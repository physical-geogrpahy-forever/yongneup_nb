"""용늪 논문 부록(민감도 분석)을 대한지리학회지 양식(hwpx)에 넣는다.

본문용 build_kgs_hwpx_v2.py의 함수(글자 모양, 표, 제목 단계)를 그대로 가져다 쓴다.
사용법: python build_kgs_supp_hwpx_v2.py 부록.md 본문.md 출력.hwpx
  부록.md: Claude Docs '용늪 논문 부록 (민감도 분석)'을 markdown으로 내보낸 파일
  본문.md: 참고문헌을 가져올 본문 원고(md)
"""
import importlib.util
import re
import sys
from pathlib import Path

SUPP, MAIN, OUT = (Path(a) for a in sys.argv[1:4])
HERE = Path(__file__).resolve().parent

sys.argv = [sys.argv[0], str(MAIN), str(OUT)]
spec = importlib.util.spec_from_file_location("v2", HERE / "build_kgs_hwpx_v2.py")
v2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v2)

from hwpx import HwpxDocument  # noqa: E402

HP = v2.HP

# 부록에서 기울일 거리 기호 d
v2.PHRASES.update({
    "1/d²": v2.S(("1/", v2.N), ("d", v2.I), ("²", v2.N)),
    "1/d,": v2.S(("1/", v2.N), ("d", v2.I), (",", v2.N)),
    "1/d)": v2.S(("1/", v2.N), ("d", v2.I), (")", v2.N)),
    "1/d ": v2.S(("1/", v2.N), ("d", v2.I), (" ", v2.N)),
    "(d는": v2.S(("(", v2.N), ("d", v2.I), ("는", v2.N)),
})
_phr_rx = "|".join(re.escape(k) for k in sorted(v2.PHRASES, key=len, reverse=True))
_tok_rx = "|".join(re.escape(k) for k in sorted(v2.TOKENS, key=len, reverse=True))
v2.RX = re.compile(
    rf"(?P<phr>{_phr_rx})"
    rf"|(?<![A-Za-z0-9])(?P<tok>{_tok_rx})(?![A-Za-z0-9])"
    r"|(?<![A-Za-z0-9.°″′/])(?P<bra>[A-Za-z])(?=\[)"
    r"|(?P<grk>[βθξρ])"
)

# 부록의 표에는 본문의 자료 출처를 쓰지 않는다. 표 1만 배정 체계의 출처를 단다.
v2.TABLE_SOURCE = {1: "자료: Ni et al.(2010), Takahara et al.(2000), Prentice et al.(1996)"}


def supp_blocks(md):
    lines = md.split("\n")
    i0 = next(k for k, l in enumerate(lines) if l.startswith("## "))
    blks = v2.blocks(lines[i0:])
    out = []
    for b in blks:
        if b[0] == "tab" and b[1] == 1:  # 표 1의 칸: '약어:' 줄과 분류군 줄을 두 문단으로
            rows = [[c if k == 0 or ": " not in c else c.replace(": ", ":<br>", 1) for k, c in enumerate(r)]
                    for r in b[3]]
            b = (b[0], b[1], b[2], rows)
        out.append(b)
    return out


REFS_ALL = Path(__file__).resolve().parents[2] / "pb4_chelsa21k" / "tools" / "REFERENCES_KGS.txt"


def _key(line):
    plain = v2.unesc(line.replace("*", ""))
    au = re.split(r"[,·]", plain)[0].split()[0]
    yr = re.search(r", (\d{4})[a-z]?,", plain).group(1)
    return au, yr


def main_refs(md, supp_text):
    """본문 참고문헌을 먼저 쓰고, 본문에 없는 문헌은 전체 참고문헌 목록에서 가져온다."""
    lines = md.split("\n")
    iref = lines.index("## 참고문헌")
    iapp = lines.index("## 부록") if "## 부록" in lines else len(lines)
    pool = [l for l in lines[iref + 1:iapp] if l.strip()]
    have = {_key(l) for l in pool}
    pool += [l for l in REFS_ALL.read_text(encoding="utf-8").split("\n") if l.strip() and _key(l) not in have]
    refs = []
    for line in pool:
        au, yr = _key(line)
        if re.search(re.escape(au) + r".{0,60}?" + yr, supp_text, re.S):
            refs.append(line)
    ko = sorted(l for l in refs if re.match(r"[가-힣一-鿿]", l))
    en = sorted((l for l in refs if l not in ko), key=lambda l: l.lower())
    return ko + en


def main():
    supp_md = SUPP.read_text(encoding="utf-8")
    body = supp_blocks(supp_md)
    refs = main_refs(MAIN.read_text(encoding="utf-8"), supp_md)

    doc = HwpxDocument.open(v2.TEMPLATE)
    st = v2.Styler(doc)
    # 표지(제목, 저자, 요약, 주요어)는 넣지 않는다. 구역 설정(secPr)과 쪽 번호가 든
    # 첫 문단의 앞 두 run을 '1. 서론' 문단 앞으로 옮기고, 그 앞의 문단은 모두 지운다.
    ps = doc.sections[0].paragraphs
    head = ps[25]
    for p in list(ps)[26:]:
        p.remove()
    keep = ps[0].element.findall(f"{HP}run")[:2]
    for k, r in enumerate(keep):
        head.element.insert(k, r)
    for p in list(ps)[:25]:
        p.remove()
    head.element.set("pageBreak", "0")
    assert body[0][0] == "h1"
    v2._set_run_text(head.element.findall(f"{HP}run")[2], body[0][1])
    v2.body_blocks(doc, body, st)
    # 참고문헌: 부록에서 인용한 문헌만
    for p in list(doc.sections[1].paragraphs)[1:]:
        p.remove()
    for line in refs:
        ko = bool(re.match(r"[가-힣一-鿿]", line))
        p = doc.add_paragraph("", section=1, para_pr_id_ref=v2.P_REF_KO if ko else v2.P_REF_EN, include_run=False)
        for k, part in enumerate(re.split(r"(?<!\\)\*", line)):
            if part:
                p.add_run(v2.unesc(part), char_pr_id_ref=v2.C_REF_I if k % 2 else v2.C_REF)
    doc.validate()
    doc.save(OUT)
    print("saved", OUT, "refs", len(refs))
    for r in refs:
        print("  ", r[:70])
    for k, v in v2.SYMLOG.items():
        print(k, sorted(v))


if __name__ == "__main__":
    main()
