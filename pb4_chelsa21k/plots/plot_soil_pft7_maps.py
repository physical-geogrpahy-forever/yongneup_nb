"""동적 지형 모델의 0 ka 토심 분포와 3 ka의 PFT7 우점 격자, 두 코어 위치."""
from pathlib import Path

import os
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from pyproj import Transformer

import thesis_style as ts

ROOT = Path(__file__).resolve().parents[1]
CUBE = ROOT / "results" / os.environ.get("PB4_FINAL_DIR", "final_fab30_fg_sg250_20261203") / "FINAL_STATE_CUBE.npz"
OUT_DIR = Path(__file__).resolve().parent
STEM = "fig_soil_pft7_maps"

RES = 30.0
GRID_X0, GRID_Y0 = 122623.3057, 625198.8839  # 최종 모델 격자 왼쪽 위 모서리(EPSG:5187)
_TR = Transformer.from_crs("EPSG:4326", "EPSG:5187", always_xy=True)
CORES = {
    "A": _TR.transform(128 + 7 / 60 + 30.2 / 3600, 38 + 12 / 60 + 57.4 / 3600),   # Jang et al.(2011)
    "B": _TR.transform(128 + 7 / 60 + 25.1 / 3600, 38 + 12 / 60 + 54.40 / 3600),  # Park et al.(2021) YN-C
}


def main() -> None:
    ts.setup()
    d = np.load(CUBE)
    t = d["times_ka"]
    i0 = int(np.argmin(abs(t - 0.0)))
    i3 = int(np.argmin(abs(t - 3.0)))
    land = d["dynamic__land"][i0]
    sd0 = np.where(land, d["dynamic__soil_depth_m"][i0], np.nan)
    pft7 = d["dynamic__optpft_node"][i3] == 7
    ny, nx = land.shape
    ext = [GRID_X0 / 1000, (GRID_X0 + nx * RES) / 1000, (GRID_Y0 - ny * RES) / 1000, GRID_Y0 / 1000]

    # 그림 범위: 유역 둘레 5격자
    rows = np.where(land.any(1))[0]
    cols = np.where(land.any(0))[0]
    xl = (ext[0] + (cols.min() - 5) * RES / 1000, ext[0] + (cols.max() + 6) * RES / 1000)
    yl = (ext[3] - (rows.max() + 6) * RES / 1000, ext[3] - (rows.min() - 5) * RES / 1000)

    fig, axes = plt.subplots(1, 2, figsize=(ts.WIDTH, 0.5 * ts.WIDTH), constrained_layout=True)

    ax = axes[0]
    # 색 범위는 토심지도(plot_manuscript_set.py)와 같게: 21-0 ka 다섯 시점 두 모델의 99백분위
    import rasterio
    snap = ROOT / "results" / os.environ.get("PB4_FINAL_DIR", "final_fab30_fg_sg250_20261203") / "snapshot_maps"
    vals = []
    for case in ("model_dynamic", "model_static"):
        for k in (21, 15, 10, 5, 0):
            with rasterio.open(snap / case / f"snapshot_{k}ka" / "soil_depth_m.tif") as src:
                a = src.read(1).astype(float)
                vals.append(a[(a != src.nodata) & np.isfinite(a)])
    vmax = float(np.percentile(np.concatenate(vals), 99))
    cm = plt.get_cmap("YlOrBr").copy()
    cm.set_bad("white")
    im = ax.imshow(np.ma.masked_invalid(sd0), cmap=cm, vmin=0, vmax=vmax, extent=ext, origin="upper",
                   interpolation="nearest")
    ts.colorbar(fig, im, ax, "토심 (m)")

    ax = axes[1]
    base = np.where(land, np.where(pft7, 1.0, 0.0), np.nan)
    ax.imshow(base, cmap=ListedColormap(["#e0e0e0", "#2ca02c"]), vmin=0, vmax=1, extent=ext,
              origin="upper", interpolation="nearest")
    ax.plot([], [], marker="s", ms=6, color="#2ca02c", ls="none", label=f"PFT7 우점 격자 ({int(pft7.sum())}개)")
    ax.plot([], [], marker="s", ms=6, color="#e0e0e0", ls="none", label="그 밖의 격자")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, handletextpad=0.4, columnspacing=1.2)

    for ax, letter in zip(axes, "ab"):
        ax.contour(land.astype(float), levels=[0.5], extent=ext, origin="upper",
                   colors=ts.INK, linewidths=1.0)
        ts.cores(ax, {k: (x / 1000, y / 1000) for k, (x, y) in CORES.items()})
        ts.map_frame(ax, xl, yl)
        ts.panel(ax, letter)
    ts.scalebar(axes[0], xl[0] + 0.05, yl[0] + 0.05)
    ts.north(axes[0], xl[1] - 0.06, yl[1] - 0.04)

    ts.save(fig, OUT_DIR, STEM)


if __name__ == "__main__":
    main()
