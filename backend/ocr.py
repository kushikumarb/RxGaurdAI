import pytesseract
from PIL import Image
from fastapi import HTTPException
import os

# Set the path to the Tesseract executable if you are on Windows
# You will need to change this path to wherever you installed Tesseract
# If you are on Mac/Linux, you can comment this line out
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def image_to_text(image_file) -> str:
    """
    Performs OCR on an image file and returns the extracted text.
    """
    try:
        image = Image.open(image_file)
        text = pytesseract.image_to_string(image)
        return text
    except pytesseract.TesseractNotFoundError:
        raise HTTPException(status_code=500, detail="Tesseract is not installed or not in your PATH. Please install it.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process image: {e}")