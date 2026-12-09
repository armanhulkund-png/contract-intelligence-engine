
from pathlib import Path
from docx import Document
import pymupdf

from app.services.document_processor import DocumentProcessor


# Create a temporary test DOCX
docx_path = "sample_contract.docx"

document = Document()
document.add_paragraph("SERVICE AGREEMENT")
document.add_paragraph("The agreement is between ABC Company and XYZ Company.")
document.add_paragraph("Payment must be completed within 30 days.")
document.save(docx_path)


# Test DOCX extraction
docx_text = DocumentProcessor.extract_text(docx_path)

assert "SERVICE AGREEMENT" in docx_text
assert "30 days" in docx_text

print("DOCX extraction: PASSED")


# Create a temporary test PDF
pdf_path = "sample_contract.pdf"

pdf = pymupdf.open()
page = pdf.new_page()
page.insert_text((72, 72), "SERVICE AGREEMENT")
page.insert_text((72, 100), "Payment must be completed within 30 days.")
pdf.save(pdf_path)
pdf.close()


# Test PDF extraction
pdf_text = DocumentProcessor.extract_text(pdf_path)

assert "SERVICE AGREEMENT" in pdf_text
assert "30 days" in pdf_text

print("PDF extraction: PASSED")


# Test unsupported file format
# Test unsupported file format
txt_path = "sample_contract.txt"
Path(txt_path).write_text("This is a test file.", encoding="utf-8")

try:
    DocumentProcessor.extract_text(txt_path)
except ValueError:
    print("Unsupported file validation: PASSED")
else:
    raise AssertionError("Unsupported file was not rejected")


# Clean up test files
Path(docx_path).unlink()
Path(pdf_path).unlink()
Path(txt_path).unlink()

print("\nALL DOCUMENT PROCESSOR TESTS PASSED!")
