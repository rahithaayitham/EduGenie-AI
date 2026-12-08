"""
Unit Tests for Document Readers and Notes Summarizer
"""

import pytest
import os
from io import BytesIO
import docx
from pptx import Presentation
from notes.readers import extract_text_from_uploaded_file
from ai.summarizer import generate_notes_summary
from database.database import create_user, get_user_summaries
from authentication.password import generate_salt, hash_password

def test_txt_reader():
    content = b"Supervised learning algorithms map input X to ground truth Y using labeled examples."
    ok, text, ftype = extract_text_from_uploaded_file("notes.txt", content)
    assert ok is True
    assert "Supervised learning" in text
    assert ftype == "TXT"

def test_docx_reader():
    doc = docx.Document()
    doc.add_heading("Machine Learning Overview", level=1)
    doc.add_paragraph("Neural networks consist of stacked layers of neurons.")
    bio = BytesIO()
    doc.save(bio)
    bio.seek(0)

    ok, text, ftype = extract_text_from_uploaded_file("lesson.docx", bio.getvalue())
    assert ok is True
    assert "Neural networks" in text
    assert ftype == "DOCX"

def test_pptx_reader():
    prs = Presentation()
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = "Deep Learning Fundamentals"
    bio = BytesIO()
    prs.save(bio)
    bio.seek(0)

    ok, text, ftype = extract_text_from_uploaded_file("presentation.pptx", bio.getvalue())
    assert ok is True
    assert "Deep Learning Fundamentals" in text
    assert ftype == "PPTX"

def test_summarizer_storage():
    salt = generate_salt()
    rand_email = f"note_{os.urandom(4).hex()}@edugenie.ai"
    uid = create_user("Note Student", rand_email, hash_password("p", salt), salt)
    assert uid is not None

    summary_out = generate_notes_summary(
        user_id=uid,
        file_name="linear_algebra.txt",
        file_type="TXT",
        mode="Short Notes",
        text="Eigenvectors and eigenvalues represent invariant directions under linear transformations.",
        language="English"
    )

    assert "linear_algebra.txt" in summary_out
    saved = get_user_summaries(uid)
    assert len(saved) == 1
    assert saved[0]["mode"] == "Short Notes"
