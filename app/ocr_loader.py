import pymupdf
import pytesseract
from PIL import Image
from io import BytesIO
from pathlib import Path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
def load_scanned_pdf(file_path):
    documents = []

    pdf = pymupdf.open(file_path)

    for page_number, page in enumerate(pdf):
        pix = page.get_pixmap(dpi=200)
        image = Image.open(BytesIO(pix.tobytes("png")))

        text = pytesseract.image_to_string(image)

        documents.append({
            "text": text,
            "source": Path(file_path).name,
            "page_or_section": page_number + 1
        })

    pdf.close()
    return documents