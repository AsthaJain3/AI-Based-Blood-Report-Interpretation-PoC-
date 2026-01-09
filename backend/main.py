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
from rules.classify import classify_biomarker, calculate_health_score, validate_differential
from ai.explain import generate_explanations, get_summary, generate_panel_summaries, generate_recommendations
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
    import time
    t0 = time.time()
    print(f"[PERF] Starting file read: {file.filename}")
    content = await file.read()
    t1 = time.time()
    print(f"[PERF] File read complete ({len(content)} bytes). Time: {t1-t0:.2f}s")
    
    # DEBUG Logs Container
    debug_logs = []

    # 2. Extract Text
    print(f"[PERF] Starting OCR extraction...")
    text = extract_text(content, file.filename, logs=debug_logs) # Pass logs
    t2 = time.time()
    print(f"[PERF] OCR extraction complete. Time: {t2-t1:.2f}s")
    if not text:
        raise HTTPException(status_code=400, detail="Could not extract text from file.")
        
    # DEBUG Flag
    DEBUG = True

    if DEBUG:
        msg = f"[OCR_RAW_TEXT]\n{text}"
        print(msg)
        debug_logs.append(msg)
    
    # 3. Parse Attributes
    # DEBUG: Write text to file
    with open("debug_extracted.txt", "w", encoding="utf-8") as f:
        f.write(text)
        
    patient_info = parse_patient_details(text)
    print(f"DEBUG: Parsed Patient Info: {patient_info}")
    
    raw_biomarkers = parse_biomarkers(text, logs=debug_logs) # Pass logs
    
    if not raw_biomarkers:
        # Fallback or empty result
        pass # We return what we found, even if empty

    # Explicitly check for Essential Biomarkers (Platelets)
    # If not found, add dummy entry so UI shows "Error" (Data Missing)
    detected_names = [b['name'] for b in raw_biomarkers]
    if "Platelets" not in detected_names:
        raw_biomarkers.append({
            "name": "Platelets",
            "value": -1.0, # Negative Value Triggers Error
            "unit": "", 
            "category": "CBC",
            "multiplier": 1.0
        })

    # 4. Classify & Enrich
    enriched_biomarkers = []
    
    # AI Explanations keys
    # To save time/cost, we'll request explanations for all detected items in one go
    # inside generate_explanations
    
    # First build basic enriched list without explanation
    for b in raw_biomarkers:
        # PASS Context (stored in 'unit') as range_text, and multiplier
        status, color, is_analyzed, normalized_value, final_unit = classify_biomarker(
            b['name'], 
            b['value'], 
            range_text=b['unit'], 
            is_absolute=b.get('is_abs', False),
            multiplier=b.get('multiplier', 1.0),
            logs=debug_logs # Pass logs
        )
        
        enriched_biomarkers.append({
            "name": b['name'],
            "value": normalized_value,
            "raw_value": b.get('raw_value'),
            "unit": final_unit, # Use the finalized unit (matches value scaling)
            "category": b['category'],
            "is_analyzed": is_analyzed,
            "status": status,
            "color": color,
            "explanation": "Loading..." # Placeholder
        })
        
        # Populate range info for visualization if available
        # Usage of b.get('mode') from new Parser
        mode = b.get('mode')
        if mode:
            enriched_biomarkers[-1]['range_min'] = mode['min']
            enriched_biomarkers[-1]['range_max'] = mode['max']
        else:
             enriched_biomarkers[-1]['range_min'] = None
             enriched_biomarkers[-1]['range_max'] = None
        
    # Validate differential sum
    validate_differential(enriched_biomarkers, logs=debug_logs)
        
    # 5. Calculation
    health_score = calculate_health_score(enriched_biomarkers)

    # 6. Parallel AI Tasks
    # FEATURE FLAG: Disable AI by default to debug latency/hanging issues
    ENABLE_AI = True # Enabled for production/testing
    
    explanations = {}
    summary = ""
    panel_summaries = {}
    recs = {"diet": [], "lifestyle": []}

    import asyncio

    if ENABLE_AI:
        try:
            debug_logs.append("[AI] Starting parallel generation...")
            print("[AI] Starting parallel generation...")
            
            # Create coroutines
            task_explanations = generate_explanations(enriched_biomarkers)
            task_summary = get_summary(health_score, enriched_biomarkers)
            task_panels = generate_panel_summaries(enriched_biomarkers)
            task_recs = generate_recommendations(enriched_biomarkers)
            
            # Await all with return_exceptions=True to prevent one failure crashing all
            results = await asyncio.gather(
                task_explanations,
                task_summary,
                task_panels,
                task_recs,
                return_exceptions=True
            )
            
            # Unpack and handle errors
            explanations = results[0] if not isinstance(results[0], Exception) else {}
            summary = results[1] if not isinstance(results[1], Exception) else "AI Summary Failed."
            panel_summaries = results[2] if not isinstance(results[2], Exception) else {}
            recs = results[3] if not isinstance(results[3], Exception) else {"diet": [], "lifestyle": []}
            
            # Log specific errors if any
            if isinstance(results[0], Exception): 
                msg = f"[AI] Explanations Task Failed: {results[0]}"
                print(msg)
                debug_logs.append(msg)
            if isinstance(results[1], Exception):
                msg = f"[AI] Summary Task Failed: {results[1]}"
                print(msg)
                debug_logs.append(msg)
            if isinstance(results[2], Exception):
                msg = f"[AI] Panels Task Failed: {results[2]}"
                print(msg)
                debug_logs.append(msg)
            if isinstance(results[3], Exception):
                msg = f"[AI] Recs Task Failed: {results[3]}"
                print(msg)
                debug_logs.append(msg)

            debug_logs.append("[AI] Parallel generation complete.")
            print("[AI] Parallel generation complete.")
        except Exception as e:
            msg = f"[AI] FATAL ERROR in gather: {e}"
            print(msg)
            debug_logs.append(msg)
            import traceback
            traceback.print_exc()
    else:
        msg = "[AI] SKIPPED (Enable via ENABLE_AI=true env var)"
        print(msg)
        debug_logs.append(msg)
        summary = "AI Analysis Skipped (Disabled)."
    
    # 7. Comparison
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
                 outcome = "Stable"
                 continue
             else:
                 # Both Abnormal. Check distances.
                 r_min = curr.get('range_min')
                 r_max = curr.get('range_max')
                 
                 if r_min is None:
                     pass # No range available to compare distance
                     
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
                     outcome = "Still Abnormal"
             
             changes_list.append(f"{curr['name']}|{direction}|{outcome}")
        
        if changes_list:
            comparison_text = "Changes: " + ", ".join(changes_list)
        else:
            comparison_text = "No significant changes from last report."

    # Apply explanations to biomarkers
    for b in enriched_biomarkers:
        if b['status'] == 'Error':
             b['explanation'] = "Data Error: Value missing or invalid format. Please verify manually."
        else:
             b['explanation'] = explanations.get(b['name'], "No explanation available.")

        # [UI_PAYLOAD] Log
        import json
        payload_log = {
            "name": b['name'],
            "value": b['value'],
            "unit": b['unit'],
            "status": b['status'],
            "category": b['category']
        }
        msg_payload = f"[UI_PAYLOAD]\n{json.dumps(payload_log, indent=2)}"
        print(msg_payload)
        debug_logs.append(msg_payload)
        
    print(f"DEBUG: Recommendations generated: {recs}")

    # Convert to Pydantic models
    final_biomarkers = [Biomarker(**b) for b in enriched_biomarkers]
    
    result = AnalysisResult(
        biomarkers=final_biomarkers,
        health_score=health_score,
        summary=summary,
        panel_summaries=panel_summaries,
        recommendations=recs,
        comparison=comparison_text,
        raw_text=text,
        patient_details=patient_info,
        debug_logs=debug_logs # Add logs to result
    )
    
    # Store history
    HISTORY.append(result)
    
    return UploadResponse(
        filename=file.filename,
        analysis=result
    )

from fastapi.responses import FileResponse
from utils.pdf_generator import generate_pdf_report

@app.post("/generate_pdf")
async def generate_pdf(analysis: AnalysisResult):
    """
    Generate a PDF report from the analysis result.
    """
    # Create temp filename
    import uuid
    filename = f"report_{uuid.uuid4()}.pdf"
    file_path = f"/tmp/{filename}"
    
    # Convert Pydantic model to dict
    data = analysis.dict()
    
    # Generate
    try:
        generate_pdf_report(data, file_path)
        return FileResponse(file_path, media_type="application/pdf", filename="Blood_Analysis_Report.pdf")
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
