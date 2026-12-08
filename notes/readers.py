"""
EduGenie AI - Unified Document Reader Factory
Extracts text from PDF, DOCX, PPTX, TXT, and Markdown files with validation.
"""

from pathlib import Path
from typing import Tuple
from notes.pdf_reader import extract_text_from_pdf
from notes.docx_reader import extract_text_from_docx
from notes.pptx_reader import extract_text_from_pptx

SUPPORTED_EXTENSIONS = [".pdf", ".docx", ".pptx", ".txt", ".md"]

def extract_text_from_uploaded_file(file_name: str, file_bytes: bytes) -> Tuple[bool, str, str]:
    """
    Extracts text based on file extension.
    Returns (success, extracted_text_or_error, file_type).
    """
    ext = Path(file_name).suffix.lower()

    if ext not in SUPPORTED_EXTENSIONS:
        return False, f"Unsupported file type '{ext}'. Supported formats: PDF, DOCX, PPTX, TXT, MD.", ""

    try:
        if ext == ".pdf":
            text = extract_text_from_pdf(file_bytes)
            file_type = "PDF"
        elif ext == ".docx":
            text = extract_text_from_docx(file_bytes)
            file_type = "DOCX"
        elif ext == ".pptx":
            text = extract_text_from_pptx(file_bytes)
            file_type = "PPTX"
        elif ext in (".txt", ".md"):
            text = file_bytes.decode("utf-8", errors="ignore").strip()
            file_type = "TXT"
        else:
            return False, "Unsupported format.", ""

        if not text or len(text.strip()) < 10:
            return False, ("The uploaded file does not contain enough readable text. "
                           "For scanned PDFs, add a Gemini API key in Settings so EduGenie can "
                           "use AI document OCR. You can also install Tesseract OCR for local fallback."), file_type

        return True, text, file_type

    except Exception as e:
        return False, f"Failed to parse document: {str(e)}", ext.upper().replace(".", "")
