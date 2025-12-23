import openai
import os
import json
from typing import List, Dict, Any

# Ensure API key is set in environment
# openai.api_key = os.getenv("OPENAI_API_KEY")

SYSTEM_PROMPT = """
You are a helpful medical assistant explaining blood test reports to a layperson.
Your goal is to explain the following biomarkers in simple, non-medical language.

Rules by State:

1. IF STATUS is 'Low' OR 'High' OR 'Uncertain':
   You MUST output the explanation in exactly these 3 sections (use HTML-like keys or just newlines, but structure matters):

   **WHAT THIS MEANS**
   - One or two short sentences explaining the biomarker function.
   - Explain what the low/high/uncertain status means in plain English.
   - NO medical jargon.

   **COMMON REASONS**
   - Bullet points (3-5 items).
   - Use soft language: "can sometimes", "may be".
   - Examples: diet, stress, infection, hydration.
   - NO scary diseases.

   **WHO TO CONSULT**
   - Recommendation: "General Physician" or specific specialist (e.g., Endocrinologist).
   - Add: "They can guide you if any follow-up is needed."
   
   *Ends with Disclaimer: "This information is for understanding only and does not replace medical advice."*

2. IF STATUS is 'Normal':
   - Simple sentence: "Your levels are within the healthy range."
   - Brief function: "This helps with [function]."
   - General tip: "Keep up the good work!"

3. IF STATUS is 'Detected':
   - "Found in report but analysis is not currently available."

Output strictly in JSON format: { "biomarker_name": "Explanation string (can include markdown/newlines)", ... }
"""

def generate_explanations(biomarkers: List[Dict[str, Any]]) -> Dict[str, str]:
    if not os.getenv("OPENAI_API_KEY"):
        return {b['name']: "AI explanation unavailable (API Key missing)." for b in biomarkers}

    client = openai.OpenAI()
    
    # Prepare prompt
    items_str = ", ".join([f"{b['name']}: {b['value']} ({b['status']})" for b in biomarkers])
    
    user_prompt = f"""
    Explain these results:
    {items_str}
    
    Remember: Simple language, 6th grade reading level. No diagnosis.
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o", # or gpt-3.5-turbo if preferred for speed/cost
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        explanations = json.loads(content)
        return explanations
    except Exception as e:
        print(f"AI Error: {e}")
        return {b['name']: "Explanation currently unavailable." for b in biomarkers}

def generate_panel_summaries(biomarkers: List[Dict[str, Any]]) -> Dict[str, str]:
    if not os.getenv("OPENAI_API_KEY"):
        return {}

    # Group by category
    panels = {}
    for b in biomarkers:
        cat = b.get('category', 'Other')
        if cat not in panels:
            panels[cat] = []
        panels[cat].append(f"{b['name']}: {b['value']} ({b['status']})")
    
    # Filter panels to only those with content
    panel_prompts = []
    for cat, items in panels.items():
        if not items: continue
        # For PoC, only summarizing main panels or huge lists
        panel_prompts.append(f"PANEL: {cat}\nITEMS: {', '.join(items)}")
    
    if not panel_prompts:
        return {}

    prompt_text = "\n\n".join(panel_prompts)
    
    system_prompt = """
    You are a helpful medical assistant.
    For EACH panel provided, write a summary in STRICT JSON structure.
    
    Output Format:
    {
      "Panel Name": {
          "what_this_means": ["Bullet point 1", "Bullet point 2"],
          "common_reasons": ["Reason 1", "Reason 2", "Reason 3"],
          "who_to_consult": {
             "doctor": "General Physician / Specialist Name",
             "note": "They can guide you on..."
          }
      },
      ...
    }

    Rules:
    - what_this_means: 2-3 simple sentences split into list items. Functional explanation.
    - common_reasons: 3-5 bullet points. Soft language ("can be", "may"). NO diagnosis.
    - who_to_consult: Specific doctor title. Note should be encouraging.
    """
    
    client = openai.OpenAI()
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt_text}
            ],
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"Panel Summary AI Error: {e}")
        return {}

def get_summary(health_score: float, biomarkers: List[Dict[str, Any]]) -> str:
    # We can also use AI for a summary, or simple logic.
    # For PoC, let's use a simple template to save tokens, or a quick AI call if we want "Plain English".
    # Let's use AI for consistency if key exists.
    if not os.getenv("OPENAI_API_KEY"):
        return f"Bio-Report Analysis Complete. Health Score: {health_score}/100. Please review your results below."
        
    client = openai.OpenAI()
    # Filter for AI Summary: Only include Analyzed and non-Uncertain items
    valid_biomarkers = [b for b in biomarkers if b.get('is_analyzed') and b['status'] not in ['Uncertain', 'Detected']]
    abnormal = [b['name'] for b in valid_biomarkers if b['status'] != 'Normal']
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "Summarize the overall health status based on blood report in 2 sentences. Friendly, encouraging tone. No diagnosis."},
                {"role": "user", "content": f"Score: {health_score}. Abnormal items: {', '.join(abnormal) if abnormal else 'None'}. Total items: {len(biomarkers)}."}
            ]
        )
        return response.choices[0].message.content
    except:
        return "Analysis complete."
