"""DOCX Report Generator for Startup Credit Scoring.

Generates professional Word documents (.docx) for credit assessment reports.
Follows the patterns from docx-skills.md but using Python's python-docx library.
"""

import os
import re
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
from docx.enum.style import WD_STYLE_TYPE


COLORS = {
    "primary": "0F1F3D",
    "accent": "1A73E8",
    "accent_lt": "E8F0FE",
    "grey": "4A5568",
    "grey_lt": "A0AEC0",
    "light": "F7FAFC",
    "green": "10B981",
    "red": "EF4444",
    "orange": "F59E0B",
    "white": "FFFFFF",
    "black": "000000",
}

RISK_COLORS = {
    "A": "10B981",
    "B": "34D399",
    "C": "F59E0B",
    "D": "F97316",
    "E": "EF4444",
    "F": "DC2626",
}


def hex_to_rgb(hex_str):
    hex_str = hex_str.lstrip("#")
    return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))


def set_cell_shading(cell, color_hex):
    """Set cell background color."""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)


def set_cell_border(cell, **kwargs):
    """Set cell borders."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}></w:tcBorders>')
    for edge in ("start", "top", "end", "bottom", "insideH", "insideV"):
        if edge in kwargs:
            element = parse_xml(
                f'<w:{edge} {nsdecls("w")} w:val="single" w:sz="{kwargs[edge].get("sz", 4)}" '
                f'w:space="0" w:color="{kwargs[edge].get("color", "D1D5DB")}"/>'
            )
            tcBorders.append(element)
    tcPr.append(tcBorders)


def add_styled_paragraph(doc, text, style=None, font_size=11, bold=False, color=None,
                         alignment=None, space_before=0, space_after=6, font_name="Segoe UI"):
    """Add a paragraph with consistent styling."""
    p = doc.add_paragraph(style=style)
    run = p.add_run(text)
    run.font.size = Pt(font_size)
    run.font.name = font_name
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*hex_to_rgb(color))
    if alignment is not None:
        p.alignment = alignment
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    return p


def add_page_number(doc):
    """Add page numbers to footer."""
    for section in doc.sections:
        footer = section.footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run("Page ")
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(*hex_to_rgb(COLORS["grey_lt"]))
        fldChar1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
        run._r.append(fldChar1)
        instrText = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>')
        run._r.append(instrText)
        fldChar2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
        run._r.append(fldChar2)


def create_styles(doc):
    """Set up document styles."""
    style = doc.styles['Normal']
    style.font.name = 'Segoe UI'
    style.font.size = Pt(11)
    style.font.color.rgb = RGBColor(*hex_to_rgb(COLORS["black"]))
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.15

    for i in range(1, 4):
        heading_style = doc.styles[f'Heading {i}']
        heading_style.font.name = 'Segoe UI'
        heading_style.font.color.rgb = RGBColor(*hex_to_rgb(COLORS["primary"]))
        if i == 1:
            heading_style.font.size = Pt(18)
            heading_style.font.bold = True
            heading_style.paragraph_format.space_before = Pt(24)
            heading_style.paragraph_format.space_after = Pt(12)
        elif i == 2:
            heading_style.font.size = Pt(14)
            heading_style.font.bold = True
            heading_style.paragraph_format.space_before = Pt(18)
            heading_style.paragraph_format.space_after = Pt(8)
        elif i == 3:
            heading_style.font.size = Pt(12)
            heading_style.font.bold = True
            heading_style.font.color.rgb = RGBColor(*hex_to_rgb(COLORS["accent"]))
            heading_style.paragraph_format.space_before = Pt(12)
            heading_style.paragraph_format.space_after = Pt(6)


def add_table(doc, headers, rows, col_widths=None, header_color=None):
    """Add a professionally styled table."""
    if header_color is None:
        header_color = COLORS["primary"]

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(header)
        run.font.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(*hex_to_rgb(COLORS["white"]))
        set_cell_shading(cell, header_color)

    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = table.rows[r + 1].cells[c]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(10)
            if r % 2 == 1:
                set_cell_shading(cell, COLORS["light"])

    if col_widths:
        for row in table.rows:
            for i, width in enumerate(col_widths):
                row.cells[i].width = Cm(width)

    doc.add_paragraph()
    return table


def generate_credit_report(report_text, startup_name, credit_score=None, risk_rating=None, confidence=None):
    """Generate a professional DOCX credit report from the markdown report text.

    Args:
        report_text: The full markdown report from the crew output
        startup_name: Name of the startup evaluated
        credit_score: Credit score (1-100) if parsed, else None
        risk_rating: Risk rating (A-F) if parsed, else None
        confidence: Confidence level if parsed, else None

    Returns:
        bytes: The DOCX file content as bytes
    """
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    create_styles(doc)
    add_page_number(doc)

    # ── Cover Page ──
    for _ in range(6):
        doc.add_paragraph()

    add_styled_paragraph(doc, "STARTUP CREDIT SCORING", font_size=10, bold=True,
                         color=COLORS["accent"], alignment=WD_ALIGN_PARAGRAPH.CENTER,
                         space_after=12)

    add_styled_paragraph(doc, "Credit Assessment Report", font_size=28, bold=True,
                         color=COLORS["primary"], alignment=WD_ALIGN_PARAGRAPH.CENTER,
                         space_after=6)

    add_styled_paragraph(doc, startup_name, font_size=20, bold=False,
                         color=COLORS["accent"], alignment=WD_ALIGN_PARAGRAPH.CENTER,
                         space_after=24)

    # Accent line
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="12" w:space="8" w:color="{COLORS["accent"]}"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)

    doc.add_paragraph()
    add_styled_paragraph(doc, f"Assessment Date: {datetime.now().strftime('%B %d, %Y')}",
                         font_size=10, color=COLORS["grey"], alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_styled_paragraph(doc, "Classification: CONFIDENTIAL",
                         font_size=9, color=COLORS["grey_lt"], alignment=WD_ALIGN_PARAGRAPH.CENTER,
                         space_after=24)

    doc.add_page_break()

    # ── Executive Summary ──
    doc.add_heading('Executive Summary', level=1)

    if credit_score and risk_rating and confidence:
        add_table(doc,
                  ["Metric", "Result", "Scale"],
                  [
                      ["Credit Score", str(credit_score), "1–100"],
                      ["Risk Rating", risk_rating, "A (best) – F (worst)"],
                      ["Confidence", confidence, "High / Medium / Low"],
                  ],
                  col_widths=[5, 5, 5],
                  header_color=COLORS["accent"])

    add_styled_paragraph(doc, "This report contains the comprehensive credit assessment "
                         f"for {startup_name}, including financial analysis, market positioning, "
                         "team evaluation, risk assessment, and compliance review.",
                         font_size=10, color=COLORS["grey"], space_after=12)

    doc.add_page_break()

    # ── Report Body ──
    lines = report_text.split('\n')
    in_table = False
    table_rows = []
    table_headers = []

    for line in lines:
        stripped = line.strip()

        if stripped.startswith('# ') and not stripped.startswith('# Credit Decision:'):
            doc.add_heading(stripped[2:], level=1)
            continue
        if stripped.startswith('## '):
            title = stripped[3:]
            if 'Credit Decision:' in title:
                doc.add_heading(title.replace('Credit Decision:', '').strip() or 'Credit Decision', level=1)
            elif 'AUDIT TRAIL' in title.upper():
                doc.add_page_break()
                doc.add_heading(title, level=1)
            else:
                doc.add_heading(title, level=2)
            continue
        if stripped.startswith('### '):
            doc.add_heading(stripped[4:], level=3)
            continue

        if '|' in stripped and stripped.startswith('|'):
            parts = [p.strip() for p in stripped.split('|')[1:-1]]
            if all(p.replace('-', '').strip() == '' for p in parts):
                continue
            if not table_headers:
                table_headers = parts
                in_table = True
                continue
            if in_table:
                table_rows.append(parts)
                continue
        else:
            if in_table and table_headers and table_rows:
                add_table(doc, table_headers, table_rows)
                table_headers = []
                table_rows = []
                in_table = False

            if stripped.startswith('- **'):
                match = re.match(r'- \*\*(.+?)\*\*:?\s*(.*)', stripped)
                if match:
                    p = doc.add_paragraph()
                    run_label = p.add_run(f"• {match.group(1)}: ")
                    run_label.bold = True
                    run_label.font.size = Pt(11)
                    if match.group(2):
                        run_val = p.add_run(match.group(2))
                        run_val.font.size = Pt(11)
                    continue

            if stripped.startswith('- '):
                doc.add_paragraph(stripped[2:], style='List Bullet')
                continue

            if stripped.startswith('1. ') or stripped.startswith('2. ') or stripped.startswith('3. '):
                doc.add_paragraph(stripped[3:], style='List Number')
                continue

            if stripped:
                p = doc.add_paragraph()
                run = p.add_run(stripped)
                run.font.size = Pt(11)

    if in_table and table_headers and table_rows:
        add_table(doc, table_headers, table_rows)

    output_dir = "./outputs"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    filepath = os.path.join(output_dir, f"{startup_name}_credit_report.docx")
    doc.save(filepath)
    return filepath


def parse_score_from_report(report_text):
    """Attempt to parse credit score, risk rating, and confidence from report text."""
    credit_score = None
    risk_rating = None
    confidence = None

    score_match = re.search(r'(?:TOTAL CREDIT SCORE|Credit Score).*?(\d{1,3})\s*/\s*100', report_text, re.IGNORECASE)
    if not score_match:
        score_match = re.search(r'\*\*(\d{1,3})\s*/\s*100\*\*', report_text)
    if score_match:
        try:
            credit_score = int(score_match.group(1))
        except ValueError:
            pass

    rating_match = re.search(r'Risk Rating:\s*\**\s*([A-F])\s*\**', report_text, re.IGNORECASE)
    if rating_match:
        risk_rating = rating_match.group(1).upper()

    conf_match = re.search(r'Confidence Level:\s*\**\s*(High|Medium|Low)\s*\**', report_text, re.IGNORECASE)
    if conf_match:
        confidence = conf_match.group(1).capitalize()

    return credit_score, risk_rating, confidence
