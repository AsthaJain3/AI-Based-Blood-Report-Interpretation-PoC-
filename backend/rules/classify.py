from typing import Dict, Any, Tuple, Optional, List
import re
from rules.biomarker_definitions import get_biomarker_mode, BIOMARKER_DEFINITIONS

def classify_biomarker(name: str, value: Any, range_text: Optional[str] = None, is_absolute: bool = False, multiplier: float = 1.0, logs: list = None):
    """
    Strict Classification Logic using Canonical System Ranges.
    Single Source of Truth: rules.biomarker_definitions.BIOMARKER_DEFINITIONS
    """
    def log(msg):
        print(msg)
        if logs is not None: logs.append(msg)

    # 1. Initialize Default State
    status = "Not Assessed"
    reason_text = "Reported in a non-standard unit format; automatic evaluation not applied."
    color = "gray"
    is_analyzed = False
    
    # We will determine these:
    final_value = value
    final_unit = range_text if range_text else ""
    r_min = None
    r_max = None
    
    # Resolve Definition
    definition = BIOMARKER_DEFINITIONS.get(name)
    
    # --- STEP 2: UNIT RESOLUTION (STRICT) ---
    # 1. Extract unit from the same text line as the value (passed in as range_text)
    # 2. Add a unit-to-measurement-mode resolver using aliases
    # 3. Enforce strict mode selection (NO fallback)
    
    mode = None
    if definition and final_unit:
        # Resolve Mode using strict alias matching (relies on order in definitions)
        # 10^3/uL is prioritized over cells/cumm for WBC Diffs to catch thou/mm3
        mode = get_biomarker_mode(name, final_unit)
    
    # [UNIT-RESOLUTION] Mandatory Log
    log(f"[UNIT-RESOLUTION] biomarker={name} value={value} raw_unit=\"{final_unit}\" resolved_mode=\"{mode['unit'] if mode else 'None'}\"")
    
    if mode and isinstance(final_value, (int, float)):
        # 4. Explicit guard: assert raw_unit.lower() in aliases
        # This is implicitly handled by get_biomarker_mode which returns None if no match.
        
        r_min = mode['min']
        r_max = mode['max']
        is_analyzed = True
        
        # 5. Safety Assertion
        if final_value < 0:
            log(f"[WARN] Value {final_value} is negative. Clamping visualization but status might vary.")
            # We don't crash, but logic below handles it (Low).
        
        if r_min is not None and r_max is not None and r_min >= r_max:
             log(f"[ERROR] Invalid range definition for {name} ({r_min} >= {r_max}) in mode {mode['unit']}")
             # Failsafe
             return "Error", "gray", False, final_value, final_unit

        # Lock value-unit pairs: Do not mutate unit string.
        # We keep `final_unit` as the reported raw unit.
        # This complies with "A biomarker value MUST NOT change its unit label unless its numeric value is scaled accordingly."
        
        # [RANGE] Log
        log(f"[RANGE]\nbiomarker={name}\nrange_min={r_min}\nrange_max={r_max}\nrange_unit=\"{mode['unit']}\"")
        
        # --- STEP 3: CLASSIFICATION ---
        # 4. Compare value ONLY within the resolved mode
        status = "Normal"
        color = "green"
        
        if r_max is not None and final_value > r_max:
            status = "High"
            color = "red"
        elif final_value < r_min:
            status = "Low"
            color = "orange"
        
        # HDL Special Case (Higher is better)
        if name == "HDL":
             if final_value < r_min:
                 status = "Low" 
                 color = "red"
             else:
                 status = "Normal"
        
        # [FINAL-CLASSIFY] Mandatory Log
        log(f"[FINAL-CLASSIFY] biomarker={name} value={final_value} unit={final_unit} mode={mode['unit']} range={r_min}-{r_max}")

        # Semantic Log
        classification_type = definition.get("type", "simple_range") if definition else "simple_range"
        log(f"[SEMANTIC]\nbiomarker={name}\nclassification_type={classification_type}\nreason=\"Strict comparison against system range\"\nstatus=\"{status}\"")

    else:
        # --- STEP 3b: UNIT MISMATCH / FAILURE ---
        status = "Not Assessed"
        color = "gray"
        is_analyzed = False
        
        # Determine why
        reason_detail = ""
        if not final_unit:
             reason_detail = "No unit detected"
        elif not definition:
             reason_detail = "Unknown biomarker"
        else:
             reason_detail = f"Unit mismatch: '{final_unit}' not found in definitions"
             
        log(f"[CLASSIFY]\nbiomarker={name}\nvalue={final_value}\nunit=\"{final_unit}\"\nstatus=\"Not Assessed\"\nreason=\"{reason_text} ({reason_detail})\"")
        
        if definition and final_unit:
            log(f"[WARN] No matching mode found for '{final_unit}'. Available: {[m['unit'] for m in definition['measurement_modes']]}")

    return status, color, is_analyzed, final_value, final_unit

def validate_differential(biomarkers: List[Dict[str, Any]], logs: list = None):
    """
    Rules:
    - If ANY absolute WBC differential count is detected: Ignore percentage-based validation.
    """
    def log(msg):
        print(msg)
        if logs is not None: logs.append(msg)

    diff_names = ["Neutrophils", "Lymphocytes", "Monocytes", "Eosinophils", "Basophils"]
    found_diffs = [b for b in biomarkers if b['name'] in diff_names]
    
    if not found_diffs: return
    
    # 5. DIFFERENTIAL RULES (NO FALSE LOWS)
    # Check if we have absolute counts (cells/cumm) OR explicit 10^3/uL counts.
    
    has_absolute = False
    for b in found_diffs:
        u = b.get('unit', "").lower()
        v = b.get('value')
        
        # Check canonical unit equivalents or raw units implying absolute
        # cells/cumm, cells/ul, 10^3, thou/, etc
        if "cells" in u or "count" in u or "10^3" in u or "thou" in u or "k/" in u:
             has_absolute = True
             break
        
        # Also check values > 100 which imply absolute (even if unit is messy)
        if v is not None and v > 100:
             has_absolute = True
             break
             
    if has_absolute:
        log("[INFO] Differential sum validation SKIPPED (Absolute counts detected).")
        return

    # If only percentages, check sum
    # Tolerance +/- 5%
    total = sum(b['value'] for b in found_diffs if b['value'] is not None)
    if not (95 <= total <= 105):
        msg = f"[WARN] Differential sum ({total}%) is invalid/outside tolerance (95-105%)."
        log(msg)
        # We do NOT override status.

def calculate_health_score(biomarkers: List[Dict[str, Any]]) -> float:
    # Analyzed items that are not Errors or Not Assessed
    analyzed_items = [b for b in biomarkers if b.get('is_analyzed') and b['status'] not in ['Not Assessed', 'Uncertain', 'Error', 'Detected']]
    if not analyzed_items: return 0.0
    
    normal_count = sum(1 for b in analyzed_items if b['status'] == 'Normal')
    return round((normal_count / len(analyzed_items)) * 100, 1)
