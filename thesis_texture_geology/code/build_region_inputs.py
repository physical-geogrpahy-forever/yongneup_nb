"""표준유역 하나의 30 m 모델 입력을 만든다 (용늪 입력과 같은 절차: results/final_fab30_20261113/tools/build_fabdem_basin_grid.py).

사용: python build_region_inputs.py <자료 폴더> <용늪 입력 폴더(embedded_inputs/yongneup_exact20m)> <출력 폴더> <표준유역 코드> <기후 묶음 npz>
  - 고도: FABDEM V1-2 타일을 EPSG:5187, 30 m 로 쌍선형 보간. 격자는 용늪 격자 원점에 맞춤.
  - 유역: 와지를 채운 지형의 D8 흐름. 출구 = 표준유역 다각형 안에서 기여면적이 가장 큰 칸.
  - 토심: SoilGrids250m 2017-03 BDRICM_M_250m_ll.tif (cm) 를 쌍선형 보간, m.
  - 토성: 자료 폴더 BIOME4_Texture_250m.tif 최근린. 유효수분: AWC_Profile_250m.tif 6밴드 쌍선형.
  - 기후 색인: 칸 중심이 들어가는 1 km 기후 격자의 행, 열.
"""
import sys, os, json, glob, heapq, time
import numpy as np, rasterio, geopandas as gpd
from rasterio.warp import reproject, Resampling, transform as wt
from rasterio.merge import merge
from rasterio.features import shapes, rasterize
from affine import Affine

DATA, YN, OUT, CODE, CUBE = sys.argv[1:6]
RES, MARGIN = 30.0, 1500.0
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
with rasterio.open(YN + "/dem_20m_exact.tif") as s:
    T0, crs = s.transform, s.crs
g = gpd.read_file(DATA + "/mgnl_sbsn_bsn/mgnl_sbsn_bsn.shp")
poly = g[g.stdbsncd.astype(str) == CODE].to_crs(crs)
assert len(poly) == 1, len(poly)
xmin, ymin, xmax, ymax = poly.total_bounds
c0 = int(np.floor((xmin - MARGIN - T0.c) / RES)); c1 = int(np.ceil((xmax + MARGIN - T0.c) / RES))
r0 = int(np.floor((T0.f - (ymax + MARGIN)) / RES)); r1 = int(np.ceil((T0.f - (ymin - MARGIN)) / RES))
W, H = c1 - c0, r1 - r0
T = Affine(RES, 0, T0.c + c0 * RES, 0, -RES, T0.f - r0 * RES)

# 1. 고도
lon, lat = wt(crs, "EPSG:4326", [T.c, T.c + W * RES, T.c, T.c + W * RES], [T.f, T.f, T.f - H * RES, T.f - H * RES])
tiles = []
for la in range(int(np.floor(min(lat))), int(np.floor(max(lat))) + 1):
    for lo in range(int(np.floor(min(lon))), int(np.floor(max(lon))) + 1):
        tiles += glob.glob(f"{DATA}/N*_FABDEM_V1-2/N{la:02d}E{lo:03d}_FABDEM_V1-2.tif")
assert tiles, "FABDEM 타일 없음"
srcs = [rasterio.open(f) for f in tiles]
mos, mT = merge(srcs, bounds=(min(lon) - 0.01, min(lat) - 0.01, max(lon) + 0.01, max(lat) + 0.01))
z = np.full((H, W), np.nan)
reproject(mos[0].astype("float64"), z, src_transform=mT, src_crs=srcs[0].crs, dst_transform=T, dst_crs=crs,
          resampling=Resampling.bilinear, src_nodata=srcs[0].nodata, dst_nodata=np.nan)
print("고도 격자", z.shape, "타일", [os.path.basename(f) for f in tiles], "빈 칸", int(np.isnan(z).sum()), "%.0f초" % (time.time() - t0), flush=True)

# 2. 와지 채움 + D8 (용늪과 같은 방식)
m = np.isfinite(z); ny, nx = z.shape
N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
F = np.full(z.shape, np.nan); done = np.zeros(z.shape, bool); pq = []
edge = np.zeros(z.shape, bool); edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
pad = np.pad(m, 1, constant_values=False)
for a, b in N8:
    edge |= ~pad[1 + a:1 + a + ny, 1 + b:1 + b + nx]
for i, j in zip(*np.where(m & edge)):
    F[i, j] = z[i, j]; done[i, j] = True; heapq.heappush(pq, (z[i, j], int(i), int(j)))
while pq:
    e, i, j = heapq.heappop(pq)
    for a, b in N8:
        p, q = i + a, j + b
        if 0 <= p < ny and 0 <= q < nx and m[p, q] and not done[p, q]:
            done[p, q] = True; F[p, q] = max(z[p, q], e + 1e-4); heapq.heappush(pq, (F[p, q], p, q))
Fp = np.pad(F, 1, constant_values=np.nan)
best = np.zeros(z.shape); rec = -np.ones(z.shape, dtype=np.int64)
ii, jj = np.indices(z.shape)
for a, b in N8:   # 원본과 같은 순서, 엄격히 더 큰 경사만 교체
    nb = Fp[1 + a:1 + a + ny, 1 + b:1 + b + nx]
    sl = (F - nb) / np.hypot(a, b)
    ok = m & np.isfinite(nb) & (sl > best)
    best[ok] = sl[ok]; rec[ok] = ((ii + a) * nx + (jj + b))[ok]
order = np.argsort(-np.nan_to_num(F, nan=-1e9).ravel(), kind="stable"); acc = np.where(m, 1.0, 0.0).ravel(); rr = rec.ravel()
for k in order:
    if rr[k] >= 0: acc[rr[k]] += acc[k]
acc = acc.reshape(z.shape)
inside = rasterize([(poly.geometry.iloc[0], 1)], out_shape=z.shape, transform=T, fill=0).astype(bool)
k = int(np.argmax(np.where(inside, acc, -1))); oi, oj = divmod(k, nx)
# 유역
ups_n = np.bincount(rr[rr >= 0], minlength=ny * nx); start = np.concatenate([[0], np.cumsum(ups_n)]); fill = start[:-1].copy()
ups = np.empty(int(ups_n.sum()), dtype=np.int64)
for c in np.flatnonzero(rr >= 0):
    ups[fill[rr[c]]] = c; fill[rr[c]] += 1
basin = np.zeros(ny * nx, bool); basin[k] = True; st = [k]
while st:
    c = st.pop()
    for u in ups[start[c]:start[c + 1]]:
        if not basin[u]: basin[u] = True; st.append(int(u))
basin = basin.reshape(z.shape)
nb_, ni_ = int(basin.sum()), int(inside.sum())
touch = bool(basin[0, :].any() or basin[-1, :].any() or basin[:, 0].any() or basin[:, -1].any())
print("유역 칸 %d (%.1f km2), 표준유역 다각형 칸 %d (%.1f km2), 겹침: 다각형의 %.1f %%, 유역 중 다각형 밖 %.1f %%, 창 가장자리에 닿음 %s, %.0f초"
      % (nb_, nb_ * RES * RES / 1e6, ni_, ni_ * RES * RES / 1e6, 100 * (basin & inside).sum() / ni_, 100 * (basin & ~inside).sum() / nb_, touch, time.time() - t0), flush=True)

rows = np.where(basin.any(1))[0]; cols = np.where(basin.any(0))[0]
ra, rb, ca, cb = max(rows.min() - 1, 0), min(rows.max() + 2, ny), max(cols.min() - 1, 0), min(cols.max() + 2, nx)
zc = z[ra:rb, ca:cb]; bc = basin[ra:rb, ca:cb]; Tc = Affine(RES, 0, T.c + ca * RES, 0, -RES, T.f - ra * RES)
p = dict(driver="GTiff", dtype="float32", nodata=np.nan, width=zc.shape[1], height=zc.shape[0], count=1, crs=crs, transform=Tc)
_ri, _ci = np.indices(zc.shape)
xs, ys = rasterio.transform.xy(Tc, _ri.ravel(), _ci.ravel(), offset="center")
xs = np.asarray(xs).ravel(); ys = np.asarray(ys).ravel()
lo, la = wt(crs, "EPSG:4326", xs, ys); lo = np.asarray(lo); la = np.asarray(la)

# 3. 토심 (SoilGrids250m 2017-03, cm)
GENV = dict(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", GDAL_HTTP_TIMEOUT="120")
if os.environ.get("https_proxy"): GENV["GDAL_HTTP_PROXY"] = os.environ["https_proxy"]
URL = "https://files.isric.org/soilgrids/former/2017-03-10/data/BDRICM_M_250m_ll.tif"
with rasterio.Env(**GENV):
    with rasterio.open("/vsicurl/" + URL) as s:
        w = rasterio.windows.from_bounds(lo.min() - 0.01, la.min() - 0.01, lo.max() + 0.01, la.max() + 0.01, transform=s.transform).round_offsets().round_lengths()
        bd = s.read(1, window=w); bT = s.window_transform(w); bnod = s.nodata; bcrs = s.crs
with rasterio.open(OUT + "/BDRICM_M_250m_ll_window.tif", "w", driver="GTiff", dtype=bd.dtype, count=1, width=bd.shape[1], height=bd.shape[0], crs=bcrs, transform=bT, nodata=bnod) as d:
    d.write(bd, 1)
hs = np.full(zc.shape, np.nan)
reproject(bd.astype("float64"), hs, src_transform=bT, src_crs=bcrs, dst_transform=Tc, dst_crs=crs, resampling=Resampling.bilinear, src_nodata=bnod, dst_nodata=np.nan)
hs = hs / 100.0
print("토심 창", bd.shape, "값 범위 cm", int(bd.min()), int(bd.max()), "nodata", bnod, "| 유역 안 토심 m %.2f~%.2f 중앙 %.2f, 빈 칸 %d"
      % (np.nanmin(hs[bc]), np.nanmax(hs[bc]), np.nanmedian(hs[bc]), int(np.isnan(hs[bc]).sum())), flush=True)

# 4. 토성, 유효수분
with rasterio.open(DATA + "/BIOME4_Texture_250m.tif") as s:
    tex = np.full(zc.shape, np.nan)
    reproject(rasterio.band(s, 1), tex, dst_transform=Tc, dst_crs=crs, resampling=Resampling.nearest, src_nodata=s.nodata, dst_nodata=np.nan)
u, n = np.unique(tex[bc][np.isfinite(tex[bc])], return_counts=True)
print("토성 등급별 칸 수", dict(zip(u.tolist(), n.tolist())), "빈 칸", int(np.isnan(tex[bc]).sum()), flush=True)
with rasterio.open(DATA + "/AWC_Profile_250m.tif") as s:
    awc = np.full((s.count,) + zc.shape, np.nan, dtype="float64")
    for b in range(s.count):
        reproject(rasterio.band(s, b + 1), awc[b], dst_transform=Tc, dst_crs=crs, resampling=Resampling.bilinear, src_nodata=s.nodata, dst_nodata=np.nan)
print("유효수분 깊이별 유역 중앙값", [round(float(np.nanmedian(a[bc])), 1) for a in awc], "빈 칸", int(np.isnan(awc[:, bc]).sum()), flush=True)

# 5. 기후 색인
cz = np.load(CUBE); x0, y0, dxy = float(cz["x0"]), float(cz["y0"]), float(cz["dx"]); cshape = cz["cube"].shape[-2:]
iy = np.floor((y0 - la) / dxy).astype("int64").reshape(zc.shape); ix = np.floor((lo - x0) / dxy).astype("int64").reshape(zc.shape)
assert iy.min() >= 0 and ix.min() >= 0 and iy.max() < cshape[0] and ix.max() < cshape[1]
np.save(OUT + "/climate_index.npy", np.stack([iy, ix]))
print("기후 격자 칸 수(유역이 걸치는 1 km 칸)", len(set(zip(iy[bc].tolist(), ix[bc].tolist()))), flush=True)

# 6. 쓰기
for fn, arr in [("dem_20m_exact.tif", zc), ("soil_depth_20m_exact_m.tif", hs), ("soil_texture_20m_exact.tif", tex)]:
    with rasterio.open(os.path.join(OUT, fn), "w", **p) as d: d.write(arr.astype("float32"), 1)
np.save(OUT + "/awc_profile.npy", awc.astype("float32"))
name = "basin_" + CODE
geoms = [gg for gg, v in shapes(bc.astype("uint8"), mask=bc, transform=Tc) if v == 1]
json.dump({"type": "FeatureCollection", "name": name, "crs": {"type": "name", "properties": {"name": "EPSG:5187"}},
           "features": [{"type": "Feature", "properties": {}, "geometry": gg} for gg in geoms]}, open(OUT + "/basin_exact20m.geojson", "w"))
oi2, oj2 = oi - ra, oj - ca; x, y = rasterio.transform.xy(Tc, oi2, oj2)
json.dump({"type": "FeatureCollection", "name": name + "_outlet", "crs": {"type": "name", "properties": {"name": "EPSG:5187"}},
           "features": [{"type": "Feature", "properties": {"boundary": "OPEN_FREE", "row": int(oi2), "col": int(oj2)},
                         "geometry": {"type": "Point", "coordinates": [float(x), float(y)]}}]}, open(OUT + "/outlet_open_free_exact20m.geojson", "w"))
gj = json.load(open(YN + "/PB4STUDIO_EXACT_GRID.json"))
gj.update(purpose=f"standard basin {CODE}: FABDEM V1-2 to EPSG:5187 30 m (bilinear), D8 catchment of the largest-accumulation cell inside the basin polygon",
          shape=list(zc.shape), active_cells=nb_, model_resolution_m=RES, outlet_row_col=[int(oi2), int(oj2)], crs="EPSG:5187",
          transform=[RES, 0.0, Tc.c, 0.0, -RES, Tc.f, 0.0, 0.0, 1.0], basin_area_ha=nb_ * RES * RES / 1e4,
          initial_mean_elevation_m=float(np.nanmean(zc[bc])), initial_min_elevation_m=float(np.nanmin(zc[bc])), initial_max_elevation_m=float(np.nanmax(zc[bc])),
          initial_mean_soil_depth_m=float(np.nanmean(hs[bc])))
json.dump(gj, open(OUT + "/PB4STUDIO_EXACT_GRID.json", "w"), indent=1)
sx = np.abs(np.diff(zc, axis=1))[bc[:, 1:] & bc[:, :-1]] / RES; sy = np.abs(np.diff(zc, axis=0))[bc[1:, :] & bc[:-1, :]] / RES
print(json.dumps(dict(shape=list(zc.shape), active_cells=nb_, outlet_row_col=[int(oi2), int(oj2)], outlet_elev=float(zc[oi2, oj2]),
                      elev=[float(np.nanmin(zc[bc])), float(np.nanmax(zc[bc]))], max_adjacent_slope=float(max(sx.max(), sy.max())),
                      slope_gt_0p7_pct=float(100 * (np.concatenate([sx, sy]) > 0.7).mean()), seconds=round(time.time() - t0))), flush=True)
