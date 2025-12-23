import re
from typing import List, Dict, Any

# Grouped definitions for completeness
# Structure: "Name": { "patterns": [...], "unit": "...", "category": "..." }

BIOMARKER_CONFIG = {
    # --- CBC ---
    "Hemoglobin": {"patterns": [r"Hemoglobin[\s:.-]*([\d.]+)", r"Hb[\s:.-]*([\d.]+)"], "unit": "g/dL", "category": "CBC"},
    "WBC": {
        "patterns": [
            r"(?:Total\s+)?(?:Leucocyte|Leukocyte|White\s+Blood\s+Cell)\s*(?:Count)?(?:\s*\(TLC\))?[\s:.-]*([\d,]+)", # Handles "Total Leukocyte Count (TLC) 4.5"
            r"WBC[\s:.-]*([\d,]+)", 
            r"TLC[\s:.-]*([\d,]+)"
        ], 
        "unit": "/cumm", 
        "category": "CBC"
    },
    "Platelets": {"patterns": [r"Platelet[\s\w]*[\s:.-]*([\d,]+)", r"PLT[\s:.-]*([\d,]+)"], "unit": "/cumm", "category": "CBC"},
    
    # --- WBC Differential (Only if WBC detected usually, but we capture them regardless for now) ---
    "Neutrophils": {"patterns": [r"Neutrophils[\s:.-]*([\d.]+)", r"Neutrophils %[\s:.-]*([\d.]+)"], "unit": "%", "category": "WBC Differential"},
    "Lymphocytes": {"patterns": [r"Lymphocytes[\s:.-]*([\d.]+)", r"Lymphocytes %[\s:.-]*([\d.]+)"], "unit": "%", "category": "WBC Differential"},
    "Monocytes": {"patterns": [r"Monocytes[\s:.-]*([\d.]+)", r"Monocytes %[\s:.-]*([\d.]+)"], "unit": "%", "category": "WBC Differential"},
    "Eosinophils": {"patterns": [r"Eosinophils[\s:.-]*([\d.]+)", r"Eosinophils %[\s:.-]*([\d.]+)"], "unit": "%", "category": "WBC Differential"},
    "Basophils": {"patterns": [r"Basophils[\s:.-]*([\d.]+)", r"Basophils %[\s:.-]*([\d.]+)"], "unit": "%", "category": "WBC Differential"},

    # --- Metabolic ---
    "Fasting Glucose": {"patterns": [r"Fasting Glucose[\s:.-]*([\d.]+)", r"FBS[\s:.-]*([\d.]+)", r"Glucose Fasting[\s:.-]*([\d.]+)"], "unit": "mg/dL", "category": "Metabolic"},
    "HbA1c": {"patterns": [r"HbA1c[\s:.-]*([\d.]+)"], "unit": "%", "category": "Metabolic"},

    # --- Lipid ---
    "Total Cholesterol": {"patterns": [r"Total Cholesterol[\s:.-]*([\d.]+)", r"Cholesterol Total[\s:.-]*([\d.]+)"], "unit": "mg/dL", "category": "Lipid"},
    "LDL": {"patterns": [r"LDL[\s\w]*[\s:.-]*([\d.]+)", r"Low Density Lipoprotein[\s:.-]*([\d.]+)"], "unit": "mg/dL", "category": "Lipid"},
    "HDL": {"patterns": [r"HDL[\s\w]*[\s:.-]*([\d.]+)", r"High Density Lipoprotein[\s:.-]*([\d.]+)"], "unit": "mg/dL", "category": "Lipid"},
    "Triglycerides": {"patterns": [r"Triglycerides[\s:.-]*([\d.]+)"], "unit": "mg/dL", "category": "Lipid"},

    # --- Thyroid ---
    "TSH": {"patterns": [r"TSH[\s:.-]*([\d.]+)", r"Thyroid Stimulating Hormone[\s:.-]*([\d.]+)"], "unit": "µIU/mL", "category": "Thyroid"},

    # --- Other / Detected but not analyzed ---
    "RBC": {
        "patterns": [
            r"RBC[\s:.-]*Count[\s:.-]*([\d.]+)",
            r"RBC[\s:.-]*([\d.]+)", 
            r"Red Blood Cell[\s:.-]*Count[\s:.-]*([\d.]+)",
            r"Red Blood Cell[\s:.-]*([\d.]+)"
        ], 
        "unit": "million/cumm", 
        "category": "CBC"
    },
    "PCV": {
        "patterns": [
            r"PCV[\s:.-]*([\d.]+)", 
            r"Packed Cell Volume[\s:.-]*([\d.]+)",
            r"Hematocrit[\s:.-]*([\d.]+)"
        ], 
        "unit": "%", 
        "category": "CBC"
    },
    # --- Red Cell Indices (CBC) ---
    "MCV": {"patterns": [r"MCV[\s:.-]*([\d.]+)", r"Mean Corpuscular Volume[\s:.-]*([\d.]+)"], "unit": "fL", "category": "CBC"},
    "MCH": {"patterns": [r"MCH[\s:.-]*([\d.]+)", r"Mean Corpuscular Hemoglobin[\s:.-]*([\d.]+)"], "unit": "pg", "category": "CBC"},
    "MCHC": {"patterns": [r"MCHC[\s:.-]*([\d.]+)", r"Mean Corpuscular Hemoglobin Conc[\s:.-]*([\d.]+)"], "unit": "g/dL", "category": "CBC"},
    "RDW": {"patterns": [r"RDW[\s:.-]*([\d.]+)", r"Red Cell Distribution Width[\s:.-]*([\d.]+)"], "unit": "%", "category": "CBC"},
    
    # --- Inflammation ---
    "ESR": {"patterns": [r"ESR[\s:.-]*([\d.]+)", r"Erythrocyte Sedimentation Rate[\s:.-]*([\d.]+)"], "unit": "mm/hr", "category": "Inflammation"},
    
    # --- Renal / Kidney ---
    "Urea": {"patterns": [r"Urea[\s:.-]*([\d.]+)", r"Blood Urea[\s:.-]*([\d.]+)"], "unit": "mg/dL", "category": "Renal Profile"},
    "Creatinine": {"patterns": [r"Creatinine[\s:.-]*([\d.]+)", r"Serum Creatinine[\s:.-]*([\d.]+)"], "unit": "mg/dL", "category": "Renal Profile"},
    "Uric Acid": {"patterns": [r"Uric Acid[\s:.-]*([\d.]+)", r"Serum Uric Acid[\s:.-]*([\d.]+)"], "unit": "mg/dL", "category": "Renal Profile"},
    
    # --- Liver ---
    "Bilirubin Total": {"patterns": [r"Total Bilirubin[\s:.-]*([\d.]+)", r"Bilirubin Total[\s:.-]*([\d.]+)"], "unit": "mg/dL", "category": "Liver Profile"},
    "SGOT": {"patterns": [r"SGOT[\s/AST]*[\s:.-]*([\d.]+)", r"AST[\s:.-]*([\d.]+)"], "unit": "U/L", "category": "Liver Profile"},
    "SGPT": {"patterns": [r"SGPT[\s/ALT]*[\s:.-]*([\d.]+)", r"ALT[\s:.-]*([\d.]+)"], "unit": "U/L", "category": "Liver Profile"},
    "Alkaline Phosphatase": {"patterns": [r"Alkaline Phosphatase[\s:.-]*([\d.]+)", r"ALP[\s:.-]*([\d.]+)"], "unit": "U/L", "category": "Liver Profile"},
    "Total Protein": {"patterns": [r"Total Protein[\s:.-]*([\d.]+)"], "unit": "g/dL", "category": "Liver Profile"},
    "Albumin": {"patterns": [r"Albumin[\s:.-]*([\d.]+)"], "unit": "g/dL", "category": "Liver Profile"},
}

def parse_biomarkers(text: str) -> List[Dict[str, Any]]:
    results = []
    
    # Iterate through all configured biomarkers
    for name, config in BIOMARKER_CONFIG.items():
        found = False
        for pattern in config["patterns"]:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    value_str = match.group(1)
                    start, end = match.span(1)
                    
                    # Anti-Range Heuristic:
                    # If the character immediately following the match is '-' or ' -', it's likely a range (e.g. "12-14")
                    # We should skip this unless we are sure.
                    # Dictionary extraction is linear, so simple lookahead.
                    if end < len(text):
                        next_char = text[end]
                        if next_char == '-':
                             continue # Skip ranges
                        if next_char == ' ' and (end + 1 < len(text)) and text[end+1] == '-':
                             continue # Skip ranges like "12 - 14"

                    value_str = value_str.strip().replace(',', '').rstrip('.')
                    
                    # Safety check: if empty
                    if not value_str:
                         continue

                    value = float(value_str)
                    
                    # Absolute Safety Rule 1: Never default to 0 for critical counts if parsing seems weird
                    # Basophils CAN be 0. Others generally cannot be exactly 0 in a live patient.
                    if value == 0 and name not in ["Basophils", "Eosinophils", "Monocytes"]:
                        continue
                    
                    # Platelet specific normalization (PoC simple check)
                    # If unit is lakh/cumm (implied by config), but value is huge e.g. 250000, keep it.
                    # We will handle range checks in classify.
                    
                    results.append({
                        "name": name,
                        "value": value,
                        "unit": config["unit"],
                        "category": config["category"]
                    })
                    found = True
                    break
                except ValueError:
                    continue
            if found: break

    return results
