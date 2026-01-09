import sqlite3
from typing import Optional
from datetime import datetime
import os

DB_PATH = "jobs.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY,
            status TEXT,
            input_path TEXT,
            output_path TEXT,
            error_message TEXT,
            created_at TIMESTAMP,
            updated_at TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def create_job(job_id: str, input_path: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.utcnow()
    c.execute(
        "INSERT INTO jobs (job_id, status, input_path, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
        (job_id, "pending", input_path, now, now)
    )
    conn.commit()
    conn.close()

def update_job_status(job_id: str, status: str, output_path: Optional[str] = None, error_message: Optional[str] = None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.utcnow()
    query = "UPDATE jobs SET status = ?, updated_at = ?"
    params = [status, now]
    
    if output_path:
        query += ", output_path = ?"
        params.append(output_path)
    if error_message:
        query += ", error_message = ?"
        params.append(error_message)
        
    query += " WHERE job_id = ?"
    params.append(job_id)
    
    c.execute(query, tuple(params))
    conn.commit()
    conn.close()

def get_job(job_id: str):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None
