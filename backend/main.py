# backend/main.py
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
import requests
from dotenv import load_dotenv

# Import your business logic and schemas
from .schemas import AnalyzeResponse
from .rules import find_interactions, dosage_for, suggest_alternatives
from .data_loader import DataStore
from .nlp import extract_medications

# Load environment variables
load_dotenv()
HF_API_KEY = os.getenv("HF_API_KEY")

if not HF_API_KEY:
    raise ValueError("HF_API_KEY not found in .env")

# FastAPI app
app = FastAPI(title="RxGuideAI", version="1.0.0")

# Consolidated Pydantic model for incoming requests
class DrugRequest(BaseModel):
    age: int
    drugs: Optional[List[str]] = None
    text: Optional[str] = None

# Initialize the data store once to avoid reloading files on every request
store = DataStore()

@app.get("/")
def home():
    return {"message": "RxGuideAI API is running!"}

@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: DrugRequest):
    # Determine the drugs to analyze based on the request
    drugs_to_analyze = []
    if request.text:
        # If unstructured text is provided, use NLP to extract drugs
        meds = extract_medications(request.text)
        drugs_to_analyze = [m["name"] for m in meds if m["name"]]
    elif request.drugs:
        # Otherwise, use the provided list of drugs
        drugs_to_analyze = request.drugs
    
    # Normalize the list of drugs
    normalized_drugs = store.normalize_list(drugs_to_analyze)

    # Step 1: Detect interactions
    # `find_interactions` takes two arguments
    interactions = find_interactions(normalized_drugs, store)

    # Step 2: Dosage recommendations
    # `dosage_for` takes three arguments: drug, age, and store
    dosages = [
        dosage_for(drug, request.age, store) for drug in normalized_drugs
    ]

    # Step 3: Alternative suggestions
    # `suggest_alternatives` takes four arguments: drugs, age, interactions, and store
    alternatives = suggest_alternatives(normalized_drugs, request.age, interactions, store)

    return AnalyzeResponse(
        normalized_drugs=normalized_drugs,
        interactions=interactions,
        dosages=dosages,
        alternatives=alternatives
    )