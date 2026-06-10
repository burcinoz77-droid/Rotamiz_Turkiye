"""
exporter.py  –  Excel ve PDF dışa aktarma yardımcı modülü
Desteklenen: memories, trips, favorites
"""

import os
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# ── Sabitler ──────────────────────────────────────────────────────────────────
WHITE    = "FFFFFF"
GRAY_ROW = "FAFAFA"
_SIDE = Side(style="thin", color="CCCCCC")
_BORDER = Border(left=_SIDE, right=_SIDE, top=_SIDE, bottom=_SIDE)


# ─────────────────────────────────────────────────────────────────────────────
#  EXCEL yardımcıları
# ─────────────────────────────────────────────────────────────────────────────

def _apply_hdr(ws, row_idx, n_cols, hex_color):
    for c in range(1, n_cols + 1):
        cell = ws.cell(row_idx, c)
        cell.font      = Font(bold=True, color=WHITE, size=12, name="Arial")
        cell.fill      = PatternFill("solid", fgColor=hex_color)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border    = _BORDER
    ws.row_dimensions[row_idx].height = 28


def _title_row(ws, text, hex_color, n_cols):
    ws.append([text])
    r = ws.max_row
    cell = ws.cell(r, 1)
    cell.font      = Font(bold=True, size=16, color=WHITE, name="Arial")
    cell.fill      = PatternFill("solid", fgColor=hex_color)
    cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[r].height = 36
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n_cols)


def _info_row(ws, n_cols):
    ws.append([f"Oluşturulma: {datetime.now():%d.%m.%Y %H:%M}"])
    r = ws.max_row
    cell = ws.cell(r, 1)
    cell.font      = Font(italic=True, size=10, color="888888", name="Arial")
    cell.alignment = Alignment(horizontal="right")
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n_cols)
    ws.append([])


def _set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _data_row(ws, row_num, n_cols, alt_bg, wrap_col=None):
    bg = alt_bg if row_num % 2 == 0 else GRAY_ROW
    r  = ws.max_row
    for c in range(1, n_cols + 1):
        cell = ws.cell(r, c)
        cell.fill      = PatternFill("solid", fgColor=bg)
        cell.border    = _BORDER
        cell.alignment = Alignment(vertical="top", wrap_text=(wrap_col and c == wrap_col))
        cell.font      = Font(name="Arial", size=11)


# ─────────────────────────────────────────────────────────────────────────────
#  EXCEL  –  Anılar
# ─────────────────────────────────────────────────────────────────────────────

def export_memories_excel(memories: list, path: str):
    COLS   = ["#", "Şehir", "Anı Metni", "Tarih Eklendi"]
    WIDTHS = [5, 18, 65, 18]
    HEX    = "7B1FA2"
    ALT    = "F3E5F5"

    wb = Workbook()
    ws = wb.active
    ws.title = "Anılarım"
    ws.sheet_view.showGridLines = False

    _title_row(ws, "Anılarım", HEX, len(COLS))
    _info_row(ws, len(COLS))
    ws.append(COLS)
    _apply_hdr(ws, ws.max_row, len(COLS), HEX)

    for i, mem in enumerate(memories, 1):
        city = mem[2] if len(mem) > 2 else ""
        text = mem[3] if len(mem) > 3 else ""
        date = str(mem[4])[:10] if len(mem) > 4 and mem[4] else ""
        ws.append([i, city, text, date])
        _data_row(ws, i, len(COLS), ALT, wrap_col=3)
        ws.row_dimensions[ws.max_row].height = max(15, min(120, 15 * (len(text) // 80 + 1)))

    _set_widths(ws, WIDTHS)
    ws.freeze_panes = "A4"
    wb.save(path)


# ─────────────────────────────────────────────────────────────────────────────
#  EXCEL  –  Geziler
# ─────────────────────────────────────────────────────────────────────────────

def export_trips_excel(trips: list, path: str):
    COLS   = ["#", "Şehir", "Ziyaret Tarihi", "Notlar"]
    WIDTHS = [5, 20, 18, 55]
    HEX    = "1A237E"
    ALT    = "E8EAF6"

    wb = Workbook()
    ws = wb.active
    ws.title = "Gezilerim"
    ws.sheet_view.showGridLines = False

    _title_row(ws, "Gezilerim", HEX, len(COLS))
    _info_row(ws, len(COLS))
    ws.append(COLS)
    _apply_hdr(ws, ws.max_row, len(COLS), HEX)

    for i, trip in enumerate(trips, 1):
        city  = trip[2] if len(trip) > 2 else ""
        date  = trip[3] if len(trip) > 3 else ""
        notes = trip[4] if len(trip) > 4 else ""
        ws.append([i, city, date, notes])
        _data_row(ws, i, len(COLS), ALT, wrap_col=4)
        ws.row_dimensions[ws.max_row].height = max(15, min(90, 15 * (len(str(notes)) // 80 + 1)))

    _set_widths(ws, WIDTHS)
    ws.freeze_panes = "A4"
    wb.save(path)


# ─────────────────────────────────────────────────────────────────────────────
#  EXCEL  –  Favoriler
# ─────────────────────────────────────────────────────────────────────────────

def export_favorites_excel(favorites: list, path: str):
    COLS   = ["#", "Tür", "Ad", "Şehir / Bilgi", "Eklenme Tarihi"]
    WIDTHS = [5, 14, 28, 28, 18]
    HEX    = "E65100"
    ALT    = "FFF3E0"
    TYPE_TR = {"city": "Şehir", "place": "Mekan", "food": "Yemek"}

    wb = Workbook()
    ws = wb.active
    ws.title = "Favorilerim"
    ws.sheet_view.showGridLines = False

    _title_row(ws, "Favorilerim", HEX, len(COLS))
    _info_row(ws, len(COLS))
    ws.append(COLS)
    _apply_hdr(ws, ws.max_row, len(COLS), HEX)

    for i, fav in enumerate(favorites, 1):
        ws.append([
            i,
            TYPE_TR.get(fav.get("type", ""), fav.get("type", "")),
            fav.get("name", ""),
            fav.get("sub", "").replace("📅 ", "").replace("📍 ", ""),
            "",
        ])
        _data_row(ws, i, len(COLS), ALT)
        ws.row_dimensions[ws.max_row].height = 22

    _set_widths(ws, WIDTHS)
    ws.freeze_panes = "A4"
    wb.save(path)


# ─────────────────────────────────────────────────────────────────────────────
#  PDF yardımcısı
# ─────────────────────────────────────────────────────────────────────────────

def _build_pdf(path, title_text, headers, rows, col_widths, hdr_hex, alt_hex):
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CT", parent=styles["Heading1"],
        fontSize=20, spaceAfter=2,
        textColor=colors.HexColor(hdr_hex),
        fontName="Helvetica-Bold",
    )
    sub_style = ParagraphStyle(
        "CS", parent=styles["Normal"],
        fontSize=9, textColor=colors.grey, spaceAfter=12,
    )

    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm,  bottomMargin=2*cm,
    )
    story = [
        Paragraph(title_text, title_style),
        Paragraph(f"Oluşturulma tarihi: {datetime.now():%d.%m.%Y %H:%M}", sub_style),
    ]

    tbl = Table([headers] + rows, colWidths=col_widths, repeatRows=1)
    alt = colors.HexColor(alt_hex)
    hdr = colors.HexColor(hdr_hex)
    tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), hdr),
        ("TEXTCOLOR",     (0,0), (-1,0), colors.white),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,0), 11),
        ("ALIGN",         (0,0), (-1,0), "CENTER"),
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("TOPPADDING",    (0,0), (-1,0), 8),
        ("BOTTOMPADDING", (0,0), (-1,0), 8),
        ("FONTNAME",      (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE",      (0,1), (-1,-1), 10),
        ("TOPPADDING",    (0,1), (-1,-1), 6),
        ("BOTTOMPADDING", (0,1), (-1,-1), 6),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
        ("RIGHTPADDING",  (0,0), (-1,-1), 8),
        ("GRID",          (0,0), (-1,-1), 0.4, colors.HexColor("#CCCCCC")),
        ("LINEBELOW",     (0,0), (-1,0), 1.5, hdr),
        *[("BACKGROUND",  (0,i), (-1,i), alt) for i in range(2, len(rows)+1, 2)],
    ]))
    story.append(tbl)
    doc.build(story)


# ─────────────────────────────────────────────────────────────────────────────
#  PDF  –  Anılar
# ─────────────────────────────────────────────────────────────────────────────

def export_memories_pdf(memories: list, path: str):
    headers = ["#", "Şehir", "Anı Metni", "Tarih"]
    col_w   = [1*cm, 3.5*cm, 10*cm, 2.5*cm]
    rows = []
    for i, mem in enumerate(memories, 1):
        rows.append([
            str(i),
            mem[2] if len(mem) > 2 else "",
            mem[3] if len(mem) > 3 else "",
            str(mem[4])[:10] if len(mem) > 4 and mem[4] else "",
        ])
    _build_pdf(path, "Anılarım", headers, rows, col_w, "#7B1FA2", "#F8F0FF")


# ─────────────────────────────────────────────────────────────────────────────
#  PDF  –  Geziler
# ─────────────────────────────────────────────────────────────────────────────

def export_trips_pdf(trips: list, path: str):
    headers = ["#", "Şehir", "Tarih", "Notlar"]
    col_w   = [1*cm, 3.5*cm, 3*cm, 9.5*cm]
    rows = []
    for i, trip in enumerate(trips, 1):
        rows.append([
            str(i),
            trip[2] if len(trip) > 2 else "",
            trip[3] if len(trip) > 3 else "",
            trip[4] if len(trip) > 4 else "",
        ])
    _build_pdf(path, "Gezilerim", headers, rows, col_w, "#1A237E", "#F0F2FF")


# ─────────────────────────────────────────────────────────────────────────────
#  PDF  –  Favoriler
# ─────────────────────────────────────────────────────────────────────────────

def export_favorites_pdf(favorites: list, path: str):
    TYPE_TR = {"city": "Şehir", "place": "Mekan", "food": "Yemek"}
    headers = ["#", "Tür", "Ad", "Şehir / Bilgi"]
    col_w   = [1*cm, 2.5*cm, 6*cm, 7.5*cm]
    rows = []
    for i, fav in enumerate(favorites, 1):
        rows.append([
            str(i),
            TYPE_TR.get(fav.get("type",""), ""),
            fav.get("name",""),
            fav.get("sub","").replace("📅 ","").replace("📍 ",""),
        ])
    _build_pdf(path, "Favorilerim", headers, rows, col_w, "#E65100", "#FFF8F0")