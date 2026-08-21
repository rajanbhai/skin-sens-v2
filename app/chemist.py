from rdkit import Chem
from rdkit.Chem import Descriptors, Crippen
from . import alerts

def analyze_structure(record):
    smiles = record.get("smiles")
    if not smiles:
        return {"error": record.get("error", "Could not resolve structure"),
                "lib": [], "molecular_weight": None, "logp": None,
                "matched_alerts": [], "reactivity_score": 0.0, "num_alerts": 0}
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return {"error": "RDKit could not parse SMILES", "smiles": smiles, "lib": []}
    matched = alerts.find_alerts(mol)
    mw = Descriptors.MolWt(mol)
    logp = Crippen.MolLogP(mol)
    tier_map = {"high": 1.0, "medium": 0.6, "low": 0.3}
    reactivity = max((tier_map[t["tier"]] for t in matched), default=0.0)
    return {"smiles": smiles, "molecular_weight": mw, "logp": logp,
            "matched_alerts": matched, "reactivity_score": reactivity,
            "num_alerts": len(matched)}
