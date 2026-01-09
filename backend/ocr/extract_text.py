import pdfplumber
import pytesseract
from PIL import Image
import io
import os

# Set tesseract cmd if not in path (Windows specific common path)
# You can adjust this path if Tesseract is installed elsewhere
tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if os.path.exists(tesseract_cmd):
    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

def extract_text(file_bytes: bytes, filename: str, logs: list = None) -> str:
    """
    Extract text from PDF or Image bytes.
    """
    def log(msg):
        print(msg)
        if logs is not None: logs.append(msg)

    ext = filename.split('.')[-1].lower()
    text = ""

    import time
    t_start = time.time()
    
    if ext == 'pdf':
        try:
            log("[OCR] Processing PDF with pdfplumber...")
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
            log(f"[OCR] PDF extraction done. Length: {len(text)}")
        except Exception as e:
            log(f"Error reading PDF: {e}")
            return ""
            
    elif ext in ['jpg', 'jpeg', 'png']:
        try:
            log("[OCR] Processing Image with Tesseract...")
            image = Image.open(io.BytesIO(file_bytes))
            text = pytesseract.image_to_string(image)
            log(f"[OCR] Image extraction done. Length: {len(text)}")
        except Exception as e:
            log(f"Error reading Image: {e}")
            return ""
            
    log(f"[OCR] Total Time: {time.time() - t_start:.2f}s")
    return text
