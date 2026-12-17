import os
import re
import uuid
import textwrap
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Preformatted, Table, TableStyle,
    HRFlowable, XPreformatted,
)

FONT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "static", "fonts"))

# Latin font (English) and Devanagari font (Hindi) are separate files, because
# the Devanagari font has no English letters. Text is split into runs and each
# run is drawn with the right font.
FONT_FILES = {
    "LatinReg":  "NotoSans-Regular.ttf",
    "LatinBold": "NotoSans-Bold.ttf",
    "DevReg":    "NotoSansDevanagari-Regular.ttf",
    "DevBold":   "NotoSansDevanagari-Bold.ttf",
}

DEVANAGARI_RUN = re.compile(r"[\u0900-\u097F\u200c\u200d\u1CD0-\u1CFF\uA8E0-\uA8FF]+")


def _register_fonts():
    """Register bundled fonts. Returns (latin_regular, latin_bold, has_hindi)."""
    registered = set(pdfmetrics.getRegisteredFontNames())
    for name, filename in FONT_FILES.items():
        path = os.path.join(FONT_DIR, filename)
        if name not in registered and os.path.exists(path):
            pdfmetrics.registerFont(TTFont(name, path))
    registered = set(pdfmetrics.getRegisteredFontNames())

    has_latin = {"LatinReg", "LatinBold"} <= registered
    has_hindi = {"DevReg", "DevBold"} <= registered
    if has_latin:
        pdfmetrics.registerFontFamily(
            "LatinReg", normal="LatinReg", bold="LatinBold",
            italic="LatinReg", boldItalic="LatinBold",
        )
        return "LatinReg", "LatinBold", has_hindi
    return "Helvetica", "Helvetica-Bold", False


def _segment(text, bold, has_hindi):
    """Escape a plain text segment and wrap Devanagari runs in the Hindi font."""
    out, last = [], 0
    for m in DEVANAGARI_RUN.finditer(text):
        out.append(escape(text[last:m.start()]))
        run = escape(m.group())
        if has_hindi:
            out.append(f'<font name="{"DevBold" if bold else "DevReg"}">{run}</font>')
        else:
            out.append(run)
        last = m.end()
    out.append(escape(text[last:]))
    result = "".join(out)
    return f"<b>{result}</b>" if bold else result


INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")


def rich(text, has_hindi, all_bold=False):
    """Convert simple markdown (**bold**, `code`) into safe ReportLab markup."""
    parts = []
    for piece in INLINE.split(text):
        if not piece:
            continue
        if piece.startswith("**") and piece.endswith("**") and len(piece) > 4:
            parts.append(_segment(piece[2:-2], True, has_hindi))
        elif piece.startswith("`") and piece.endswith("`") and len(piece) > 2:
            parts.append(
                f'<font name="Courier" color="#B42318">{escape(piece[1:-1])}</font>'
            )
        else:
            parts.append(_segment(piece, all_bold, has_hindi))
    return "".join(parts)


def _build_styles(reg, bold):
    styles = getSampleStyleSheet()

    def add(name, parent, **kw):
        styles.add(ParagraphStyle(name=name, parent=styles[parent], **kw))

    add("CoverTitleCustom", "Title", fontName=bold, fontSize=23, leading=34,
        alignment=TA_CENTER, textColor=colors.HexColor("#17365D"), spaceAfter=12)
    add("BodyCustom", "BodyText", fontName=reg, fontSize=10.2, leading=17,
        spaceAfter=7, textColor=colors.HexColor("#263238"))
    add("BulletCustom", "BodyText", fontName=reg, fontSize=10.2, leading=17,
        spaceAfter=4, textColor=colors.HexColor("#263238"),
        leftIndent=16, bulletIndent=4, bulletFontName=reg)
    add("SubBulletCustom", "BodyText", fontName=reg, fontSize=10.2, leading=17,
        spaceAfter=3, textColor=colors.HexColor("#263238"),
        leftIndent=32, bulletIndent=20, bulletFontName=reg)
    add("H1Custom", "Heading1", fontName=bold, fontSize=16, leading=24,
        textColor=colors.HexColor("#1F4E79"), spaceBefore=12, spaceAfter=7)
    add("H2Custom", "Heading2", fontName=bold, fontSize=12.5, leading=20,
        textColor=colors.HexColor("#38761D"), spaceBefore=9, spaceAfter=5)
    add("CodeCustom", "Code", fontName="Courier", fontSize=8.5, leading=12,
        leftIndent=8, rightIndent=8, backColor=colors.HexColor("#F2F4F7"),
        borderPadding=7, spaceBefore=4, spaceAfter=8)
    add("CellCustom", "BodyText", fontName=reg, fontSize=9, leading=13, spaceAfter=0)
    add("CellHeadCustom", "BodyText", fontName=bold, fontSize=9, leading=13,
        spaceAfter=0, textColor=colors.white)
    return styles


def _split_row(line):
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def _is_separator(line):
    return bool(re.match(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?$", line.strip()))


def _build_table(rows, styles, has_hindi, content_width):
    ncols = max(len(r) for r in rows)
    data = []
    for i, row in enumerate(rows):
        row = row + [""] * (ncols - len(row))
        style = styles["CellHeadCustom"] if i == 0 else styles["CellCustom"]
        data.append([Paragraph(rich(c, has_hindi, all_bold=(i == 0)), style) for c in row])
    table = Table(data, colWidths=[content_width / ncols] * ncols, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F6FA")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B7C4D1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def create_pdf(topic, content, language, output_dir):
    reg, bold, has_hindi = _register_fonts()
    styles = _build_styles(reg, bold)

    os.makedirs(output_dir, exist_ok=True)
    filename = f"study_notes_{uuid.uuid4().hex[:10]}.pdf"
    path = os.path.join(output_dir, filename)

    left = right = 19 * mm
    content_width = A4[0] - left - right
    doc = SimpleDocTemplate(
        path, pagesize=A4, rightMargin=right, leftMargin=left,
        topMargin=18 * mm, bottomMargin=18 * mm,
        title=topic, author="Smart PDF Maker",
    )

    story = [
        Spacer(1, 20 * mm),
        Paragraph(rich(topic, has_hindi, all_bold=True), styles["CoverTitleCustom"]),
        Paragraph("SMART PDF MAKER • STUDY NOTES", ParagraphStyle(
            "Sub", parent=styles["Normal"], fontName=reg, alignment=TA_CENTER,
            textColor=colors.HexColor("#5F6B7A"))),
        Spacer(1, 5 * mm),
        HRFlowable(width="100%", thickness=1.2, color=colors.HexColor("#2F75B5")),
        Spacer(1, 7 * mm),
        Paragraph(f"<b>Language:</b> {escape(language)}", styles["BodyCustom"]),
        Paragraph("<b>Prepared for learning and revision</b>", styles["BodyCustom"]),
        Spacer(1, 8 * mm),
    ]

    in_code, code_lines, table_rows = False, [], []
    code_width = 88  # characters that fit in the code box

    def flush_code():
        nonlocal code_lines
        if code_lines:
            wrapped = []
            for ln in code_lines:
                ln = ln.expandtabs(4)
                width = code_width - 12 if DEVANAGARI_RUN.search(ln) else code_width
                wrapped.extend(textwrap.wrap(
                    ln, width, replace_whitespace=False, drop_whitespace=False,
                    subsequent_indent="    ") or [""])
            # XPreformatted keeps spacing but lets Hindi comments use the Hindi font.
            marked = "\n".join(_segment(ln, False, has_hindi) for ln in wrapped)
            story.append(XPreformatted(marked, styles["CodeCustom"]))
            code_lines = []

    def flush_table():
        nonlocal table_rows
        if table_rows:
            story.append(_build_table(table_rows, styles, has_hindi, content_width))
            story.append(Spacer(1, 8))
            table_rows = []

    for raw in content.splitlines():
        line = raw.rstrip()
        stripped = line.strip()

        if stripped.startswith("```"):
            flush_table()
            if in_code:
                flush_code()
            in_code = not in_code
            continue
        if in_code:
            code_lines.append(line)
            continue

        # Markdown tables
        if stripped.startswith("|") and stripped.count("|") >= 2:
            if not _is_separator(stripped):
                table_rows.append(_split_row(stripped))
            continue
        flush_table()

        if not stripped:
            story.append(Spacer(1, 3))
        elif re.match(r"^(-{3,}|\*{3,}|_{3,})$", stripped):
            story.append(HRFlowable(width="100%", thickness=0.6,
                                    color=colors.HexColor("#C5CED8"),
                                    spaceBefore=4, spaceAfter=6))
        elif re.match(r"^#{3,6}\s+", stripped):
            text = re.sub(r"^#{3,6}\s+", "", stripped)
            story.append(Paragraph(rich(text, has_hindi, True), styles["H2Custom"]))
        elif stripped.startswith("##"):
            story.append(Paragraph(rich(stripped[2:].strip(), has_hindi, True), styles["H1Custom"]))
        elif stripped.startswith("# "):
            story.append(Paragraph(rich(stripped[2:].strip(), has_hindi, True), styles["H1Custom"]))
        elif re.match(r"^[-*•]\s+", stripped):
            indent = len(line) - len(line.lstrip())
            text = re.sub(r"^[-*•]\s+", "", stripped)
            style = styles["SubBulletCustom"] if indent >= 2 else styles["BulletCustom"]
            story.append(Paragraph(rich(text, has_hindi), style, bulletText="•"))
        elif re.match(r"^\d+[.)]\s+", stripped):
            num, text = re.split(r"(?<=[.)])\s+", stripped, maxsplit=1)
            story.append(Paragraph(rich(text, has_hindi), styles["BulletCustom"], bulletText=num))
        else:
            story.append(Paragraph(rich(stripped, has_hindi), styles["BodyCustom"]))

    flush_table()
    if in_code:
        flush_code()

    def footer(canvas, doc_obj):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(left, 10 * mm, "Smart PDF Maker")
        canvas.drawRightString(A4[0] - right, 10 * mm, f"Page {doc_obj.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return filename
