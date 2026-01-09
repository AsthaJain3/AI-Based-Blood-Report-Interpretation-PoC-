from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException, Security, Depends
from fastapi.security.api_key import APIKeyHeader
from fastapi.responses import FileResponse
import shutil
import os
import uuid
import hashlib

from async_service.api.schemas import JobSubmitResponse, JobStatusResponse, JobStatus
from async_service.database import create_job, get_job
from async_service.workers.tasks import process_pdf_job

API_KEY_NAME = "X-API-Key"
API_KEY = "secret-token-123" # In production use env vars

api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=True)

async def get_api_key(api_key_header: str = Security(api_key_header)):
    if api_key_header == API_KEY:
        return api_key_header
    raise HTTPException(status_code=403, detail="Could not validate credentials")

router = APIRouter(
    prefix="/api/v1/cbc", 
    tags=["CBC Pipeline"],
    dependencies=[Depends(get_api_key)]
)

# Config
UPLOAD_DIR = "storage/input_pdfs"
OUTPUT_DIR = "storage/output_pdfs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

def hash_filename(content: bytes) -> str:
    return hashlib.md5(content).hexdigest()

@router.post("/upload", response_model=JobSubmitResponse)
async def upload_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    # 1. Validation
    if file.content_type != "application/pdf":
         raise HTTPException(status_code=400, detail="Only PDF files are allowed.")
    
    # 2. Read & Hash (Idempotency Key if needed, but we use random job_id for simplicity)
    content = await file.read()
    if len(content) > 10 * 1024 * 1024: # 10MB Limit
        raise HTTPException(status_code=400, detail="File too large (Max 10MB)")
        
    job_id = f"job_{uuid.uuid4().hex}"
    
    # 3. Save Input
    input_filename = f"{job_id}.pdf"
    input_path = os.path.join(UPLOAD_DIR, input_filename)
    
    with open(input_path, "wb") as f:
        f.write(content)
        
    # 4. output path
    output_filename = f"{job_id}_report.pdf"
    output_path = os.path.join(OUTPUT_DIR, output_filename)
        
    # 5. Create Job Record
    create_job(job_id, input_path)
    
    # 6. Enqueue Task
    background_tasks.add_task(process_pdf_job, job_id, input_path, output_path)
    
    return {
        "status": "accepted",
        "job_id": job_id,
        "message": "PDF received and processing started"
    }

@router.get("/status/{job_id}", response_model=JobStatusResponse)
async def check_status(job_id: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    response = {
        "status": job["status"],
        "message": job["error_message"],
        "created_at": job["created_at"],
        "completed_at": job["updated_at"]
    }
    
    if job["status"] == "completed":
        # Construct Download URL (Assuming base URL handled by proxy or relative)
        # Using a direct download endpoint
        response["download_url"] = f"/api/v1/cbc/download/{job_id}"
        
    return response

@router.get("/download/{job_id}")
async def download_report(job_id: str):
    job = get_job(job_id)
    if not job or job["status"] != "completed":
        raise HTTPException(status_code=404, detail="Report not ready or not found")
        
    file_path = job["output_path"]
    if not os.path.exists(file_path):
        raise HTTPException(status_code=500, detail="File missing from storage")
        
    return FileResponse(
        file_path, 
        media_type="application/pdf", 
        filename=f"CBC_Report_{job_id}.pdf"
    )
