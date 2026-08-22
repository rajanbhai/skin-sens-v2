import json, urllib.request, urllib.parse
from rdkit import Chem

LOCAL_DB = "data/reference_db.json"

def load_local_db():
    try:
        with open(LOCAL_DB) as f:
            return json.load(f)
    except Exception:
        return {}

def _pubchem_lookup(identifier):
    q = urllib.parse.quote(identifier)
    url = ("https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
           f"{q}/property/CanonicalSMILES,ConnectivitySMILES,InChI,"
           f"MolecularWeight,IUPACName/JSON")
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            d = json.loads(r.read())
        p = d["PropertyTable"]["Properties"][0]
        raw = p.get("CanonicalSMILES") or p.get("ConnectivitySMILES")
        smiles = None
        mol = Chem.MolFromSmiles(raw) if raw else None
        if mol:
            smiles = Chem.MolToSmiles(mol)
        return {"smiles": smiles, "inchi": p.get("InChI"),
                "mw": p.get("MolecularWeight"), "alias": p.get("IUPACName"),
                "source": "pubchem"}
    except Exception:
        return None

def resolve_compound(identifier: str) -> dict:
    record = {"input": identifier, "smiles": None,
              "inchi": None, "mw": None, "alias": None}
    local = load_local_db()
    key = identifier.strip().upper()
    if key in local:
        record.update(local[key]); record["source"] = "local-db"
        return record
    hit = _pubchem_lookup(identifier)
    if hit and hit.get("smiles"):
        record.update(hit)
    else:
        record["error"] = f"Could not resolve '{identifier}'."
    return record

def to_mol(record):
    return Chem.MolFromSmiles(record.get("smiles"))
