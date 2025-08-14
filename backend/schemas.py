from typing import Any, Optional, List, Dict
from pydantic import BaseModel, Field

# Re-using your existing models, but simplifying the final response model
class DrugItem(BaseModel):
    name: str
    dose: Optional[float] = None
    unit: Optional[str] = None
    frequency: Optional[str] = None

class Interaction(BaseModel):
    drug1: str
    drug2: str
    severity: str
    mechanism: Optional[str] = None
    guidance: Optional[str] = None

class DosageRec(BaseModel):
    drug: str
    age_band: str
    recommended_dose: Optional[str] = None
    notes: Optional[str] = None

class Alternative(BaseModel):
    problematic_drug: str
    alternatives: List[str] = Field(default_factory=list)
    rationale: str = "Same class; avoids known interactions; age-safe"

# Consolidated and clean response model
class AnalyzeResponse(BaseModel):
    normalized_drugs: List[str]
    interactions: List[Interaction]
    dosages: List[DosageRec]
    alternatives: List[Alternative]