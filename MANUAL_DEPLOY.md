# Manual Server Deployment Guide

This guide will help you deploy the application to a linux server with SSH access.

## Prerequisites
- **Local Machine**: Node.js installed (to build frontend).
- **Server**: 
  - Python 3.8+ installed.
  - Sudo access (to install Tesseract).
  - Ports `8000` (Backend) and `3000` (Frontend) opened in firewall.

---

## Step 1: Prepare the Build (Local Machine)

1. **Build Frontend**:
   Open a terminal in the project root:
   ```powershell
   cd frontend
   npm install
   npm run build
   # This creates a 'dist' folder in frontend/
   cd ..
   ```

2. **Package Project**:
   Create a zip file named `blood_report_app.zip` containing:
   - `backend/` folder
   - `frontend/dist/` folder
   - `frontend/serve_spa.py` file

---

## Step 2: Set Up Server (SSH)

1. **Connect to Server**:
   ```bash
   ssh username@your-server-ip
   ```

2. **Install System Dependencies**:
   ```bash
   sudo apt-get update
   sudo apt-get install -y python3-pip tesseract-ocr
   ```

3. **Upload Files**:
   (Run this from your *Local Machine* in a new terminal)
   ```powershell
   scp blood_report_app.zip username@your-server-ip:~/
   ```

4. **Extract Files**:
   (Back in *SSH Session*)
   ```bash
   unzip blood_report_app.zip -d app
   cd app
   ```

---

## Step 3: Start Backend

1. **Install Python Deps**:
   ```bash
   cd backend
   pip3 install -r requirements.txt
   ```

2. **Run Backend (Background)**:
   ```bash
   # Run using nohup to keep alive after disconnect
   nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > backend.log 2>&1 &
   
   # Verify it's running
   echo "Backend PID: $!"
   ```

---

## Step 4: Start Frontend

1. **Go to Frontend Directory**:
   ```bash
   cd ../frontend
   # Ensure 'dist' folder and 'serve_spa.py' are here
   ls -l 
   ```

2. **Run Frontend Server (Background)**:
   We use a python script to serve the static files with correct routing.
   ```bash
   nohup python3 serve_spa.py > frontend.log 2>&1 &
   
   # Verify it's running
   echo "Frontend PID: $!"
   ```

---

## Verification

Open your browser and navigate to:
**http://<YOUR_SERVER_IP>:3000**

- **Frontend**: Should load the UI.
- **Backend**: You can verify API at `http://<YOUR_SERVER_IP>:8000/docs`.

### Troubleshooting
- **Logs**: Check `backend/backend.log` or `frontend/frontend.log` if something fails.
- **Ports**: If site doesn't load, check AWS Security Groups or Firewall (`sudo ufw allow 3000` / `8000`).
- **Tesseract**: If OCR fails, run `which tesseract` to confirm installation.
