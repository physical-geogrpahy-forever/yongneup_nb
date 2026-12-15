"""부록 그림: 곡지와 사면 지도, 곡지와 사면에 따른 NPP와 EEMT, EEMT 지도.

곡지와 사면은 원고 그림 5와 같이 동적 지형 모형의 0 ka 지형에서 식 20으로 구분한다(유역 출구 제외).
NPP와 EEMT의 곡지, 사면, 유역 평균은 landform_soil/npp_eemt_landform.csv를 쓴다(plot_npp_eemt.py가 만든 표).

사용법: python plot_appendix_landform.py <PB4Studio 패키지 폴더>
"""
import dataclasses
import json
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
os.environ.setdefault("PB4_FINAL_DIR", "final_fab30_fg_sg250_awc_20261212")
sys.path.insert(0, str(HERE))
import thesis_style as ts  # noqa: E402
import plot_manuscript_set as ms  # noqa: E402

FINAL = ms.FINAL
SNAP = FINAL / "snapshot_maps"
CSV = FINAL / "landform_soil" / "npp_eemt_landform.csv"
APPX = Path(os.environ.get("PB4_APPX_OUT", FINAL / "부록그림"))
DYN_C, STA_C = ms.DYN_C, ms.STA_C
VALLEY_C, SLOPE_C = "#2166ac", "#e8e1d0"


def landform_masks(pkg_dir: Path):
    sys.path.insert(0, str(pkg_dir))
    from pb4studio.pelletier_geomorph import pelletier2010_unit_contributing_area, PelletierStrictConfig
    from pb4studio.boundary import BoundaryConfig

    pc = json.load(open(FINAL / "reference_run" / "run_config_input.json")).get("pelletier", {})
    names = {f.name for f in dataclasses.fields(PelletierStrictConfig)}
    cfg = PelletierStrictConfig(**{k: v for k, v in pc.items() if k in names})

    def rd(t, name):
        lab = ("%g" % t) if t > 1e-9 else "0"
        with rasterio.open(SNAP / "model_dynamic" / f"snapshot_{lab}ka" / f"{name}.tif") as s:
            a = s.read(1).astype(float)
        a[a < -1e3] = np.nan
        return a

    z21 = rd(21.0, "elevation_m")
    land = np.isfinite(z21)
    outlet = tuple(np.argwhere(land & (z21 == np.nanmin(z21)))[0])
    bc = BoundaryConfig.from_legacy_single_outlet(land.shape, outlet)
    z0 = rd(0.0, "elevation_m")
    _, _, _, _, valley = pelletier2010_unit_contributing_area(cfg, np.nan_to_num(z0, nan=0.0), land, bc, 30.0)
    inner = land.copy()
    inner[outlet] = False
    return land, valley & inner, inner & ~valley, outlet, z0


def landform_map(land, valley, slope, outlet, z0):
    ts.setup()
    r = np.where(land.any(1))[0]
    c = np.where(land.any(0))[0]
    img = np.full(land.shape + (3,), 1.0)
    for m, col in ((slope, SLOPE_C), (valley, VALLEY_C)):
        img[m] = plt.matplotlib.colors.to_rgb(col)
    img[outlet] = plt.matplotlib.colors.to_rgb("#d7301f")
    fig, ax = plt.subplots(figsize=(0.55 * ts.WIDTH, 0.62 * ts.WIDTH))
    ax.imshow(img, interpolation="nearest")
    zc = np.where(land, z0, np.nan)
    lv = np.arange(np.floor(np.nanmin(zc) / 20) * 20, np.nanmax(zc) + 20, 20)
    cs = ax.contour(zc, levels=lv, colors="#6b6b6b", linewidths=0.4)
    ax.clabel(cs, levels=lv[::2], fmt="%d", fontsize=6, inline_spacing=1)
    ms._frame(ax, land, r, c)
    # 축척 막대: 격자 30 m, 200 m
    x0, y0 = c.min() + 0.5, r.max() + 0.6
    ax.plot([x0, x0 + 200 / 30], [y0, y0], color=ts.INK, lw=1.6, solid_capstyle="butt")
    ax.text(x0 + 100 / 30, y0 - 0.5, "200 m", ha="center", va="bottom", fontsize=7)
    ax.annotate("", xy=(c.max() + 0.2, r.min() + 1.6), xytext=(c.max() + 0.2, r.min() + 4.2),
                arrowprops=dict(arrowstyle="-|>", color=ts.INK, lw=0.8))
    ax.text(c.max() + 0.2, r.min() + 1.3, "N", ha="center", va="bottom", fontsize=8)
    handles = [Patch(fc=VALLEY_C, ec="none", label=f"곡지 ({int(valley.sum())}개 격자)"),
               Patch(fc=SLOPE_C, ec="#9a9a9a", lw=0.4, label=f"사면 ({int(slope.sum())}개 격자)"),
               Patch(fc="#d7301f", ec="none", label="유역 출구"),
               Line2D([], [], color="#6b6b6b", lw=0.6, label="등고선 (20 m 간격)"),
               ms.CORE_HANDLE]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.98, 0.9), fontsize=7)
    ts.save(fig, APPX, "곡지사면지도")


def npp_eemt_series():
    ts.setup()
    d = pd.read_csv(CSV).sort_values("ka", ascending=False)
    fig, axes = plt.subplots(2, 1, figsize=(ts.WIDTH, 0.72 * ts.WIDTH), sharex=True, constrained_layout=True)
    panels = (("npp", "NPP (gC/m²/yr)"), ("eemt", "EEMT (MJ/m²/yr)"))
    styles = (("v", "곡지", "--"), ("h", "사면", ":"), ("b", "유역 평균", "-"))
    for ax, (key, ylabel) in zip(axes, panels):
        for s, name, ls in styles:
            ax.plot(d.ka, d[f"d_{key}_{s}"], color=DYN_C, ls=ls, lw=1.2, label=f"동적 지형 모형 {name}")
        ax.plot(d.ka, d[f"s_{key}_b"], color=STA_C, lw=1.2, label="정적 지형 모형 유역 평균")
        ax.set_ylabel(ylabel)
        ax.set_xlim(21, 0)
        ax.set_xticks(np.arange(21, -0.1, -3))
        ax.set_xticks(np.arange(21, -0.1, -1), minor=True)
        ax.margins(y=0.06)
    axes[1].set_xlabel("연대 (ka)")
    axes[0].legend(loc="upper left", ncol=2, fontsize=7)
    for ax, letter in zip(axes, "ab"):
        ts.panel(ax, letter)
    ts.save(fig, APPX, "NPP_EEMT_곡지사면")


def eemt_map():
    ts.setup()
    ms.map_board(None, "EEMT지도", "plasma", "EEMT (MJ/m²/yr)", "EEMT 차 (MJ/m²/yr)",
                 arrays=ms.cube_maps("eemt_node"), out=APPX)


if __name__ == "__main__":
    land, valley, slope, outlet, z0 = landform_masks(Path(sys.argv[1]))
    landform_map(land, valley, slope, outlet, z0)
    npp_eemt_series()
    eemt_map()
