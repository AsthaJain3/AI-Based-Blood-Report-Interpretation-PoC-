import os
from dotenv import load_dotenv
from typing import List, Dict, Any
from ai.explain import generate_explanations, generate_panel_summaries, generate_recommendations

# 1. Load Environment
load_dotenv()
print(f"DEBUG: API KEY LOADED: {bool(os.getenv('OPENAI_API_KEY'))}")

# 2. Mock Data
mock_biomarkers = [
    {"name": "Hemoglobin", "value": 13.5, "status": "Normal", "category": "CBC", "is_analyzed": True},
    {"name": "Total Cholesterol", "value": 240, "status": "High", "category": "Lipid", "is_analyzed": True},
    {"name": "Vitamin D", "value": 15, "status": "Low", "category": "Vitamin", "is_analyzed": True},
    {"name": "Platelets", "value": 300000, "status": "Normal", "category": "CBC", "is_analyzed": True}
]

print("\n--- Testing generate_recommendations ---")
recs = generate_recommendations(mock_biomarkers)
print(recs)

print("\n--- Testing generate_explanations ---")
explanations = generate_explanations(mock_biomarkers)
for k, v in explanations.items():
    print(f"\n[{k}]:\n{v}")

print("\n--- Testing generate_panel_summaries ---")
summaries = generate_panel_summaries(mock_biomarkers)
import json
print(json.dumps(summaries, indent=2))
