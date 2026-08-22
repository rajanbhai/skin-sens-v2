import os, sys

# Add project root so `app` is importable
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app import robust_runner
from app import pipeline

app = FastAPI(title="Skin Sensitization Predictor v2")
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates"))

# Prefer OpenAI if key present, else offline rule-fallback (Ollama won't run on Render)
def _llm_mode():
    if os.environ.get("OPENAI_API_KEY"):
        return "openai"
    return "offline"

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        name="index.html",
        request=request,
        context={"report": None, "input": ""},
    )

@app.post("/predict", response_class=HTMLResponse)
async def do_predict(request: Request, identifier: str = Form(...)):
    identifier = identifier.strip()
    if not identifier:
        return templates.TemplateResponse(name="index.html", request=request,
                                          context={"report": "<p class='err'>Enter a CAS number or name.</p>", "input": identifier})
    # split comma/space separated; robust runner handles each
    ids = [x.strip() for x in identifier.replace(";", ",").split(",") if x.strip()]
    rows = list(robust_runner.run_many(ids, llm_mode=_llm_mode()))
    reports = []
    for r in rows:
        if r.get("chemistry", {}).get("error"):
            reports.append(f"<pre class='err'>{r.get('input_id','?')}: could not resolve</pre>")
        else:
            reports.append(f"<pre>{pipeline.pretty_report(r)}</pre>")
    html = "<hr>".join(reports)
    return templates.TemplateResponse(name="index.html", request=request,
                                      context={"report": html, "input": identifier})
