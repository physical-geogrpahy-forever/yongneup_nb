"""석호 세 곳의 화분 기록과 모형 비교. 쓰는 법: python score_lagoons.py <led 폴더> <출력 csv>
기준: PLAN_COAST_SITES_KO.md. 새 한계값 결과에는 그림 A1 규칙(최난월 21 도 초과인 생물군계 7 은 온대 낙엽활엽수림이고 상록 침엽수 함께 출현)을 적용, 원래 한계값 결과에는 적용하지 않음."""
import os, sys, numpy as np, pandas as pd, rasterio
LL, OUT = sys.argv[1:3]; O = LL + "/out"; PKN = "PB4Studio_v6.6.3_CHELSA21K"; IN = "embedded_inputs/yongneup_exact20m"
dn = lambda a, b: [round(a - .1 * i, 1) for i in range(int(round((a - b) * 10)) + 1)]
pres = set(dn(3.8, 0.5)) | {4.0, 4.7, 4.9, 5.2, 5.4, 5.7}; sj = [t for t in dn(6.8, 0.5) if t not in (4.4, 5.0, 5.9)]; bp = dn(3.2, 0.5)
OBS = {"송지호": [(t, g, 1) for t in sj for g in ("TBD", "CON")] + [(t, "BDE", int(t in pres)) for t in sj],
       "봉포": [(t, g, v) for t in bp for g, v in (("TBD", 1), ("CON", 1), ("TBE", 0))] + [(t, "BDE", 1) for t in bp if t not in (2.4, 3.0, 3.1)],
       "순포개호": [(t, "TBD", 1) for t in dn(8.2, 4.4)] + [(t, g, 1) for t in dn(5.9, 4.4) for g in ("CON", "BDE")]}
def twser(p):
    d = pd.read_csv(p); T = np.array([(d[f"tasmin_raw_{m:02d}"] + d[f"tasmax_raw_{m:02d}"]) / 2 - 273.15 for m in range(1, 13)]); return dict(zip(d.ka_bp.round(1), T.max(0)))
def rd(out, mode, ka, v):
    t = f"{ka:.1f}".rstrip("0").rstrip(".") or "0"
    with rasterio.open(f"{O}/{out}/model_{mode}/snapshot_{t}ka/{v}.tif") as r: a = r.read(1).astype(float); nd = r.nodata
    return np.where(a == nd, np.nan, a) if nd is not None else a
def sea_mask(tag, ka):   # 그 시점에 바다에 잠긴 칸(동적 실행의 기록을 정적에도 씀)
    import glob; q = np.load(glob.glob(f"{O}/{tag[:2]}D_dynamic/**/sea_mask_cube.npz", recursive=True)[0]); return q["sea"][int(np.argmin(np.abs(q["times_ka"] - ka)))]
def ser(tag, mode, a1):
    tw = twser(f"{LL}/pkg_{tag}/{PKN}/{IN}/YONGNEUP_CHELSA_TRACE21k_ENVICLOUD_RAW_WIDE.csv"); rows = []
    for ka in dn(10.0, 0.0):
        b, o, n3 = [rd(f"{tag}_{mode}", mode, ka, v) for v in ("biome4_native", "optpft", "pft03_npp")]
        m = ~sea_mask(tag, ka); b, o, n3 = [np.where(m, x, np.nan) for x in (b, o, n3)]
        inc = (b == 7) & (a1 and tw[ka] > 21); b = np.where(inc, 4, b)
        rows.append(dict(ka=ka, nveg=int((o > 0).sum()), TBD=int(((b == 7) | (b == 4) | ((b == 9) & np.isin(o, [4, 6])) | ((b == 6) & (o == 4))).sum()), BDE=int((((b == 4) & (o == 7)) | ((b == 9) & np.isin(o, [5, 7])) | (b == 11)).sum()),
                         CON=int((inc | np.isin(b, [5, 7, 8, 10]) | ((b == 9) & np.isin(o, [4, 5, 6])) | ((b == 6) & (o == 5))).sum()), TBE=int(((b == 6) & (n3 > 0)).sum())))
    return pd.DataFrame(rows).set_index("ka")
out = []
for s, k in (("송지호", "sj"), ("봉포", "bp"), ("순포개호", "sp")):
    for lim, suf in (("원래", "O"), ("적용", "D")):
        for m in ("static", "dynamic"):
            S = ser(k + suf, m, suf == "D")
            for thr in (0, 1, 2, 3, 5):
                v = int(sum((S.loc[t, g] >= max(1, thr / 100 * S.loc[t, "nveg"])) == bool(p) for t, g, p in OBS[s])); out.append((s, lim, m, thr, v, len(OBS[s]), round(v / len(OBS[s]), 3)))
pd.DataFrame(out, columns=["site", "limits", "terrain", "threshold_pct", "match", "n", "accuracy"]).to_csv(OUT, index=False)
