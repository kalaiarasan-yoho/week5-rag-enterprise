import pymupdf
from pathlib import Path

def load_pdf(file_path):
    documents = []

    pdf = pymupdf.open(file_path)

    for page_number, page in enumerate(pdf):
        text = page.get_text()

        documents.append({
            "text": text,
            "source": Path(file_path).name,
            "page_or_section": page_number + 1
        })

    pdf.close()
    return documents