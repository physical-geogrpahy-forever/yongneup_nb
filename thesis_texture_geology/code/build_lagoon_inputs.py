"""해안 지점 유역의 30 m 입력.  쓰는 법: python build_coastal_inputs.py <자료 폴더> <용늪 입력 폴더> <GEBCO npz> <해수면 csv> <기후 묶음 npz> <출력 폴더> <site_id 또는 이름@경도,위도> [시작 ka=21] [융기율 m/kyr=0]
융기율을 주면 시작 고도 = 현재 고도 - 융기율 x 시작 ka (Salles et al. 2021 처럼 융기율을 거꾸로 적용). 침식량은 되돌리지 않는다.
용늪 절차(FABDEM -> EPSG:5187 30 m 쌍선형, 와지 채움 + D8, BDRICM 쌍선형, 지점이 들어가는 1 km 기후 칸 하나)에
바다 쪽 GEBCO_2024 쌍선형 보간 지형을 더한다. 시작 시점 해수면 이하를 바다로 보고, 지점 칸에서 물길이 바다에 닿는 칸의 상류 전체를 유역으로 잡는다.
출구 = 그 칸이 흘러드는 바다 칸(유역에 넣음, 고정 기준면). 바다 쪽 칸의 토심, 유효수분, 토성은 가장 가까운 육지 칸 값(가정)."""
import sys, os, json, glob, heapq, csv
import numpy as np, rasterio, geopandas as gpd
from rasterio.warp import reproject, Resampling, transform as wt
from rasterio.merge import merge
from rasterio.features import shapes
from rasterio.transform import from_origin
from scipy import ndimage as ndi
from affine import Affine
DATA, YN, GZ, SLF, CUBE, OUT, SID = sys.argv[1:8]; KA0 = float(sys.argv[8]) if len(sys.argv) > 8 else 21.0; UPL = float(sys.argv[9]) if len(sys.argv) > 9 else 0.0
RES, R = 30.0, 12000.0; os.makedirs(OUT, exist_ok=True)
N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
t = np.genfromtxt(SLF, delimiter=",", names=True); L0 = float(np.interp(KA0, t["age_ka"], t["sea_level_m"]))
with rasterio.open(YN + "/dem_20m_exact.tif") as s: T0, crs = s.transform, s.crs
if "@" in SID:
    from shapely.geometry import Point
    SID, ll = SID.split("@"); st = gpd.GeoDataFrame(geometry=[Point(*map(float, ll.split(",")))], crs="EPSG:4326")
else:
    st = gpd.read_file(DATA + "/site_area.shp"); st = st[st.site_id == SID]; assert len(st) == 1
P = st.to_crs(crs).geometry.iloc[0]; slon, slat = st.geometry.iloc[0].x, st.geometry.iloc[0].y
c0 = int(np.floor((P.x - R - T0.c) / RES)); r0 = int(np.floor((T0.f - (P.y + R)) / RES)); n = int(2 * R / RES)
T = Affine(RES, 0, T0.c + c0 * RES, 0, -RES, T0.f - r0 * RES)
si, sj = int((T.f - P.y) / RES), int((P.x - T.c) / RES)
lo_, la_ = wt(crs, "EPSG:4326", [T.c, T.c + n * RES] * 2, [T.f, T.f, T.f - n * RES, T.f - n * RES])
tl = [f for a in range(int(min(la_)), int(max(la_)) + 1) for o in range(int(min(lo_)), int(max(lo_)) + 1) for f in glob.glob(f"{DATA}/N*_FABDEM_V1-2/N{a:02d}E{o:03d}_FABDEM_V1-2.tif")]
ss = [rasterio.open(f) for f in tl]; t0 = ss[0].transform; sn = lambda v, o, d, f: o + f((v - o) / d) * d; import math; mos, mT = merge(ss, bounds=(sn(min(lo_) - .01, t0.c, t0.a, math.floor), sn(min(la_) - .01, t0.f, -t0.e, math.floor), sn(max(lo_) + .01, t0.c, t0.a, math.ceil), sn(max(la_) + .01, t0.f, -t0.e, math.ceil)))   # 화소 경계에 맞춤
zl = np.full((n, n), np.nan); reproject(mos[0].astype("f8"), zl, src_transform=mT, src_crs=ss[0].crs, dst_transform=T, dst_crs=crs, resampling=Resampling.bilinear, src_nodata=ss[0].nodata, dst_nodata=np.nan)
g = np.load(GZ); G = g["z"][::-1].astype("f8"); gla, glo = g["lat"], g["lon"]; d = float(glo[1] - glo[0])
zg = np.full((n, n), np.nan); reproject(G, zg, src_transform=from_origin(glo[0] - d / 2, gla[-1] + d / 2, d, d), src_crs="EPSG:4326", dst_transform=T, dst_crs=crs, resampling=Resampling.bilinear, dst_nodata=np.nan)
land = np.isfinite(zl) & (zl > 0); z = np.where(land, zl, np.minimum(zg, -0.5)); z[~np.isfinite(z)] = np.nan; znow = z.copy(); z = z - UPL * KA0
sea = ~np.isfinite(z) | (z <= L0); m = ~sea
F = np.full(z.shape, np.nan); done = np.zeros(z.shape, bool); pq = []
edge = np.zeros(z.shape, bool); edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
nbs = ndi.binary_dilation(sea, structure=np.ones((3, 3))) & m
for p, q in zip(*np.where(m & (edge | nbs))): F[p, q] = z[p, q]; done[p, q] = True; heapq.heappush(pq, (z[p, q], int(p), int(q)))
while pq:
    e, p0, q0 = heapq.heappop(pq)
    for a, b in N8:
        p, q = p0 + a, q0 + b
        if 0 <= p < n and 0 <= q < n and m[p, q] and not done[p, q]:
            done[p, q] = True; F[p, q] = max(z[p, q], e + 1e-4); heapq.heappush(pq, (F[p, q], p, q))
Fp = np.pad(F, 1, constant_values=np.nan); best = np.zeros(z.shape); rec = -np.ones(z.shape, dtype=np.int64); ii, jj = np.indices(z.shape)
for a, b in N8:
    nb = Fp[1 + a:1 + a + n, 1 + b:1 + b + n]; sl = (F - nb) / np.hypot(a, b); ok = m & np.isfinite(nb) & (sl > best); best[ok] = sl[ok]; rec[ok] = ((ii + a) * n + (jj + b))[ok]
rr = rec.ravel(); k = si * n + sj; assert m.ravel()[k], "지점 칸이 바다"
acc = np.where(m, 1.0, 0.0).ravel()
for c in np.argsort(-np.nan_to_num(F, nan=-1e9).ravel(), kind="stable"):
    if rr[c] >= 0: acc[rr[c]] += acc[c]
from collections import defaultdict
don = defaultdict(list)
for c in np.where(rr >= 0)[0]: don[int(rr[c])].append(int(c))
CUT = None
while rr[k] >= 0:   # 지금 해안선 바깥(드러난 해저)에서 자기보다 큰 물길과 만나면 그 직전 칸이 출구
    nx = int(rr[k])
    if not land.ravel()[nx] and any(q != k and acc[q] > acc[k] for q in don[nx]): CUT = (round(acc[k] * 9e-4, 2), round(max(acc[q] for q in don[nx] if q != k) * 9e-4, 2)); break
    k = nx
oi, oj = divmod(k, n); assert (CUT or nbs[oi, oj]) and not edge[oi, oj], "물길이 바다가 아닌 창 가장자리에서 끝남"; print("cut before larger stream (km2 own, other):", CUT, "z", round(float(z[oi, oj]), 1))
if CUT: rr[k] = -1
order = np.argsort(np.nan_to_num(F, nan=1e9).ravel(), kind="stable"); end = np.arange(n * n)
for c in order:
    if rr[c] >= 0: end[c] = end[rr[c]]
bas = (end == k).reshape(z.shape) & m
cand = [(z[oi + a, oj + b], oi + a, oj + b) for a, b in N8 if sea[oi + a, oj + b] and np.isfinite(z[oi + a, oj + b])]; zs, wi, wj = min(cand) if not CUT else (z[oi, oj], oi, oj); bas[wi, wj] = True
assert not (bas & edge).any(), "유역이 창 가장자리에 닿음"
rw = np.where(bas.any(1))[0]; cw = np.where(bas.any(0))[0]; ra, rb, ca, cb = rw.min() - 1, rw.max() + 2, cw.min() - 1, cw.max() + 2
zc, bc, lc = z[ra:rb, ca:cb], bas[ra:rb, ca:cb], land[ra:rb, ca:cb]; Tc = Affine(RES, 0, T.c + ca * RES, 0, -RES, T.f - ra * RES)
i2, j2 = np.indices(zc.shape); xs = Tc.c + (j2.ravel() + .5) * RES; ys = Tc.f - (i2.ravel() + .5) * RES
lo, la = map(np.asarray, wt(crs, "EPSG:4326", xs, ys))
bdf = OUT + "/BDRICM_M_250m_ll_window.tif"
if not os.path.exists(bdf):
    env = dict(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", GDAL_HTTP_TIMEOUT="60")
    if os.environ.get("https_proxy"): env["GDAL_HTTP_PROXY"] = os.environ["https_proxy"]
    with rasterio.Env(**env), rasterio.open("/vsicurl/https://files.isric.org/soilgrids/former/2017-03-10/data/BDRICM_M_250m_ll.tif") as s:
        w = rasterio.windows.from_bounds(lo.min() - .01, la.min() - .01, lo.max() + .01, la.max() + .01, transform=s.transform).round_offsets().round_lengths()
        bd = s.read(1, window=w); pr = dict(driver="GTiff", dtype=bd.dtype, count=1, width=bd.shape[1], height=bd.shape[0], crs=s.crs, transform=s.window_transform(w), nodata=s.nodata)
    with rasterio.open(bdf, "w", **pr) as dd: dd.write(bd, 1)
def rp(path, band, how):
    o = np.full(zc.shape, np.nan)
    with rasterio.open(path) as s: reproject(s.read(band).astype("f8"), o, src_transform=s.transform, src_crs=s.crs, dst_transform=Tc, dst_crs=crs, resampling=how, src_nodata=s.nodata, dst_nodata=np.nan)
    return o
def near(a):
    ok = lc & np.isfinite(a); ix = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True); return a[tuple(ix)], int((bc & lc & ~ok).sum()), int((bc & ~lc).sum())
hs, f1, f2 = near(rp(bdf, 1, Resampling.bilinear) / 100.0); tex, t1, _ = near(rp(DATA + "/BIOME4_Texture_250m.tif", 1, Resampling.nearest))
aw = [near(rp(DATA + "/AWC_Profile_250m.tif", b, Resampling.bilinear)) for b in range(1, 7)]; awc = np.stack([a[0] for a in aw])
for fn, arr in (("dem_20m_exact.tif", zc), ("soil_depth_20m_exact_m.tif", hs), ("soil_texture_20m_exact.tif", tex)):
    with rasterio.open(OUT + "/" + fn, "w", driver="GTiff", dtype="float32", nodata=np.nan, width=zc.shape[1], height=zc.shape[0], count=1, crs=crs, transform=Tc) as dd: dd.write(arr.astype("float32"), 1)
np.save(OUT + "/awc_profile_bilinear.npy", awc.astype("float32")); np.savez_compressed(OUT + "/masks.npz", basin=bc, land=lc, site=np.array([si - ra, sj - ca]), z_present=znow[ra:rb, ca:cb], uplift=UPL)
CR = {"type": "name", "properties": {"name": "EPSG:5187"}}
json.dump({"type": "FeatureCollection", "name": SID, "crs": CR, "features": [{"type": "Feature", "properties": {}, "geometry": gg} for gg, v in shapes(bc.astype("uint8"), mask=bc, transform=Tc)]}, open(OUT + "/basin_exact20m.geojson", "w"))
o2, p2 = int(wi - ra), int(wj - ca)
json.dump({"type": "FeatureCollection", "name": SID + "_outlet", "crs": CR, "features": [{"type": "Feature", "properties": {"boundary": "OPEN_FREE", "row": o2, "col": p2}, "geometry": {"type": "Point", "coordinates": [Tc.c + (p2 + .5) * RES, Tc.f - (o2 + .5) * RES]}}]}, open(OUT + "/outlet_open_free_exact20m.geojson", "w"))
gj = json.load(open(YN + "/PB4STUDIO_EXACT_GRID.json")); N = int(bc.sum())
gj.update(purpose=f"{SID}: FABDEM V1-2 + GEBCO_2024 to EPSG:5187 30 m, catchment at sea level {L0:.2f} m ({KA0} ka)", shape=list(zc.shape), active_cells=N, model_resolution_m=RES, outlet_row_col=[o2, p2], crs="EPSG:5187", transform=[RES, 0.0, Tc.c, 0.0, -RES, Tc.f, 0.0, 0.0, 1.0], basin_area_ha=N * RES * RES / 1e4,
          initial_mean_elevation_m=float(zc[bc].mean()), initial_min_elevation_m=float(zc[bc].min()), initial_max_elevation_m=float(zc[bc].max()), initial_mean_soil_depth_m=float(hs[bc].mean()))
json.dump(gj, open(OUT + "/PB4STUDIO_EXACT_GRID.json", "w"), indent=1)
cz = np.load(CUBE); iy = int((float(cz["y0"]) - slat) / float(cz["dx"])); ix = int((slon - float(cz["x0"])) / float(cz["dx"])); q = cz["cube"][:, :, :, iy, ix].astype("f8")
src = list(csv.reader(open(YN + "/YONGNEUP_CHELSA_TRACE21k_ENVICLOUD_RAW_WIDE.csv")))
with open(OUT + "/CHELSA_TRACE21k_ENVICLOUD_RAW_WIDE.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(src[0])
    for i, r in enumerate(x for x in src[1:] if x):
        assert int(float(r[2])) == int(cz["time_id"][i]); w.writerow(r[:3] + [v for mth in range(12) for v in (q[0, i, mth] / 10, q[1, i, mth] / 10, int(q[2, i, mth]))])
sx = np.concatenate([(np.abs(np.diff(zc, axis=1)) / RES)[bc[:, 1:] & bc[:, :-1]], (np.abs(np.diff(zc, axis=0)) / RES)[bc[1:] & bc[:-1]]])
print(json.dumps(dict(sea_level_start=round(L0, 2), shape=list(zc.shape), cells=N, km2=round(N * 9e-4, 2), land_cells=int((bc & lc).sum()), seafloor_cells=int((bc & ~lc).sum()), outlet=[o2, p2, round(float(zs), 1)], elev=[round(float(zc[bc].min()), 1), round(float(zc[bc].max()), 1)],
    soil_m=[round(float(v), 2) for v in np.percentile(hs[bc], [0, 50, 100])], soil_filled_land=f1, texture={int(a): int(b) for a, b in zip(*np.unique(tex[bc], return_counts=True))}, tex_filled_land=t1, awc_filled_land=[a[1] for a in aw], awc_med=[round(float(np.median(a[bc])), 0) for a in awc], slope_gt07_pct=round(float(100 * (sx > .7).mean()), 2), climate_cell=[iy, ix], site_cell=[int(si - ra), int(sj - ca)], site_elev=round(float(z[si, sj]), 2)), ensure_ascii=False))
