import os
import requests
from dotenv import load_dotenv

load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY")
MODEL = "ibm-granite/granite-3.3-2b-instruct"
API_URL = f"https://api-inference.huggingface.co/models/{MODEL}"
HEADERS = {"Authorization": f"Bearer {HF_API_KEY}"}

def extract_drug_info(text: str):
    payload = {"inputs": f"Extract drug names from: {text}"}
    response = requests.post(API_URL, headers=HEADERS, json=payload)
    try:
        data = response.json()
        # Mock extraction for now
        return {"drugs": ["aspirin", "ibuprofen"]}
    except Exception:
        return {"drugs": []}
