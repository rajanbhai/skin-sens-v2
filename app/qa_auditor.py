import hashlib, json
from datetime import datetime, timezone

def audit(res, identifier):
    payload = json.dumps({"input": identifier,
        "smiles": res["chemistry"].get("smiles"),
        "score": res["statistics"]["sensitization_score"],
        "cls": res["regulation"]["ghs_class"]}, sort_keys=True)
    cs = hashlib.sha256(payload.encode()).hexdigest()[:12]
    issues = []
    if res["chemistry"].get("error"): issues.append("Structure unresolved")
    if res["statistics"]["confidence"] < 0.50: issues.append("Low confidence")
    return {"audit_id": f"QA-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M')}-{cs}",
            "checksum": cs,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "sign_off": "APPROVED" if not issues else "REQUIRES_MANUAL_REVIEW",
            "issues": issues}
