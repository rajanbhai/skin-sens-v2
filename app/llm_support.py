# LLM-based prediction support with rule fallback.
# Modes: anthropic | openai | ollama | offline
import os, json

class LLMAdvisor:
    def __init__(self, mode="offline"):
        self.mode = mode
        self.client = None
        self._init_client()

    def _init_client(self):
        try:
            if self.mode == "anthropic":
                import anthropic
                self.client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
            elif self.mode == "openai":
                from openai import OpenAI
                self.client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        except Exception as e:
            print(f"LLM init failed ({e}); falling back to offline rule mode.")
            self.mode = "offline"

    # ---- Build the prompt from pipeline outputs ----
    def _build_prompt(self, cas, alerts, toxcast, score, confidence, ghs):
        alert_lines = ", ".join(a["name"] for a in alerts) or "none"
        return (f"Assess this chemical for skin sensitization.\n"
                f"CAS: {cas}\n"
                f"Electrophilic alerts detected: {alert_lines}\n"
                f"ToxCast evidence: {json.dumps(toxcast, default=str)}\n"
                f"Rule-based score: {score} (confidence {confidence}), GHS: {ghs}\n"
                f"Reply in 3 short bullet points: (1) agreement with rule score, "
                f"(2) key sensitization mechanism, (3) recommended regulatory assay. "
                f"Also give a predicted 0-1 confidence (0.0-1.0) on the last line as only a number.")

    # ---- Public method ----
    def interpret(self, cas, alerts, toxcast, score, confidence, ghs):
        try:
            if self.mode == "offline":
                return self._rule_fallback(score, confidence)
            prompt = self._build_prompt(cas, alerts, toxcast, score, confidence, ghs)
            return self._call(prompt)
        except Exception as e:
            return {"llm_error": str(e), **self._rule_fallback(score, confidence)}

    # ---- Provider calls ----
    def _call(self, prompt):
        if self.mode == "anthropic":
            r = self.client.messages.create(
                model=os.environ.get("ANTHROPIC_MODEL", "claude-3-5-haiku-latest"),
                max_tokens=500, messages=[{"role": "user", "content": prompt}])
            text = r.content[0].text
        elif self.mode == "openai":
            r = self.client.chat.completions.create(
                model="gpt-4o-mini", max_tokens=500,
                messages=[{"role": "user", "content": prompt}])
            text = r.choices[0].message.content
        elif self.mode == "ollama":
            import urllib.request, json
            payload = json.dumps({"model": "llama3.2:1b", "prompt": prompt, "stream": False}).encode()
            req = urllib.request.Request("http://localhost:11434/api/generate", data=payload,
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read())
            text = data.get("response", "")
        else:
            text = self._rule_fallback_text()
        return self._parse(text, score=0)

    # ---- Rule fallback (no network) ----
    def _rule_fallback(self, score, confidence):
        return {"llm_text": "No LLM available. Rule-based assessment used.",
                "llm_confidence": round(confidence, 2),
                "source": "rule-fallback"}

    def _rule_fallback_text(self):
        return "No LLM available. Rule-based assessment used. LLM_CF: 0.5"

    def _parse(self, text, score):
        # try to pull a trailing numeric confidence off the last line
        cf = None
        lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
        if lines:
            try:
                cf = float(lines[-1])
            except ValueError:
                try:
                    import re
                    m = re.search(r"(\d\.\d{1,3})", lines[-1])
                    cf = float(m.group(1)) if m else None
                except Exception:
                    cf = None
        return {"llm_text": text,
                "llm_confidence": round(min(cf, 1.0), 2) if cf is not None else None,
                "source": self.mode}
