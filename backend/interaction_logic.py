# backend/interaction_logic.py

# Example database (you can replace with real data)
from backend.nlp_utils import extract_drug_info

DRUG_DATABASE = {
    "aspirin": {"interactions": ["ibuprofen"], "dosage_by_age": {30: "75mg", 60: "50mg"}},
    "ibuprofen": {"interactions": ["aspirin"], "dosage_by_age": {30: "200mg", 60: "150mg"}},
}


DRUG_INTERACTIONS = {
    ("warfarin", "ibuprofen"): "Increased risk of bleeding.",
    ("simvastatin", "clarithromycin"): "Increased risk of muscle damage."
}

AGE_DOSAGE_GUIDELINES = {
    "ibuprofen": {
        "child": "10 mg/kg every 6-8 hours",
        "adult": "200-400 mg every 4-6 hours",
        "senior": "Lower dose advised due to kidney risk"
    },
    "warfarin": {
        "child": "Dosage based on INR monitoring",
        "adult": "2-10 mg daily",
        "senior": "Lower initial dose to avoid bleeding"
    }
}

ALTERNATIVES = {
    "ibuprofen": ["acetaminophen"],
    "warfarin": ["dabigatran", "apixaban"]
}

def detect_interactions(drugs):
    interactions = []
    for i in range(len(drugs)):
        for j in range(i + 1, len(drugs)):
            pair = (drugs[i].lower(), drugs[j].lower())
            reverse_pair = (drugs[j].lower(), drugs[i].lower())
            if pair in DRUG_INTERACTIONS:
                interactions.append(DRUG_INTERACTIONS[pair])
            elif reverse_pair in DRUG_INTERACTIONS:
                interactions.append(DRUG_INTERACTIONS[reverse_pair])
    return interactions

def recommend_dosage(drug, age):
    if age < 12:
        return AGE_DOSAGE_GUIDELINES.get(drug.lower(), {}).get("child", "No data")
    elif age > 65:
        return AGE_DOSAGE_GUIDELINES.get(drug.lower(), {}).get("senior", "No data")
    else:
        return AGE_DOSAGE_GUIDELINES.get(drug.lower(), {}).get("adult", "No data")

def suggest_alternatives(drug):
    return ALTERNATIVES.get(drug.lower(), ["No alternatives found"])

def analyze_drugs(text: str, age: int | None):
    extracted = extract_drug_info(text)
    drugs = [d.lower() for d in extracted.get("drugs", [])]
    results = {"drugs_found": drugs, "interactions": [], "dosage_recommendations": {}}

    # Check interactions
    for drug in drugs:
        if drug in DRUG_DATABASE:
            for interaction in DRUG_DATABASE[drug]["interactions"]:
                if interaction in drugs:
                    results["interactions"].append((drug, interaction))

    # Age-specific dosage
    if age:
        for drug in drugs:
            if drug in DRUG_DATABASE:
                closest_age = min(DRUG_DATABASE[drug]["dosage_by_age"], key=lambda x: abs(x - age))
                results["dosage_recommendations"][drug] = DRUG_DATABASE[drug]["dosage_by_age"][closest_age]

    return results