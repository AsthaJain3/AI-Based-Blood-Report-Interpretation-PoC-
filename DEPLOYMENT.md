# Deployment Guide

This project is containerized using Docker, making it easy to deploy locally or on any cloud platform supporting Docker (AWS, Azure, DigitalOcean, Render, Railway).

## Prerequisites
- Docker & Docker Compose installed on your machine/server.
- An OpenAI API Key in `backend/.env`.

## 1. Quick Start (Local Deployment)

To run the full stack (Frontend + Backend) locally:

1.  **Configure Environment**:
    Ensure `backend/.env` exists and contains your `OPENAI_API_KEY`.

2.  **Build and Run**:
    Open a terminal in the project root and run:
    ```bash
    docker-compose up --build
    ```

3.  **Access the App**:
    - **Frontend**: [http://localhost:3000](http://localhost:3000)
    - **Backend API**: [http://localhost:8000/docs](http://localhost:8000/docs)

## 2. Cloud Deployment (VPS / EC2)

1.  Clone this repository to your server.
2.  Create/Update `backend/.env` with production keys.
3.  Update `docker-compose.yml` if you have a custom domain for the API:
    - Change `VITE_API_URL: http://your-domain.com:8000` under the `frontend` service args.
4.  Run `docker-compose up -d --build`.

## 3. Platform-as-a-Service (Render/Railway)

Since this project requires **Tesseract OCR**, standard serverless functions (like Vercel API) are not sufficient. You must use a service that supports Docker.

### Deploying Backend (e.g., on Render):
1.  Connect your repo.
2.  Select **Docker** as the environment.
3.  Root directory: `backend`.
4.  It will automatically build using `backend/Dockerfile`.
5.  Add your Environment Variables in the Render dashboard.

### Deploying Frontend (e.g., on Vercel):
1.  Connect your repo.
2.  Root directory: `frontend`.
3.  Build Command: `npm run build`.
4.  Output Directory: `dist`.
5.  **Environment Variables**: Add `VITE_API_URL` set to your deployed Backend URL (e.g., `https://my-backend.onrender.com`).
