from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import shutil
import os
from dotenv import load_dotenv

load_dotenv()

from models.schema import AnalysisResult, Biomarker, UploadResponse
from ocr.extract_text import extract_text
from parser.biomarkers import parse_biomarkers
from parser.patient_details import parse_patient_details
from rules.classify import classify_biomarker, calculate_health_score, validate_differential, REFERENCE_RANGES
from ai.explain import generate_explanations, get_summary
from utils.compare import compare_values

app = FastAPI(title="Blood Report AI PoC")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for PoC
# Storing entire AnalysisResult objects
HISTORY: List[AnalysisResult] = []

@app.get("/")
def read_root():
    return {"message": "Blood Report AI Backend is running"}

@app.post("/upload", response_model=UploadResponse)
async def upload_report(file: UploadFile = File(...)):
    # 1. Validate file
    if file.content_type not in ["application/pdf", "image/jpeg", "image/png"]:
        # Fallback check for extensions if content-type is generic
        ext = file.filename.split('.')[-1].lower()
        if ext not in ["pdf", "jpg", "jpeg", "png"]:
             raise HTTPException(status_code=400, detail="Invalid file type. Only PDF, JPG, PNG allowed.")
    
    # Read bytes
    content = await file.read()
    
    # 2. Extract Text
    text = extract_text(content, file.filename)
    if not text:
        raise HTTPException(status_code=400, detail="Could not extract text from file.")
        
    print(f"Extracted Text Preview: {text[:200]}...")

    # 3. Parse Attributes
    patient_info = parse_patient_details(text)
    print(f"DEBUG: Parsed Patient Info: {patient_info}")
    raw_biomarkers = parse_biomarkers(text)
    
    if not raw_biomarkers:
        # Fallback or empty result
        pass # We return what we found, even if empty

    # Explicitly check for Essential Biomarkers (Platelets)
    # If not found, add dummy entry so UI shows "Uncertain / Not Found" instead of hiding it
    detected_names = [b['name'] for b in raw_biomarkers]
    if "Platelets" not in detected_names:
        raw_biomarkers.append({
            "name": "Platelets",
            "value": 0.0, # Will be flagged as Uncertain by rules
            "unit": "lakh/cumm",
            "category": "CBC"
        })

    # 4. Classify & Enrich
    enriched_biomarkers = []
    
    # AI Explanations keys
    # To save time/cost, we'll request explanations for all detected items in one go
    # inside generate_explanations
    
    # First build basic enriched list without explanation
    # First build basic enriched list without explanation
    for b in raw_biomarkers:
        status, color, is_analyzed, normalized_value = classify_biomarker(b['name'], b['value'])
        enriched_biomarkers.append({
            "name": b['name'],
            "value": normalized_value,
            "unit": b['unit'],
            "category": b['category'],
            "is_analyzed": is_analyzed,
            "status": status,
            "color": color,
            "explanation": "Loading..." # Placeholder
        })
        
        # Populate range info for visualization if available
        if b['name'] in REFERENCE_RANGES:
            r_min, r_max = REFERENCE_RANGES[b['name']]
            enriched_biomarkers[-1]['range_min'] = r_min
            enriched_biomarkers[-1]['range_max'] = r_max
        
    # Validate differential sum
    validate_differential(enriched_biomarkers)
        
    # generate explanations
    explanations = generate_explanations(enriched_biomarkers)
    for b in enriched_biomarkers:
        b['explanation'] = explanations.get(b['name'], "No explanation available.")

    # 5. Calculation
    health_score = calculate_health_score(enriched_biomarkers)
    summary = get_summary(health_score, enriched_biomarkers)
    
    # 6. Comparison
    # 6. Comparison
    comparison_text = "No previous report found."
    if HISTORY:
        last_report = HISTORY[-1]
        changes_list = []
        
        for curr in enriched_biomarkers:
             # Find in last
             prev_match = next((p for p in last_report.biomarkers if p.name == curr['name']), None)
             if not prev_match:
                 continue
                 
             # 1. Direction
             curr_val = curr['value']
             prev_val = prev_match.value
             
             # Calculate % change to filter noise
             diff = curr_val - prev_val
             pct_change = (diff / prev_val) * 100 if prev_val != 0 else 0
             
             if abs(pct_change) < 5:
                 continue # Stable
                 
             direction = "Increased" if diff > 0 else "Decreased"
             
             # 2. Outcome Logic
             outcome = "Still Abnormal" # Default
             
             # statuses
             curr_status = curr['status']
             prev_status = prev_match.status
             
             if curr_status == 'Normal' and prev_status != 'Normal':
                 outcome = "Improved"
             elif curr_status != 'Normal' and prev_status == 'Normal':
                 outcome = "Worsened"
             elif curr_status == 'Normal' and prev_status == 'Normal':
                 outcome = "Stable" # Should be caught by % check usually, but if large change within normal...
                 # If large change within normal, arguably just "Changed" but user wants clinical impact. 
                 # Let's call it "Normal Variance" or just skip if we want to focus on abnormalities.
                 # User request: "Compare previous and current... Determine... closer/further from normal"
                 # If both normal, improvement is moot. Let's skip.
                 continue
             else:
                 # Both Abnormal. Check distances.
                 # Get Ref Range
                 r_min = curr.get('range_min')
                 r_max = curr.get('range_max')
                 
                 # If we don't have range on the object, try look up (Redundancy)
                 if r_min is None and curr['name'] in REFERENCE_RANGES:
                     r_min, r_max = REFERENCE_RANGES[curr['name']]
                     
                 if r_min is not None and r_max is not None:
                     def get_dist(v, mn, mx):
                         if v < mn: return mn - v
                         if v > mx: return v - mx
                         return 0
                     
                     dist_curr = get_dist(curr_val, r_min, r_max)
                     dist_prev = get_dist(prev_val, r_min, r_max)
                     
                     if dist_curr < dist_prev:
                         outcome = "Improved" # Closer to normal
                     elif dist_curr > dist_prev:
                         outcome = "Worsened" # Further from normal
                     else:
                         outcome = "Still Abnormal"
                 else:
                     outcome = "Still Abnormal" # Unknown range
             
             # Format: "Name|Direction|Outcome"
             changes_list.append(f"{curr['name']}|{direction}|{outcome}")
        
        if changes_list:
            comparison_text = "Changes: " + ", ".join(changes_list)
        else:
            comparison_text = "No significant changes from last report."

    # Generate Panel Summaries
    from ai.explain import generate_panel_summaries
    panel_summaries = generate_panel_summaries(enriched_biomarkers)

    # Convert to Pydantic models
    final_biomarkers = [Biomarker(**b) for b in enriched_biomarkers]
    
    result = AnalysisResult(
        biomarkers=final_biomarkers,
        health_score=health_score,
        summary=summary,
        panel_summaries=panel_summaries,
        comparison=comparison_text,
        raw_text=text,
        patient_details=patient_info
    )
    
    # Store history
    HISTORY.append(result)
    
    return UploadResponse(
        filename=file.filename,
        analysis=result
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
