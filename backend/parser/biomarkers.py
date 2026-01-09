import re
from typing import List, Dict, Any, Optional
from rules.biomarker_definitions import BIOMARKER_DEFINITIONS, get_biomarker_mode

# --- Patterns Configuration ---
# Only keeping patterns here. Definitions are in rules/biomarker_definitions.py
BIOMARKER_PATTERNS = {
    "Hemoglobin": [r"Hemoglobin[\s:.-]*([\d.]+)", r"Hb[\s:.-]*([\d.]+)"],
    "WBC": [
        r"Total\s+(?:Leucocyte|Leukocyte|White\s+Blood\s+Cell)\s*(?:Count)?(?:\s*\(TLC\))?[\s:.-]*([\d,.]+)", 
        r"WBC[\s:.-]*([\d,.]+)", 
        r"TLC[\s:.-]*([\d,.]+)"
    ],
    
    "Platelets": [
        r"Platelet\s+Count[\s:.-]+([\d,.]+)", 
        r"Platelet(?:s)?\s+Count.*?([\d,.]+)", 
        r"Platelet(?:s)?[\s:.-]+([\d,.]+)", 
        r"PLT[\s:.-]*([\d,.]+)", 
        r"Thrombocytes.*?([\d,.]+)"
    ],
    "Neutrophils": [r"Neutrophils[\s:.-]*([\d.]+)", r"Neutrophils %[\s:.-]*([\d.]+)"],
    "Lymphocytes": [r"Lymphocytes[\s:.-]*([\d.]+)", r"Lymphocytes %[\s:.-]*([\d.]+)"],
    "Monocytes": [r"Monocytes[\s:.-]*([\d.]+)", r"Monocytes %[\s:.-]*([\d.]+)"],
    "Eosinophils": [r"Eosinophils[\s:.-]*([\d.]+)", r"Eosinophils %[\s:.-]*([\d.]+)"],
    "Basophils": [r"Basophils[\s:.-]*([\d.]+)", r"Basophils %[\s:.-]*([\d.]+)"],
    "Fasting Glucose": [r"Fasting Glucose[\s:.-]*([\d.]+)", r"FBS[\s:.-]*([\d.]+)", r"Glucose Fasting[\s:.-]*([\d.]+)"],
    "HbA1c": [r"HbA1c[\s:.-]*([\d.]+)"],
    "Total Cholesterol": [r"Total Cholesterol[\s:.-]*([\d.]+)", r"Cholesterol Total[\s:.-]*([\d.]+)"],
    "LDL": [r"LDL[\s\w]*[\s:.-]*([\d.]+)", r"Low Density Lipoprotein[\s:.-]*([\d.]+)"],
    "HDL": [r"HDL[\s\w]*[\s:.-]*([\d.]+)", r"High Density Lipoprotein[\s:.-]*([\d.]+)"],
    "Triglycerides": [r"Triglycerides[\s:.-]*([\d.]+)"],
    "TSH": [r"TSH[\s:.-]*([\d.]+)", r"Thyroid Stimulating Hormone[\s:.-]*([\d.]+)"],
    "RBC": [r"RBC[\s:.-]*Count[\s:.-]*([\d.]+)", r"RBC[\s:.-]*([\d.]+)", r"Red Blood Cell[\s:.-]*([\d.]+)"],
    "PCV": [r"PCV[\s:.-]*([\d.]+)", r"Packed Cell Volume[\s:.-]*([\d.]+)"],
    "MCV": [r"MCV[\s:.-]*([\d.]+)", r"Mean Corpuscular Volume[\s:.-]*([\d.]+)"],
    "MCH": [r"MCH[\s:.-]*([\d.]+)", r"Mean Corpuscular Hemoglobin[\s:.-]*([\d.]+)"],
    "MCHC": [r"MCHC[\s:.-]*([\d.]+)", r"Mean Corpuscular Hemoglobin Conc[\s:.-]*([\d.]+)"],
    "RDW": [r"RDW[\s:.-]*([\d.]+)", r"Red Cell Distribution Width[\s:.-]*([\d.]+)"],
    "ESR": [r"ESR[\s:.-]*([\d.]+)", r"Erythrocyte Sedimentation Rate[\s:.-]*([\d.]+)"],
    "Urea": [r"Urea[\s:.-]*([\d.]+)", r"Blood Urea[\s:.-]*([\d.]+)"],
    "Creatinine": [r"Creatinine[\s:.-]*([\d.]+)", r"Serum Creatinine[\s:.-]*([\d.]+)"],
    "Uric Acid": [r"Uric Acid[\s:.-]*([\d.]+)", r"Serum Uric Acid[\s:.-]*([\d.]+)"],
    "Bilirubin Total": [r"Total Bilirubin[\s:.-]*([\d.]+)", r"Bilirubin Total[\s:.-]*([\d.]+)"],
    "SGOT": [r"SGOT[\s/AST]*[\s:.-]*([\d.]+)", r"AST[\s:.-]*([\d.]+)"],
    "SGPT": [r"SGPT[\s/ALT]*[\s:.-]*([\d.]+)", r"ALT[\s:.-]*([\d.]+)"],
    "Alkaline Phosphatase": [r"Alkaline Phosphatase[\s:.-]*([\d.]+)", r"ALP[\s:.-]*([\d.]+)"],
    "Total Protein": [r"Total Protein[\s:.-]*([\d.]+)"],
    "Albumin": [r"Albumin[\s:.-]*([\d.]+)"],
}

def extract_context(text: str, start_index: int, window: int = 60) -> str:
    """Extracts text immediately following the value."""
    segment = text[start_index : start_index + window]
    if '\n' in segment:
        segment = segment.split('\n')[0]
    return segment.strip()

def parse_biomarkers(text: str, logs: list = None) -> List[Dict[str, Any]]:
    def log(msg):
        print(msg)
        if logs is not None: logs.append(msg)

    results = []
    
    # Iterate over ONLY definitions that we have patterns for
    for name, patterns in BIOMARKER_PATTERNS.items():
        if name not in BIOMARKER_DEFINITIONS:
            continue
            
        definition = BIOMARKER_DEFINITIONS[name]
        candidates = []
        
        # 1. Collect all raw matches
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE | re.DOTALL):
                try:
                    val_str = match.group(1)
                    clean_val = val_str.strip().replace(',', '').rstrip('.')
                    if not clean_val: continue
                    val = float(clean_val)
                    
                    # Zero value check configuration?
                    # Keeping simple default: skip 0 unless specified types
                    if val == 0 and name not in ["Basophils", "Eosinophils", "Monocytes", "Total Cholesterol", "Triglycerides", "LDL", "VLDL"]:
                        continue

                    end_idx = match.end(1)
                    context = extract_context(text, end_idx) # matches 'unit'
                    
                    # 2. Try to resolve Mode IMMEDIATELY to help with selection
                    mode = get_biomarker_mode(name, context)
                    
                    candidates.append({
                        "name": name,
                        "value": val,
                        "raw_value": clean_val,
                        "unit": context, # This is the raw unit from text
                        "category": definition["category"],
                        "mode": mode,
                         # Legacy keys for compatibility if needed (but we should move away)
                        "multiplier": 1.0, 
                        "is_abs": False # Deprecated, logic handled via Mode
                    })
                    
                    # --- SPECIAL LOGIC FOR WBC DIFFERENTIAL "Double Reporting" ---
                    if definition["category"] == "WBC Differential":
                         sec_match = re.search(r'(?<!^)(?:[\s(\)-]+)?([\d,.]+)\s+([a-zA-Z/%^3]+)', context)
                         if sec_match:
                             try:
                                 sec_val_str = sec_match.group(1).replace(',', '')
                                 sec_val = float(sec_val_str)
                                 sec_unit_candidate = sec_match.group(2)
                                 
                                 # Check if valid mode exists
                                 sec_mode = get_biomarker_mode(name, sec_unit_candidate)
                                 if sec_mode:
                                     candidates.append({
                                        "name": name,
                                        "value": sec_val,
                                        "raw_value": sec_val_str,
                                        "unit": sec_unit_candidate,
                                        "category": definition["category"],
                                        "mode": sec_mode,
                                        "multiplier": 1.0,
                                        "is_abs": False
                                     })
                             except ValueError:
                                 pass

                except ValueError:
                    continue
        
        if not candidates:
            continue

        DEBUG = True # Explicitly enabled for debugging output

        # --- LOG: PARSING STAGE ---
        parsed_candidates = []
        for cand in candidates:
             m_str = cand['mode']['unit'] if cand['mode'] else "None"
             m_type = "absolute" if cand.get("is_abs") or (cand['mode'] and "cells/cumm" in cand['mode']['unit']) else "relative"
             parsed_candidates.append({
                 "value": cand['value'],
                 "unit": cand['unit'],
                 "type": m_type
             })
        
        if DEBUG:
            log(f"[PARSE]\nbiomarker={name}\nparsed_candidates={parsed_candidates}")

        # 3. Selection Strategy strategy
        # Filter for candidates with matching mode
        valid_candidates = [c for c in candidates if c["mode"] is not None]
        
        selected = None
        selection_reason = "None"
        
        if valid_candidates:
            # Sort priority logic
            def priority(c):
                u = c['mode']['unit'].lower()
                if "%" in u: return 1
                return 0
                
            valid_candidates.sort(key=priority)
            selected = valid_candidates[0]
            
            if len(valid_candidates) > 1:
                if priority(selected) == 0:
                     selection_reason = "absolute preferred"  # matched "absolute preferred"
                else:
                     selection_reason = "first valid mode"
            else:
                selection_reason = "single valid mode found"
                
        else:
            # No valid mode found. Return the first candidate (best guess) but it will be Uncertain.
            selected = candidates[0]
            selection_reason = "fallback" # matched "fallback"
            
        # --- LOG: SELECTION STAGE ---
        if selected and DEBUG:
            log(f"[SELECT]\nbiomarker={name}\nselected_value={selected['value']}\nselected_unit=\"{selected['unit']}\"\nselected_type=\"{selected.get('type','unknown')}\"\nselection_reason=\"{selection_reason}\"")
            
            # Validation Warnings
            # Warn if Absolute exists but Relative used (impossible with current priority, but good check)
            if selection_reason == "absolute preferred":
                pass 
            elif any(c['mode'] and "cells/cumm" in c['mode']['unit'] for c in valid_candidates) and "%" in selected['mode']['unit']:
                 log(f"[WARN]\nbiomarker={name}\nmessage=\"Absolute value exists but was not selected\"")
            
            results.append(selected)

    return results
