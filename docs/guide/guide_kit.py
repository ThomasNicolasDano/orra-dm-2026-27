"""Shared layout kit for the project guides (fonts, colours, styles, reusable blocks).

Requires reportlab (pip install reportlab) and the Segoe UI fonts (Windows).
Scripts that use it: build_guide.py (overview) and build_guides.py (the five detailed guides).
"""

import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

# ---------------------------------------------------------------- fonts
FONTS = r"C:\Windows\Fonts" + "\\"
pdfmetrics.registerFont(TTFont("Seg", FONTS + "segoeui.ttf"))
pdfmetrics.registerFont(TTFont("Seg-B", FONTS + "segoeuib.ttf"))
pdfmetrics.registerFont(TTFont("Seg-I", FONTS + "segoeuii.ttf"))
pdfmetrics.registerFont(TTFont("Seg-BI", FONTS + "segoeuiz.ttf"))
pdfmetrics.registerFontFamily("Seg", normal="Seg", bold="Seg-B", italic="Seg-I", boldItalic="Seg-BI")
pdfmetrics.registerFont(TTFont("Sym", FONTS + "seguisym.ttf"))  # check boxes
pdfmetrics.registerFont(TTFont("Mono", FONTS + "consola.ttf"))
pdfmetrics.registerFont(TTFont("Mono-B", FONTS + "consolab.ttf"))
pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="Mono-B", italic="Mono", boldItalic="Mono-B")

# ---------------------------------------------------------------- palette
NAVY = colors.HexColor("#1B2A41")
INK = colors.HexColor("#243040")
MUTED = colors.HexColor("#5F6F81")
PAPER = colors.HexColor("#F4F7FB")
LINE = colors.HexColor("#D6DDE6")
TEAL = colors.HexColor("#2A9D8F")
C_MIP = colors.HexColor("#2F6FB3")
C_HEU = colors.HexColor("#DE7A22")
C_EVA = colors.HexColor("#2E9E6B")
C_REP = colors.HexColor("#7A4FB5")
WARN = colors.HexColor("#B5473A")
WARN_BG = colors.HexColor("#FBF1EF")
WHITE = colors.white

W = A4[0] - 36 * mm  # usable width


def hexs(c):
    return "#" + c.hexval()[2:]


# ---------------------------------------------------------------- styles
def style(name, **kw):
    base = dict(fontName="Seg", fontSize=9.4, leading=13.2, textColor=INK, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)


BODY = style("body")
SMALL = style("small", fontSize=8.4, leading=11.6, textColor=MUTED)
H1 = style("h1", fontName="Seg-B", fontSize=14, leading=18, textColor=NAVY, spaceBefore=11, spaceAfter=3)
H2 = style("h2", fontName="Seg-B", fontSize=10.6, leading=14, textColor=NAVY, spaceBefore=6, spaceAfter=2)
CELL = style("cell", fontSize=8.9, leading=12.2)
CELLB = style("cellb", fontName="Seg-B", fontSize=8.9, leading=12.2)
CELLH = style("cellh", fontName="Seg-B", fontSize=8.6, leading=11.5, textColor=WHITE)
STEP = style("step", fontSize=8.9, leading=12.3, leftIndent=11, firstLineIndent=-11, spaceAfter=1.6)
BUL = style("bul", fontSize=9.0, leading=12.4, leftIndent=10, firstLineIndent=-10, spaceAfter=1.8)
LABEL = style("label", fontName="Seg-B", fontSize=7.8, leading=10, textColor=MUTED, spaceBefore=4, spaceAfter=1.5)
TITLE = style("title", fontName="Seg-B", fontSize=27, leading=31, textColor=WHITE)
SUB = style("sub", fontSize=12.5, leading=16, textColor=colors.HexColor("#CFE3F2"))
META = style("meta", fontSize=8.6, leading=11, textColor=colors.HexColor("#9FB4C7"))
CARDT = style("cardt", fontName="Seg-B", fontSize=11.4, leading=14.5, textColor=NAVY)
FORMULA = style("formula", fontName="Seg-I", fontSize=10.6, leading=15, textColor=NAVY)
CODE = style("code", fontName="Mono", fontSize=8.3, leading=11.4, textColor=colors.HexColor("#1F3A5F"))


def P(text, st=BODY):
    return Paragraph(text, st)


def bullets(items, st=BUL, color=TEAL):
    return [P(f"<font color='{hexs(color)}'>•</font>&nbsp; {t}", st) for t in items]


def steps(items):
    return [P(f"<font name='Seg-B' color='{hexs(MUTED)}'>{i}.</font>&nbsp; {t}", STEP) for i, t in enumerate(items, 1)]


def rule(color=LINE, thickness=0.6):
    t = Table([[""]], colWidths=[W], rowHeights=[thickness])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return t


def h1(text, color=TEAL):
    return [P(text, H1), rule(color, 1.4), Spacer(1, 5)]


def banner(title, subtitle, meta, accent=TEAL):
    inner = Table([[P(title, TITLE)], [P(subtitle, SUB)], [Spacer(1, 4)], [P(meta, META)]], colWidths=[W - 16 * mm])
    inner.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                               ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    outer = Table([[inner], [""]], colWidths=[W], rowHeights=[None, 3.2 * mm])
    outer.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("BACKGROUND", (0, 1), (-1, 1), accent),
                               ("LEFTPADDING", (0, 0), (-1, 0), 8 * mm), ("TOPPADDING", (0, 0), (-1, 0), 7 * mm),
                               ("BOTTOMPADDING", (0, 0), (-1, 0), 6 * mm), ("LEFTPADDING", (0, 1), (-1, 1), 0),
                               ("TOPPADDING", (0, 1), (-1, 1), 0), ("BOTTOMPADDING", (0, 1), (-1, 1), 0)]))
    return outer


def box(flowables, bg=PAPER, border=LINE, pad=7):
    t = Table([[flowables]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("BOX", (0, 0), (-1, -1), 0.6, border),
                           ("LEFTPADDING", (0, 0), (-1, -1), pad + 2), ("RIGHTPADDING", (0, 0), (-1, -1), pad + 2),
                           ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad)]))
    return t


def callout(title, body, color=TEAL, bg=PAPER):
    """Box with a coloured left bar, a small title and body flowables."""
    content = [P(f"<font name='Seg-B' size='8' color='{hexs(color)}'>{title.upper()}</font>", style("ctl", leading=11))]
    content += body if isinstance(body, list) else [body]
    t = Table([["", content]], colWidths=[2 * mm, W - 2 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), color), ("BACKGROUND", (1, 0), (1, 0), bg),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (1, 0), (1, 0), 9),
                           ("RIGHTPADDING", (1, 0), (1, 0), 9), ("TOPPADDING", (1, 0), (1, 0), 6),
                           ("BOTTOMPADDING", (1, 0), (1, 0), 6), ("LEFTPADDING", (0, 0), (0, 0), 0),
                           ("RIGHTPADDING", (0, 0), (0, 0), 0), ("TOPPADDING", (0, 0), (0, 0), 0),
                           ("BOTTOMPADDING", (0, 0), (0, 0), 0)]))
    return t


def code_box(lines):
    """Monospaced block (prompts, formulas in plain text)."""
    body = [P(l.replace(" ", "&nbsp;") if l.startswith(" ") else l, CODE) for l in lines]
    t = Table([[body]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EEF3F9")),
                           ("BOX", (0, 0), (-1, -1), 0.5, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 9),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t


def three_cards(cards):
    gap = 4 * mm
    cw = (W - 2 * gap) / 3
    row = []
    for i, (num, color, title, text) in enumerate(cards):
        content = [P(f"<font color='{hexs(color)}' name='Seg-B' size='19'>{num}</font>", style("n", leading=22)),
                   P(title, style("ct", fontName="Seg-B", fontSize=10.2, leading=13, textColor=NAVY, spaceBefore=1)),
                   Spacer(1, 2), P(text, style("cc", fontSize=8.7, leading=12))]
        row.append(content)
        if i < 2:
            row.append("")
    t = Table([row], colWidths=[cw, gap, cw, gap, cw])
    ts = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
          ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]
    for idx, (num, color, _, _) in zip((0, 2, 4), cards):
        ts += [("BACKGROUND", (idx, 0), (idx, 0), PAPER), ("LINEABOVE", (idx, 0), (idx, 0), 3, color),
               ("LEFTPADDING", (idx, 0), (idx, 0), 8), ("RIGHTPADDING", (idx, 0), (idx, 0), 8),
               ("TOPPADDING", (idx, 0), (idx, 0), 6), ("BOTTOMPADDING", (idx, 0), (idx, 0), 8)]
    t.setStyle(TableStyle(ts))
    return t


def data_table(header, rows, widths, first_bold=True):
    data = [[P(h, CELLH) for h in header]] + [[P(c, CELLB if (j == 0 and first_bold) else CELL)
                                               for j, c in enumerate(r)] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 6),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t


def role_card(num, color, name, tagline, deliverable, step_list, watch):
    head = Table([[P(f"<font color='white' name='Seg-B' size='14'>{num}</font>", style("rn", alignment=1, leading=16)),
                   [P(name, CARDT), P(tagline, SMALL)]]], colWidths=[11 * mm, W - 11 * mm - 6 * mm])
    head.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), color), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                              ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                              ("LEFTPADDING", (1, 0), (1, 0), 8)]))
    body = [head, Spacer(1, 3), P("LIVRABLE", LABEL), P(deliverable, CELL), P("ÉTAPES", LABEL)] + steps(step_list) + \
           [P("POINT DE VIGILANCE", LABEL), P(watch, CELL)]
    t = Table([["", body]], colWidths=[2.2 * mm, W - 2.2 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), color), ("BACKGROUND", (1, 0), (1, 0), PAPER),
                           ("BOX", (0, 0), (-1, -1), 0.5, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (1, 0), (1, 0), 9), ("RIGHTPADDING", (1, 0), (1, 0), 9),
                           ("TOPPADDING", (1, 0), (1, 0), 6), ("BOTTOMPADDING", (1, 0), (1, 0), 7),
                           ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0)]))
    return t


def step_block(num, title, why, how, done, color):
    """One numbered step: what it is for, how to go about it, and when it is finished."""
    lab = lambda t: f"<font name='Seg-B' size='7.4' color='{hexs(color)}'>{t}</font>&nbsp;&nbsp;"
    right = [P(title, style("stt", fontName="Seg-B", fontSize=10.2, leading=13.5, textColor=NAVY, spaceAfter=2)),
             P(lab("POURQUOI") + why, style("stl", fontSize=8.9, leading=12.2, spaceAfter=1.5)),
             P(lab("COMMENT") + how, style("stl2", fontSize=8.9, leading=12.2, spaceAfter=1.5)),
             P(lab("TERMINÉ QUAND") + done, style("stl3", fontSize=8.9, leading=12.2))]
    t = Table([[P(f"<font color='white' name='Seg-B' size='12'>{num}</font>", style("sn", alignment=1, leading=15)), right]],
              colWidths=[9 * mm, W - 9 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), color), ("VALIGN", (0, 0), (0, 0), "TOP"),
                           ("VALIGN", (1, 0), (1, 0), "TOP"), ("BACKGROUND", (1, 0), (1, 0), PAPER),
                           ("BOX", (0, 0), (-1, -1), 0.5, LINE), ("TOPPADDING", (0, 0), (0, 0), 6),
                           ("LEFTPADDING", (1, 0), (1, 0), 9), ("RIGHTPADDING", (1, 0), (1, 0), 8),
                           ("TOPPADDING", (1, 0), (1, 0), 6), ("BOTTOMPADDING", (1, 0), (1, 0), 7),
                           ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0)]))
    return KeepTogether([t, Spacer(1, 5)])


def flow_strip(labels, color):
    """Horizontal chain of boxes separated by arrows."""
    n = len(labels)
    arrow_w = 6 * mm
    bw = (W - (n - 1) * arrow_w) / n
    row, widths = [], []
    for i, lab in enumerate(labels):
        row.append(P(lab, style("fs", fontSize=8.4, leading=11, alignment=1, textColor=NAVY)))
        widths.append(bw)
        if i < n - 1:
            row.append(P(f"<font color='{hexs(color)}' size='13'>→</font>", style("fa", alignment=1, leading=14)))
            widths.append(arrow_w)
    t = Table([row], colWidths=widths)
    ts = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    for c in range(0, 2 * n - 1, 2):
        ts += [("BACKGROUND", (c, 0), (c, 0), PAPER), ("BOX", (c, 0), (c, 0), 0.6, color)]
    t.setStyle(TableStyle(ts))
    return t


def checklist(items, color=TEAL):
    check = style("check", fontSize=8.9, leading=12.2, leftIndent=13, firstLineIndent=-13)
    cells = [P("<font name='Sym' color='%s' size='10'>\u2610</font>&nbsp; %s" % (hexs(color), t), check) for t in items]
    half = (len(cells) + 1) // 2
    rows = [[cells[i], cells[i + half] if i + half < len(cells) else ""] for i in range(half)]
    t = Table(rows, colWidths=[W / 2, W / 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 2),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    return t


# ---------------------------------------------------------------- document
def make_canvas(label):
    class Numbered(canvas.Canvas):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._saved = []

        def showPage(self):
            self._saved.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._saved)
            for state in self._saved:
                self.__dict__.update(state)
                self.setFont("Seg", 7.8)
                self.setFillColor(MUTED)
                self.drawString(18 * mm, 10 * mm, label)
                self.drawRightString(A4[0] - 18 * mm, 10 * mm, f"{self._pageNumber} / {total}")
                self.setStrokeColor(LINE)
                self.setLineWidth(0.5)
                self.line(18 * mm, 13.5 * mm, A4[0] - 18 * mm, 13.5 * mm)
                super().showPage()
            super().save()

    return Numbered


def make_pdf(path, story, footer, title):
    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=14 * mm,
                          bottomMargin=18 * mm, title=title, author="Équipe ORRA 2026-27")
    doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(18 * mm, 18 * mm, W, A4[1] - 32 * mm, id="f", leftPadding=0,
                                                              rightPadding=0, topPadding=0, bottomPadding=0)])])
    doc.build(story, canvasmaker=make_canvas(footer))
    print("written", path)
