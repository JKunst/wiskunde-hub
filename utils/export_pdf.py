"""Export BTC task to PDF with formula support."""
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, HRFlowable,
)
from reportlab.lib.colors import HexColor
from utils.math_render import has_math, render_math_line, split_paragraphs


def _build_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        "TaskTitle",
        parent=styles["Heading1"],
        fontSize=16,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        "Meta",
        parent=styles["Normal"],
        fontSize=9,
        textColor=HexColor("#666666"),
        spaceAfter=12,
    ))
    styles.add(ParagraphStyle(
        "SectionHead",
        parent=styles["Heading2"],
        fontSize=12,
        spaceBefore=12,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=11,
        leading=15,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        "Hint",
        parent=styles["Normal"],
        fontSize=10,
        textColor=HexColor("#555555"),
        leftIndent=12,
        spaceAfter=3,
    ))
    return styles


def export_task_pdf(task: dict) -> bytes:
    """Generate a PDF for a single BTC task. Returns bytes."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        leftMargin=2.5 * cm,
        rightMargin=2.5 * cm,
    )
    styles = _build_styles()
    story = []

    # Title
    story.append(Paragraph(task.get("titel", "Taak"), styles["TaskTitle"]))

    # Meta line
    meta_parts = []
    if task.get("onderwerp"):
        meta_parts.append(f"Onderwerp: {task['onderwerp']}")
    if task.get("type"):
        meta_parts.append(f"Type: {task['type']}")
    if task.get("moeilijkheid"):
        meta_parts.append(f"Moeilijkheid: {task['moeilijkheid']}")
    if task.get("streams"):
        meta_parts.append(f"Streams: {', '.join(task['streams'])}")
    if meta_parts:
        story.append(Paragraph(" | ".join(meta_parts), styles["Meta"]))

    story.append(HRFlowable(width="100%", thickness=0.5, color=HexColor("#cccccc")))
    story.append(Spacer(1, 8))

    # Beschrijving
    if task.get("beschrijving"):
        story.append(Paragraph("Beschrijving", styles["SectionHead"]))
        story.append(Paragraph(task["beschrijving"], styles["Body"]))

    # Opgave
    opgave = task.get("opgave", "")
    if opgave:
        story.append(Paragraph("Opgave", styles["SectionHead"]))
        for line in split_paragraphs(opgave):
            if has_math(line):
                img_buf = render_math_line(line, fontsize=12, dpi=150)
                img = Image(img_buf, width=15 * cm, height=0.8 * cm)
                img.hAlign = "LEFT"
                story.append(img)
            else:
                story.append(Paragraph(line, styles["Body"]))

    # Hints
    hints = task.get("hints", [])
    if hints:
        story.append(Spacer(1, 8))
        story.append(Paragraph("Hints", styles["SectionHead"]))
        for i, hint in enumerate(hints, 1):
            story.append(Paragraph(f"{i}. {hint}", styles["Hint"]))

    doc.build(story)
    buf.seek(0)
    return buf.getvalue()
