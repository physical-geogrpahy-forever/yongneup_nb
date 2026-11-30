"""원고 그림 세트 (PB4Studio 표준 보고서 그림의 형식, 최종 실행 59.0 ha).

원고(hwpx)의 그림과 같은 구성으로 최종 실행 결과를 다시 그린다.
  기후            CHELSA-TraCE21k 연평균 기온과 연강수량
  고도지도        동적, 정적 지형 모델과 그 차이 (21, 15, 10, 5, 0 ka)
  토심지도        같은 구성
  평균고도, 평균토심, 평균NPP   유역 평균 시계열
  식생유형비율    BIOME4 생물군계를 표 3의 다섯 식생유형으로 묶은 면적 비율
모델 구성 다이어그램은 원고의 그림을 그대로 쓴다(manuscript_figs/모델구성_원고.png).

사용법: python plot_manuscript_set.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from matplotlib.colors import TwoSlopeNorm
from pyproj import Transformer

import thesis_style as ts

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FINAL = ROOT / "results" / "final_fab30_20261113"
SNAP = FINAL / "snapshot_maps"
RUN = FINAL / "reference_run"
BIOME = FINAL / "tools" / "biome_native" / "biome_native_cells.csv"
CLIMATE = ROOT / "data" / "YONGNEUP_CHELSA_TRACE21k_ENVICLOUD_RAW_WIDE.csv"
OUT = HERE / "manuscript_figs"

DYN_C, STA_C = "firebrick", "royalblue"
DYN_L, STA_L = "동적 지형 모델", "정적 지형 모델"
AGES = (21, 15, 10, 5, 0)
XLABEL = "연대 (ka)"

GRID_X0, GRID_Y0, RES = 122623.3057, 625198.8839, 30.0
_lon, _lat = 128 + 7 / 60 + 30.2 / 3600, 38 + 12 / 60 + 57.4 / 3600   # 용늪, Jang et al.(2011) 코어
_x, _y = Transformer.from_crs("EPSG:4326", "EPSG:5187", always_xy=True).transform(_lon, _lat)
YONGNEUP_CR = ((_x - GRID_X0) / RES - 0.5, (GRID_Y0 - _y) / RES - 0.5)   # imshow 좌표(열, 행)

VEG = [  # 표 3의 식생유형, PB4Studio 표준 보고서 색
    ("침엽수림", "#2c7fb8", {5, 8, 10, 11}),
    ("활엽수림", "#2ca02c", {1, 2, 3, 4}),
    ("혼효림", "#addd8e", {6, 7, 9}),
    ("초본 및 개방식생", "#fdbf6f", set(range(12, 27))),
    ("무식생", "#bdbdbd", {0, 27, 28}),
]


def x_axis(ax):
    ax.set_xlim(21, 0)
    ax.set_xticks(np.arange(21, -0.1, -3))
    ax.set_xticks(np.arange(21, -0.1, -1), minor=True)


def series(name, col, ylabel, loc="upper left"):
    fig, ax = plt.subplots(figsize=(ts.WIDTH, 0.5 * ts.WIDTH), constrained_layout=True)
    for case, c, lab, z in (("model_dynamic", DYN_C, DYN_L, 3), ("model_static", STA_C, STA_L, 2)):
        d = pd.read_csv(RUN / case / "summary_timeseries.csv", encoding="utf-8-sig").sort_values("ka_bp", ascending=False)
        ax.plot(d["ka_bp"], d[col], color=c, lw=1.2, label=lab, zorder=z)
    ax.set_ylabel(ylabel)
    ax.set_xlabel(XLABEL)
    ax.ticklabel_format(axis="y", useOffset=False, style="plain")
    x_axis(ax)
    ax.legend(loc=loc)
    ts.save(fig, OUT, name)


def climate():
    df = pd.read_csv(CLIMATE)
    t = pd.concat([(df[f"tasmin_raw_{m:02d}"] + df[f"tasmax_raw_{m:02d}"]) / 2 - 273.15 for m in range(1, 13)], axis=1).mean(axis=1)
    p = pd.concat([df[f"pr_raw_{m:02d}"] for m in range(1, 13)], axis=1).sum(axis=1)
    fig, ax = plt.subplots(figsize=(ts.WIDTH, 0.5 * ts.WIDTH), constrained_layout=True)
    ax2 = ax.twinx()
    ax2.spines["right"].set_visible(True)
    l1, = ax.plot(df["ka_bp"], t, color=DYN_C, lw=1.2, label="기온")
    l2, = ax2.plot(df["ka_bp"], p, color=STA_C, lw=1.2, label="강수량")
    ax.set_ylabel("연평균 기온 (°C)")
    ax2.set_ylabel("연강수량 (mm)")
    ax.set_xlabel(XLABEL)
    x_axis(ax)
    ax.legend([l1, l2], ["기온", "강수량"], loc="upper left")
    ts.save(fig, OUT, "기후")


def _frame(ax, land, r, c):
    ax.contour(land.astype(float), levels=[0.5], colors=ts.INK, linewidths=0.6)
    ax.plot(*YONGNEUP_CR, marker="*", ms=6, color="red", mec="white", mew=0.4, ls="none")
    ax.set_xlim(c.min() - 1.5, c.max() + 1.5)
    ax.set_ylim(r.max() + 1.5, r.min() - 1.5)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_linewidth(0.6)


def read(case, ka, var):
    with rasterio.open(SNAP / case / f"snapshot_{ka}ka" / f"{var}.tif") as s:
        a = s.read(1).astype(float)
        a[a == s.nodata] = np.nan
    return a


def cube_maps(key):
    d = np.load(FINAL / "FINAL_STATE_CUBE.npz")
    t = d["times_ka"]
    out = {}
    for case in ("dynamic", "static"):
        out[case] = []
        for k in AGES:
            i = int(np.argmin(abs(t - k)))
            a = d[f"{case}__{key}"][i].astype(float)
            out[case].append(np.where(d[f"{case}__land"][i], a, np.nan))
    return out["dynamic"], out["static"]


def map_board(var, name, cmap, label, dlabel, vmin=None, arrays=None):
    if arrays is None:
        dyn = [read("model_dynamic", k, var) for k in AGES]
        sta = [read("model_static", k, var) for k in AGES]
    else:
        dyn, sta = arrays
    dif = [d - s for d, s in zip(dyn, sta)]
    land = np.isfinite(dyn[0])
    r = np.where(land.any(1))[0]
    c = np.where(land.any(0))[0]
    ylim = (r.max() + 1.5, r.min() - 1.5)
    xlim = (c.min() - 1.5, c.max() + 1.5)
    allv = np.concatenate([a[np.isfinite(a)] for a in dyn + sta])
    lo = np.nanpercentile(allv, 1) if vmin is None else vmin
    hi = np.nanpercentile(allv, 99)
    lim = np.nanpercentile(np.abs(np.concatenate([a[np.isfinite(a)] for a in dif])), 99)
    lim = lim if lim > 0 else 1.0
    cm = plt.get_cmap(cmap).copy()
    cm.set_bad("white")
    cd = plt.get_cmap("coolwarm").copy()
    cd.set_bad("white")

    fig = plt.figure(figsize=(ts.WIDTH, 0.62 * ts.WIDTH))
    gs = fig.add_gridspec(3, 6, width_ratios=[1] * 5 + [0.06], left=0.06, right=0.93,
                          bottom=0.02, top=0.94, wspace=0.06, hspace=0.18)
    rows = ((dyn, DYN_L, cm, dict(vmin=lo, vmax=hi)), (sta, STA_L, cm, dict(vmin=lo, vmax=hi)),
            (dif, "동적-정적", cd, dict(norm=TwoSlopeNorm(0, -lim, lim))))
    for i, (arrs, rl, cmp, kw) in enumerate(rows):
        for j, (k, a) in enumerate(zip(AGES, arrs)):
            ax = fig.add_subplot(gs[i, j])
            im = ax.imshow(np.ma.masked_invalid(a), cmap=cmp, interpolation="nearest", **kw)
            _frame(ax, land, r, c)
            if i == 0:
                ax.set_title(f"{k} ka", fontsize=8)
            if j == 0:
                ax.set_ylabel(rl, fontsize=8)
        if i == 0:
            cb = fig.colorbar(im, cax=fig.add_subplot(gs[0:2, 5]))
            cb.set_label(label)
        if i == 2:
            cb = fig.colorbar(im, cax=fig.add_subplot(gs[2, 5]))
            cb.set_label(dlabel)
        cb.outline.set_linewidth(0.6)
    ts.save(fig, OUT, name)


def vegetation_ratio():
    d = pd.read_csv(BIOME, encoding="utf-8-sig")
    fig, axes = plt.subplots(2, 1, figsize=(ts.WIDTH, 0.62 * ts.WIDTH), sharex=True)
    for ax, (case, title) in zip(axes, (("dynamic", DYN_L), ("static", STA_L))):
        s = d[d["model"] == case]
        tot = s.groupby("ka")["cells"].sum()
        ka = np.sort(tot.index.values)[::-1]
        ys = []
        for _, _, codes in VEG:
            v = s[s["biome"].isin(codes)].groupby("ka")["cells"].sum().reindex(ka, fill_value=0)
            ys.append(100 * v.values / tot.reindex(ka).values)
        ax.stackplot(ka, ys, colors=[c for _, c, _ in VEG], labels=[n for n, _, _ in VEG], lw=0)
        ax.set_ylim(0, 100)
        ax.set_ylabel("면적 비율 (%)")
        ax.set_title(title, fontsize=8)
        x_axis(ax)
    axes[-1].set_xlabel(XLABEL)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.01))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.17, top=0.95, hspace=0.3)
    ts.save(fig, OUT, "식생유형비율")


def _veg_class(b):
    out = np.full(b.shape, np.nan)
    out[b == -1] = 4  # 기반암 노출
    for i, (_, _, codes) in enumerate(VEG):
        out[np.isin(b, list(codes))] = i
    return out


def vegetation_maps():
    from matplotlib.colors import BoundaryNorm, ListedColormap
    from matplotlib.patches import Patch
    dyn = [_veg_class(read("model_dynamic", k, "biome4_native")) for k in AGES]
    sta = [_veg_class(read("model_static", k, "biome4_native")) for k in AGES]
    agree = [np.where(np.isfinite(d) & np.isfinite(s), (d == s).astype(float), np.nan) for d, s in zip(dyn, sta)]
    land = np.isfinite(dyn[0])
    r = np.where(land.any(1))[0]
    c = np.where(land.any(0))[0]
    vc = ListedColormap([col for _, col, _ in VEG]); vc.set_bad("white")
    vn = BoundaryNorm(np.arange(-0.5, 5), 5)
    ac = ListedColormap(["#e31a1c", "#1b9e77"]); ac.set_bad("white")
    an = BoundaryNorm([-0.5, 0.5, 1.5], 2)
    fig = plt.figure(figsize=(ts.WIDTH, 0.66 * ts.WIDTH))
    gs = fig.add_gridspec(3, 5, left=0.06, right=0.99, bottom=0.12, top=0.94, wspace=0.06, hspace=0.18)
    for i, (arrs, rl, cm, nm) in enumerate(((dyn, DYN_L, vc, vn), (sta, STA_L, vc, vn), (agree, "일치 여부", ac, an))):
        for j, (k, a) in enumerate(zip(AGES, arrs)):
            ax = fig.add_subplot(gs[i, j])
            ax.imshow(np.ma.masked_invalid(a), cmap=cm, norm=nm, interpolation="nearest")
            _frame(ax, land, r, c)
            if i == 0:
                ax.set_title(f"{k} ka", fontsize=8)
            if j == 0:
                ax.set_ylabel(rl, fontsize=8)
    h = [Patch(facecolor=col, label=n) for n, col, _ in VEG] + [Patch(facecolor="#1b9e77", label="일치"), Patch(facecolor="#e31a1c", label="불일치")]
    fig.legend(handles=h, loc="lower center", ncol=7, bbox_to_anchor=(0.5, 0.0), handlelength=1.2, columnspacing=1.0)
    ts.save(fig, OUT, "식생유형지도")


def validation():
    jz = [("1대", "0/12", "12/12"), ("2대", "15/15", "15/15"), ("3대", "0/31", "31/31"), ("4대", "4/4", "4/4")]
    jang = pd.read_csv(FINAL / "tools" / "biome_native" / "jang_native_vs_rule.csv", encoding="utf-8-sig")
    jang = jang[(jang["classes"] == "원래 생물군계") & (jang["threshold"] == 0.01)].set_index("model")
    park = pd.read_csv(FINAL / "tools" / "biome_native" / "park_native.csv", encoding="utf-8-sig")
    park = park[park["case"] == "A 본 검증"].set_index("model")
    groups = [("TBD", "온대\n낙엽활엽수"), ("BDE", "아한대\n낙엽수"), ("CON", "상록\n침엽수"),
              ("TBE", "온대\n상록활엽수"), ("GRS", "초본"), ("DWD", "건조지\n목본")]
    def frac(t):
        a, b = t.split("/")
        return int(a) / int(b)
    fig, axes = plt.subplots(1, 2, figsize=(ts.WIDTH, 0.42 * ts.WIDTH), constrained_layout=True,
                             gridspec_kw=dict(width_ratios=[4, 6]))
    w = 0.38
    zones = ["1대", "2대", "3대", "4대"]
    x = np.arange(len(zones))
    for off, case, col, lab in ((-w / 2, "dynamic", DYN_C, DYN_L), (w / 2, "static", STA_C, STA_L)):
        axes[0].bar(x + off, [100 * frac(jang.loc[case, z]) for z in zones], w, color=col, label=lab)
    axes[0].set_xticks(x, zones)
    axes[0].set_ylabel("일치 시점 비율 (%)")
    axes[0].set_ylim(0, 105)
    x = np.arange(len(groups))
    for off, case, col in ((-w / 2, "dynamic", DYN_C), (w / 2, "static", STA_C)):
        vals = []
        for g, _ in groups:
            tp, fp, fn, tn = map(int, park.loc[case, g].split("/"))
            vals.append(100 * (tp + tn) / 28)
        axes[1].bar(x + off, vals, w, color=col)
    axes[1].set_xticks(x, [n for _, n in groups])
    axes[1].set_ylabel("일치 시점 비율 (%)")
    axes[1].set_ylim(0, 105)
    axes[0].legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    for ax, l in zip(axes, "ab"):
        ts.panel(ax, l)
    ts.save(fig, OUT, "고식생검증")


def main():
    ts.setup()
    climate()
    map_board("elevation_m", "고도지도", "viridis", "고도 (m)", "고도차 (m)")
    map_board("soil_depth_m", "토심지도", "YlOrBr", "토심 (m)", "토심차 (m)", vmin=0.0)
    series("평균고도", "mean_elevation_m", "평균 고도 (m)")
    series("평균토심", "mean_soil_depth_m", "평균 토심 (m)", loc=(0.3, 0.72))
    series("평균NPP", "mean_npp", "평균 NPP (gC/m²/yr)")
    vegetation_ratio()
    vegetation_maps()
    map_board(None, "NPP지도", "Greens", "NPP (gC/m²/yr)", "NPP 차 (gC/m²/yr)", vmin=0.0, arrays=cube_maps("npp_node"))
    map_board(None, "EEMT지도", "plasma", "EEMT (MJ/m²/yr)", "EEMT 차 (MJ/m²/yr)", arrays=cube_maps("eemt_node"))
    series("평균EEMT", "mean_eemt", "평균 EEMT (MJ/m²/yr)")
    validation()


if __name__ == "__main__":
    main()
