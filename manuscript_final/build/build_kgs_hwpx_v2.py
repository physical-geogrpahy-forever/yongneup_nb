"""용늪 논문 원고(Claude Doc 내보내기 md)를 대한지리학회지 양식(hwpx)에 넣는다 (2판).

- 양식의 문단 모양과 글자 모양을 그대로 쓰고, 기호용 글자 모양(기울임, 아래첨자, 윗첨자)만 양식의 글자 모양에서 파생한다.
- 본문 속 기호는 수식 개체가 아니라 글자로 넣는다(변수는 기울임, 숫자와 낱말 첨자는 바로 세움).
- 번호가 붙은 식은 한글 수식 개체로 넣는다.
사용법: python build_kgs_hwpx_v2.py 원고.md 출력.hwpx
"""
import re
import sys
from pathlib import Path

from lxml import etree
from PIL import Image
from hwpx import HwpxDocument

Image.MAX_IMAGE_PIXELS = None
MD = Path(sys.argv[1])
OUT = Path(sys.argv[2])
ROOT = Path(__file__).resolve().parent.parent  # manuscript_final/
TEMPLATE = ROOT / "template" / "대한지리학회지_원고작성방법_양식.hwpx"
HQ = ROOT / "figures"

HP = "{http://www.hancom.co.kr/hwpml/2011/paragraph}"
P_BODY, P_HEAD, P_CENTER, P_CELL_C, P_CELL_L = "1", "20", "27", "12", "24"
P_REF_KO, P_REF_EN = "19", "22"
C_BODY, C_HEAD, C_SUB = "19", "34", "25"
C_REF, C_REF_I = "15", "7"
C_CELL, C_SRC = "26", "43"
C_FIGCAP, C_TABCAP, C_TABCAP2 = "42", "44", "45"

FIG_FILES = {1: (HQ / "fig_basin_analysis.png", 160), 2: (HQ / "기후.png", 150), 3: (HQ / "모델구성.png", 150),
             4: (HQ / "fig_soil_texture_triangle.png", 95), 5: (HQ / "곡지사면_고도토심.png", 160), 6: (HQ / "고도지도.png", 160),
             7: (HQ / "토심지도.png", 160), 8: (HQ / "식생유형비율.png", 160), 9: (HQ / "식생유형지도.png", 160),
             10: (HQ / "평균NPP.png", 150)}
# 부록 그림은 캡션 제목으로 파일을 찾는다(본문 원고의 부록과 부록 원고가 다른 그림을 쓴다)
APPX_BY_TITLE = {
    "곡지와 사면의 구분": (HQ / "곡지사면지도.png", 120),
    "동적 지형 모형의 곡지와 사면에 따른 순일차생산량(NPP)과 유효에너지질량전달(EEMT)": (HQ / "NPP_EEMT_곡지사면.png", 150),
    "동적 지형 모형의 곡지와 사면에 따른 순일차생산량(NPP)과 정적 지형 모형의 유역 평균 NPP": (HQ / "NPP_곡지사면.png", 150),
    "동적 지형 모형과 정적 지형 모형의 NPP와 그 차이": (HQ / "NPP지도.png", 160),
    "동적 지형 모형과 정적 지형 모형의 EEMT와 그 차이": (HQ / "EEMT지도.png", 160),
}
FIG_TITLES = {1: "모형 유역", 2: "용늪 격자의 연평균기온과 연강수량", 3: "식생-토양-지형발달모형의 구성",
              4: "FAO-UNESCO의 토성 구분과 모형 유역의 토성", 5: "동적 지형 모형의 곡지와 사면에 따른 고도와 토심",
              6: "동적 지형 모형과 정적 지형 모형의 고도와 그 차이", 7: "동적 지형 모형과 정적 지형 모형의 토심과 그 차이",
              8: "동적 지형 모형과 정적 지형 모형의 생물군계 면적 비율", 9: "동적 지형 모형과 정적 지형 모형의 생물군계와 두 모형의 비교",
              10: "동적 지형 모형과 정적 지형 모형의 유역 평균 순일차생산량(NPP)"}
TABLE_SOURCE = {1: "자료: Jang et al.(2011)", 2: "자료: Park et al.(2021)", 3: "자료: Ni et al.(2010), Kaplan(1999)"}

# 번호가 붙은 식 (한글 수식 스크립트, "..."는 바로 세움)
EQS = {
    1: 'T _{"min"} = 0.006 `T _{c} ^{2} + 1.316 `T _{c} - 21.9',
    2: 'p = 101325 ` (1 - 2.25577 times 10 ^{-5} `z ) ^{5.25588}',
    3: '"WHC" _{"top"} = 1000 int _{0} ^{min (H,` 0.3)} LEFT [ theta _{-10} ( xi ) - theta _{-1500} ( xi ) RIGHT ] `d xi ,~~~~~~ '
       '"WHC" _{"bottom"} = 1000 int _{0.3} ^{min ( max (H,` 0.3),` 1.5)} LEFT [ theta _{-10} ( xi ) - theta _{-1500} ( xi ) RIGHT ] `d xi',
    4: 'beta = (1 - r _{30} ) ^{1/30}',
    5: 'r _{"top"} = 1 - beta ^{min (d,` 30)} ,~~~~~~ r _{"bottom"} = beta ^{30} - beta ^{min (d,` 150)}',
    6: 'W _{r} = r _{"top"} `W _{1} + r _{"bottom"} `W _{2}',
    7: 'z = b + H',
    8: '{partial b} over {partial t} = U - {P} over {cos theta }',
    9: '{partial H} over {partial t} = {rho _{r}} over {rho _{s}} {P} over {cos theta } - E _{c} - E _{f}',
    10: 'P = P _{0} `e ^{-H cos theta / H _{0}} ,~~~~~~ P _{0} = a `e ^{b _{E} "EEMT"}',
    11: '"EEMT" = E _{"PPT"} + E _{"BIO"}',
    12: 'E _{"PPT"} = sum _{m=1} ^{12} c _{w} ` max (T _{m} ,` 0) ` max (P _{m} - "AET" _{m} ,` 0)',
    13: 'E _{"BIO"} = {h _{"BIO"}} over {f _{"C"}} ` max ( "NPP" ,` 0)',
    14: 'bold q = - {k _{d} `H cos theta ` nabla z} over {1 - LEFT ( LEFT | nabla z RIGHT | / S _{c} RIGHT ) ^{2}}',
    15: 'k _{d} = c _{E} ` "EEMT" + c _{A} ` "AGB"',
    16: '"AGB" = "LAI" LEFT ( s + {L ^{0.43}} over {0.1 times 10 ^{2.44}} RIGHT )',
    17: 'log _{10} "SLA" = 2.44 - 0.43 ` log _{10} L',
    18: 'nabla ^{2} z _{i,j} = {z _{i+1,j} + z _{i-1,j} + z _{i,j+1} + z _{i,j-1} - 4z _{i,j}} over {DELTA x ^{2}}',
    19: 'E _{f} = K {A} over {w} LEFT | nabla z RIGHT | ,~~~~~~ K = {K _{0}} over {"EEMT"}',
    20: 'w = cases{ DELTA x , ~~ & f >= 1.2 # g `A ^{1/2} , ~~ & f < 1.2 } ,~~~~~~ f = {A} over {A prime}',
    21: "z prime _{i} = min LEFT [ z _{i} ,~ min _{j} LEFT ( z _{j} + S _{c} `d _{ij} RIGHT ) RIGHT ]",
}

KO_TITLE = "고식생 모의를 위한 식생-토양-지형발달모형의 개발: 강원도 대암산 용늪 소유역을 사례로"
EN_TITLE = ("Development of a Vegetation–Soil–Landscape Evolution Model for Paleovegetation Simulation: "
            "A Case Study of the Yongneup Moor Catchment, Mt. Daeamsan, Gangwon Province")
AUTHORS_KO = ["우성재", "김대현"]
AUTHORS_EN = "Seongjae Woo*·Daehyun Kim**"
AFFILS = [("서울대학교 사회과학대학 지리학과 석사과정(",
           "Master Student, Department of Geography, College of Social Sciences, Seoul National University), dntjdwo4990@snu.ac.kr"),
          ("서울대학교 사회과학대학 지리학과 교수/서울대학교 국토문제연구소 겸무연구원(",
           "Professor, Department of Geography, College of Social Sciences, Seoul National University/Adjunct Researcher, "
           "Institute for Korean Regional Studies, Seoul National University), biogeokim@snu.ac.kr")]
ACK = ("본 연구는 과학기술정보통신부 지원 한국연구재단의 ‘한우물파기 기초연구’(RS-2024-00353634)의 지원을 받아 수행되었습니다. "
       "아울러, 기후에너지환경부의 재원으로 한국에너지기술평가원(KETEP) ‘고준위방폐물 처분을 위한 부지환경 장기변화 예측기술 개발"
       "(RS-2024-00419276)’사업의 일환으로 ‘시나리오 기반 한반도 생태계 변화 개념모델 개발(RS-2024-00425601)’의 지원을 받았습니다.")

# ---------------------------------------------------------------- 글 조각과 기호
# 조각 종류: n(보통), i(기울임), sub/sup(바로 선 첨자), subi/supi(기울인 첨자)
def S(*parts):
    return list(parts)


I, N = "i", "n"
TOKENS = {  # 단어 경계로 찾는 기호
    "r30": S(("r", I), ("30", "sub")), "kd": S(("k", I), ("d", "subi")), "Wr": S(("W", I), ("r", "subi")),
    "W1": S(("W", I), ("1", "sub")), "W2": S(("W", I), ("2", "sub")),
    "rtop": S(("r", I), ("top", "sub")), "rbottom": S(("r", I), ("bottom", "sub")),
    "WHCtop": S(("WHC", N), ("top", "sub")), "WHCbottom": S(("WHC", N), ("bottom", "sub")),
    "Ec": S(("E", I), ("c", "subi")), "Ef": S(("E", I), ("f", "subi")),
    "P0": S(("P", I), ("0", "sub")), "H0": S(("H", I), ("0", "sub")), "K0": S(("K", I), ("0", "sub")),
    "bE": S(("b", I), ("E", "subi")), "cE": S(("c", I), ("E", "subi")), "cA": S(("c", I), ("A", "subi")),
    "cw": S(("c", I), ("w", "subi")), "Tc": S(("T", I), ("c", "subi")), "Tm": S(("T", I), ("m", "subi")),
    "Pm": S(("P", I), ("m", "subi")), "AETm": S(("AET", N), ("m", "subi")),
    "hBIO": S(("h", I), ("BIO", "sub")), "fC": S(("f", I), ("C", "sub")), "Sc": S(("S", I), ("c", "subi")),
    "dij": S(("d", I), ("ij", "subi")), "EPPT": S(("E", I), ("PPT", "sub")), "EBIO": S(("E", I), ("BIO", "sub")),
    "CO2": S(("CO", N), ("2", "sub")),
}
PHRASES = {  # 글자 그대로 찾는 식 조각 (긴 것부터)
    "0.01Δx²/(2kd)": S(("0.01Δ", N), ("x", I), ("2", "sup"), ("/(2", N), ("k", I), ("d", "subi"), (")", N)),
    "(1 + S²)^(−1/2)": S(("(1 + ", N), ("S", I), ("2", "sup"), (")", N), ("−1/2", "sup")),
    "w = gA^(1/2)": S(("w", I), (" = ", N), ("g", I), ("A", I), ("1/2", "sup")),
    "Y = 1 − β^d": S(("Y", I), (" = 1 − ", N), ("β", I), ("d", "supi")),
    "Ec=∇⋅q": S(("E", I), ("c", "subi"), ("=∇⋅", N), ("q", I)),
    "f = A/A′": S(("f", I), (" = ", N), ("A", I), ("/", N), ("A", I), ("′", N)),
    "P/cosθ": S(("P", I), ("/cos", N), ("θ", I)),
    "H cosθ": S(("H", I), (" cos", N), ("θ", I)),
    "cosθ": S(("cos", N), ("θ", I)),
    "∇²z": S(("∇", N), ("2", "sup"), ("z", I)),
    "10⁻⁶": S(("10", N), ("−6", "sup")),
    "θ−1500": S(("θ", I), ("−1500", "sub")), "θ−10": S(("θ", I), ("−10", "sub")),
    "Δx": S(("Δ", N), ("x", I)), "Δt": S(("Δ", N), ("t", I)), "A′": S(("A", I), ("′", N)),
    "g = 0.005": S(("g", I), (" = 0.005", N)),
    "ρr/ρs": S(("ρ", I), ("r", "subi"), ("/", N), ("ρ", I), ("s", "subi")),
    "격자 i와 j 사이": S(("격자 ", N), ("i", I), ("와 ", N), ("j", I), (" 사이", N)),
    "(a, bE": S(("(", N), ("a", I), (", ", N), ("b", I), ("E", "subi")),
    ", g)": S((", ", N), ("g", I), (")", N)),
    "a와 bE": S(("a", I), ("와 ", N), ("b", I), ("E", "subi")),
}
for s in ("H", "q", "Y", "S", "A"):
    PHRASES[f"({s})"] = S(("(", N), (s, I), (")", N))
for s in ("s는", "L은", "f가", "p는", "p제곱"):
    PHRASES[s] = S((s[0], I), (s[1:], N))
PHRASES["p < "] = S(("p", I), (" < ", N))

_tok_rx = "|".join(re.escape(k) for k in sorted(TOKENS, key=len, reverse=True))
_phr_rx = "|".join(re.escape(k) for k in sorted(PHRASES, key=len, reverse=True))
RX = re.compile(
    rf"(?P<phr>{_phr_rx})"
    rf"|(?<![A-Za-z0-9])(?P<tok>{_tok_rx})(?![A-Za-z0-9])"
    r"|(?<![A-Za-z0-9.°″′/])(?P<bra>[A-Za-z])(?=\[)"      # 정의 꼴 z[m]
    r"|(?P<grk>[βθξρ])"
)


def unesc(s):
    s = s.replace("&#32;", " ")
    return re.sub(r"\\([\\`*_{}\[\]()#+\-.!~|<>])", r"\1", s)


def segs_of(text, symbols=True):
    """md 한 줄 -> [(글, 종류)]. *기울임*, et al., 기호를 처리한다."""
    out = []
    parts = re.split(r"(?<!\\)\*", text)
    for k, part in enumerate(parts):
        part = unesc(part)
        if not part:
            continue
        if k % 2:
            out.append((part, I))
            continue
        pos = 0
        for m in re.finditer(r"et al\.", part):
            out += _sym(part[pos:m.start()], symbols)
            out.append((m.group(0), I))
            pos = m.end()
        out += _sym(part[pos:], symbols)
    return [x for x in out if x[0]]


def _sym(text, symbols):
    if not symbols:
        return [(text, N)]
    out, pos = [], 0
    for m in RX.finditer(text):
        out.append((text[pos:m.start()], N))
        if m.group("phr"):
            out += PHRASES[m.group("phr")]
        elif m.group("tok"):
            out += TOKENS[m.group("tok")]
        else:
            out.append((m.group(0), I))
        pos = m.end()
    out.append((text[pos:], N))
    return out


SYMLOG = {}


class Styler:
    def __init__(self, doc):
        self.doc, self.cache = doc, {}

    def cpr(self, base, kind):
        if kind == N:
            return base
        key = (base, kind)
        if key not in self.cache:
            italic = kind in ("i", "subi", "supi")
            script = "sub" if kind.startswith("sub") else ("sup" if kind.startswith("sup") else None)
            kw = dict(italic=italic, base_char_pr_id=base)
            if script:
                kw["script"] = script
            self.cache[key] = self.doc.oxml.ensure_run_style(**kw)
        return self.cache[key]


def add_segs(par, segs, base, st):
    for text, kind in segs:
        if kind != N:
            SYMLOG.setdefault(kind, set()).add(text)
        par.add_run(text, char_pr_id_ref=st.cpr(base, kind))


def xml_runs(p_el, segs, base, st):
    for text, kind in segs:
        r = etree.SubElement(p_el, f"{HP}run", charPrIDRef=st.cpr(base, kind))
        t = etree.SubElement(r, f"{HP}t")
        t.text = text


# ---------------------------------------------------------------- md 읽기
def parse(md):
    lines = md.split("\n")
    i0 = lines.index("## 1. 서론")
    iref = lines.index("## 참고문헌")
    iapp = lines.index("## 부록")
    front = "\n".join(lines[:i0])
    ko = re.search(r"## 요약\n\n(.+?)\n", front).group(1)
    kw = re.search(r"주요어: (.+)", front).group(1)
    en = re.search(r"## Abstract\n\n(.+?)\n", front).group(1)
    kwe = re.search(r"Key Words: (.+)", front).group(1)
    body = blocks(lines[i0:iref])
    refs = [unesc_keep_star(l) for l in lines[iref + 1:iapp] if l.strip()]
    appx = blocks(lines[iapp + 1:])
    return (ko, kw, en, kwe), body, refs, appx


def unesc_keep_star(l):
    return l


def blocks(lines):
    out, i = [], 0
    while i < len(lines):
        l = lines[i].strip()
        if not l:
            i += 1
            continue
        m = re.match(r"^(#{2,5}) (.+)$", l)
        if m:
            lv = len(m.group(1))
            out.append(({2: "h1", 3: "h2", 4: "h3", 5: "h4"}[lv], m.group(2)))
        elif l.startswith("```latex"):
            tex = lines[i + 1].strip()
            n = int(re.search(r"\((\d+)\)\s*$", tex).group(1))
            out.append(("eq", n, tex))
            i += 3
            continue
        elif re.match(r"^그림 \d+\. ", l):
            n = int(re.match(r"^그림 (\d+)\.", l).group(1))
            out.append(("fig", n, l.split(". ", 1)[1]))
        elif re.match(r"^부록 그림 \d+\. ", l):
            n = int(re.match(r"^부록 그림 (\d+)\.", l).group(1))
            out.append(("afig", n, l.split(". ", 1)[1]))
        elif re.match(r"^표 \d+\. ", l):
            n = int(re.match(r"^표 (\d+)\.", l).group(1))
            cap = l.split(". ", 1)[1]
            j = i + 1
            while not lines[j].strip().startswith("|"):
                j += 1
            rows = []
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split(" | ")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append([c.replace(",; ", ",<br>") for c in cells])
                j += 1
            out.append(("tab", n, cap, rows))
            i = j
            continue
        else:
            out.append(("p", l))
        i += 1
    return out


# ---------------------------------------------------------------- 캡션, 표, 그림
def _subpar(cap, width):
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


def split_caption(text, title):
    assert text.startswith(title), (text[:40], title)
    rest = text[len(title):].strip().lstrip(".").strip()
    src = None
    m = re.search(r"\s*출처: (.+)$", rest)
    if m:
        src = "출처: " + m.group(1)
        rest = rest[:m.start()].strip()
    return [x for x in (rest, src) if x]


def figure_caption(label_num, title, lines, width, st, appendix=False):
    """양식대로: 첫 줄은 캡션 글꼴의 번호와 제목, 다음 줄부터 설명과 출처."""
    cap = etree.Element(f"{HP}caption", side="BOTTOM", fullSz="0", width="8504", gap="850", lastWidth=str(width))
    p = _subpar(cap, width)
    r = etree.SubElement(p, f"{HP}run", charPrIDRef=C_FIGCAP)
    if appendix:
        _t(r, f"부록 그림 {label_num}. " + title, line_break=bool(lines))
    else:
        _t(r, "그림 ")
        _autonum(r, label_num, "PICTURE")
        _t(r, ". " + title, line_break=bool(lines))
    for k, line in enumerate(lines):
        xml_runs(p, segs_of(line), C_SRC, st)
        if k < len(lines) - 1:
            br = etree.SubElement(p, f"{HP}run", charPrIDRef=C_SRC)
            t = etree.SubElement(br, f"{HP}t")
            etree.SubElement(t, f"{HP}lineBreak")
    return cap


def build_figure(doc, path, width_mm, cap_el_fn, section=0):
    data = path.read_bytes()
    with Image.open(path) as im:
        wpx, hpx = im.size
    pic = doc.add_picture(data, "png", section=section, width_mm=width_mm, height_mm=width_mm * hpx / wpx,
                          alignment="CENTER", para_pr_id_ref=P_CENTER, char_pr_id_ref=C_BODY)
    el = pic.element
    el.append(cap_el_fn(el.find(f"{HP}sz").get("width")))
    return pic


def table_caption(n, title, width):
    cap = etree.Element(f"{HP}caption", side="TOP", fullSz="0", width="8504", gap="850", lastWidth=str(width))
    p = _subpar(cap, width)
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


def _cell(tc, text, ppr, cpr, st):
    import copy
    p = tc.find(f"{HP}subList/{HP}p")
    p.set("paraPrIDRef", ppr)
    for r in p.findall(f"{HP}run"):
        p.remove(r)
    for ls in p.findall(f"{HP}linesegarray"):
        p.remove(ls)
    parts = text.split("<br>")
    proto = copy.deepcopy(p)
    xml_runs(p, segs_of(parts[0]), cpr, st)
    prev = p
    for part in parts[1:]:
        q = copy.deepcopy(proto)
        xml_runs(q, segs_of(part), cpr, st)
        prev.addnext(q)
        prev = q
    tc.find(f"{HP}subList").set("vertAlign", "CENTER")


def build_table(doc, n, caption, rows, source, st):
    ncol = len(rows[0])
    nrow = len(rows) + (1 if source else 0)
    total = 48000
    w = [max(max(text_width(unesc(s)) for s in r[c].split("<br>")) for r in rows) for c in range(ncol)]
    w = [min(max(x, 6), 60) for x in w]
    widths = [int(total * x / sum(w)) for x in w]
    widths[-1] = total - sum(widths[:-1])
    par = doc.add_paragraph("", section=0, para_pr_id_ref=P_CELL_C, char_pr_id_ref=C_SUB, include_run=False)
    tbl = par.add_table(nrow, ncol, width=total, border_fill_id_ref="7", char_pr_id_ref=C_SUB)
    el = tbl.element
    el.set("repeatHeader", "1")
    cap = table_caption(n, caption, total)
    inm = el.find(f"{HP}inMargin")
    (inm.addprevious if inm is not None else el.find(f"{HP}outMargin").addnext)(cap)
    last_data = len(rows) - 1
    for ri, tr in enumerate(el.findall(f"{HP}tr")):
        tcs = tr.findall(f"{HP}tc")
        if source and ri == nrow - 1:
            first = tcs[0]
            for extra in tcs[1:]:
                tr.remove(extra)
            first.set("borderFillIDRef", "10")
            first.find(f"{HP}cellSpan").set("colSpan", str(ncol))
            first.find(f"{HP}cellSz").set("width", str(total))
            _cell(first, source, P_CELL_L, C_SRC, st)
            continue
        for ci, tc in enumerate(tcs):
            pos = 0 if ci == 0 else (2 if ci == ncol - 1 else 1)
            bf = (("14", "15", "16") if ri == 0 else ("11", "12", "13") if ri == last_data else ("8", "7", "9"))[pos]
            tc.set("borderFillIDRef", bf)
            tc.find(f"{HP}cellSz").set("width", str(widths[ci]))
            txt = rows[ri][ci]
            left = ri > 0 and ("<br>" in txt or text_width(unesc(txt)) > 24)
            _cell(tc, txt, P_CELL_L if left else P_CELL_C, C_CELL, st)


# ---------------------------------------------------------------- 앞부분
def _set_run_text(run, text):
    ts = [c for c in run if c.tag == f"{HP}t"]
    for t in ts[1:]:
        run.remove(t)
    if ts:
        for k in list(ts[0]):
            ts[0].remove(k)
        ts[0].text = text


def _replace_runs(par_el, items):
    lsa = par_el.find(f"{HP}linesegarray")
    for r in par_el.findall(f"{HP}run"):
        if not [c for c in r if c.tag == f"{HP}ctrl"]:
            par_el.remove(r)
    for cpr, text in items:
        r = etree.Element(f"{HP}run", charPrIDRef=cpr)
        etree.SubElement(r, f"{HP}t").text = text
        (lsa.addprevious if lsa is not None else par_el.append)(r)
    if lsa is not None:
        par_el.remove(lsa)


def front_matter(doc, fm):
    ko, kw, en, kwe = fm
    ps = doc.sections[0].paragraphs
    _set_run_text(ps[0].element.findall(f"{HP}run")[2], KO_TITLE)
    r = ps[1].element.findall(f"{HP}run")[0]
    tnodes = [c for c in r if c.tag == f"{HP}t"]
    ctrls = [c for c in r if c.tag == f"{HP}ctrl"]
    tnodes[0].text = AUTHORS_KO[0]
    tnodes[1].text = "·" + AUTHORS_KO[1]
    for k, ctrl in enumerate(ctrls[:2]):
        fps = list(ctrl.find(f"{HP}footNote").iter(f"{HP}p"))
        if k == 0:  # 연구비 각주 문단은 지운다(사사로 옮김)
            fps[0].getparent().remove(fps[0])
            fps = fps[1:]
        aruns = fps[0].findall(f"{HP}run")
        ko_run = [rn for rn in aruns if rn.get("charPrIDRef") == "11"][0]
        en_run = [rn for rn in aruns if rn.get("charPrIDRef") == "12"][0]
        kt = ko_run.findall(f"{HP}t")[-1]
        kt.text = (" " if (kt.text or "").startswith(" ") else "") + AFFILS[k][0]
        en_run.findall(f"{HP}t")[-1].text = AFFILS[k][1]
    rr = ps[3].element.findall(f"{HP}run")
    _set_run_text(rr[0], EN_TITLE)
    ps[3].element.remove(rr[1])
    _set_run_text(ps[4].element.findall(f"{HP}run")[0], AUTHORS_EN)
    _replace_runs(ps[6].element, [("13", "요약: "), ("17", ko)])
    _replace_runs(ps[8].element, [("13", "주요어 : " + kw)])
    _replace_runs(ps[10].element, [("13", "Abstract: "), ("40", en)])
    _replace_runs(ps[12].element, [("13", "Key Words : " + kwe)])


# ---------------------------------------------------------------- 본문
def body_blocks(doc, blks, st, section=0, skip_first_h1=True):
    """게재본처럼: 장(1.)과 절(1)) 제목 앞뒤, (1)과 ① 제목 앞(① 제외)에 빈 줄. 그림, 식, 표와 문단 사이에도 빈 줄."""
    first = skip_first_h1
    OBJ, TXT, BIG = {"fig", "afig", "eq", "tab"}, {"p", "h4"}, {"fig", "afig", "tab"}
    prev = None
    state = {"blank": skip_first_h1 is False}

    def blank():
        if not state["blank"]:
            doc.add_paragraph("", section=section, para_pr_id_ref=P_BODY, char_pr_id_ref=C_BODY)
            state["blank"] = True

    for b in blks:
        kind = b[0]
        if (kind in OBJ and prev in TXT) or (kind in TXT and prev in OBJ) or (kind in BIG and prev in BIG):
            blank()
        before, prev = prev, kind
        if kind == "h1":
            if first:  # 양식의 '1. 서론' 문단을 그대로 쓴다
                first = False
                state["blank"] = False
                blank()
                continue
            blank()
            doc.add_paragraph(b[1], section=section, para_pr_id_ref=P_HEAD, char_pr_id_ref=C_HEAD)
            state["blank"] = False
            blank()
            continue
        if kind in ("h2", "h3"):
            blank()
            p = doc.add_paragraph("", section=section, para_pr_id_ref=P_BODY, include_run=False)
            add_segs(p, segs_of(b[1]), C_SUB, st)
            state["blank"] = False
            if kind == "h2":
                blank()
            continue
        if kind == "h4":
            if before not in ("h3",):  # ①은 앞 문단과 빈 줄로 띄우되 (1) 바로 아래에서는 붙인다
                blank()
            p = doc.add_paragraph("", section=section, para_pr_id_ref=P_BODY, include_run=False)
            add_segs(p, segs_of(b[1]), C_SUB, st)
        elif kind == "p":
            p = doc.add_paragraph("", section=section, para_pr_id_ref=P_BODY, include_run=False)
            add_segs(p, segs_of(b[1]), C_BODY, st)
        elif kind == "eq":
            p = doc.add_paragraph("", section=section, para_pr_id_ref=P_CENTER, include_run=False)
            p.add_equation(EQS[b[1]], font_size=10.0, char_pr_id_ref=C_BODY)
            p.add_run(f"    ({b[1]})", char_pr_id_ref=C_BODY)
        elif kind == "fig":
            n = b[1]
            path, wmm = FIG_FILES[n]
            lines = split_caption(b[2], FIG_TITLES[n])
            build_figure(doc, path, wmm, lambda w, n=n, lines=lines: figure_caption(n, FIG_TITLES[n], lines, w, st),
                         section=section)
        elif kind == "afig":
            n = b[1]
            title = max((t for t in APPX_BY_TITLE if unesc(b[2]).startswith(t)), key=len)
            path, wmm = APPX_BY_TITLE[title]
            lines = split_caption(b[2], title)
            build_figure(doc, path, wmm,
                         lambda w, n=n, title=title, lines=lines: figure_caption(n, title, lines, w, st, appendix=True),
                         section=section)
        elif kind == "tab":
            n, cap, rows = b[1], b[2], b[3]
            title, note = (cap.split(". ", 1) + [None])[:2]
            src = TABLE_SOURCE.get(n)
            if note:
                src = "주: " + note + ("<br>" + src if src else "")
            build_table(doc, n, unesc(title), rows, src, st)
        state["blank"] = False


def main():
    fm, body, refs, appx = parse(MD.read_text(encoding="utf-8"))
    doc = HwpxDocument.open(TEMPLATE)
    st = Styler(doc)
    front_matter(doc, fm)
    for p in list(doc.sections[0].paragraphs)[26:]:
        p.remove()
    assert body[0] == ("h1", "1. 서론")
    body_blocks(doc, body, st)
    # 사사 (양식의 '사사' 제목과 본문 모양)
    doc.add_paragraph("", section=0, para_pr_id_ref=P_BODY, char_pr_id_ref=C_BODY)
    doc.add_paragraph("사사", section=0, para_pr_id_ref="12", char_pr_id_ref="33")
    doc.add_paragraph(ACK, section=0, para_pr_id_ref="1", char_pr_id_ref="25")
    # 참고문헌
    for p in list(doc.sections[1].paragraphs)[1:]:
        p.remove()
    for line in refs:
        ko = bool(re.match(r"[가-힣一-鿿]", line))
        p = doc.add_paragraph("", section=1, para_pr_id_ref=P_REF_KO if ko else P_REF_EN, include_run=False)
        for k, part in enumerate(re.split(r"(?<!\\)\*", line)):
            if part:
                p.add_run(unesc(part), char_pr_id_ref=C_REF_I if k % 2 else C_REF)
    # 부록은 별도 파일(build_kgs_supp_hwpx_v2.py)로 만든다
    doc.validate()
    doc.save(OUT)
    print("saved", OUT)
    for k, v in SYMLOG.items():
        print(k, sorted(v))


if __name__ == "__main__":
    main()
