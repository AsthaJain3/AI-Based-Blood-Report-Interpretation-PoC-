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

def get_async_client():
    return openai.AsyncOpenAI()

async def generate_explanations(biomarkers: List[Dict[str, Any]]) -> Dict[str, str]:
    if not os.getenv("OPENAI_API_KEY"):
        return {b['name']: "AI explanation unavailable (API Key missing)." for b in biomarkers}

    client = get_async_client()
    
    # Prepare prompt
    items_str = ", ".join([f"{b['name']}: {b['value']} ({b['status']})" for b in biomarkers])
    
    user_prompt = f"""
    Explain these results:
    {items_str}
    
    Remember: Simple language, 6th grade reading level. No diagnosis.
    """
    
    try:
        print("[AI] Requesting Explanations...")
        response = await client.chat.completions.create(
            model="gpt-4o", 
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            timeout=15.0 # 15s timeout
        )
        print("[AI] Explanations Received.")
        content = response.choices[0].message.content
        explanations = json.loads(content)
        return explanations
    except Exception as e:
        print(f"[AI] Error in Explanations: {e}")
        return {b['name']: "Explanation currently unavailable." for b in biomarkers}

async def generate_panel_summaries(biomarkers: List[Dict[str, Any]]) -> Dict[str, str]:
    if not os.getenv("OPENAI_API_KEY"):
        return {}
    
    # ... (skipping setup logic for brevity in replace block, assuming usage of TargetContent matches uniquely)
    # Actually need to include setup logic to match TargetContent or just match the try/except block.
    # The tool requires precise TargetContent.
    
    # Let's search for the client creation and try block in generate_panel_summaries
    
async def generate_panel_summaries(biomarkers: List[Dict[str, Any]]) -> Dict[str, str]:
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
    
    client = get_async_client()
    try:
        print("[AI] Requesting Panel Summaries...")
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt_text}
            ],
            response_format={"type": "json_object"},
            timeout=15.0
        )
        print("[AI] Panel Summaries Received.")
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"[AI] Error in Panel Summary: {e}")
        return {}

async def get_summary(health_score: float, biomarkers: List[Dict[str, Any]]) -> str:
    # ... logic ...
    if not os.getenv("OPENAI_API_KEY"):
         # ...
         return f"Bio-Report Analysis Complete. Health Score: {health_score}/100. Please review your results below."

    client = get_async_client()
    # Filter
    valid_biomarkers = [b for b in biomarkers if b.get('is_analyzed') and b['status'] not in ['Uncertain', 'Detected']]
    abnormal = [b['name'] for b in valid_biomarkers if b['status'] != 'Normal']
    
    try:
        print("[AI] Requesting Health Summary...")
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "Summarize the overall health status based on blood report in 2 sentences. Friendly, encouraging tone. No diagnosis."},
                {"role": "user", "content": f"Score: {health_score}. Abnormal items: {', '.join(abnormal) if abnormal else 'None'}. Total items: {len(biomarkers)}."}
            ],
            timeout=10.0
        )
        print("[AI] Health Summary Received.")
        return response.choices[0].message.content
    except Exception as e:
        print(f"[AI] Error in Summary: {e}")
        return "Analysis complete."

async def generate_recommendations(biomarkers: List[Dict[str, Any]]) -> Dict[str, List[str]]:
    if not os.getenv("OPENAI_API_KEY"):
        return {"diet": ["Eat a balanced diet."], "lifestyle": ["Exercise regularly."]}
        
    client = get_async_client()
    
    # Identify non-normal biomarkers to focus recommendations
    abnormal = [f"{b['name']} ({b['status']})" for b in biomarkers if b['status'] not in ['Normal', 'Detected', 'Uncertain']]
    
    # If healthy, provide general wellness tips
    focus_str = f"Abnormal findings: {', '.join(abnormal)}" if abnormal else "All results appear normal. Suggest maintenance tips."
    
    prompt = f"""
    Based on the following blood report findings:
    {focus_str}
    
    Provide:
    1. 5 Specific food items to ADD to the diet (single words or short phrases, e.g. "Spinach", "Fatty Fish").
    2. 5 Specific lifestyle changes (short phrases, e.g. "30min Walk Daily", "Reduce Screen Time").
    
    Output strictly in JSON format:
    {{
        "diet": ["item1", "item2", ...],
        "lifestyle": ["change1", "change2", ...]
    }}
    """
    
    try:
        print("[AI] Requesting Recommendations...")
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a nutritionist and wellness coach. Output strict JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            timeout=15.0
        )
        print("[AI] Recommendations Received.")
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"[AI] Error in Recommendations: {e}")
        return {"diet": ["Dietary advice unavailable."], "lifestyle": ["Lifestyle advice unavailable."]}
