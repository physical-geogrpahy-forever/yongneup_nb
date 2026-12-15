"""논문 그림 공통 형식."""
from pathlib import Path

import matplotlib.font_manager as fm
import matplotlib.pyplot as plt

CM = 1 / 2.54
WIDTH = 16 * CM          # 본문 폭
INK = "#000000"
GRAY = "#808080"
LIGHT = "#d9d9d9"
DYN = dict(color=INK, lw=1.0, ls="-")
STA = dict(color=GRAY, lw=1.0, ls="--")


def setup() -> None:
    for name in ("Noto Sans CJK KR", "Noto Sans KR", "NanumGothic", "Malgun Gothic"):
        if name in {f.name for f in fm.fontManager.ttflist}:
            plt.rcParams["font.family"] = name
            break
    plt.rcParams.update({
        "font.size": 8,
        "axes.labelsize": 8,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "legend.fontsize": 7.5,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.minor.width": 0.5,
        "ytick.minor.width": 0.5,
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "xtick.minor.size": 1.8,
        "ytick.minor.size": 1.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": False,
        "axes.unicode_minus": False,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
    })


def panel(ax, letter: str) -> None:
    ax.annotate(f"({letter})", xy=(0, 1), xycoords="axes fraction", xytext=(-2, 7),
                textcoords="offset points", ha="right", va="bottom", fontsize=8.5)


def save(fig, out_dir: Path, stem: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{stem}.png", dpi=int(__import__("os").environ.get("PB4_DPI", "600")), bbox_inches="tight", facecolor="white")
    fig.savefig(out_dir / f"{stem}.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(out_dir / f"{stem}.png")


# 지도 공통 요소 (좌표 단위 km)
import matplotlib.patheffects as _pe

HALO = [_pe.withStroke(linewidth=2.2, foreground="white")]


def scalebar(ax, x0, y0, length_km=0.2):
    ax.plot([x0, x0 + length_km], [y0, y0], color=INK, lw=1.6, solid_capstyle="butt")
    ax.text(x0 + length_km / 2, y0 + 0.025, f"{int(length_km * 1000)} m", ha="center", va="bottom")


def north(ax, x, y):
    ax.annotate("", xy=(x, y), xytext=(x, y - 0.12),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.8, mutation_scale=9))
    ax.text(x, y - 0.14, "N", ha="center", va="top")


def cores(ax, pts):
    """코어 지점 A, B (흰 원, 흰 테두리 글자)."""
    for lab, (cx, cy) in pts.items():
        ax.plot(cx, cy, marker="o", ms=5, mfc="white", mec=INK, mew=0.9, ls="none", zorder=5)
        dx, ha = (0.03, "left") if lab == "A" else (-0.03, "right")
        ax.text(cx + dx, cy, lab, ha=ha, va="center", zorder=6, path_effects=HALO)


def map_frame(ax, xl, yl):
    ax.set_xlim(*xl)
    ax.set_ylim(*yl)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_linewidth(0.6)


def colorbar(fig, im, ax, label):
    cb = fig.colorbar(im, ax=ax, shrink=0.7, pad=0.02, aspect=25)
    cb.outline.set_linewidth(0.6)
    cb.set_label(label)
    return cb
