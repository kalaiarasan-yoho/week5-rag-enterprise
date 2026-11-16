from pathlib import Path
import fitz
from docx import Document
from openpyxl import Workbook
from PIL import Image, ImageDraw

documents = Path("documents")
documents.mkdir(exist_ok=True)

# PDF 1: Employee policy
pdf = fitz.open()
page = pdf.new_page()
page.insert_text(
    (50, 70),
    "EMPLOYEE POLICY\n\n"
    "1. Employees receive 20 days of annual leave.\n"
    "2. Leave requests must be approved by the manager.\n"
    "3. Sick leave requires supporting documents.\n"
    "4. HR policy code: HR-204.\n",
    fontsize=12
)
pdf.save(documents / "employee_policy.pdf")
pdf.close()

# PDF 2: Scanned policy PDF
image = Image.new("RGB", (1200, 800), "white")
draw = ImageDraw.Draw(image)
draw.text(
    (60, 80),
    "WORKPLACE SAFETY POLICY\n\n"
    "Employees must follow workplace safety rules.\n"
    "Report workplace accidents to HR immediately.\n"
    "Emergency contact: HR Department.",
    fill="black"
)
image.save(documents / "scanned_safety_policy.pdf", "PDF")

# Word document
doc = Document()
doc.add_heading("Employee Handbook", 0)
doc.add_paragraph("Employees must follow company attendance rules.")
doc.add_paragraph("Working hours are 9 AM to 6 PM.")
doc.add_paragraph("Contact HR for employee policy questions.")
doc.save(documents / "employee_handbook.docx")

# Excel workbook with two sheets
workbook = Workbook()

sheet1 = workbook.active
sheet1.title = "Leave"
sheet1.append(["Employee ID", "Name", "Leave Balance"])
sheet1.append([101, "Ravi", 12])
sheet1.append([102, "Priya", 15])
sheet1.append([103, "Kumar", 8])

sheet2 = workbook.create_sheet("Departments")
sheet2.append(["Department", "Employee Count"])
sheet2.append(["HR", 10])
sheet2.append(["IT", 25])
sheet2.append(["Finance", 12])

workbook.save(documents / "employee_data.xlsx")

print("All four sample documents created successfully!")