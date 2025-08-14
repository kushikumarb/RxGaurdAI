from typing import List, Tuple, Dict
import itertools

def find_interactions(drugs: List[str], store) -> List[Dict]:
    pairs = set()
    for a, b in itertools.combinations(sorted(set(drugs)), 2):
        pairs.add((a, b))
    hits = []
    for a, b in pairs:
        mask1 = (store.ddi["drug1"] == a) & (store.ddi["drug2"] == b)
        mask2 = (store.ddi["drug1"] == b) & (store.ddi["drug2"] == a)
        row = store.ddi[mask1 | mask2]
        if len(row):
            r = row.iloc[0]
            hits.append(dict(
                drug1=a, drug2=b,
                severity=r.get("severity", ""),
                mechanism=r.get("mechanism", ""),
                guidance=r.get("guidance", "")
            ))
    # sort by severity (major > moderate > minor)
    order = {"major": 0, "moderate": 1, "minor": 2}
    hits.sort(key=lambda x: order.get(str(x["severity"]).lower(), 9))
    return hits

def dosage_for(drug: str, age: int, store) -> Dict:
    row = store.ages[store.ages["drug"] == drug]
    if row.empty:
        return dict(drug=drug, age_band="unknown", recommended_dose=None, notes="No local dosage record")
    r = row.iloc[0]
    # pick pediatric if age within min_age..max_age and max_age <=12 as crude demo
    if age <= int(r.get("max_age", 12)):
        rec = r.get("pediatric_dose_mg")
        band = f"pediatric (≤{int(r.get('max_age',12))}y)"
        dose_text = f"{rec} {r.get('unit','mg')} (demo)" if rec else None
    else:
        rec = r.get("adult_dose_mg")
        band = "adult"
        dose_text = f"{rec} {r.get('unit','mg')} (demo)" if rec else None

    return dict(drug=drug, age_band=band, recommended_dose=dose_text, notes=r.get("notes",""))

def suggest_alternatives(drugs: List[str], age: int, interactions: List[Dict], store) -> List[Dict]:
    # Mark drugs involved in major/moderate interactions as problematic
    problematic = set()
    for hit in interactions:
        if str(hit["severity"]).lower() in {"major", "moderate"}:
            problematic.update([hit["drug1"], hit["drug2"]])

    suggestions = []
    for bad in sorted(problematic):
        # find same-class candidates not already in regimen
        row = store.classes[store.classes["drug"] == bad]
        if row.empty:
            suggestions.append(dict(problematic_drug=bad, alternatives=[], rationale="No class info"))
            continue
        cls = row.iloc[0]["class"]
        candidates = store.classes[store.classes["class"] == cls]["drug"].tolist()
        # exclude current drugs and itself
        candidates = [c for c in candidates if c not in drugs and c != bad]
        # age-safety: ensure we have a dosage record for this age
        age_ok = []
        for c in candidates:
            r = store.ages[store.ages["drug"] == c]
            if r.empty: 
                continue
            r = r.iloc[0]
            if age <= int(r.get("max_age", 12)) or age >= int(r.get("min_age", 0)):
                age_ok.append(c)
        # avoid new interactions with remaining drugs
        safe = []
        others = [d for d in drugs if d != bad]
        for c in age_ok:
            test = find_interactions(others + [c], store)
            severities = {str(h["severity"]).lower() for h in test}
            if not ({"major","moderate"} & severities):
                safe.append(c)
        suggestions.append(dict(problematic_drug=bad, alternatives=safe[:5], rationale="Same class; no major/moderate interactions found; age-compatible"))
    return suggestions
