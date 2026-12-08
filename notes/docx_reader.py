"""
EduGenie AI - DOCX Text Extractor
Extracts paragraphs and tables from Microsoft Word (.docx) files.
"""

from io import BytesIO
import docx

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extracts text content and tables from DOCX binary data."""
    try:
        doc = docx.Document(BytesIO(file_bytes))
        paragraphs = []
        for p in doc.paragraphs:
            if p.text.strip():
                paragraphs.append(p.text.strip())

        # Also extract table text
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    paragraphs.append(row_text)

        return "\n\n".join(paragraphs)
    except Exception as e:
        raise ValueError(f"Failed to extract text from DOCX: {str(e)}")
