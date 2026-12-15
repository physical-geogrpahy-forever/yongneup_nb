"""그림 3 식생-토양-지형발달모델의 구성: 원고의 그림(모델구성_원고.png)과 같은 배치를 PowerPoint 도형으로 다시 그린다.

좌표는 원본 그림(1888 x 1078 화소)의 화소 좌표를 그대로 쓰고, 슬라이드 폭 10인치에 맞춰 환산한다.
출력: 모델구성.pptx (편집용), 렌더링은 LibreOffice -> PDF -> pdftoppm 으로 한다.
"""
import math
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "모델구성.pptx")
W_PX, H_PX = 1888, 1078
EMU_PER_PX = Emu(9144000).emu / W_PX          # 슬라이드 폭 10인치
FONT = "Noto Sans CJK KR"
BLACK = RGBColor(0, 0, 0)
BROWN = RGBColor(0x84, 0x3C, 0x0C)
GREEN = RGBColor(0x38, 0x76, 0x1D)


def E(px):
    return Emu(int(round(px * EMU_PER_PX)))


prs = Presentation()
prs.slide_width, prs.slide_height = E(W_PX), E(H_PX)
slide = prs.slides.add_slide(prs.slide_layouts[6])
S = slide.shapes


def runs(tf, lines, align=PP_ALIGN.CENTER):
    """lines: [[(글, 크기pt, 굵게, 색, 첨자)...], ...] 한 줄마다 문단 하나."""
    tf.clear()
    tf.word_wrap = False
    for k, line in enumerate(lines):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = 0.95
        for text, size, bold, color, script in line:
            r = p.add_run()
            r.text = text
            f = r.font
            f.size, f.bold, f.name = Pt(size), bold, FONT
            f.color.rgb = color
            r._r.get_or_add_rPr().set(qn("a:ea") if False else "lang", "ko-KR")
            if script == "sub":
                r._r.get_or_add_rPr().set("baseline", "-25000")
            ea = r._r.get_or_add_rPr().find(qn("a:ea"))
            if ea is None:
                ea = etree.SubElement(r._r.get_or_add_rPr(), qn("a:ea"))
            ea.set("typeface", FONT)


def frame(shape, margin=0):
    tf = shape.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = E(margin)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return tf


def box(x0, y0, x1, y1, lines, kind=MSO_SHAPE.RECTANGLE, lw=1.3):
    sh = S.add_shape(kind, E(x0), E(y0), E(x1 - x0), E(y1 - y0))
    sh.fill.solid()
    sh.fill.fore_color.rgb = RGBColor(255, 255, 255)
    sh.line.color.rgb = BLACK
    sh.line.width = Pt(lw)
    sh.shadow.inherit = False
    runs(frame(sh), lines)
    return sh


def dashed(x0, y0, x1, y1, color):
    sh = S.add_shape(MSO_SHAPE.RECTANGLE, E(x0), E(y0), E(x1 - x0), E(y1 - y0))
    sh.fill.background()
    sh.line.color.rgb = color
    sh.line.width = Pt(2.2)
    sh.line.dash_style = MSO_LINE.DASH
    sh.shadow.inherit = False
    return sh


def label(x, y, w, h, lines, rot=0.0, align=PP_ALIGN.CENTER):
    tb = S.add_textbox(E(x), E(y), E(w), E(h))
    runs(frame(tb), lines, align)
    tb.rotation = rot
    return tb


def arrow(x0, y0, x1, y1, both=False, lw=1.1):
    c = S.add_connector(MSO_CONNECTOR.STRAIGHT, E(x0), E(y0), E(x1), E(y1))
    c.line.color.rgb = BLACK
    c.line.width = Pt(lw)
    ln = c.line._get_or_add_ln()
    for tag, on in (("a:headEnd", both), ("a:tailEnd", True)):
        if on:
            el = etree.SubElement(ln, qn(tag))
            el.set("type", "triangle")
            el.set("w", "med")
            el.set("len", "med")
    return c


def T(text, size, bold=False, color=BLACK, script=None):
    return (text, size, bold, color, script)


# 점선 틀(뒤에 깔고 상자가 위를 덮도록 먼저 그린다)
dashed(35, 95, 1197, 1059, BROWN)
dashed(867, 50, 1869, 794, GREEN)
label(40, 8, 420, 80, [[T("지형발달모형", 24, True, BROWN)]], align=PP_ALIGN.LEFT)
label(1560, 795, 330, 80, [[T("식생모형", 24, True, GREEN)]], align=PP_ALIGN.RIGHT)

# 화살표 (상자보다 먼저 그려 상자 테두리에서 끝나도록)
arrow(1023, 245, 205, 379)                 # 기후 -> EEMT
arrow(1023, 245, 1677, 377)                # 기후 -> 식생유형 NPP
arrow(1023, 245, 1415, 639)                # 기후 -> 토양 수분
arrow(1677, 245, 1677, 377)                # CO2 -> 식생유형 NPP
arrow(1548, 441, 333, 443)                 # 식생유형 NPP -> EEMT
arrow(205, 507, 594, 637)                  # EEMT -> 토심 (풍화)
arrow(1548, 441, 594, 637)                 # 식생유형 NPP -> 토심 (사면확산/하천침식)
arrow(723, 701, 893, 701)                  # 토심 -> 토양 수분보유능
arrow(1154, 701, 1285, 703)                # 토양 수분보유능 -> 토양 수분
arrow(1545, 703, 1677, 507)                # 토양 수분 -> 식생유형 NPP
arrow(594, 765, 594, 895, both=True)       # 토심 <-> 고도 (사면확산)
arrow(331, 960, 465, 960)                  # 융기 -> 고도

BIG, MID, SMALL, LAB = 22, 17, 10.5, 11.5
box(893, 117, 1154, 245, [[T("기후", BIG)], [T("기온/강수량", SMALL)]])
box(1548, 117, 1807, 245, [[T("CO", BIG), T("2", BIG, script="sub")]])
box(75, 379, 333, 507, [[T("EEMT", BIG)], [T("유효에너지질량전달", SMALL - 1)]])
box(1548, 377, 1807, 505, [[T("식생유형", MID)], [T("NPP", MID)]])
box(465, 637, 723, 765, [[T("토심", BIG)]])
box(893, 637, 1154, 765, [[T("토양", MID)], [T("수분보유능", MID)]])
box(1285, 639, 1545, 767, [[T("토양", MID)], [T("수분", MID)]])
box(465, 895, 723, 1023, [[T("고도", BIG)]])
box(73, 898, 331, 1022, [[T("융기", BIG)]], kind=MSO_SHAPE.OVAL)

def on_line(x0, y0, x1, y1, t, w, h, text, gap=20, fill=False):
    """화살표 (x0,y0)->(x1,y1)의 비율 t 지점 바로 위에 선과 나란히 글을 놓는다."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if dx < 0:                      # 글이 왼쪽에서 오른쪽으로 읽히도록
        dx, dy = -dx, -dy
    nx, ny = dy / L, -dx / L        # 위쪽 법선
    cx, cy = x0 + (x1 - x0) * t + nx * gap, y0 + (y1 - y0) * t + ny * gap
    tb = label(cx - w / 2, cy - h / 2, w, h, [[T(text, LAB)]], rot=math.degrees(math.atan2(dy, dx)))
    if fill:  # 뒤의 점선 틀이 글자를 지나가지 않도록 흰 바탕
        tb.fill.solid()
        tb.fill.fore_color.rgb = RGBColor(255, 255, 255)


on_line(205, 507, 594, 637, 0.5, 110, 40, "풍화")
on_line(1548, 441, 594, 637, 0.80, 270, 34, "사면확산/하천침식", gap=23, fill=True)
label(605, 808, 140, 50, [[T("사면확산", LAB)]], align=PP_ALIGN.LEFT)

prs.save(OUT)
print("saved", OUT)
