import pandas as pd
from pathlib import Path
from rapidfuzz import process, fuzz

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

class DataStore:
    def __init__(self):
        self.ddi = pd.read_csv(DATA_DIR / "ddi_pairs.csv").assign(
            drug1=lambda d: d["drug1"].str.lower().str.strip(),
            drug2=lambda d: d["drug2"].str.lower().str.strip(),
        )
        self.ages = pd.read_csv(DATA_DIR / "ages_dosage.csv").assign(
            drug=lambda d: d["drug"].str.lower().str.strip()
        )
        self.classes = pd.read_csv(DATA_DIR / "drug_classes.csv").assign(
            drug=lambda d: d["drug"].str.lower().str.strip()
        )
        syn = pd.read_csv(DATA_DIR / "synonyms.csv")
        self.synonyms = {r["brand"].lower().strip(): r["generic"].lower().strip() for _, r in syn.iterrows()}
        # For fuzzy matching fallback:
        self.known_drugs = sorted(set(self.ages["drug"]).union(self.classes["drug"]).union(self.ddi["drug1"]).union(self.ddi["drug2"]))

    def normalize_drug(self, name: str) -> str:
        n = name.lower().strip()
        if n in self.synonyms:
            return self.synonyms[n]
        if n in self.known_drugs:
            return n
        # fuzzy match if close enough
        match, score, _ = process.extractOne(n, self.known_drugs, scorer=fuzz.WRatio)
        return match if score >= 90 else n

    def normalize_list(self, drugs):
        return [self.normalize_drug(d) for d in drugs if d and d.strip()]
