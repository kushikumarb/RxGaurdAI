# RxSafe (Demo)

**Stack**: FastAPI (backend), Streamlit (frontend), Hugging Face Inference API (Granite 3.2 2B Instruct), Python.

> ⚠️ Demo only — Replace dosage/interaction CSVs with authoritative sources before real use.

## Run
- `pip install -r requirements.txt`
- Put `HF_API_KEY=...` in `.env`
- `uvicorn backend.main:app --reload --port 8000`
- `streamlit run frontend/app.py`

## Endpoints
- `POST /extract` → {text} → {medications[]}
- `POST /interactions` → {drugs[]} → {interactions[]}
- `POST /dosage` → {drugs:[{drug,age}]} → {dosages[]}
- `POST /alternatives` → {drugs[], age} → {suggestions[]}
- `POST /analyze` → {age, drugs?[], text?} → combined result

## Replace Data
- `data/ddi_pairs.csv` (pairwise interactions, severity)
- `data/ages_dosage.csv` (age bands, doses)
- `data/drug_classes.csv` (class mapping)
- `data/synonyms.csv` (brand→generic)

## Notes
- Uses HF Inference Client to call `ibm-granite/granite-3.2-2b-instruct`.
- Defensive retries for HF 503 cold starts.
