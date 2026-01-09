# Blood Report AI Analysis (PoC)

A Proof of Concept web application that analyzes blood test reports (PDF/Image) and explains them in simple English using AI.

## Features
- **Upload**: Support for PDF, JPG, PNG reports.
- **Biomarker Extraction**: Regex-based parsing for CBC, Diabetes, Lipids, Vitamins, TSH.
- **Analysis**: Classification (Low/Normal/High), Health Score, and Trend Comparison.
- **AI Explanation**: GPT-4 powered plain-English explanations.
- **Premium UI**: Modern, glassmorphism-inspired React interface.

## Project Structure
- `backend/`: FastAPI Python backend.
- `frontend/`: React + Vite frontend.

---

## Setup Instructions

### 1. Backend Setup

1. Navigate to the `backend` folder:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   # Windows:
   .\venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. **Important**: Set your OpenAI API Key for AI explanations.
   - You can set it in your environment variables: `set OPENAI_API_KEY=sk-...`
   - Or hardcode it in `backend/ai/explain.py` (not recommended for production).
5. (Optional) Create a sample PDF for testing:
   ```bash
   python create_sample_pdf.py
   ```
   This will generate `sample_report.pdf` in the backend folder.
6. Run the server:
   ```bash
   uvicorn main:app --reload
   ```
   Server will start at `http://localhost:8000`.

### 2. Frontend Setup

1. Open a new terminal and navigate to the `frontend` folder:
   ```bash
   cd frontend
   ```
2. Install dependencies (if not done automatically):
   ```bash
   npm install axios chart.js react-chartjs-2 lucide-react react-router-dom
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
   App will start at `http://localhost:5173`.

---

## Usage Flow

1. Open the frontend URL (`http://localhost:5173`).
2. Click "Upload Report" or drag and drop your `sample_report.pdf` (from backend folder).
3. Wait ~5-10 seconds for analysis.
4. View your Health Score, Summary, and Detailed Explanations.
5. Upload a modified report (or the same one) to see the Comparison logic in action.

## Important Notes

- **Tesseract OCR**: For image support, you must have Tesseract OCR installed on your system.
  - Windows: Download installer from [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki).
  - Ensure path matches `backend/ocr/extract_text.py` or add to system PATH.
- **AI Key**: If no OpenAI key is provided, AI explanations will be unavailable, but extraction will still work.
- **Disclaimer**: This is a PoC for educational purposes only. NOT a medical device.
