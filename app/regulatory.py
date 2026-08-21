def classify(score):
    if score >= 0.80: return "Skin Sens. 1A (strong sensitizer)"
    if score >= 0.60: return "Skin Sens. 1B (moderate sensitizer)"
    if score >= 0.40: return "Inconclusive — 2-of-3 assay needed"
    return "Not classified (non-sensitizer)"

def recommended_assays(cls, conf):
    recs = []
    if "1A" in cls:
        # Strong sensitizer: confirm with all three OECD assays.
        recs += ["OECD 442C DPRA", "OECD 442D KeratinoSens", "OECD 442E h-CLAT"]
    elif "1B" in cls:
        recs += ["OECD 442C DPRA", "OECD 442D KeratinoSens"]
        if conf < 0.70:
            recs.append("OECD 442E h-CLAT")
    elif "Inconclusive" in cls:
        recs += ["OECD 442D KeratinoSens", "OECD 442C DPRA", "OECD 442E h-CLAT"]
    else:
        recs += ["No further testing required"]
    return recs
