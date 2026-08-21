from . import resolve, chemist, toxicologist, statistician, regulatory, qa_auditor

def predict(identifier):
    record = resolve.resolve_compound(identifier)
    chem = chemist.analyze_structure(record)
    if "error" in chem:

        return {"input_id": identifier, "chemistry": chem, "toxicology": {},
                "statistics": {"sensitization_score": None, "confidence": 0.0},
                "regulation": {"ghs_class": "ERROR — could not resolve", "recommended_assays": []},
                "qa": {"sign_off": "REQUIRES_MANUAL_REVIEW", "issues": [chem["error"]], "audit_id": "N/A"}}
    aop = toxicologist.interpret_aop(chem)
    score = statistician.compute_sensitization_score(aop)
    conf = statistician.confidence_estimate(chem, aop)
    ghs = regulatory.classify(score)
    assays = regulatory.recommended_assays(ghs, conf)
    result = {"input_id": identifier, "chemistry": chem, "toxicology": aop,
              "statistics": {"sensitization_score": score, "confidence": conf},
              "regulation": {"ghs_class": ghs, "recommended_assays": assays}}
    result["qa"] = qa_auditor.audit(result, identifier)
    return result

def pretty_report(r):
    c = r["chemistry"]
    L = ["="*60, "SKIN SENSITIZATION PREDICTION", f"Input: {r['input_id']}"]
    if "error" in c:
        L += ["❌ " + c["error"], f"   sign-off: {r['qa']['sign_off']}", "="*60]
        return "\n".join(L)
    L += [f"SMILES: {c.get('smiles')}",
          f"MW: {c.get('molecular_weight',0):.1f}  LogP: {c.get('logp',0):.2f}",
          "-"*60, "BOT 1 (Chemist) — Alerts:"]
    for a in c.get("matched_alerts", []):
        L.append(f"   ⚠ {a['name']} ({a['tier']})")
    if not c.get("matched_alerts"): L.append("   No structural alerts")
    L += ["-"*60, "BOT 2 (Toxicologist) — AOP:",
          *[f"   {k}: {v}" for k,v in r["toxicology"].items()],
          "-"*60, "BOT 3 (Statistician):",
          f"   Score: {r['statistics']['sensitization_score']}  Confidence: {r['statistics']['confidence']}",
          "-"*60, "BOT 4 (Regulatory):", f"   GHS: {r['regulation']['ghs_class']}",
          *[f"   → {x}" for x in r["regulation"]["recommended_assays"]],
          "-"*60, "BOT 5 (QA):", f"   ID: {r['qa'].get('audit_id','N/A')}",
          f"   Sign-off: {r['qa']['sign_off']}",
          "-"*60, "BOT 6 (LLM Advisor):"]
    llm = r.get("llm") or {}
    llm_text = (llm.get("text") or "").strip()
    if llm_text:
        L += [f"   {line}" for line in llm_text.splitlines()]
    else:
        L.append("   (no LLM text)")
    cf = llm.get("confidence")
    if cf is not None:
        L.append(f"   LLM confidence: {cf}")
    L.append(f"   source: {llm.get('source', 'rule-fallback')}")
    L.append("="*60)
    return "\n".join(L)
