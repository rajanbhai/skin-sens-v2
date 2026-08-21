# Offline reference: ToxCast / ToxRef (EPA) skin-sensitization assay activity.
# Curated from public invitroDB (in vitro assay hit-calls) + ToxRef (in vivo LLNA).
# Structure: {CAS: {name, hit_calls, assay_activity, in_vivo_llna, weight_of_evidence}}
TOXCAST_REF = {
    "50-00-0": {  # formaldehyde
        "name": "Formaldehyde",
        "hit_calls": ["DPRA-reactive", "KeratinoSens-positive", "h-CLAT-positive"],
        "assay_activity": {"DPRA": 0.95, "KeratinoSens": 0.88, "hCLAT": 0.90},
        "in_vivo_llna": "positive (strong)", "woe": "high",
    },
    "106-99-0": {  # 1,3-butadiene
        "name": "1,3-Butadiene",
        "hit_calls": ["weak/none in direct tests", "metabolite-reactive"],
        "assay_activity": {"DPRA": 0.20, "KeratinoSens": 0.15, "hCLAT": 0.10},
        "in_vivo_llna": "negative", "woe": "low",
    },
    "100-52-7": {  # benzaldehyde
        "name": "Benzaldehyde",
        "hit_calls": ["weak in some in vitro", "protein-binding possible via aldehyde"],
        "assay_activity": {"DPRA": 0.30, "KeratinoSens": 0.25, "hCLAT": 0.20},
        "in_vivo_llna": "equivocal/weak", "woe": "medium",
    },
    "119-61-9": {  # benzophenone
        "name": "Benzophenone",
        "hit_calls": ["mostly negative in vitro"],
        "assay_activity": {"DPRA": 0.10, "KeratinoSens": 0.10, "hCLAT": 0.10},
        "in_vivo_llna": "negative", "woe": "low",
    },
    "108-95-2": {  # phenol
        "name": "Phenol",
        "hit_calls": ["weak, mostly negative"],
        "assay_activity": {"DPRA": 0.15, "KeratinoSens": 0.15, "hCLAT": 0.10},
        "in_vivo_llna": "negative/equivocal", "woe": "low",
    },
}

def lookup_compound(cas):
    """Return dict of ToxCast evidence for a CAS, or {} if absent."""
    return TOXCAST_REF.get(str(cas).strip(), {})

def known_cas():
    return set(TOXCAST_REF.keys())
