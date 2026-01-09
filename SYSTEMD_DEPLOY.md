# Systemd Deployment Guide (Production)

Since you have `sudo` access, this is the robust way to deploy.

## Prerequisite: Stop Old Processes
On the server:
```bash
pkill -f serve_spa.py
pkill -f "uvicorn main:app"
```

## Step 1: Upload Service Files
Run this on your **Local Machine**:
```powershell
scp blood-backend.service blood-frontend.service ajain@98.70.41.227:~/
```

## Step 2: Install Services
Run these commands on your **Server (SSH)**:

1.  **Move files to system folder:**
    ```bash
    sudo mv ~/blood-backend.service /etc/systemd/system/
    sudo mv ~/blood-frontend.service /etc/systemd/system/
    ```

2.  **Reload Systemd:**
    ```bash
    sudo systemctl daemon-reload
    ```

3.  **Enable & Start Backend:**
    ```bash
    sudo systemctl enable blood-backend
    sudo systemctl start blood-backend
    ```

4.  **Enable & Start Frontend:**
    ```bash
    sudo systemctl enable blood-frontend
    sudo systemctl start blood-frontend
    ```

## Step 3: Verify Status
Check if they are running correctly:
```bash
sudo systemctl status blood-backend
sudo systemctl status blood-frontend
```

## Step 4: Access
Open in browser (or via SSH Tunnel if firewall is still up):
Frontend: `http://localhost:3005` (Tunnel) OR `http://98.70.41.227:3005`
Backend API: `http://98.70.41.227:8005/docs`
