"""용늪 논문 원고를 대한지리학회지 양식(hwpx)에 넣는다.

입력: 수정 원고(md), 한글 수식 스크립트(txt), 대한지리학회지 참고문헌(txt), 그림(png), 학회지 양식(hwpx)
출력: 용늪논문_대한지리학회지양식.hwpx
"""
import copy
import re
import sys
from pathlib import Path

from lxml import etree
from PIL import Image
from hwpx import HwpxDocument

ROOT = Path("/home/claude/physical-geogrpahy-forever/yongneup_nb/pb4_chelsa21k")
MD = ROOT / "manuscript" / "MANUSCRIPT_YONGNEUP_REVISED_20261128_KO.md"
EQ = ROOT / "manuscript" / "방법론_수식_한글수식편집기.txt"
REFS = Path("/home/claude/kgs/REFERENCES_KGS.txt")
FIGS = ROOT / "plots" / "manuscript_figs"
TEMPLATE = Path("/mnt/user-data/uploads/320bd367-3._______________.hwpx")
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/kgs/용늪논문_대한지리학회지양식.hwpx")

HP = "{http://www.hancom.co.kr/hwpml/2011/paragraph}"

# 양식의 문단 모양(paraPr)과 글자 모양(charPr)
P_BODY, P_HEAD, P_CENTER, P_CELL_C, P_CELL_L = "1", "20", "27", "12", "24"
P_REF_KO, P_REF_EN = "19", "22"
C_BODY, C_ITAL, C_HEAD, C_SUB = "19", "35", "34", "25"
C_REF, C_REF_I = "15", "7"
C_CELL, C_SRC = "26", "43"
C_FIGCAP, C_TABCAP, C_TABCAP2 = "42", "44", "45"

FIG_FILES = {1: ("유역.png", 160), 2: ("기후.png", 150), 3: ("모델구성_원고.png", 150),
             4: ("토성삼각도.png", 95), 5: ("평균시계열.png", 150), 6: ("토심_PFT7지도.png", 160)}
FIG_CAPTION_FIX = {
    1: "모델 유역. (a) 고도와 20 m 간격 등고선, (b) D8 흐름 방향으로 계산한 기여면적. 지형은 FABDEM V1-2(Hawker et al., 2022)를 30 m 격자로 보간한 것이다. 검은 선은 유출구로 흘러드는 656개 격자(59.0 ha)의 경계, 역삼각형은 유출구, A와 B는 Jang et al.(2011)과 Park et al.(2021)의 코어 지점이다.",
    2: "CHELSA-TraCE21k(Karger et al., 2023) 용늪 격자의 연평균 기온과 연강수량.",
}
TABLE_SOURCE = {1: "자료: Jang et al.(2011)", 2: "자료: Turek et al.(2023)", 4: "자료: Ni et al.(2010)"}
TABLE_CAPTION_FIX = {4: "화분 분류군의 PFT 그룹"}

# 본문 속 식 (문자열 -> 수식 스크립트). 앞뒤 글자는 그대로 둔다.
INLINE = [
    ("$E_c = \\nabla \\cdot \\mathbf{q}$", "E _{c} = nabla cdot bold q"),
    ("Y = 1 − β^d", "Y = 1 - beta ^{d}"),
    ("cosθ = (1 + S²)^(−1/2)", "cos theta = (1 + S ^{2} ) ^{-1/2}"),
    ("w = gA^(1/2), g = 0.005", "w = gA ^{1/2} ,~ g = 0.005"),
    ("PΔt/cosθ", "P DELTA t / cos theta"),
    ("0.01Δx²/(2kd)", "0.01 DELTA x ^{2} / (2k _{d} )"),
    ("10⁻⁶ m", "10 ^{-6} `{rm m}"),
    ("ρr/ρs", "rho _{r} / rho _{s}"),
    ("θ−10과 θ−1500", None),  # 아래 변수 처리
]
# 방법 절의 아래첨자 변수
VARS = [
    ("WHCtop", "{rm WHC} _{rm top}"), ("WHCbottom", "{rm WHC} _{rm bottom}"),
    ("θ−1500", "theta _{-1500}"), ("θ−10", "theta _{-10}"),
    ("rtop", "r _{rm top}"), ("rbottom", "r _{rm bottom}"), ("r30", "r _{30}"),
    ("W1", "W _{1}"), ("W2", "W _{2}"), ("Wr", "W _{r}"),
    ("P0", "P _{0}"), ("H0", "H _{0}"), ("Ec", "E _{c}"), ("Ef", "E _{f}"), ("bE", "b _{E}"),
    ("EPPT", "E _{rm PPT}"), ("EBIO", "E _{rm BIO}"), ("AETm", "{rm AET} _{m}"),
    ("Tm", "T _{m}"), ("Pm", "P _{m}"), ("cw", "c _{w}"), ("hBIO", "h _{rm BIO}"), ("fC", "f _{rm C}"),
    ("k̄d", "bar {k} _{d}"), ("H̄", "bar {H}"), ("kd", "k _{d}"), ("Sc", "S _{c}"),
    ("cE", "c _{E}"), ("cA", "c _{A}"), ("K0", "K _{0}"), ("dij", "d _{ij}"), ("Tc", "T _{c}"),
    ("Δx", "DELTA x"),
]
GLOBAL_VARS = [("CO2", "{rm CO} _{2}")]
ITALIC = r"et al\.|Quercus mongolica|Pinus densiflora|Betula ermanii|Abies|Pinus|Quercus"


def segments(text, use_vars):
    """본문 문자열을 (종류, 값) 조각으로 나눈다: ('t', 글), ('i', 기울임 글), ('eq', 스크립트)."""
    text = text.replace("(Ni, 2002)", "(倪健, 2002)").replace("Ni(2002)", "倪健(2002)")
    pats = [(re.escape(s), q) for s, q in INLINE if q]
    tokens = (VARS if use_vars else []) + GLOBAL_VARS
    pats += [(r"(?<![A-Za-z0-9])" + re.escape(s) + r"(?![A-Za-z0-9])", q) for s, q in tokens]
    rx = re.compile("|".join(f"(?P<g{i}>{p})" for i, (p, _) in enumerate(pats)))
    out, pos = [], 0
    for m in rx.finditer(text):
        if m.start() > pos:
            out.append(("t", text[pos:m.start()]))
        q = pats[int(m.lastgroup[1:])][1]
        out.append(("eq", q))
        pos = m.end()
    if pos < len(text):
        out.append(("t", text[pos:]))
    res = []
    for k, v in out:
        if k != "t":
            res.append((k, v))
            continue
        p = 0
        for m in re.finditer(ITALIC, v):
            if m.start() > p:
                res.append(("t", v[p:m.start()]))
            res.append(("i", m.group(0)))
            p = m.end()
        if p < len(v):
            res.append(("t", v[p:]))
    return res


def write(par, segs, c_normal=C_BODY, c_ital=C_ITAL, eq_size=10.0):
    for k, v in segs:
        if k == "t":
            par.add_run(v, char_pr_id_ref=c_normal)
        elif k == "i":
            par.add_run(v, char_pr_id_ref=c_ital)
        else:
            par.add_equation(v, font_size=eq_size, char_pr_id_ref=c_normal)


def parse_md():
    lines = MD.read_text(encoding="utf-8").split("\n")
    blocks, i = [], 0
    while i < len(lines):
        l = lines[i].strip()
        if not l:
            i += 1
            continue
        if re.match(r"^\d\. ", l):
            blocks.append(("h1", l))
        elif re.match(r"^\d\) ", l):
            blocks.append(("h2", l))
        elif re.match(r"^\(\d\) ", l):
            blocks.append(("h3", l))
        elif re.match(r"^[①②③④⑤] ", l):
            blocks.append(("h4", l))
        elif l.startswith("$$"):
            n = int(re.search(r"\\tag\{(\d+)\}", l).group(1))
            blocks.append(("eq", n))
        elif re.match(r"^그림 \d+\. ", l):
            n = int(re.match(r"^그림 (\d+)\.", l).group(1))
            blocks.append(("fig", n, l.split(". ", 1)[1]))
        elif re.match(r"^표 \d+\. ", l):
            n = int(re.match(r"^표 (\d+)\.", l).group(1))
            cap = l.split(". ", 1)[1]
            j = i + 1
            while not lines[j].strip().startswith("|"):
                j += 1
            rows = []
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                j += 1
            blocks.append(("tab", n, cap, rows))
            i = j
            continue
        else:
            blocks.append(("p", l))
        i += 1
    return blocks


def eq_scripts():
    txt = EQ.read_text(encoding="utf-8-sig")
    return {int(n): s.strip() for n, s in re.findall(r"\[식 (\d+)\]\n(.+)", txt)}


def make_caption(kind, n, text, width, c_first, c_text):
    """양식의 그림, 표 캡션(자동 번호) 요소."""
    side = "BOTTOM" if kind == "PICTURE" else "TOP"
    cap = etree.Element(f"{HP}caption", side=side, fullSz="0", width="8504", gap="850", lastWidth=str(width))
    sub = etree.SubElement(cap, f"{HP}subList", id="", textDirection="HORIZONTAL", lineWrap="BREAK",
                           vertAlign="TOP", linkListIDRef="0", linkListNextIDRef="0", textWidth="0",
                           textHeight="0", hasTextRef="0", hasNumRef="0")
    p = etree.SubElement(sub, f"{HP}p", id="0", paraPrIDRef=P_CELL_C if kind == "TABLE" else "12",
                         styleIDRef="0", pageBreak="0", columnBreak="0", merged="0")
    r = etree.SubElement(p, f"{HP}run", charPrIDRef=c_first)
    t = etree.SubElement(r, f"{HP}t")
    t.text = "그림 " if kind == "PICTURE" else "표 "
    ctrl = etree.SubElement(r, f"{HP}ctrl")
    an = etree.SubElement(ctrl, f"{HP}autoNum", num=str(n), numType=kind)
    etree.SubElement(an, f"{HP}autoNumFormat", type="DIGIT", userChar="", prefixChar="", suffixChar="", supscript="0")
    t2 = etree.SubElement(r, f"{HP}t")
    t2.text = ". "
    r2 = etree.SubElement(p, f"{HP}run", charPrIDRef=c_text)
    t3 = etree.SubElement(r2, f"{HP}t")
    t3.text = text
    return cap


def text_width(s):
    return sum(2 if ord(ch) > 0x2E80 else 1 for ch in s)


def build_table(doc, n, caption, rows, source):
    ncol = len(rows[0])
    nrow = len(rows) + (1 if source else 0)
    total = 48000
    w = [max(text_width(r[c]) for r in rows) for c in range(ncol)]
    w = [min(max(x, 6), 60) for x in w]
    widths = [int(total * x / sum(w)) for x in w]
    widths[-1] = total - sum(widths[:-1])
    par = doc.add_paragraph("", section=0, para_pr_id_ref=P_CELL_C, char_pr_id_ref=C_SUB, include_run=False)
    tbl = par.add_table(nrow, ncol, width=total, border_fill_id_ref="7", char_pr_id_ref=C_SUB)
    el = tbl.element
    el.set("repeatHeader", "1")
    # 캡션: inMargin 앞(양식 순서: sz, pos, outMargin, caption, inMargin)
    cap = make_caption("TABLE", n, caption, total, C_TABCAP, C_TABCAP2)
    inm = el.find(f"{HP}inMargin")
    if inm is not None:
        inm.addprevious(cap)
    else:
        el.find(f"{HP}outMargin").addnext(cap)
    trs = el.findall(f"{HP}tr")
    last_data = len(rows) - 1
    for ri, tr in enumerate(trs):
        tcs = tr.findall(f"{HP}tc")
        if source and ri == nrow - 1:
            # 출처 행: 한 칸으로 합침
            first = tcs[0]
            for extra in tcs[1:]:
                tr.remove(extra)
            first.set("borderFillIDRef", "10")
            first.find(f"{HP}cellSpan").set("colSpan", str(ncol))
            first.find(f"{HP}cellSz").set("width", str(total))
            _cell_text(first, source, P_CELL_L, C_SRC)
            continue
        for ci, tc in enumerate(tcs):
            pos = 0 if ci == 0 else (2 if ci == ncol - 1 else 1)
            if ri == 0:
                bf = ("14", "15", "16")[pos]
            elif ri == last_data:
                bf = ("11", "12", "13")[pos]
            else:
                bf = ("8", "7", "9")[pos]
            tc.set("borderFillIDRef", bf)
            tc.find(f"{HP}cellSz").set("width", str(widths[ci]))
            txt = rows[ri][ci]
            left = ri > 0 and text_width(txt) > 24
            _cell_text(tc, txt, P_CELL_L if left else P_CELL_C, C_CELL)
    return par


def _cell_text(tc, text, ppr, cpr):
    p = tc.find(f"{HP}subList/{HP}p")
    p.set("paraPrIDRef", ppr)
    for r in p.findall(f"{HP}run"):
        p.remove(r)
    for ls in p.findall(f"{HP}linesegarray"):
        p.remove(ls)
    r = etree.SubElement(p, f"{HP}run", charPrIDRef=cpr)
    t = etree.SubElement(r, f"{HP}t")
    t.text = text
    tc.find(f"{HP}subList").set("vertAlign", "CENTER")


def build_figure(doc, n, caption):
    fname, width_mm = FIG_FILES[n]
    data = (FIGS / fname).read_bytes()
    with Image.open(FIGS / fname) as im:
        wpx, hpx = im.size
    height_mm = width_mm * hpx / wpx
    pic = doc.add_picture(data, "png", section=0, width_mm=width_mm, height_mm=height_mm,
                          alignment="CENTER", para_pr_id_ref=P_CENTER, char_pr_id_ref=C_BODY)
    el = pic.element
    w = el.find(f"{HP}sz").get("width")
    cap = make_caption("PICTURE", n, FIG_CAPTION_FIX.get(n, caption), w, C_FIGCAP, C_FIGCAP)
    el.append(cap)
    return pic


def main():
    doc = HwpxDocument.open(TEMPLATE)
    s0 = doc.sections[0].paragraphs
    # 양식의 안내 본문(1. 서론 이후) 삭제, '1. 서론' 제목 문단(쪽 나눔)은 남긴다
    for p in list(s0)[26:]:
        p.remove()
    head1 = doc.sections[0].paragraphs[25]
    eqs = eq_scripts()
    blocks = parse_md()
    assert blocks[0] == ("h1", "1. 서론")
    in_methods = False
    first = True
    for b in blocks:
        kind = b[0]
        if kind == "h1":
            in_methods = False
            if first:
                first = False
                continue
            doc.add_paragraph("", section=0, para_pr_id_ref=P_BODY, char_pr_id_ref=C_BODY)
            doc.add_paragraph(b[1], section=0, para_pr_id_ref=P_HEAD, char_pr_id_ref=C_HEAD)
        elif kind in ("h2", "h3", "h4"):
            if b[1].startswith("2) 연구 방법"):
                in_methods = True
            if kind != "h4":
                doc.add_paragraph("", section=0, para_pr_id_ref=P_BODY, char_pr_id_ref=C_BODY)
            p = doc.add_paragraph("", section=0, para_pr_id_ref=P_BODY, include_run=False)
            write(p, segments(b[1], False), c_normal=C_SUB)
        elif kind == "p":
            p = doc.add_paragraph("", section=0, para_pr_id_ref=P_BODY, include_run=False)
            write(p, segments(b[1], in_methods))
        elif kind == "eq":
            p = doc.add_paragraph("", section=0, para_pr_id_ref=P_CENTER, include_run=False)
            p.add_equation(eqs[b[1]], font_size=10.0, char_pr_id_ref=C_BODY)
            p.add_run(f"    ({b[1]})", char_pr_id_ref=C_BODY)
        elif kind == "fig":
            build_figure(doc, b[1], b[2])
        elif kind == "tab":
            n, cap, rows = b[1], b[2], b[3]
            build_table(doc, n, TABLE_CAPTION_FIX.get(n, cap), rows, TABLE_SOURCE.get(n))
    # 참고문헌 (section 1): 양식 예시 삭제 후 입력
    s1 = doc.sections[1].paragraphs
    for p in list(s1)[1:]:
        p.remove()
    for line in REFS.read_text(encoding="utf-8").split("\n"):
        if not line.strip():
            continue
        ko = bool(re.match(r"[가-힣\u4e00-\u9fff]", line))
        p = doc.add_paragraph("", section=1, para_pr_id_ref=P_REF_KO if ko else P_REF_EN, include_run=False)
        for k, part in enumerate(line.split("*")):
            if part:
                p.add_run(part, char_pr_id_ref=C_REF_I if k % 2 else C_REF)
    doc.validate()
    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
