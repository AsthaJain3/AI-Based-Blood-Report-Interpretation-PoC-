from pydantic import BaseModel
from typing import List, Optional, Dict

class Biomarker(BaseModel):
    name: str
    value: float
    unit: str
    category: str # CBC, Metabolic, Lipid, Thyroid, Other
    is_analyzed: bool
    status: str  # "Normal", "Low", "High", "Uncertain", "Detected", "Not Detected"
    color: str   # "red", "green", "yellow", "gray"
    raw_value: Optional[str] = None
    range_min: Optional[float] = None
    range_max: Optional[float] = None
    explanation: Optional[str] = None

class PanelSummary(BaseModel):
    what_this_means: List[str]
    common_reasons: List[str]
    who_to_consult: Dict[str, str] # {"doctor": "...", "note": "..."}

class PatientDetails(BaseModel):
    name: Optional[str] = None
    age: Optional[str] = None
    gender: Optional[str] = None
    report_date: Optional[str] = None
    sample_id: Optional[str] = None

class Recommendations(BaseModel):
    diet: List[str]
    lifestyle: List[str]

class AnalysisResult(BaseModel):
    biomarkers: List[Biomarker]
    health_score: float
    summary: str
    panel_summaries: Optional[Dict[str, PanelSummary]] = {}
    recommendations: Optional[Recommendations] = None
    comparison: Optional[str] = None
    raw_text: Optional[str] = None
    patient_details: Optional[PatientDetails] = None
    debug_logs: Optional[List[str]] = []

class UploadResponse(BaseModel):
    filename: str
    analysis: AnalysisResult
