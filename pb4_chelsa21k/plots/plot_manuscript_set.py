"""원고 그림 세트 (PB4Studio 표준 보고서 그림의 형식, 최종 실행 59.0 ha).

원고(hwpx)의 그림과 같은 구성으로 최종 실행 결과를 다시 그린다.
  기후            CHELSA-TraCE21k 연평균기온과 연강수량
  고도지도        동적, 정적 지형 모형과 그 차이 (21, 15, 10, 5, 0 ka)
  토심지도        같은 구성
  평균고도, 평균토심, 평균NPP   유역 평균 시계열
  식생유형비율    BIOME4 생물군계의 면적 비율 (생물군계를 묶지 않고 그대로 표시)
  식생유형지도    생물군계 지도와 두 모형의 생물군계 비교
모델 구성 다이어그램은 원고의 그림을 그대로 쓴다(manuscript_figs/모델구성_원고.png).

사용법: python plot_manuscript_set.py
"""
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from matplotlib.colors import TwoSlopeNorm
from pyproj import Transformer

import thesis_style as ts
from matplotlib.lines import Line2D
CORE_HANDLE = Line2D([], [], marker="o", ms=4, mfc="white", mec="#000000", mew=0.7, ls="none",
                     label="화분 코어 (Jang et al., 2011; Park et al., 2021)")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FINAL = ROOT / "results" / os.environ.get("PB4_FINAL_DIR", "final_fab30_fg_sg250_20261203")
SNAP = FINAL / "snapshot_maps"
RUN = FINAL / "reference_run"
BIOME = FINAL / "tools" / "biome_native" / "biome_native_cells.csv"
CLIMATE = ROOT / "data" / "YONGNEUP_CHELSA_TRACE21k_ENVICLOUD_RAW_WIDE.csv"
OUT = Path(os.environ.get("PB4_FIG_OUT", HERE / "manuscript_figs"))

DYN_C, STA_C = "firebrick", "royalblue"
DYN_L, STA_L = "동적 지형 모형", "정적 지형 모형"
AGES = (21, 15, 10, 5, 0)
XLABEL = "연대 (ka)"

GRID_X0, GRID_Y0, RES = 122623.3057, 625198.8839, 30.0
_TR = Transformer.from_crs("EPSG:4326", "EPSG:5187", always_xy=True)


def _cr(lon, lat):
    x, y = _TR.transform(lon, lat)
    return (x - GRID_X0) / RES - 0.5, (GRID_Y0 - y) / RES - 0.5   # imshow 좌표(열, 행)


CORES_CR = [_cr(128 + 7 / 60 + 30.2 / 3600, 38 + 12 / 60 + 57.4 / 3600),    # Jang et al.(2011)
            _cr(128 + 7 / 60 + 25.1 / 3600, 38 + 12 / 60 + 54.40 / 3600)]   # Park et al.(2021) YN-C

VEG = [  # 최종 실행에서 나타난 BIOME4 생물군계(코드). 이름은 BIOME4 원본 코드의 영문 이름을 옮김
    ("상록 타이가/산지림", "#08306b", {10}),
    ("냉온대 침엽수림", "#4292c6", {8}),
    ("낙엽 타이가/산지림", "#807dba", {11}),
    ("아한대 혼효림", "#41b6c4", {9}),
    ("냉온대 혼효림", "#addd8e", {7}),
    ("온대 낙엽수림", "#238b45", {4}),
    ("건조 관목림", "#fdbf6f", {21}),
    ("나지", "#d9d9d9", {27}),
    ("기반암 노출 격자", "#737373", {0, -1}),   # 생물군계가 아님(BIOME4 미계산). 표에서는 0, 지도에서는 -1
]


VEG_EN = {"상록 타이가/산지림": "evergreen taiga/montane forest", "냉온대 침엽수림": "cool conifer forest",
          "낙엽 타이가/산지림": "deciduous taiga/montane forest", "아한대 혼효림": "cold mixed forest",
          "냉온대 혼효림": "cool mixed forest", "온대 낙엽수림": "temperate deciduous forest",
          "건조 관목림": "desert", "나지": "barren", "기반암 노출 격자": "bare bedrock"}


def veg_label(n):
    return f"{n} ({VEG_EN[n]})"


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
    ax.set_ylabel("연평균기온 (°C)")
    ax2.set_ylabel("연강수량 (mm)")
    ax.set_xlabel(XLABEL)
    x_axis(ax)
    ax.legend([l1, l2], ["기온", "강수량"], loc="upper left")
    ts.save(fig, OUT, "기후")


def _frame(ax, land, r, c):
    ax.contour(land.astype(float), levels=[0.5], colors=ts.INK, linewidths=0.6)
    for cx, cy in CORES_CR:
        ax.plot(cx, cy, marker="o", ms=3.2, mfc="white", mec=ts.INK, mew=0.7, ls="none", zorder=5)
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


def map_board(var, name, cmap, label, dlabel, vmin=None, arrays=None, out=None):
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
                          bottom=0.07, top=0.94, wspace=0.06, hspace=0.18)
    rows = ((dyn, DYN_L, cm, dict(vmin=lo, vmax=hi)), (sta, STA_L, cm, dict(vmin=lo, vmax=hi)),
            (dif, "차이 (동적-정적)", cd, dict(norm=TwoSlopeNorm(0, -lim, lim))))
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
    fig.legend(handles=[CORE_HANDLE], loc="lower left", bbox_to_anchor=(0.05, -0.01))
    ts.save(fig, out or OUT, name)


def vegetation_ratio():
    """원고 그림 8: (a) 동적 지형 모형, (b) 정적 지형 모형의 생물군계 면적 비율.
    세로축을 BREAK에서 끊어 BREAK-100% 구간을 늘려 그림(비율이 작은 생물군계를 보이기 위함)."""
    d = pd.read_csv(BIOME, encoding="utf-8-sig")
    BREAK = 90
    cols = [c for _, c, _ in VEG]
    fig = plt.figure(figsize=(ts.WIDTH, 0.72 * ts.WIDTH))
    gs = fig.add_gridspec(5, 1, height_ratios=[1.6, 0.55, 0.45, 1.6, 0.55], hspace=0.06)
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.21, top=0.95)   # 축 이름 위치 계산 전에 배치를 고정
    for k, ((case, title), letter) in enumerate(zip((("dynamic", DYN_L), ("static", STA_L)), "ab")):
        s = d[d["model"] == case]
        tot = s.groupby("ka")["cells"].sum()
        ka = np.sort(tot.index.values)[::-1]
        ys = [100 * s[s["biome"].isin(codes)].groupby("ka")["cells"].sum().reindex(ka, fill_value=0).values / tot.reindex(ka).values
              for _, _, codes in VEG]
        left = 100 - np.sum(ys, axis=0)
        assert np.abs(left).max() < 1e-6, f"{case}: 분류되지 않은 생물군계 {np.abs(left).max():.3f}%"
        # 끊긴 구간(BREAK 아래)에는 우점 생물군계 하나만 있어야 비율이 작은 생물군계가 모두 위쪽 구간에 보임
        assert (np.max(ys, axis=0) >= BREAK).all(), f"{case}: 우점 생물군계가 {BREAK}% 미만인 시점이 있음"
        top = fig.add_subplot(gs[3 * k])
        bot = fig.add_subplot(gs[3 * k + 1], sharex=top)
        for ax in (top, bot):
            ax.stackplot(ka, ys, colors=cols, labels=[veg_label(n) for n, _, _ in VEG], lw=0)
            x_axis(ax)
        top.set_ylim(BREAK, 100)
        top.set_yticks([95, 100])   # 절단 표시와 겹치지 않도록 절단 지점(90%)에는 눈금 글자를 두지 않음
        bot.set_ylim(0, BREAK)
        bot.set_yticks([0, 30, 60])
        top.spines["bottom"].set_visible(False)
        top.tick_params(axis="x", which="both", bottom=False, labelbottom=False)
        for ax, y in ((top, 0), (bot, 1)):   # 축 절단 표시
            ax.plot([-0.012, 0.012], [y - 0.035, y + 0.035], transform=ax.transAxes, color="k", lw=0.8, clip_on=False)
        top.set_title(title, fontsize=8)
        ts.panel(top, letter)
        fig.text(0.03, (top.get_position().y1 + bot.get_position().y0) / 2, "면적 비율 (%)", rotation=90, ha="center", va="center", fontsize=8)
        if k == 1:
            bot.set_xlabel(XLABEL)
        else:
            bot.tick_params(labelbottom=False)
    h, l = top.get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.01), handlelength=1.0, columnspacing=0.8, fontsize=7)
    ts.save(fig, OUT, "식생유형비율")


def _veg_class(b):
    out = np.full(b.shape, np.nan)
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
    vn = BoundaryNorm(np.arange(-0.5, len(VEG)), len(VEG))
    ac = ListedColormap(["#e31a1c", "#d9d9d9"]); ac.set_bad("white")
    an = BoundaryNorm([-0.5, 0.5, 1.5], 2)
    fig = plt.figure(figsize=(ts.WIDTH, 0.66 * ts.WIDTH))
    gs = fig.add_gridspec(3, 5, left=0.06, right=0.99, bottom=0.2, top=0.94, wspace=0.06, hspace=0.18)
    for i, (arrs, rl, cm, nm) in enumerate(((dyn, DYN_L, vc, vn), (sta, STA_L, vc, vn), (agree, "두 모형 비교", ac, an))):
        for j, (k, a) in enumerate(zip(AGES, arrs)):
            ax = fig.add_subplot(gs[i, j])
            ax.imshow(np.ma.masked_invalid(a), cmap=cm, norm=nm, interpolation="nearest")
            _frame(ax, land, r, c)
            if i == 0:
                ax.set_title(f"{k} ka", fontsize=8)
            if j == 0:
                ax.set_ylabel(rl, fontsize=8)
    shown = set(np.unique(np.concatenate([x[np.isfinite(x)] for x in dyn + sta])).astype(int))
    v = [Patch(facecolor=col, label=veg_label(n)) for i, (n, col, _) in enumerate(VEG) if i in shown]   # 지도에 나타난 생물군계만
    e = [Patch(facecolor="#d9d9d9", label="두 모형 같음"), Patch(facecolor="#e31a1c", label="두 모형 다름"), CORE_HANDLE]
    fig.legend(handles=v, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.045), handlelength=1.0, columnspacing=0.8, fontsize=7)
    fig.legend(handles=e, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.0), handlelength=1.2, columnspacing=1.2)
    ts.save(fig, OUT, "식생유형지도")


def validation():
    """고식생 검증 요약: 정적 지형 모형(파랑)에서 동적 지형 모형(빨강)로의 변화."""
    jang = pd.read_csv(FINAL / "tools" / "biome_native" / "jang_native_vs_rule.csv", encoding="utf-8-sig")
    jang = jang[(jang["classes"] == "원래 생물군계") & (jang["threshold"] == 0.01)].set_index("model")["total"]
    park = pd.read_csv(FINAL / "tools" / "biome_native" / "park_native.csv", encoding="utf-8-sig")
    park = park[park["case"] == "A 본 검증"].set_index("model")
    rows = [
        ("Jang et al.(2011)\n화분대 일치율", jang["static"] / 62, jang["dynamic"] / 62,
         f"{jang['static']}/62", f"{jang['dynamic']}/62"),
        ("Park et al.(2021)\nPFT 정확도", park.loc["static", "accuracy"], park.loc["dynamic", "accuracy"], None, None),
        ("Park et al.(2021)\nPFT TSS", park.loc["static", "TSS"], park.loc["dynamic", "TSS"], None, None),
    ]
    fig, ax = plt.subplots(figsize=(ts.WIDTH, 0.45 * ts.WIDTH), constrained_layout=True)
    x = np.arange(len(rows))
    w = 0.34
    for k, (name, a, b, la, lb) in enumerate(rows):
        for xx, v, lab, c in ((k - w / 2, a, la, STA_C), (k + w / 2, b, lb, DYN_C)):
            ax.bar(xx, v, w, color=c)
            ax.text(xx, v + 0.015, lab or f"{v:.3f}", ha="center", va="bottom", fontsize=7.5)
    ax.set_xticks(x, [r[0] for r in rows])
    ax.set_xlim(-0.6, len(rows) - 0.4)
    ax.set_ylim(0, 1.1)
    ax.set_yticks(np.arange(0, 1.01, 0.2))
    ax.set_ylabel("값 (1 = 완전 일치)")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(fc=STA_C, label=STA_L), Patch(fc=DYN_C, label=DYN_L)], loc="upper right", ncol=2)
    ts.save(fig, OUT, "고식생검증")

def series3():
    """원고 그림 5: 유역 평균 (a) 고도, (b) 토심, (c) NPP."""
    panels = (("mean_elevation_m", "평균 고도 (m)"), ("mean_soil_depth_m", "평균 토심 (m)"),
              ("mean_npp", "순일차생산량 (gC/m²/yr)"))
    fig, axes = plt.subplots(3, 1, figsize=(ts.WIDTH, 0.8 * ts.WIDTH), sharex=True, constrained_layout=True)
    for ax, (col, ylabel), letter in zip(axes, panels, "abc"):
        for case, c, lab, z in (("model_dynamic", DYN_C, DYN_L, 3), ("model_static", STA_C, STA_L, 2)):
            d = pd.read_csv(RUN / case / "summary_timeseries.csv", encoding="utf-8-sig").sort_values("ka_bp", ascending=False)
            ax.plot(d["ka_bp"], d[col], color=c, lw=1.2, label=lab, zorder=z)
        ax.set_ylabel(ylabel)
        ax.ticklabel_format(axis="y", useOffset=False, style="plain")
        ts.panel(ax, letter)
    x_axis(axes[-1])
    axes[-1].set_xlabel(XLABEL)
    axes[0].legend(loc="upper left")
    ts.save(fig, OUT, "평균시계열")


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
    map_board(None, "NPP지도", "Greens", "NPP (gC/m²/yr)", "NPP 차 (gC/m²/yr)", vmin=0.0, arrays=cube_maps("npp_node"), out=FINAL / "부록그림")
    map_board(None, "EEMT지도", "plasma", "EEMT (MJ/m²/yr)", "EEMT 차 (MJ/m²/yr)", arrays=cube_maps("eemt_node"))
    series("평균EEMT", "mean_eemt", "평균 EEMT (MJ/m²/yr)")
    validation()
    series3()


if __name__ == "__main__":
    main()
