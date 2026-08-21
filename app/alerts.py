from rdkit import Chem

ALERTS = [
    ("Aldehyde (carbonyl-H)", "[CX3H1](=[OX1])[#6]", "high"),
    ("Aldehyde (H2C=O)",      "[CX3H2]=[OX1]",        "high"),
    ("Alpha-beta unsaturated carbonyl", "[CX3](=O)[CX3]=[CX3]", "high"),
    ("Epoxide", "[OX2]1[CX4][CX4]1", "high"),
    ("Aromatic amine", "[NX3;H2;!$(NC=O)]c", "medium"),
    ("Hydroquinone", "OC1=CC=C(O)C=C1", "medium"),
    ("Benzoquinone", "O=C1C=CC(=O)C=C1", "high"),
    ("Alpha-halo carbonyl", "[CX3](=O)[CX4][Cl,Br,I]", "high"),
    ("Isocyanate", "[NX1]=[CX2]=[OX1]", "high"),
    ("Primary aliphatic amine", "[NX3;H2;!$(NC=O)][CX4]", "low"),
    ("Michael acceptor (nitrile)", "[CX3]#[NX1]", "medium"),
    ("Anhydride", "[CX3](=O)[OX2][CX3](=O)", "high"),
]

def find_alerts(mol):
    if mol is None: return []
    found = []
    for name, smarts, tier in ALERTS:
        p = Chem.MolFromSmarts(smarts)
        if p and mol.HasSubstructMatch(p):
            found.append({"name": name, "tier": tier})
    return found
