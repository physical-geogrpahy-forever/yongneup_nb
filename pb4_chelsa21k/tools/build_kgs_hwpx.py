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
             4: ("토성삼각도.png", 95), 5: ("평균시계열.png", 150), 6: ("고도지도.png", 160),
             7: ("토심지도.png", 160), 8: ("식생유형비율.png", 160), 9: ("식생유형지도.png", 160)}
FIG_CAPTION = {  # (제목, [설명 줄], 출처)
    1: ("모델 유역",
        ["(a) 고도와 20 m 간격 등고선, (b) D8 흐름 방향으로 계산한 기여면적. 검은 선은 유출구로 흘러드는 656개 격자(59.0 ha)의 경계, "
         "역삼각형은 유출구, A와 B는 Jang et al.(2011)과 Park et al.(2021)의 코어 지점이다."],
        "출처: FABDEM V1-2(Hawker et al., 2022)"),
    2: ("용늪 격자의 연평균기온과 연강수량", [], "출처: CHELSA-TraCE21k(Karger et al., 2023)"),
    3: ("식생-토양-지형발달모델의 구성", [], None),
    4: ("FAO-UNESCO의 토성 구분과 모델 유역의 토성", ["조립질, 중립질, 세립질은 BIOME4의 토성 등급 1, 2, 3에 해당하며, 검은 점은 모델 유역에 걸치는 SoilGrids 2.0 격자 22개의 깊이별(0-5, 5-15, 15-30, 30-60, 60-100, 100-200 cm) 토성이다."], "출처: FAO-UNESCO(1974), SoilGrids 2.0(Poggio et al., 2021)"),
    5: ("동적 지형 모델과 정적 지형 모델의 유역 평균 고도, 토심, NPP", ["(a) 평균 고도, (b) 평균 토심, (c) 평균 NPP"], None),
    6: ("동적 지형 모델과 정적 지형 모델의 고도와 그 차이",
        ["21, 15, 10, 5, 0 ka의 고도와 두 모델의 차이(동적 지형 모델 − 정적 지형 모델). 흰 원은 Jang et al.(2011)과 Park et al.(2021)의 코어 지점이다."],
        None),
    7: ("동적 지형 모델과 정적 지형 모델의 토심과 그 차이",
        ["21, 15, 10, 5, 0 ka의 토심과 두 모델의 차이(동적 지형 모델 − 정적 지형 모델). 흰 원은 Jang et al.(2011)과 Park et al.(2021)의 코어 지점이다."],
        None),
    8: ("동적 지형 모델과 정적 지형 모델의 식생유형 면적 비율", ["BIOME4의 생물군계를 표 3의 식생유형으로 묶었다."], None),
    9: ("동적 지형 모델과 정적 지형 모델의 식생유형과 두 모델의 비교",
        ["21, 15, 10, 5, 0 ka의 식생유형(표 3)과 두 모델의 식생유형이 같은 격자와 다른 격자. 흰 원은 Jang et al.(2011)과 Park et al.(2021)의 코어 지점이다."],
        None),
}
TABLE_SOURCE = {1: "자료: Jang et al.(2011), Park et al.(2021)", 2: "자료: Turek et al.(2023)", 4: "자료: Ni et al.(2010)"}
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
            while i + 1 < len(lines) and lines[i + 1].strip():  # 캡션의 설명, 출처 줄
                i += 1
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


def _subpar(cap, side, width):
    sub = etree.SubElement(cap, f"{HP}subList", id="", textDirection="HORIZONTAL", lineWrap="BREAK",
                           vertAlign="TOP", linkListIDRef="0", linkListNextIDRef="0", textWidth="0",
                           textHeight="0", hasTextRef="0", hasNumRef="0")
    return etree.SubElement(sub, f"{HP}p", id="0", paraPrIDRef="12", styleIDRef="0", pageBreak="0",
                            columnBreak="0", merged="0")


def _autonum(run, n, kind):
    ctrl = etree.SubElement(run, f"{HP}ctrl")
    an = etree.SubElement(ctrl, f"{HP}autoNum", num=str(n), numType=kind)
    etree.SubElement(an, f"{HP}autoNumFormat", type="DIGIT", userChar="", prefixChar="", suffixChar="", supscript="0")


def _t(run, text, line_break=False):
    t = etree.SubElement(run, f"{HP}t")
    t.text = text
    if line_break:
        etree.SubElement(t, f"{HP}lineBreak")
    return t


def figure_caption(n, width):
    """양식의 그림 캡션: '그림 n. 제목'(42) + 강제 개행 + 설명과 출처(43), 제목 끝 마침표 없음."""
    title, lines, source = FIG_CAPTION[n]
    rest = list(lines) + ([source] if source else [])
    cap = etree.Element(f"{HP}caption", side="BOTTOM", fullSz="0", width="8504", gap="850", lastWidth=str(width))
    p = _subpar(cap, "BOTTOM", width)
    r = etree.SubElement(p, f"{HP}run", charPrIDRef=C_FIGCAP)
    _t(r, "그림 ")
    _autonum(r, n, "PICTURE")
    _t(r, ". " + title, line_break=bool(rest))
    if rest:
        r2 = etree.SubElement(p, f"{HP}run", charPrIDRef=C_SRC)
        for k, line in enumerate(rest):
            _t(r2, line, line_break=k < len(rest) - 1)
    return cap


def table_caption(n, title, width):
    """양식의 표 캡션: '표 n. '(44) + 제목(45) + 빈 run(44), 끝 마침표 없음."""
    cap = etree.Element(f"{HP}caption", side="TOP", fullSz="0", width="8504", gap="850", lastWidth=str(width))
    p = _subpar(cap, "TOP", width)
    r = etree.SubElement(p, f"{HP}run", charPrIDRef=C_TABCAP)
    _t(r, "표 ")
    _autonum(r, n, "TABLE")
    _t(r, ". ")
    r2 = etree.SubElement(p, f"{HP}run", charPrIDRef=C_TABCAP2)
    _t(r2, title.rstrip("."))
    r3 = etree.SubElement(p, f"{HP}run", charPrIDRef=C_TABCAP)
    etree.SubElement(r3, f"{HP}t")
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
    cap = table_caption(n, caption, total)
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
    cap = figure_caption(n, w)
    el.append(cap)
    return pic


KO_TITLE = "고식생 모의를 위한 식생-토양-지형발달모델의 개발: 강원도 대암산 용늪 소유역을 사례로"
EN_TITLE = ("Development of a Vegetation-Soil-Landscape Evolution Model for Palaeovegetation Simulation: "
            "A Case Study of the Yongneup Catchment, Mt. Daeam, Gangwon Province")
AUTHORS_KO = ["우성재", "김대현"]
AUTHORS_EN = "Seongjae Woo*·Daehyun Kim**"
AFFILS = [("서울대학교 지리학과 석사과정(",
           "Master Student, Department of Geography, Seoul National University), dntjdwo4990@snu.ac.kr"),
          ("서울대학교 지리학과 교수",
           "(Professor, Department of Geography, Seoul National University), biogeokim@snu.ac.kr")]
ABSTRACT_KO = '과거 기후 변화에 따른 식생의 분포와 생산성을 복원하기 위해 BIOME4와 같은 식생모델을 이용한 고식생 모의 연구가 지속적으로 이루어져 왔다. 그러나 식생의 분포는 기후뿐만 아니라 토양 조건에도 영향을 받으며, 특히 토심은 식물이 이용할 수 있는 수분량을 결정하는 주요 요인임에도 기존 연구에서는 이를 고정된 값으로 다루어 지형발달에 따른 토심의 변화를 고려하지 않았다. 이에 본 연구에서는 BIOME4와 지형발달모델을 토심을 통해 결합한 식생-토양-지형발달모델을 개발하고, 이를 대암산 용늪의 소유역에 적용하여 21 ka 이후 지형과 토심이 변화하는 동적 지형 모델과 이를 고정한 정적 지형 모델을 비교하였다. 해당 모델에서는 식생 생산성이 토양생성과 사면 물질이동을 조절하고, 변화한 토심이 다시 BIOME4의 토양수분보유능력에 반영된다. 모의 결과, 우점 생물군계는 두 모델에서 같은 순서로 변화하였으나 동적 지형 모델에서만 곡지 축의 얇은 토양에 아한대 낙엽수가 우점하였으며, 이에 따라 Jang et al.(2011)과 Park et al.(2021)의 화분 기록과의 정확도는 각각 0.306에서 1.000으로, 0.536에서 0.702로 높아졌다. 이는 유역 규모의 우점 식생은 기후가 결정하지만, 유역 내부의 국지적인 식생 분포는 지형발달에 따른 토심의 분화에 의해 달라질 수 있음을 의미한다. 또한 코어 가까이 분포하는 얇은 토양의 식생은 유역의 3% 안팎에 불과하더라도 화분 기록에 남을 수 있으므로, 고식생 모의에서는 기후뿐만 아니라 토심의 변화를 함께 고려할 필요가 있다.'
KEYWORDS_KO = "식생-토양-지형발달모델, 고식생 모의, 토심, BIOME4, 대암산 용늪"
ABSTRACT_EN = 'Vegetation models such as BIOME4 have been widely used to reconstruct the distribution and productivity of past vegetation under climate change. However, although vegetation is also affected by soil conditions and soil depth is a major factor determining the water available to plants, previous studies have treated soil depth as a fixed value and have not considered its changes driven by landscape evolution. This study developed a vegetation-soil-landscape evolution model that couples BIOME4 with a landscape evolution model through soil depth, and applied it to a small catchment of the Yongneup moor on Mt. Daeam, Korea, comparing a dynamic landscape model, in which topography and soil depth evolve after 21 ka, with a static landscape model, in which both are fixed. In the model, vegetation productivity controls soil production and hillslope transport, and the evolved soil depth in turn modifies the soil water holding capacity in BIOME4. The dominant biome changed in the same sequence in both models, but boreal deciduous trees dominated the thin soils along the valley axes only in the dynamic model, which increased the accuracies against the pollen records of Jang et al. (2011) and Park et al. (2021) from 0.306 to 1.000 and from 0.536 to 0.702, respectively. This indicates that climate determines the dominant vegetation of the catchment, whereas soil depth differentiation by landscape evolution can alter the local vegetation pattern within it. Moreover, because vegetation on thin soils near the coring sites can be recorded in pollen even when it covers only about 3% of the catchment, palaeovegetation simulations need to consider changes in soil depth as well as climate.'
KEYWORDS_EN = ("vegetation-soil-landscape evolution model, palaeovegetation simulation, soil depth, BIOME4, "
               "Yongneup moor")


def _texts(run):
    return [c for c in run if c.tag == f"{HP}t"]


def _set_run_text(run, text):
    ts = _texts(run)
    for t in ts[1:]:
        run.remove(t)
    if ts:
        for k in list(ts[0]):
            ts[0].remove(k)
        ts[0].text = text


def _replace_runs(par_el, items):
    """문단의 글 run을 지우고 (글자 모양, 글) 목록으로 다시 쓴다. ctrl만 든 run은 남긴다."""
    lsa = par_el.find(f"{HP}linesegarray")
    for r in par_el.findall(f"{HP}run"):
        if not [c for c in r if c.tag == f"{HP}ctrl"]:
            par_el.remove(r)
    for cpr, text in items:
        r = etree.Element(f"{HP}run", charPrIDRef=cpr)
        t = etree.SubElement(r, f"{HP}t")
        t.text = text
        if lsa is not None:
            lsa.addprevious(r)
        else:
            par_el.append(r)
    if lsa is not None:
        par_el.remove(lsa)


def _ital_items(text, c_norm, c_ital):
    out, p = [], 0
    for m in re.finditer(r"et al\.", text):
        out.append((c_norm, text[p:m.start()]))
        out.append((c_ital, m.group(0)))
        p = m.end()
    out.append((c_norm, text[p:]))
    return [x for x in out if x[1]]


def front_matter(doc):
    ps = doc.sections[0].paragraphs
    # 국문 제목
    p0 = ps[0].element
    runs = p0.findall(f"{HP}run")
    _set_run_text(runs[2], KO_TITLE)
    # 저자와 각주: 연구비 각주 문단만 삭제하고 두 저자의 소속 각주를 채운다
    p1 = ps[1].element
    r = p1.findall(f"{HP}run")[0]
    children = list(r)
    tnodes = [c for c in children if c.tag == f"{HP}t"]
    ctrls = [c for c in children if c.tag == f"{HP}ctrl"]
    tnodes[0].text = AUTHORS_KO[0]
    tnodes[1].text = "·" + AUTHORS_KO[1]
    for k, ctrl in enumerate(ctrls[:2]):
        fn = ctrl.find(f"{HP}footNote")
        fps = list(fn.iter(f"{HP}p"))
        if k == 0:
            fps[0].getparent().remove(fps[0])
            fps = fps[1:]
        aff_p = fps[0]
        aruns = aff_p.findall(f"{HP}run")
        texts = [rn for rn in aruns if rn.get("charPrIDRef") in ("11", "12")]
        ko_run = [rn for rn in texts if rn.get("charPrIDRef") == "11"][0]
        en_run = [rn for rn in texts if rn.get("charPrIDRef") == "12"][0]
        kt = ko_run.findall(f"{HP}t")[-1]
        kt.text = (" " if (kt.text or "").startswith(" ") else "") + AFFILS[k][0]
        en_run.findall(f"{HP}t")[-1].text = AFFILS[k][1]
    # 영문 제목, 영문 저자
    p3 = ps[3].element
    rr = p3.findall(f"{HP}run")
    _set_run_text(rr[0], EN_TITLE)
    p3.remove(rr[1])
    _set_run_text(ps[4].element.findall(f"{HP}run")[0], AUTHORS_EN)
    # 요약, 주요어, Abstract, Key Words
    _replace_runs(ps[6].element, [("13", "요약: ")] + _ital_items(ABSTRACT_KO, "17", "35"))
    _replace_runs(ps[8].element, [("13", "주요어 : " + KEYWORDS_KO)])
    _replace_runs(ps[10].element, [("13", "Abstract: "), ("40", ABSTRACT_EN)])
    _replace_runs(ps[12].element, [("13", "Key Words : " + KEYWORDS_EN)])


def main():
    doc = HwpxDocument.open(TEMPLATE)
    front_matter(doc)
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
