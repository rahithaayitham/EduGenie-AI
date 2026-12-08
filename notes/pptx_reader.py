"""
EduGenie AI - PPTX Text Extractor
Extracts slide titles, bullet points, text frames, and tables from PowerPoint presentations.
"""

from io import BytesIO
from pptx import Presentation

def extract_text_from_pptx(file_bytes: bytes) -> str:
    """Extracts text content slide by slide from PPTX binary data."""
    try:
        prs = Presentation(BytesIO(file_bytes))
        slide_texts = []

        for idx, slide in enumerate(prs.slides):
            texts = []
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for paragraph in shape.text_frame.paragraphs:
                        if paragraph.text.strip():
                            texts.append(paragraph.text.strip())
                elif shape.has_table:
                    for row in shape.table.rows:
                        row_txt = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                        if row_txt:
                            texts.append(row_txt)

            if texts:
                slide_texts.append(f"--- Slide {idx+1} ---\n" + "\n".join(texts))

        return "\n\n".join(slide_texts)
    except Exception as e:
        raise ValueError(f"Failed to extract text from PPTX: {str(e)}")
