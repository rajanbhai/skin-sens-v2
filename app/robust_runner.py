# Run the pipeline over many CAS entries, tolerating per-item failures.
from . import pipeline
from . import toxcast_ref
from . import llm_support
from .config import SENSITIZER_CUTOFF, NON_SENSITIZER_CUTOFF

def run_many(identifiers, llm_mode="offline"):
    advisor = llm_support.LLMAdvisor(mode=llm_mode)
    rows = []
    for ident in identifiers:
        ident = ident.strip()
        if not ident:
            continue
        try:
            res = pipeline.predict(ident)
            if res["chemistry"].get("error"):
                rows.append({"CAS": ident, "Status": "SKIPPED", "Score": None,
                             "GHS": res["regulation"]["ghs_class"],
                             "Reason": res["chemistry"]["error"]})
                continue
            score = res["statistics"]["sensitization_score"]
            conf  = res["statistics"]["confidence"]
            ghs   = res["regulation"]["ghs_class"]
            tox   = toxcast_ref.lookup_compound(ident)
            llm   = advisor.interpret(ident, res["chemistry"].get("matched_alerts", []),
                                      tox, score, conf, ghs)
            res["llm"] = {"text": llm.get("llm_text","")[:2000],
                          "confidence": llm.get("llm_confidence"),
                          "source": llm.get("source", "rule-fallback")}
            res["InSilicoVerdict"] = _verdict(score)
            res["ToxCastHits"] = len(tox.get("hit_calls", []))
            rows.append(res)
        except Exception as e:
            rows.append({"CAS": ident, "Status": "SKIPPED", "Score": None,
                         "GHS": "ERROR", "Reason": str(e)})
    return rows

def _verdict(score):
    if score is None: return "UNKNOWN"
    if score >= SENSITIZER_CUTOFF: return "SENSITIZER"
    if score <= NON_SENSITIZER_CUTOFF: return "NON-SENSITIZER"
    return "INCONCLUSIVE"

def print_table(rows):
    from . import pipeline
    for r in rows:
        if r.get("chemistry", {}).get("error") or r.get("Status") == "SKIPPED":
            ident = r.get("input_id") or r.get("CAS", "?")
            print(f"[SKIP] {ident}: {r.get('chemistry', {}).get('error') or r.get('Reason','')}")
            continue
        ident = r.get("input_id") or r.get("CAS", "?")
        score = r["statistics"]["sensitization_score"]
        conf  = r["statistics"]["confidence"]
        ghs   = r["regulation"]["ghs_class"]
        llm   = r.get("llm") or {}
        print("-"*64)
        print(f"Input {ident}  |  Score {score}  Conf {conf}  |  {ghs}")
        print(f"  Verdict: {r.get('InSilicoVerdict','?')}  |  ToxCast hits: {r.get('ToxCastHits',0)}  |  LLM(src:{llm.get('source','rule-fallback')})")
        if llm.get("text"): print(f"  LLM: {llm['text']}")
    print("="*64)
