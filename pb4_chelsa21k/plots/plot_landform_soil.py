"""원고 그림 5: 곡지와 사면에 따른 고도와 토심의 변화, 사면 곡률과 토심.

곡지와 사면은 모델이 흐름 폭을 정할 때 쓰는 Pelletier(2010)의 구분(f < 1.2, 원고 식 20)을
0 ka 지형에 적용하여 정하고, 유역 출구 격자는 고정 경사 경계조건으로 낮아지므로 뺀다.
곡률은 상하좌우 4개 격자로 계산한 라플라시안(원고 식 18)이다.

사용법:
  python plot_landform_soil.py <실행 출력 폴더(model_static, model_dynamic 포함)> <PB4Studio 패키지 폴더>
  두 CSV(landform_soil_timeseries.csv, hillslope_curvature_soil.csv)가 있으면 인자 없이 그림만 다시 그린다.
"""
import dataclasses
import json
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import spearmanr
import pandas as pd

import thesis_style as ts

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FINAL = ROOT / "results" / os.environ.get("PB4_FINAL_DIR", "final_fab30_fg_sg250_awc_20261212")
DATA = FINAL / "landform_soil"
OUT = Path(os.environ.get("PB4_FIG_OUT", FINAL / "manuscript_figs"))
TS_CSV = DATA / "landform_soil_timeseries.csv"
CURV_CSV = DATA / "hillslope_curvature_soil.csv"

DYN_C, STA_C = "firebrick", "royalblue"


def lab(t):
    return ("%g" % t) if t > 1e-9 else "0"


def compute(run_dir: Path, pkg_dir: Path) -> None:
    import rasterio
    sys.path.insert(0, str(pkg_dir))
    from pb4studio.pelletier_geomorph import pelletier2010_unit_contributing_area, PelletierStrictConfig
    from pb4studio.boundary import BoundaryConfig

    pc = json.load(open(run_dir / "run_config_input.json")).get("pelletier", {})
    names = {f.name for f in dataclasses.fields(PelletierStrictConfig)}
    cfg = PelletierStrictConfig(**{k: v for k, v in pc.items() if k in names})

    def rd(mode, t, name):
        a = rasterio.open(run_dir / f"model_{mode}" / f"snapshot_{lab(t)}ka" / f"{name}.tif").read(1).astype(float)
        a[a < -1e3] = np.nan
        return a

    z21 = rd("dynamic", 21.0, "elevation_m")
    land = np.isfinite(z21)
    outlet = tuple(np.argwhere(land & (z21 == np.nanmin(z21)))[0])
    bc = BoundaryConfig.from_legacy_single_outlet(land.shape, outlet)
    z0 = rd("dynamic", 0.0, "elevation_m")
    _, _, _, _, valley = pelletier2010_unit_contributing_area(cfg, np.nan_to_num(z0, nan=0.0), land, bc, 30.0)
    inner = land.copy()
    inner[outlet] = False
    v = valley & inner
    h = inner & ~valley

    rows = []
    for t in np.round(np.arange(21.0, -0.001, -0.1), 1):
        zd, hd, hs = rd("dynamic", t, "elevation_m"), rd("dynamic", t, "soil_depth_m"), rd("static", t, "soil_depth_m")
        rows.append(dict(ka=t,
                         dz_valley=np.nanmean(zd[v] - z21[v]), dz_hill=np.nanmean(zd[h] - z21[h]),
                         dz_basin=np.nanmean(zd[land] - z21[land]),
                         z_valley=np.nanmean(zd[v]), z_hill=np.nanmean(zd[h]), z_basin=np.nanmean(zd[land]),
                         h_valley=np.nanmean(hd[v]), h_hill=np.nanmean(hd[h]), h_basin=np.nanmean(hd[land]),
                         h_static_basin=np.nanmean(hs[land]), h_static_valley=np.nanmean(hs[v])))
    DATA.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(TS_CSV, index=False)

    ny, nx = z0.shape

    def laplacian(z):
        lap = np.full(z.shape, np.nan)
        for i in range(1, ny - 1):
            for j in range(1, nx - 1):
                nb = [z[i - 1, j], z[i + 1, j], z[i, j - 1], z[i, j + 1]]
                if land[i, j] and all(np.isfinite(nb)):
                    lap[i, j] = (sum(nb) - 4 * z[i, j]) / 900.0
        return lap

    out = []
    for t in (21.0, 0.0):
        lap = laplacian(rd("dynamic", t, "elevation_m"))
        soil = rd("dynamic", t, "soil_depth_m")
        m = h & np.isfinite(lap)
        out.append(pd.DataFrame(dict(ka=t, curvature_per_m=lap[m], soil_depth_m=soil[m])))
    pd.concat(out).to_csv(CURV_CSV, index=False)
    print("n valley", int(v.sum()), "n hillslope", int(h.sum()))


def plot() -> None:
    ts.setup()
    d = pd.read_csv(TS_CSV).sort_values("ka", ascending=False)
    c = pd.read_csv(CURV_CSV)
    fig = plt.figure(figsize=(ts.WIDTH, 0.62 * ts.WIDTH), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.6, 1])
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[1, 0], sharex=ax_a)
    ax_c = fig.add_subplot(gs[:, 1])

    styles = (("valley", "곡지", "--"), ("hill", "사면", ":"), ("basin", "유역 평균", "-"))
    for key, name, ls in styles:
        ax_a.plot(d.ka, d[f"dz_{key}"], color=DYN_C, ls=ls, lw=1.2, label=name)
        ax_b.plot(d.ka, d[f"h_{key}"], color=DYN_C, ls=ls, lw=1.2, label=f"동적 지형 모형 {name}")
    ax_b.plot(d.ka, d.h_static_basin, color=STA_C, lw=1.2, label="정적 지형 모형 유역 평균")
    ax_a.axhline(0, color="#808080", lw=0.6)
    ax_a.set_ylabel("고도 변화 (m)")
    ax_b.set_ylabel("평균 토심 (m)")
    ax_b.set_xlabel("연대 (ka)")
    for ax in (ax_a, ax_b):
        ax.set_xlim(21, 0)
        ax.set_xticks(np.arange(21, -0.1, -3))
        ax.set_xticks(np.arange(21, -0.1, -1), minor=True)
    plt.setp(ax_a.get_xticklabels(), visible=False)
    ax_a.legend(loc="lower left", ncol=3)
    ax_b.legend(loc="center right", bbox_to_anchor=(1.0, 0.42), fontsize=7)
    ax_b.set_ylim(0, 2.2)

    for t, col, name, z in ((21.0, "#9e9e9e", "21 ka", 2), (0.0, DYN_C, "0 ka", 3)):
        s = c[c.ka == t]
        rho, p = spearmanr(s.curvature_per_m, s.soil_depth_m)
        star = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""
        label = f"{name} ($\\rho$ = {rho:.2f}{star})".replace("-", "\u2212")
        ax_c.scatter(s.curvature_per_m * 1e3, s.soil_depth_m, s=5, color=col, alpha=0.6, lw=0, label=label, zorder=z)
    ax_c.axvline(0, color="#808080", lw=0.6)
    ax_c.set_xlabel("곡률 ($10^{-3}$ m$^{-1}$)")
    ax_c.set_ylabel("사면 격자의 토심 (m)")
    ax_c.legend(loc="upper left", markerscale=2)
    ax_c.margins(0.04)
    for ax, letter in ((ax_a, "a"), (ax_b, "b"), (ax_c, "c")):
        ts.panel(ax, letter)
    ts.save(fig, OUT, "곡지사면_고도토심")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        compute(Path(sys.argv[1]), Path(sys.argv[2]))
    plot()
