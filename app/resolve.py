import json, urllib.request, urllib.parse
from rdkit import Chem

LOCAL_DB = "data/reference_db.json"

def load_local_db():
    try:
        with open(LOCAL_DB) as f:
            return json.load(f)
    except Exception:
        return {}

def resolve_compound(identifier: str) -> dict:
    record = {"input": identifier, "smiles": None,
              "inchi": None, "mw": None, "alias": None}
    local = load_local_db()
    key = identifier.strip().upper()
    if key in local:
        record.update(local[key]); record["source"] = "local-db"
        return record
    prop = "CanonicalSMILES,InChI,MolecularWeight,IUPACName"
    url = ("https://pubchem.ncbi.nlm.nih.gov/rest/pug/"
           f"compound/{urllib.parse.quote(identifier)}/property/{prop}/JSON")
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            d = json.loads(r.read())
        p = d["PropertyTable"]["Properties"][0]
        record = {"input": identifier, "smiles": p.get("CanonicalSMILES"),
                  "inchi": p.get("InChI"), "mw": p.get("MolecularWeight"),
                  "alias": p.get("IUPACName"), "source": "pubchem"}
    except Exception:
        record["error"] = f"Could not resolve '{identifier}'."
    return record

def to_mol(record):
    return Chem.MolFromSmiles(record.get("smiles"))
