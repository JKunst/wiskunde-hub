"""Export jaarprogramma to studiewijzer Word doc matching school template."""
import io
from docx import Document
from docx.shared import Pt, Cm, Emu, RGBColor
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml


HEADER_COLOR = "CC0E44"
HEADER_FONT_COLOR = RGBColor(0xFF, 0xFF, 0xFF)


def _set_cell_shading(cell, color):
    shading = parse_xml(
        f'<w:shd {nsdecls("w")} w:fill="{color}" w:val="clear"/>'
    )
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_text(cell, text, bold=False, font_color=None, size=None, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    if align:
        p.alignment = align
    run = p.add_run(str(text))
    run.bold = bold
    run.font.name = "Calibri"
    if font_color:
        run.font.color.rgb = font_color
    if size:
        run.font.size = size


def _merge_cells(table, row_idx, start_col, end_col):
    """Merge cells in a row from start_col to end_col (inclusive)."""
    cell_a = table.cell(row_idx, start_col)
    cell_b = table.cell(row_idx, end_col)
    cell_a.merge(cell_b)


def _set_col_widths(table, widths):
    """Set column widths on all rows."""
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            if i < len(widths):
                cell.width = widths[i]


def export_studiewijzer(sel, periode, weeks, schooljaar="2026-2027"):
    """Generate a studiewijzer Word document. Returns bytes."""
    doc = Document()

    # --- Page setup: landscape A4 ---
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Cm(29.7)
    section.page_height = Cm(21.0)
    section.top_margin = Cm(1.5)
    section.bottom_margin = Cm(1.5)
    section.left_margin = Cm(1.5)
    section.right_margin = Cm(1.5)

    # --- Default font ---
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10)

    # === TABLE 1: Weekly schedule ===
    col_count = 6
    table = doc.add_table(rows=2, cols=col_count)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    col_widths = [Cm(1.8), Cm(3.0), Cm(7.0), Cm(6.0), Cm(6.0), Cm(2.0)]

    # --- Header row 0 ---
    _merge_cells(table, 0, 0, 1)   # Week nr + date
    _merge_cells(table, 0, 4, 5)   # schooljaar spans last 2 cols

    for ci in range(col_count):
        _set_cell_shading(table.cell(0, ci), HEADER_COLOR)

    _set_cell_text(table.cell(0, 0), sel.label, bold=True,
                   font_color=HEADER_FONT_COLOR)
    _set_cell_text(table.cell(0, 2), "Vak", bold=True,
                   font_color=HEADER_FONT_COLOR)
    _set_cell_text(table.cell(0, 3), f"Periode {periode}", bold=True,
                   font_color=HEADER_FONT_COLOR)
    _set_cell_text(table.cell(0, 4), schooljaar, bold=True,
                   font_color=HEADER_FONT_COLOR)

    # --- Header row 1 ---
    headers_r1 = ["Week", "", "In de les wordt besproken",
                  "Weektaak (maken/leren):", "Overige opmerkingen", "Check"]
    _merge_cells(table, 1, 0, 1)

    for ci in range(col_count):
        _set_cell_shading(table.cell(1, ci), HEADER_COLOR)
        _set_cell_text(table.cell(1, ci), headers_r1[ci], bold=True,
                       font_color=HEADER_FONT_COLOR, size=Pt(9))

    # --- Data rows ---
    for w in weeks:
        row_cells = table.add_row().cells
        week_nr = str(w.get("week_nr", ""))
        start = w.get("start", "")

        # Format date range (mon-fri of that week)
        try:
            from datetime import datetime, timedelta
            dt = datetime.strptime(start, "%Y-%m-%d")
            end_dt = dt + timedelta(days=4)
            date_range = f"{dt.strftime('%-d %b')} - {end_dt.strftime('%-d %b')}"
        except Exception:
            date_range = start

        _set_cell_text(row_cells[0], week_nr,
                       align=WD_ALIGN_PARAGRAPH.CENTER)
        _set_cell_text(row_cells[1], date_range)
        _set_cell_text(row_cells[2], w.get("vak1", ""))
        _set_cell_text(row_cells[3], w.get("vak2", ""))

        # Combine opmerkingen from 2025-2026 reference + vak3
        opm_parts = []
        if w.get("vak3"):
            opm_parts.append(w["vak3"])
        ref = w.get("opmerkingen_2526", "")
        if ref and ref != "-":
            opm_parts.append(ref)
        _set_cell_text(row_cells[4], "; ".join(opm_parts) if opm_parts else "")
        _set_cell_text(row_cells[5], w.get("vak4", ""))

        # Gray out non-lesson weeks
        if w.get("type") == "vrij":
            for ci in range(col_count):
                _set_cell_shading(row_cells[ci], "F0F0F0")

    _set_col_widths(table, col_widths)

    # Spacing
    doc.add_paragraph()

    # === TABLE 2: Toetsoverzicht ===
    t2 = doc.add_table(rows=3, cols=4)
    t2.style = "Table Grid"
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER

    t2_headers = ["Overzicht toetsen en afronding", "Toetsvorm",
                  "Weging", "Toetsdatum: zie Magister"]
    for ci, h in enumerate(t2_headers):
        _set_cell_shading(t2.cell(0, ci), HEADER_COLOR)
        _set_cell_text(t2.cell(0, ci), h, bold=True,
                       font_color=HEADER_FONT_COLOR, size=Pt(9))

    t2_widths = [Cm(10), Cm(5), Cm(4), Cm(7)]
    _set_col_widths(t2, t2_widths)

    doc.add_paragraph()

    # === TABLE 3: Leerdoelen ===
    t3 = doc.add_table(rows=2, cols=4)
    t3.style = "Table Grid"
    t3.alignment = WD_TABLE_ALIGNMENT.CENTER

    _set_cell_shading(t3.cell(0, 0), HEADER_COLOR)
    _set_cell_text(t3.cell(0, 0), sel.label, bold=True,
                   font_color=HEADER_FONT_COLOR)
    _set_cell_shading(t3.cell(0, 1), HEADER_COLOR)
    _set_cell_text(t3.cell(0, 1), "Vak:", bold=True,
                   font_color=HEADER_FONT_COLOR)
    _set_cell_shading(t3.cell(0, 2), HEADER_COLOR)
    _set_cell_text(t3.cell(0, 2), f"Periode {periode}", bold=True,
                   font_color=HEADER_FONT_COLOR)
    _set_cell_shading(t3.cell(0, 3), HEADER_COLOR)
    _set_cell_text(t3.cell(0, 3), schooljaar, bold=True,
                   font_color=HEADER_FONT_COLOR)

    _set_cell_text(t3.cell(1, 0), "Leerdoelen:", bold=True)
    for ci in range(1, 4):
        _set_cell_text(t3.cell(1, ci), "Je kunt...\nJe weet...\nJe begrijpt...")

    t3_widths = [Cm(5), Cm(7), Cm(7), Cm(7)]
    _set_col_widths(t3, t3_widths)

    # --- Save ---
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()
