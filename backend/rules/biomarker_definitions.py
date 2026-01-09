
from typing import Dict, List, TypedDict, Optional

class MeasurementMode(TypedDict):
    unit: str
    min: float
    max: Optional[float]
    aliases: List[str]

class BiomarkerDefinition(TypedDict):
    category: str
    type: Optional[str] # "simple_range" (default), "directional"
    goal: Optional[str] # "higher_is_better", "lower_is_better" (for directional)
    measurement_modes: List[MeasurementMode]

BIOMARKER_DEFINITIONS: Dict[str, BiomarkerDefinition] = {
    "Hemoglobin": {
        "category": "CBC",
        "measurement_modes": [
            {"unit": "g/dL", "min": 12.0, "max": 16.5, "aliases": ["g/dl", "gm/dl", "gms/dl", "gram/dl"]},
            {"unit": "g/L", "min": 120.0, "max": 165.0, "aliases": ["g/l", "gm/l"]}
        ]
    },
    "WBC": {
        "category": "CBC",
        "measurement_modes": [
            # Scaled units (Prioritized to prevent partial 'mm3' match with absolute)
            {"unit": "10^3/uL", "min": 4.0, "max": 11.0, "aliases": ["10^3/ul", "thou/mm3", "k/cumm", "k/ul", "10e3/ul", "thou/cmm"]},
            # Standard absolute count
            {"unit": "cells/cumm", "min": 4000.0, "max": 11000.0, "aliases": ["/cumm", "cumm", "cells/mm3", "/mm3", "mm3", "/ul", "cells/ul", "count", "/cmm", "cmm"]}
        ]
    },
    
    "Platelets": {
        "category": "CBC",
        "measurement_modes": [
            # Scaled Units (Prioritized to prevent partial 'mm3' match with absolute)
            {"unit": "Lakh/cumm", "min": 1.5, "max": 4.5, "aliases": ["lakh", "lac", "lacs", "lakhs"]},
            {"unit": "10^3/uL", "min": 150.0, "max": 450.0, "aliases": ["10^3/ul", "thou/mm3", "k/cumm", "k/ul", "10e3/ul", "thou/cmm"]},
            # Standard absolute
            {"unit": "cells/cumm", "min": 150000.0, "max": 450000.0, "aliases": ["/cumm", "cumm", "cells/mm3", "/mm3", "mm3", "/ul", "cells/ul", "count", "/cmm", "cmm"]}
        ]
    },
    "RBC": {
        "category": "CBC",
        "measurement_modes": [
            {"unit": "million/cumm", "min": 3.8, "max": 5.8, "aliases": ["million", "10^6", "mil/cumm", "mill/cumm", "m/cumm", "m/ul", "10^12/l", "mill/mm3", "mil/mm3", "million/mm3"]}
        ]
    },
    "PCV": {
        "category": "CBC",
        "measurement_modes": [
            {"unit": "%", "min": 35.0, "max": 50.0, "aliases": ["percent"]}
        ]
    },
    "MCV": {
        "category": "CBC",
        "measurement_modes": [
            {"unit": "fL", "min": 80.0, "max": 96.0, "aliases": ["fl", "femtoliter"]}
        ]
    },
    "MCH": {
        "category": "CBC",
        "measurement_modes": [
            {"unit": "pg", "min": 27.0, "max": 32.0, "aliases": ["picogram"]}
        ]
    },
    "MCHC": {
        "category": "CBC",
        "measurement_modes": [
            {"unit": "g/dL", "min": 32.0, "max": 36.0, "aliases": ["g/dl", "gm/dl", "%"]} # MCHC sometimes reported as %
        ]
    },
    "RDW": {
        "category": "CBC",
        "measurement_modes": [
            {"unit": "%", "min": 11.5, "max": 14.5, "aliases": ["percent"]}
        ]
    },
    "ESR": {
        "category": "Inflammation",
        "measurement_modes": [
            {"unit": "mm/hr", "min": 0.0, "max": 20.0, "aliases": ["mm/1st hr", "mm/h"]}
        ]
    },
    # WBC DIFFERENTIALS (Dual Modes: % and Absolute)
    "Neutrophils": {
        "category": "WBC Differential",
        "measurement_modes": [
            {"unit": "%", "min": 40.0, "max": 75.0, "aliases": ["percent"]},
            {"unit": "10^3/uL", "min": 2.0, "max": 7.0, "aliases": ["10^3/ul", "thou/mm3", "k/cumm", "k/ul", "10e3/ul", "thou/cmm"]},
            {"unit": "cells/cumm", "min": 2000.0, "max": 7000.0, "aliases": ["/cumm", "abs", "count", "/ul", "/mm3", "/cmm", "cmm"]}
        ]
    },
    "Lymphocytes": {
        "category": "WBC Differential",
        "measurement_modes": [
            {"unit": "%", "min": 20.0, "max": 45.0, "aliases": ["percent"]},
            {"unit": "10^3/uL", "min": 1.0, "max": 3.0, "aliases": ["10^3/ul", "thou/mm3", "k/cumm", "k/ul", "10e3/ul", "thou/cmm"]},
            {"unit": "cells/cumm", "min": 1000.0, "max": 3000.0, "aliases": ["/cumm", "abs", "count", "/ul", "/mm3", "/cmm", "cmm"]}
        ]
    },
    "Monocytes": {
        "category": "WBC Differential",
        "measurement_modes": [
            {"unit": "%", "min": 2.0, "max": 10.0, "aliases": ["percent"]},
            {"unit": "10^3/uL", "min": 0.2, "max": 1.0, "aliases": ["10^3/ul", "thou/mm3", "k/cumm", "k/ul", "10e3/ul", "thou/cmm"]},
            {"unit": "cells/cumm", "min": 200.0, "max": 1000.0, "aliases": ["/cumm", "abs", "count", "/ul", "/mm3", "/cmm", "cmm"]}
        ]
    },
    "Eosinophils": {
        "category": "WBC Differential",
        "measurement_modes": [
            {"unit": "%", "min": 1.0, "max": 6.0, "aliases": ["percent"]},
            {"unit": "10^3/uL", "min": 0.02, "max": 0.5, "aliases": ["10^3/ul", "thou/mm3", "k/cumm", "k/ul", "10e3/ul", "thou/cmm"]},
            {"unit": "cells/cumm", "min": 20.0, "max": 500.0, "aliases": ["/cumm", "abs", "count", "/ul", "/mm3", "/cmm", "cmm"]}
        ]
    },
    "Basophils": {
        "category": "WBC Differential",
        "measurement_modes": [
            {"unit": "%", "min": 0.0, "max": 1.0, "aliases": ["percent"]},
            {"unit": "10^3/uL", "min": 0.0, "max": 0.1, "aliases": ["10^3/ul", "thou/mm3", "k/cumm", "k/ul", "10e3/ul", "thou/cmm"]},
            {"unit": "cells/cumm", "min": 0.0, "max": 100.0, "aliases": ["/cumm", "abs", "count", "/ul", "/mm3", "/cmm", "cmm"]}
        ]
    },
    # BIOCHEMISTRY
    "Fasting Glucose": {
        "category": "Metabolic",
        "measurement_modes": [
            {"unit": "mg/dL", "min": 70.0, "max": 100.0, "aliases": ["mg/dl", "mgs/dl"]},
            {"unit": "mmol/L", "min": 3.9, "max": 5.6, "aliases": ["mmol/l"]}
        ]
    },
    "HbA1c": {
        "category": "Metabolic",
        "measurement_modes": [
            {"unit": "%", "min": 4.0, "max": 5.7, "aliases": ["percent"]}
        ]
    },
    "Total Cholesterol": {
        "category": "Lipid",
        "measurement_modes": [
            {"unit": "mg/dL", "min": 0.0, "max": 200.0, "aliases": ["mg/dl"]}
        ]
    },
    "LDL": {
        "category": "Lipid",
        "measurement_modes": [
            {"unit": "mg/dL", "min": 0.0, "max": 100.0, "aliases": ["mg/dl"]}
        ]
    },
    "HDL": {
        "category": "Lipid",
        "type": "directional", 
        "goal": "higher_is_better",
        "measurement_modes": [
            # Note: HDL Classification logic (Higher is better) is handled in classifier, but range is range.
            {"unit": "mg/dL", "min": 40.0, "max": 100.0, "aliases": ["mg/dl"]}
        ]
    },
    "Triglycerides": {
        "category": "Lipid",
        "measurement_modes": [
            {"unit": "mg/dL", "min": 0.0, "max": 150.0, "aliases": ["mg/dl"]}
        ]
    },
    "TSH": {
        "category": "Thyroid",
        "measurement_modes": [
            {"unit": "uIU/mL", "min": 0.4, "max": 4.0, "aliases": ["uiu/ml", "miu/l", "µiu/ml", "uiu/l", "μiu/ml", "microiu/ml", "microu/ml"]}
        ]
    },
    "RDW": {
        "category": "CBC",
        "measurement_modes": [
            {"unit": "%", "min": 11.5, "max": 14.5, "aliases": ["percent"]}
        ]
    },
    "ESR": {
        "category": "Inflammation",
        "type": "simple_range",
        "measurement_modes": [
            {"unit": "mm/hr", "min": 0.0, "max": 20.0, "aliases": ["mm/1st hr", "mm/h", "mm/hr"]}
        ]
    },
    "Urea": {
        "category": "Renal Profile",
        "measurement_modes": [
            {"unit": "mg/dL", "min": 15.0, "max": 45.0, "aliases": ["mg/dl"]}
        ]
    },
    "Creatinine": {
        "category": "Renal Profile",
        "measurement_modes": [
            {"unit": "mg/dL", "min": 0.6, "max": 1.2, "aliases": ["mg/dl"]}
        ]
    },
    "Uric Acid": {
        "category": "Renal Profile",
        "measurement_modes": [
            {"unit": "mg/dL", "min": 3.5, "max": 7.2, "aliases": ["mg/dl"]}
        ]
    },
    "Bilirubin Total": {
        "category": "Liver Profile",
        "measurement_modes": [
            {"unit": "mg/dL", "min": 0.1, "max": 1.2, "aliases": ["mg/dl"]}
        ]
    },
    "SGOT": {
        "category": "Liver Profile",
        "measurement_modes": [
            {"unit": "U/L", "min": 0.0, "max": 40.0, "aliases": ["u/l", "iu/l"]}
        ]
    },
    "SGPT": {
        "category": "Liver Profile",
        "measurement_modes": [
            {"unit": "U/L", "min": 0.0, "max": 45.0, "aliases": ["u/l", "iu/l"]}
        ]
    },
    "Alkaline Phosphatase": {
        "category": "Liver Profile",
        "measurement_modes": [
            {"unit": "U/L", "min": 44.0, "max": 147.0, "aliases": ["u/l", "iu/l"]}
        ]
    },
    "Total Protein": {
        "category": "Liver Profile",
        "measurement_modes": [
            {"unit": "g/dL", "min": 6.0, "max": 8.3, "aliases": ["g/dl", "gm/dl"]}
        ]
    },
    "Albumin": {
        "category": "Liver Profile",
        "measurement_modes": [
            {"unit": "g/dL", "min": 3.5, "max": 5.5, "aliases": ["g/dl", "gm/dl"]}
        ]
    }
}

def get_biomarker_mode(name: str, unit_text: str) -> Optional[MeasurementMode]:
    """
    Finds the measurement mode for a biomarker that matches the given unit text.
    """
    if name not in BIOMARKER_DEFINITIONS:
        return None
        
    definition = BIOMARKER_DEFINITIONS[name]
    unit_lower = unit_text.lower().strip()
    
    # 1. Exact or Alias Match
    for mode in definition["measurement_modes"]:
        # Check main unit
        if mode["unit"].lower() in unit_lower:
            return mode
            
        # Check aliases
        for alias in mode["aliases"]:
            if alias in unit_lower:
                return mode
                
    return None
