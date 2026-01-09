import requests
import time
import os
import sys

# Configuration
BASE_URL = "http://localhost:8010"
API_KEY = "secret-token-123"
INPUT_PDF = "sample_report_v2.pdf"
OUTPUT_PDF = "final_smart_report.pdf"

headers = {
    "X-API-Key": API_KEY
}

def test_pipeline():
    print(f"🚀 Starting End-to-End Test against {BASE_URL}")

    # 0. Ensure we have a sample PDF
    if not os.path.exists(INPUT_PDF):
        print(f"⚠️ {INPUT_PDF} not found. Generating one...")
        try:
            from create_sample_pdf_v2 import create_sample_report
            create_sample_report()
        except ImportError:
            print("Error: Could not import sample generator. Please ensure create_sample_pdf_v2.py exists.")
            return

    # 1. Upload
    print(f"\n📤 Uploading {INPUT_PDF}...")
    with open(INPUT_PDF, "rb") as f:
        # Tuple format: (filename, file_object, content_type)
        files = {"file": (INPUT_PDF, f, "application/pdf")}
        try:
            resp = requests.post(f"{BASE_URL}/api/v1/cbc/upload", headers=headers, files=files)
            resp.raise_for_status()
        except requests.exceptions.ConnectionError:
            print("❌ Connection Error: Is the server running? (python3 main_async.py)")
            return
            
    data = resp.json()
    job_id = data["job_id"]
    print(f"✅ Upload Successful! Job ID: {job_id}")

    # 2. Poll Status
    print("\n⏳ Polling for status...")
    status = "pending"
    start_time = time.time()
    
    while status in ["pending", "processing"]:
        time.sleep(1) # Wait 1s
        resp = requests.get(f"{BASE_URL}/api/v1/cbc/status/{job_id}", headers=headers)
        state = resp.json()
        status = state["status"]
        print(f"   Status: {status} ({time.time() - start_time:.1f}s)")
        
        if time.time() - start_time > 30:
            print("❌ Timeout waiting for processing.")
            return

    if status == "failed":
        print(f"❌ Job Failed. Message: {state.get('message')}")
        return

    # 3. Download
    print(f"\n📥 Job Completed! Downloading report...")
    download_url = state['download_url'] # Relative URL
    
    # Handle relative URL
    full_url = f"{BASE_URL}{download_url}"
    
    r = requests.get(full_url, headers=headers)
    
    with open(OUTPUT_PDF, "wb") as f:
        f.write(r.content)
        
    print(f"✅ Success! Report saved to: {os.path.abspath(OUTPUT_PDF)}")
    print(f"   File size: {len(r.content)} bytes")

if __name__ == "__main__":
    test_pipeline()
