from .config import KE_WEIGHTS

def compute_sensitization_score(aop):
    raw = (aop["KE1_protein_binding"]*KE_WEIGHTS["protein_binding"] +
           aop["KE2_keratinocyte"]*KE_WEIGHTS["keratinocyte"] +
           aop["KE3_dendritic_cell"]*KE_WEIGHTS["dendritic_cell"] +
           aop["KE1_protein_binding"]*KE_WEIGHTS["toxicology_woe"])
    return round(raw, 3)

def confidence_estimate(chem, aop):
    n = chem["num_alerts"]
    base = 0.85 if n >= 2 else (0.70 if n == 1 else 0.45)
    if chem["molecular_weight"] > 800: base -= 0.15
    if chem["logp"] > 8 or chem["logp"] < -4: base -= 0.10
    return round(min(1.0, max(0.0, base)), 2)
