"""EduGenie AI - robust PDF text extraction with AI OCR fallback."""
from io import BytesIO
import logging
import pypdf

logger = logging.getLogger("EduGenie_AI.pdf_reader")

def _native_extract(file_bytes: bytes):
    reader = pypdf.PdfReader(BytesIO(file_bytes))
    pages = []
    for i, page in enumerate(reader.pages):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append(f"--- Page {i+1} ---\n{text}")
    return pages, len(reader.pages)

def _local_ocr_extract(file_bytes: bytes):
    try:
        import fitz
        import pytesseract
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Local OCR dependencies are not installed.") from exc
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    pages = []
    try:
        for i, page in enumerate(doc):
            pix = page.get_pixmap(matrix=fitz.Matrix(150/72, 150/72), alpha=False)
            image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            text = pytesseract.image_to_string(image, config="--psm 3").strip()
            if text:
                pages.append(f"--- Page {i+1} (OCR) ---\n{text}")
    finally:
        doc.close()
    return pages

def _ai_ocr_extract(file_bytes: bytes):
    from ai.gemini_service import gemini_service
    return gemini_service.extract_text_from_pdf(file_bytes)

def extract_text_from_pdf(file_bytes: bytes) -> str:
    try:
        pages, _ = _native_extract(file_bytes)
        native_text = "\n\n".join(pages)
        if len(native_text.strip()) >= 100:
            return native_text
        logger.info("PDF has insufficient native text (%s chars); attempting AI OCR", len(native_text))
        # Preferred fallback: Gemini understands scanned PDFs directly and requires no
        # separate Tesseract executable. PDF requests under the documented file limit
        # can be uploaded through the Gemini Files API.
        try:
            ai_text = _ai_ocr_extract(file_bytes)
            if len(ai_text.strip()) > len(native_text.strip()):
                return ai_text
        except Exception as ai_exc:
            logger.warning("Gemini PDF OCR failed: %s", ai_exc)

        # Secondary fallback for offline/local deployments.
        try:
            ocr_text = "\n\n".join(_local_ocr_extract(file_bytes))
            if len(ocr_text.strip()) > len(native_text.strip()):
                return ocr_text
        except Exception as local_exc:
            logger.warning("Local OCR failed: %s", local_exc)

        return native_text
    except Exception as e:
        raise ValueError(f"Failed to extract text from PDF: {str(e)}")
