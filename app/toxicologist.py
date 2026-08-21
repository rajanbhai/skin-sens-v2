from math import exp

def logistic(x, k=1.0, x0=0.0):
    return 1.0 / (1.0 + exp(-k * (x - x0)))

# Alert-name fragments -> KE multipliers vs reactivity-derived baseline.
# Strong electrophiles (high protein-binding) get boosted KE1/KE2/KE3.
ALERT_KE_BOOST = {
    "Aldehyde":        {"KE1": 0.28, "KE2": 0.22, "KE3": 0.20},
    "Anhydride":       {"KE1": 0.28, "KE2": 0.22, "KE3": 0.18},
    "Isocyanate":      {"KE1": 0.26, "KE2": 0.22, "KE3": 0.20},
    "Benzoquinone":    {"KE1": 0.24, "KE2": 0.20, "KE3": 0.18},
    "Epoxide":         {"KE1": 0.22, "KE2": 0.18, "KE3": 0.16},
    "unsaturated carbonyl": {"KE1": 0.20, "KE2": 0.18, "KE3": 0.16},
    "Alpha-halo carbonyl":  {"KE1": 0.22, "KE2": 0.18, "KE3": 0.16},
    "Aromatic amine":  {"KE1": 0.12, "KE2": 0.14, "KE3": 0.15},
    "Hydroquinone":    {"KE1": 0.12, "KE2": 0.12, "KE3": 0.12},
    "Primary aliphatic amine": {"KE1": 0.05, "KE2": 0.05, "KE3": 0.05},
}

def interpret_aop(chem):
    # Baseline from reactivity score (as before).
    ke1 = logistic(chem["reactivity_score"] * 3.0)
    ke2 = logistic(chem["reactivity_score"] * 2.2)
    ke3 = logistic(chem["reactivity_score"] * 2.5)

    # Boost from matched structural alerts (take strongest per KE).
    alerts = chem.get("matched_alerts", [])
    boost1 = boost2 = boost3 = 0.0
    for a in alerts:
        name = a.get("name", "")
        for frag, b in ALERT_KE_BOOST.items():
            if frag in name:
                boost1 = max(boost1, b["KE1"])
                boost2 = max(boost2, b["KE2"])
                boost3 = max(boost3, b["KE3"])
    return {"KE1_protein_binding": round(min(ke1 + boost1, 0.99), 3),
            "KE2_keratinocyte":    round(min(ke2 + boost2, 0.99), 3),
            "KE3_dendritic_cell":  round(min(ke3 + boost3, 0.99), 3)}
