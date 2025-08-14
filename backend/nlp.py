# backend/nlp.py
import os, json, time
from typing import List, Dict
from huggingface_hub import InferenceClient
from dotenv import load_dotenv

load_dotenv()
HF_API_KEY = os.getenv("HF_API_KEY")

# Using 'google/flan-t5-base' for better performance on the free Inference API
client = InferenceClient(model="google/flan-t5-base", token=HF_API_KEY)

SYSTEM_PROMPT = """You are a clinical text parser. Extract medications from the note.
Return STRICT JSON (no markdown) with this schema:
{
  "medications": [
    {"name": "string", "dose": number|null, "unit": "string|null", "frequency": "string|null"}
  ]
}
Rules:
- Normalize names to generic if obvious (e.g., acetaminophen for Tylenol).
- dose must be a number (no units); unit separate (e.g., "mg").
- If you are unsure, set fields to null.
- Output ONLY JSON.
"""

def _ask_llm(text: str, max_new_tokens=300) -> str:
    last_error = None
    for i in range(4):
        try:
            # A simple prompt for Flan-T5 models
            prompt = f"{SYSTEM_PROMPT}\n\n{text}"
            resp = client.text_generation(
                prompt=prompt,
                max_new_tokens=max_new_tokens,
                temperature=0.1,
                do_sample=False,
                return_full_text=False,
            )
            return resp
        except Exception as e:
            print(f"Hugging Face API call failed (attempt {i+1}): {e}")
            last_error = e
            time.sleep(1.5 * (i + 1))
            
    raise RuntimeError(f"Hugging Face call failed after multiple retries. Last error: {last_error}")

def extract_medications(text: str) -> List[Dict]:
    raw = _ask_llm(text)
    s = raw.strip()
    try:
        data = json.loads(s)
        meds = data.get("medications", [])
    except Exception:
        meds = []
    
    norm = []
    for m in meds:
        norm.append({
            "name": str(m.get("name","")).strip(),
            "dose": float(m["dose"]) if isinstance(m.get("dose"), (int,float)) else None,
            "unit": (m.get("unit") or None),
            "frequency": (m.get("frequency") or None),
        })
    return [x for x in norm if x["name"]]