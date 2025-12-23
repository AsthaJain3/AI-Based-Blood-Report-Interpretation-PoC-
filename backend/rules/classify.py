from typing import Dict, Any, List

# Only these are officially Analyzed in PoC
REFERENCE_RANGES = {
    "Hemoglobin": (12.0, 16.5),
    "WBC": (4000, 11000), # Standard /cumm
    # If using x10^9/L (e.g. 4.0 - 11.0), we need normalization in parser or here.
    # For now, PoC assumes /cumm (thousands).
    "Platelets": (150000, 450000),
    "RBC": (3.8, 5.8), # Million/cumm
    "PCV": (35, 50),   # %
    
    # Red Cell Indices
    "MCV": (80, 96),
    "MCH": (27, 32),
    "MCHC": (32, 36),
    "RDW": (11.5, 14.5),
    "ESR": (0, 20),
    
    # Differential (Percentages)
    "Neutrophils": (40, 75),
    "Lymphocytes": (20, 45),
    "Monocytes": (2, 10),
    "Eosinophils": (1, 6),
    "Basophils": (0, 1),
    
    "Fasting Glucose": (70, 100),
    "HbA1c": (4.0, 5.7),
    
    "Total Cholesterol": (0, 200),
    "LDL": (0, 100),
    "HDL": (40, 100), # HDL is reversed logic usually, check below
    "Triglycerides": (0, 150),
    
    "TSH": (0.4, 4.0),
    
    # Kidney / Renal
    "Urea": (15, 45),
    "Creatinine": (0.6, 1.2),
    "Uric Acid": (3.5, 7.2),
    
    # Liver
    "Bilirubin Total": (0.1, 1.2),
    "SGOT": (0, 40),
    "SGPT": (0, 45),
    "Alkaline Phosphatase": (44, 147),
    "Total Protein": (6.0, 8.3),
    "Albumin": (3.5, 5.5)
}

def classify_by_range(name: str, value: float):
    # Lookup range
    if name not in REFERENCE_RANGES:
         return "Detected", "gray", False, value

    low, high = REFERENCE_RANGES[name]
    is_analyzed = True

    # HDL special logic
    if name == "HDL":
        if value < low: return "Low", "orange", is_analyzed, value
        elif value > high: return "High", "green", is_analyzed, value
        else: return "Normal", "green", is_analyzed, value
        
    if value < low: return "Low", "orange", is_analyzed, value
    elif value > high: return "High", "red", is_analyzed, value
    else: return "Normal", "green", is_analyzed, value

def classify_biomarker(name: str, value: float):
    """
    Returns (status, color, is_analyzed, normalized_value)
    """
    if name not in REFERENCE_RANGES:
        return "Detected", "gray", False, value
    
    # Special Handling for Platelets unit normalization
    # If < 1000, likely x10^3 or lakh without conversion
    # Range is 150k-450k. If we see 2.5, it's ambiguous (could be 2.5 lakh or 2.5k which is deadly).
    # If we see 250, it is likely x10^3 -> 250,000.
    
    check_value = value
    if name == "Platelets":
        if value < 10:
             # e.g. 2.5 -> assume lakh -> 250,000
             check_value = value * 100000
        elif value < 1000:
             # e.g. 250 -> assume x10^3 -> 250,000 (standard thousand unit)
             check_value = value * 1000
        
        # If still strangely low (< 10000) or 0, mark Uncertain
        if (check_value < 10000 and value > 0) or value == 0.0: 
             return "Uncertain", "gray", True, value # Return original value if uncertain so user can check
        
        # Override value to normalized check_value for return
        # But wait, logic calls for returning `normalized_value`
        return classify_by_range(name, check_value)

    # Special Handling for WBC unit normalization (x10^9/L vs /cumm)
    if name == "WBC":
        if value < 50: # e.g. 4.5 -> 4500
            check_value = value * 1000
        if value == 0.0:
            return "Uncertain", "gray", True, value
        return classify_by_range(name, check_value)
    
    # Default case (no normalization needed)
    return classify_by_range(name, value)


def validate_differential(biomarkers: List[Dict[str, Any]]):
    """
    Checks if diff sum is ~100. If not, marks them Uncertain.
    Mutation in place.
    """
    diff_names = ["Neutrophils", "Lymphocytes", "Monocytes", "Eosinophils", "Basophils"]
    found_diffs = [b for b in biomarkers if b['name'] in diff_names]
    
    if not found_diffs:
        return

    total = sum(b['value'] for b in found_diffs)
    
    # Tolerance +/- 5%
    if not (95 <= total <= 105):
        for b in found_diffs:
            b['status'] = 'Uncertain'
            b['color'] = 'gray'
            b['explanation'] = f"Differential sum ({total}%) invalid. Check report."

def calculate_health_score(biomarkers: List[Dict[str, Any]]) -> float:
    # Only count Analyzed biomarkers that are NOT Uncertain
    analyzed_items = [b for b in biomarkers if b.get('is_analyzed') and b['status'] != 'Uncertain']
    
    if not analyzed_items:
        return 0.0
    
    normal_count = 0
    total = len(analyzed_items)
    
    for b in analyzed_items:
        if b['status'] == 'Normal':
            normal_count += 1
            
    return round((normal_count / total) * 100, 1)
