from docx import Document
from pathlib import Path

def load_docx(file_path):
    documents = []

    doc = Document(file_path)

    for paragraph_number, paragraph in enumerate(doc.paragraphs):
        if paragraph.text.strip():
            documents.append({
                "text": paragraph.text,
                "source": Path(file_path).name,
                "page_or_section": f"Paragraph {paragraph_number + 1}"
            })

    return documents