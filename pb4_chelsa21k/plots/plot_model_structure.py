"""식생-토양-지형발달모델(VeSLEM)의 구성."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import thesis_style as ts

OUT_DIR = Path(__file__).resolve().parent
STEM = "fig_model_structure"


def box(ax, x, y, w, h, title, lines, fill="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", fc=fill, ec=ts.INK, lw=0.8))
    ax.text(x + w / 2, y + h - 0.3, title, ha="center", va="top", fontsize=8, fontweight="bold")
    for k, s in enumerate(lines):
        ax.text(x + w / 2, y + h - 1.05 - 0.5 * k, s, ha="center", va="top", fontsize=7.5)


def arrow(ax, p, q):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=9, lw=0.9, color=ts.INK,
                                 shrinkA=0, shrinkB=0))


def label(ax, x, y, text, ha="left"):
    ax.text(x, y, text, ha=ha, va="center", fontsize=7.5, linespacing=1.3)


def main() -> None:
    ts.setup()
    fig, ax = plt.subplots(figsize=(ts.WIDTH, 0.56 * ts.WIDTH))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")

    X0, W0 = 0.05, 4.2
    X1, W1 = 5.4, 4.6
    X2, W2 = 11.15, 4.8
    YT, HT = 5.1, 3.85
    YB, HB = 0.05, 3.4

    box(ax, X0, YT, W0, HT, "입력 자료", [
        "월 기온, 월강수량",
        "(CHELSA-TraCE21k)",
        "일조율, 대기 중 CO2 농도",
        "토층 이용 가능 수분량",
    ], fill=ts.LIGHT)
    box(ax, X1, YT, W1, HT, "식생모델 (BIOME4)", [
        "토양수분보유능력 (식 1)",
        "근권 토양수분 (식 2-4)",
        "생물군계, 우점 PFT",
        "NPP, LAI, 실제증발산량",
    ])
    box(ax, X2, YT, W2, HT, "식생 생산성", [
        "EEMT (식 9)",
        "AGB (식 12, 13)",
    ], fill=ts.LIGHT)
    box(ax, X2, YB, W2, HB, "지형발달모델", [
        "(Pelletier et al., 2013)",
        "기반암 풍화 (식 8)",
        "사면 물질이동 (식 10, 11)",
        "유수침식 (식 14), 융기",
    ])
    box(ax, X1, YB, W1, HB, "지형 상태", [
        "지표 고도, 기반암 고도",
        "토심 (식 5-7)",
    ], fill=ts.LIGHT)

    ym = YT + HT / 2
    arrow(ax, (X0 + W0, ym), (X1, ym))
    arrow(ax, (X1 + W1, ym), (X2, ym))
    xr = X2 + W2 / 2
    arrow(ax, (xr, YT), (xr, YB + HB))
    label(ax, xr + 0.15, (YT + YB + HB) / 2, "0.1 kyr 동안\n일정")
    yb = YB + HB / 2
    arrow(ax, (X2, yb), (X1 + W1, yb))
    xm = X1 + W1 / 2
    arrow(ax, (xm, YB + HB), (xm, YT))
    label(ax, xm + 0.15, (YT + YB + HB) / 2, "다음 시점의\n고도, 토심")

    ts.save(fig, OUT_DIR, STEM)


if __name__ == "__main__":
    main()
