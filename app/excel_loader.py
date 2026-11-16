from openpyxl import load_workbook
from pathlib import Path

def load_excel(file_path):
    documents = []

    workbook = load_workbook(file_path, data_only=True)

    for sheet in workbook.worksheets:
        for row_number, row in enumerate(sheet.iter_rows(values_only=True), start=1):
            values = [str(value) for value in row if value is not None]

            if values:
                documents.append({
                    "text": " | ".join(values),
                    "source": Path(file_path).name,
                    "page_or_section": f"{sheet.title} - Row {row_number}"
                })

    workbook.close()
    return documents