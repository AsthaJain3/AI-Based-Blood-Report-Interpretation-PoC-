import asyncio
import os
import traceback
from typing import List

# Import Core Logic (Treating as Library)
from ocr.extract_text import extract_text
from parser.biomarkers import parse_biomarkers
from parser.patient_details import parse_patient_details
from rules.classify import classify_biomarker, calculate_health_score, validate_differential
from ai.explain import generate_explanations, get_summary, generate_panel_summaries, generate_recommendations
from models.schema import Biomarker, AnalysisResult
from utils.pdf_generator import generate_pdf_report

from async_service.database import update_job_status

async def process_pdf_job(job_id: str, input_path: str, output_path: str):
    """
    Wrapper function that orchestrates the CBC pipeline in the background.
    """
    try:
        update_job_status(job_id, "processing")
        print(f"[Worker] Starting Job {job_id}")

        # 1. Read File
        with open(input_path, "rb") as f:
            content = f.read()
        
        # 2. Extract Text (Core Logic)
        text = extract_text(content, os.path.basename(input_path))
        if not text:
            raise ValueError("OCR Extraction Failed: No text found")

        # 3. Parse Data (Core Logic)
        debug_logs = [] # Isolated logs
        patient_info = parse_patient_details(text)
        raw_biomarkers = parse_biomarkers(text, logs=debug_logs)
        
        # Platelet Fallback logic (replicating main.py)
        detected_names = [b['name'] for b in raw_biomarkers]
        if "Platelets" not in detected_names:
            raw_biomarkers.append({
                "name": "Platelets",
                "value": -1.0,
                "unit": "", 
                "category": "CBC",
                "multiplier": 1.0
            })

        # 4. Classify & Enrich (Core Logic)
        enriched_biomarkers = []
        for b in raw_biomarkers:
            status, color, is_analyzed, normalized_value, final_unit = classify_biomarker(
                b['name'], 
                b['value'], 
                range_text=b['unit'], 
                is_absolute=b.get('is_abs', False),
                multiplier=b.get('multiplier', 1.0),
                logs=debug_logs
            )
            
            enriched_biomarkers.append({
                "name": b['name'],
                "value": normalized_value,
                "raw_value": b.get('raw_value'),
                "unit": final_unit,
                "category": b['category'],
                "is_analyzed": is_analyzed,
                "status": status,
                "color": color,
                "explanation": "Loading...",
                "range_min": b.get('mode', {}).get('min'),
                "range_max": b.get('mode', {}).get('max')
            })

        validate_differential(enriched_biomarkers, logs=debug_logs)
        health_score = calculate_health_score(enriched_biomarkers)

        # 5. AI Analysis (Async Core Logic)
        # Running strictly 
        try:
            explanations = await generate_explanations(enriched_biomarkers)
            summary = await get_summary(health_score, enriched_biomarkers)
            panel_summaries = await generate_panel_summaries(enriched_biomarkers)
            recs = await generate_recommendations(enriched_biomarkers)
        except Exception as e:
            print(f"[Worker] AI Warning: {e}")
            explanations = {}
            summary = "AI Analysis Unavailable"
            panel_summaries = {}
            recs = {}

        # Merge Explanations
        for b in enriched_biomarkers:
            b['explanation'] = explanations.get(b['name'], "No explanation.")

        # 6. Build Result Object
        final_biomarkers = [Biomarker(**b) for b in enriched_biomarkers]
        result = AnalysisResult(
            biomarkers=final_biomarkers,
            health_score=health_score,
            summary=summary,
            panel_summaries=panel_summaries,
            recommendations=recs,
            comparison="No previous analysis (Async Mode)",
            raw_text=text,
            patient_details=patient_info,
            debug_logs=debug_logs
        )

        # 7. Generate PDF (New Tool)
        print(f"[Worker] Generating PDF for Job {job_id}")
        generate_pdf_report(result.dict(), output_path)

        # 8. Complete
        update_job_status(job_id, "completed", output_path=output_path)
        print(f"[Worker] Job {job_id} Completed")

    except Exception as e:
        print(f"[Worker] Job {job_id} Failed: {e}")
        traceback.print_exc()
        update_job_status(job_id, "failed", error_message=str(e))
