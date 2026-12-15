"""원고 그림 10: 곡지와 사면에 따른 NPP, EEMT, 풍화율.

landform_soil/npp_eemt_landform.csv(곡지와 사면은 그림 5와 같은 0 ka 구분, 유역 출구 제외)를 읽어 그린다.
열 이름: d_ = 동적 지형 모형, s_ = 정적 지형 모형; _v 곡지, _h 사면, _b 유역 평균.
풍화율 P는 원고 식 10(P = a exp(bE EEMT) exp(-H cos(theta)/H0), a = 0.037 m/kyr, bE = 0.03, H0 = 0.5 m)으로
각 시점의 EEMT와 토심에서 계산하였다.

사용법:
  python plot_npp_eemt.py <실행 출력 폴더(model_static, model_dynamic 포함)> <PB4Studio 패키지 폴더>
  CSV가 있으면 인자 없이 그림만 다시 그린다.
"""
import dataclasses
import json
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import thesis_style as ts

HERE = Path(__file__).resolve().parent
FINAL = HERE.parent / "results" / os.environ.get("PB4_FINAL_DIR", "final_fab30_fg_sg250_awc_20261212")
CSV = FINAL / "landform_soil" / "npp_eemt_landform.csv"
OUT = Path(os.environ.get("PB4_FIG_OUT", FINAL / "manuscript_figs"))
APPX = Path(os.environ.get("PB4_APPX_OUT", FINAL / "부록그림"))
DYN_C, STA_C = "firebrick", "royalblue"


def compute(run_dir: Path, pkg_dir: Path) -> None:
    import rasterio
    sys.path.insert(0, str(pkg_dir))
    from pb4studio.pelletier_geomorph import pelletier2010_unit_contributing_area, PelletierStrictConfig
    from pb4studio.boundary import BoundaryConfig

    pc = json.load(open(run_dir / "run_config_input.json")).get("pelletier", {})
    names = {f.name for f in dataclasses.fields(PelletierStrictConfig)}
    cfg = PelletierStrictConfig(**{k: v for k, v in pc.items() if k in names})
    a0, b_e, h0 = pc["p0_base_m_per_kyr"], pc["eemt_to_p0_b"], pc["h0_m"]

    def rd(mode, t, name):
        lab = ("%g" % t) if t > 1e-9 else "0"
        a = rasterio.open(run_dir / f"model_{mode}" / f"snapshot_{lab}ka" / f"{name}.tif").read(1).astype(float)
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
    masks = (("v", valley & inner), ("h", inner & ~valley), ("b", land))

    rows = []
    for t in np.round(np.arange(21.0, -0.001, -0.1), 1):
        r = dict(ka=t)
        for mode in ("dynamic", "static"):
            npp, eemt = rd(mode, t, "npp"), rd(mode, t, "eemt")
            h, z = rd(mode, t, "soil_depth_m"), rd(mode, t, "elevation_m")
            gy, gx = np.gradient(np.where(land, z, np.nan), 30.0)
            cos = 1.0 / np.sqrt(1.0 + gx ** 2 + gy ** 2)
            cos = np.where(np.isfinite(cos), cos, 1.0)
            p0 = a0 * np.exp(b_e * eemt)
            p = p0 * np.exp(-h * cos / h0)
            ebio = npp / 1000.0 / 0.5 * 22.0
            for nm, m in masks:
                for key, arr in (("npp", npp), ("eemt", eemt), ("P0", p0), ("P", p), ("ebio", ebio), ("eppt", eemt - ebio)):
                    r[f"{mode[0]}_{key}_{nm}"] = np.nanmean(arr[m])
        rows.append(r)
    CSV.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(CSV, index=False)


def plot() -> None:
    ts.setup()
    d = pd.read_csv(CSV).sort_values("ka", ascending=False)
    fig, axes = plt.subplots(3, 1, figsize=(ts.WIDTH, 0.85 * ts.WIDTH), sharex=True, constrained_layout=True)
    panels = (("npp", "NPP (gC/m²/yr)"), ("eemt", "EEMT (MJ/m²/yr)"), ("P", "풍화율 (m/kyr)"))
    styles = (("v", "곡지", "--"), ("h", "사면", ":"), ("b", "유역 평균", "-"))
    for ax, (key, ylabel) in zip(axes, panels):
        for s, name, ls in styles:
            ax.plot(d.ka, d[f"d_{key}_{s}"], color=DYN_C, ls=ls, lw=1.2, label=f"동적 지형 모형 {name}")
        ax.plot(d.ka, d[f"s_{key}_b"], color=STA_C, lw=1.2, label="정적 지형 모형 유역 평균")
        ax.set_ylabel(ylabel)
        ax.set_xlim(21, 0)
        ax.set_xticks(np.arange(21, -0.1, -3))
        ax.set_xticks(np.arange(21, -0.1, -1), minor=True)
    axes[2].set_yscale("log")
    axes[2].set_xlabel("연대 (ka)")
    axes[0].legend(loc="upper left", ncol=2, fontsize=7)
    for ax, letter in zip(axes, "abc"):
        ts.panel(ax, letter)
    ts.save(fig, OUT, "NPP_EEMT_풍화율")


def plot_npp() -> None:
    """부록 그림: 곡지와 사면에 따른 NPP만 그린다."""
    ts.setup()
    d = pd.read_csv(CSV).sort_values("ka", ascending=False)
    fig, ax = plt.subplots(figsize=(ts.WIDTH, 0.42 * ts.WIDTH), constrained_layout=True)
    for s, name, ls in (("v", "곡지", "--"), ("h", "사면", ":"), ("b", "유역 평균", "-")):
        ax.plot(d.ka, d[f"d_npp_{s}"], color=DYN_C, ls=ls, lw=1.2, label=f"동적 지형 모형 {name}")
    ax.plot(d.ka, d["s_npp_b"], color=STA_C, lw=1.2, label="정적 지형 모형 유역 평균")
    ax.set_ylabel("NPP (gC/m²/yr)")
    ax.set_xlabel("연대 (ka)")
    ax.set_xlim(21, 0)
    ax.set_xticks(np.arange(21, -0.1, -3))
    ax.set_xticks(np.arange(21, -0.1, -1), minor=True)
    ax.legend(loc="upper left", ncol=2, fontsize=7)
    ts.save(fig, APPX, "NPP_곡지사면")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        compute(Path(sys.argv[1]), Path(sys.argv[2]))
    plot_npp()
