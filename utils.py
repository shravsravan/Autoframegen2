# rag/utils.py
import os
from PIL import Image
from werkzeug.utils import secure_filename
import pytesseract

# Explicitly set path to Tesseract executable on Windows
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
ALLOWED_EXT = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT

def ocr_image_to_text(image_path: str) -> str:
    """Extract text from an image using pytesseract (requires tesseract binary)."""
    img = Image.open(image_path)
    text = pytesseract.image_to_string(img)
    return text

def save_uploaded_file(file_storage, upload_dir: str) -> str:
    os.makedirs(upload_dir, exist_ok=True)
    filename = secure_filename(file_storage.filename)
    dest = os.path.join(upload_dir, filename)
    file_storage.save(dest)
    return dest
