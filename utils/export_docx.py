"""Export toets to Word (.docx) format with formula support."""
import io
from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from utils.math_render import has_math, render_math_line, split_paragraphs


def add_text_or_math(doc, text: str):
    """Add a line as text paragraph or rendered math image."""
    if has_math(text):
        img_buf = render_math_line(text)
        doc.add_picture(img_buf, width=Inches(6.0))
    else:
        doc.add_paragraph(text)


def export_toets(titel: str, sel, opgaven: list, tijdsduur: int = 90) -> bytes:
    """Generate a Word document for a test and return as bytes buffer."""
    doc = Document()

    # --- Styles ---
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    # --- Header ---
    header = doc.add_paragraph()
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = header.add_run(titel)
    run.bold = True
    run.font.size = Pt(16)

    # Meta info
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run(f"{sel.label}  |  Tijdsduur: {tijdsduur} minuten").font.size = Pt(10)

    doc.add_paragraph()  # spacing

    # --- Opgaven ---
    for i, task in enumerate(opgaven, 1):
        doc.add_heading(f"Opgave {i}: {task.get('titel', '')}", level=2)

        opgave_text = task.get("opgave", task.get("beschrijving", ""))
        if opgave_text:
            for line in split_paragraphs(opgave_text):
                add_text_or_math(doc, line)

        doc.add_paragraph()  # spacing between questions

    # --- Page setup ---
    section = doc.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    # Save to buffer
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()
