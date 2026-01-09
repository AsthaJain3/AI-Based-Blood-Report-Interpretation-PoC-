from typing import Dict, Any, List

def compare_values(current: float, previous: float, biomarker_name: str) -> str:
    # Simple logic: just direction or "Same"
    # To determine "Improved", we need to know if higher is better or worse.
    # For PoC, let's stick to simple numeric comparison or a basic dictionary of "better direction".
    
    # "High" is bad for Cholesterol, LDL, Trig, Glucose, HbA1c, TSH (usually).
    # "High" is good for HDL, Vitamin D/B12 (up to a point).
    # "Normal" is best.
    
    # Simple change detection first
    if current == previous:
        return "Same"
    
    diff = current - previous
    pct_change = (diff / previous) * 100 if previous != 0 else 0
    
    if abs(pct_change) < 5: # 5% threshold
        return "Same"
        
    if diff > 0:
        return "Increased"
    else:
        return "Decreased"
