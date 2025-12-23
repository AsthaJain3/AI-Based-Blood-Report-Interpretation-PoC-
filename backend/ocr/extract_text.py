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

def extract_text(file_bytes: bytes, filename: str) -> str:
    """
    Extract text from PDF or Image bytes.
    """
    ext = filename.split('.')[-1].lower()
    text = ""

    if ext == 'pdf':
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return ""
            
    elif ext in ['jpg', 'jpeg', 'png']:
        try:
            image = Image.open(io.BytesIO(file_bytes))
            text = pytesseract.image_to_string(image)
        except Exception as e:
            print(f"Error reading Image: {e}")
            return ""
            
    return text
