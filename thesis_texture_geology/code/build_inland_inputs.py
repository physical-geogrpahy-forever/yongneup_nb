"""내륙 지점 소유역의 30 m 입력. 쓰는 법: python build_inland_inputs.py <자료 폴더> <용늪 입력 폴더> <기후 pkl> <구름 json> <출력 폴더> <이름> <경도> <위도>
용늪 논문 절차: FABDEM V1-2 -> EPSG:5187 30 m 쌍선형, 와지 채움 + D8, 유역 출구 = 지점에서 흘러나간 물길이 처음으로 다른 하천(상류면적 0.1 km2 이상)과 만나는 칸 바로 아래 칸,
초기 토심 = BDRICM(SoilGrids250m 2017) 쌍선형, 토성 최근린, 유효수분 6층 쌍선형, 기후 = 지점이 들어가는 CHELSA-TraCE21k 칸 하나, 구름 = Beyer 외 2020 의 가장 가까운 칸."""
import sys, os, json, glob, math, heapq, csv, pickle, collections
import numpy as np, rasterio
from rasterio.merge import merge
from rasterio.warp import reproject, Resampling, transform as wt
from rasterio.features import shapes
from affine import Affine
DATA, YN, CLIM, CLOUD, OUT, NAME = sys.argv[1:7]; lon, lat = map(float, sys.argv[7:9]); os.makedirs(OUT, exist_ok=True)
RES, R = 30.0, 4500.0; N8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
with rasterio.open(YN + "/dem_20m_exact.tif") as s: T0, crs = s.transform, s.crs
x, y = [v[0] for v in wt("EPSG:4326", crs, [lon], [lat])]; n = int(2 * R / RES)
T = Affine(RES, 0, T0.c + math.floor((x - R - T0.c) / RES) * RES, 0, -RES, T0.f - math.floor((T0.f - (y + R)) / RES) * RES); si, sj = int((T.f - y) / RES), int((x - T.c) / RES)
lo, la = wt(crs, "EPSG:4326", [T.c, T.c + n * RES] * 2, [T.f, T.f, T.f - n * RES, T.f - n * RES])
fs = [f for a in range(int(min(la) - .02), int(max(la) + .02) + 1) for o in range(int(min(lo) - .02), int(max(lo) + .02) + 1) for f in glob.glob(f"{DATA}/N*_FABDEM_V1-2/N{a:02d}E{o:03d}_FABDEM_V1-2.tif")]
ss = [rasterio.open(f) for f in fs]; t = ss[0].transform; sn = lambda v, o, d, f: o + f((v - o) / d) * d   # 자르는 범위를 화소 경계에 맞춤(안 맞추면 최대 반 화소 밀림)
m, mT = merge(ss, bounds=(sn(min(lo) - .01, t.c, t.a, math.floor), sn(min(la) - .01, t.f, -t.e, math.floor), sn(max(lo) + .01, t.c, t.a, math.ceil), sn(max(la) + .01, t.f, -t.e, math.ceil)))
z = np.full((n, n), np.nan); reproject(m[0].astype("f8"), z, src_transform=mT, src_crs=ss[0].crs, dst_transform=T, dst_crs=crs, resampling=Resampling.bilinear, src_nodata=ss[0].nodata, dst_nodata=np.nan); assert np.isfinite(z).all()
F = np.full(z.shape, np.nan); pq = []
for i in range(n):
    for j in range(n):
        if i in (0, n - 1) or j in (0, n - 1): F[i, j] = z[i, j]; heapq.heappush(pq, (z[i, j], i, j))
while pq:
    e, i, j = heapq.heappop(pq)
    for a, b in N8:
        p, q = i + a, j + b
        if 0 <= p < n and 0 <= q < n and np.isnan(F[p, q]): F[p, q] = max(z[p, q], e + 1e-4); heapq.heappush(pq, (F[p, q], p, q))
rec = -np.ones(n * n, int); don = collections.defaultdict(list)
for i in range(1, n - 1):
    for j in range(1, n - 1):
        s_, p, q = max(((F[i, j] - F[i + a, j + b]) / math.hypot(a, b), i + a, j + b) for a, b in N8)
        if s_ > 0: rec[i * n + j] = p * n + q; don[p * n + q].append(i * n + j)
A = np.ones(n * n)
for k in np.argsort(-F.ravel(), kind="stable"):
    if rec[k] >= 0: A[rec[k]] += A[k]
A *= RES * RES / 1e6; k = si * n + sj; prev = -1
while not (prev >= 0 and A[prev] >= .1 and any(q != prev and A[q] >= .1 for q in don[k])): prev, k = k, int(rec[k])
conf = k; k = int(rec[k]); bas = np.zeros(n * n, bool); st = [k]
while st: q = st.pop(); bas[q] = True; st += don[q]
bas = bas.reshape(z.shape); assert not (bas[0].any() or bas[-1].any() or bas[:, 0].any() or bas[:, -1].any()); assert bas[si, sj]
rw = np.where(bas.any(1))[0]; cw = np.where(bas.any(0))[0]; ra, rb, ca, cb = rw.min() - 1, rw.max() + 2, cw.min() - 1, cw.max() + 2
zc, bc = z[ra:rb, ca:cb], bas[ra:rb, ca:cb]; Tc = Affine(RES, 0, T.c + ca * RES, 0, -RES, T.f - ra * RES); o = (k // n - ra, k % n - ca); up = (conf // n, conf % n); S0 = (z[up] - z.ravel()[k]) / (RES * math.hypot(up[0] - k // n, up[1] - k % n))
bdf = OUT + "/BDRICM_M_250m_ll_window.tif"; l2, a2 = wt("EPSG:4326", "EPSG:4326", [lon], [lat])
if not os.path.exists(bdf):
    env = dict(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", GDAL_HTTP_TIMEOUT="60")
    if os.environ.get("https_proxy"): env["GDAL_HTTP_PROXY"] = os.environ["https_proxy"]
    with rasterio.Env(**env), rasterio.open("/vsicurl/https://files.isric.org/soilgrids/former/2017-03-10/data/BDRICM_M_250m_ll.tif") as s:
        w = rasterio.windows.from_bounds(lon - .03, lat - .03, lon + .03, lat + .03, transform=s.transform).round_offsets().round_lengths(); bd = s.read(1, window=w)
        pr = dict(driver="GTiff", dtype=bd.dtype, count=1, width=bd.shape[1], height=bd.shape[0], crs=s.crs, transform=s.window_transform(w), nodata=s.nodata)
    with rasterio.open(bdf, "w", **pr) as d: d.write(bd, 1)
def rp(path, band, how):
    q = np.full(zc.shape, np.nan)
    with rasterio.open(path) as s: reproject(s.read(band).astype("f8"), q, src_transform=s.transform, src_crs=s.crs, dst_transform=Tc, dst_crs=crs, resampling=how, src_nodata=s.nodata, dst_nodata=np.nan)
    return q
hs = rp(bdf, 1, Resampling.bilinear) / 100; tex = rp(DATA + "/BIOME4_Texture_250m.tif", 1, Resampling.nearest); awc = np.stack([rp(DATA + "/AWC_Profile_250m.tif", b, Resampling.bilinear) for b in range(1, 7)])
miss = dict(soil=int(np.isnan(hs[bc]).sum()), texture=int(np.isnan(tex[bc]).sum()), awc=int(np.isnan(awc[:, bc]).sum()))
for fn, arr in (("dem_20m_exact.tif", zc), ("soil_depth_20m_exact_m.tif", hs), ("soil_texture_20m_exact.tif", tex)):
    with rasterio.open(OUT + "/" + fn, "w", driver="GTiff", dtype="float32", nodata=np.nan, width=zc.shape[1], height=zc.shape[0], count=1, crs=crs, transform=Tc) as d: d.write(arr.astype("float32"), 1)
np.save(OUT + "/awc_profile_bilinear.npy", awc.astype("float32")); np.savez_compressed(OUT + "/masks.npz", basin=bc, site=np.array([si - ra, sj - ca]), outlet=np.array(o))
C = {"type": "name", "properties": {"name": "EPSG:5187"}}
json.dump({"type": "FeatureCollection", "name": "basin", "crs": C, "features": [{"type": "Feature", "properties": {}, "geometry": g} for g, v in shapes(bc.astype("uint8"), mask=bc, transform=Tc, connectivity=8)]}, open(OUT + "/basin_exact20m.geojson", "w"))
json.dump({"type": "FeatureCollection", "name": "outlet", "crs": C, "features": [{"type": "Feature", "properties": {"boundary": "OPEN_FREE", "row": int(o[0]), "col": int(o[1])}, "geometry": {"type": "Point", "coordinates": [Tc.c + (o[1] + .5) * RES, Tc.f - (o[0] + .5) * RES]}}]}, open(OUT + "/outlet_open_free_exact20m.geojson", "w"))
g = json.load(open(YN + "/PB4STUDIO_EXACT_GRID.json")); N = int(bc.sum())
g.update(purpose=f"{NAME}: FABDEM V1-2 to EPSG:5187 30 m; D8 catchment just below the first confluence", shape=list(zc.shape), active_cells=N, outlet_row_col=[int(v) for v in o], transform=[RES, 0.0, Tc.c, 0.0, -RES, Tc.f, 0.0, 0.0, 1.0], basin_area_ha=N * .09,
         initial_mean_elevation_m=float(zc[bc].mean()), initial_min_elevation_m=float(zc[bc].min()), initial_max_elevation_m=float(zc[bc].max()), initial_mean_soil_depth_m=float(np.nanmean(hs[bc]))); json.dump(g, open(OUT + "/PB4STUDIO_EXACT_GRID.json", "w"), indent=1)
G = pickle.load(open(CLIM, "rb")); ix = list(json.load(open(os.path.dirname(CLIM) + "/sites.json"))).index(NAME); src = list(csv.reader(open(YN + "/YONGNEUP_CHELSA_TRACE21k_ENVICLOUD_RAW_WIDE.csv")))
with open(OUT + "/YONGNEUP_CHELSA_TRACE21k_ENVICLOUD_RAW_WIDE.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(src[0])
    for r in (q for q in src[1:] if q): t_ = int(float(r[2])); w.writerow(r[:3] + [v for mo in range(1, 13) for v in (G["tasmin", mo, t_][ix] / 10, G["tasmax", mo, t_][ix] / 10, G["pr", mo, t_][ix])])
with open(OUT + "/AUX_BEYER_CLOUD_0_21KA.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["ka_bp", "month", "cloud_pct"])
    for i, row in enumerate(json.load(open(CLOUD))[NAME]):
        for mo, v in enumerate(row): w.writerow([float(21 - i), mo + 1, v])
print(json.dumps(dict(name=NAME, cells=N, km2=round(N * 9e-4, 3), confluence_km2=[round(float(A[prev]), 3), round(float(A[conf]), 3)], elev=[round(float(zc[bc].min()), 1), round(float(zc[bc].max()), 1)], site_elev=round(float(z[si, sj]), 1), outlet_gradient=round(float(S0), 5), soil_m=[round(float(v), 2) for v in np.nanpercentile(hs[bc], [0, 50, 100])], texture={int(a): int(b) for a, b in zip(*np.unique(tex[bc], return_counts=True))}, missing=miss), ensure_ascii=False))
