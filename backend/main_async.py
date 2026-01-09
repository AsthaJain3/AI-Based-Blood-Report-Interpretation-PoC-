from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import sys

# Ensure backend root is in path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from async_service.database import init_db
from async_service.api.routes import router as cbc_router

app = FastAPI(title="Blood Report AI - Async API Gateway", version="1.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Init DB on startup
@app.on_event("startup")
def on_startup():
    init_db()

# Mount Routes
app.include_router(cbc_router)

@app.get("/")
def health_check():
    return {"status": "ok", "service": "async-cbc-pipeline"}

if __name__ == "__main__":
    uvicorn.run("main_async:app", host="0.0.0.0", port=8010, reload=True)
