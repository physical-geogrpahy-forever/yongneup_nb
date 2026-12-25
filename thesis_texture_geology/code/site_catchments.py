"""고식생 지점별 유역 크기.  쓰는 법: python site_catchments.py <자료 폴더> [반경 km=15]
지점마다 dem_clip.tif 에서 지점 둘레 창을 EPSG:5187 30 m(쌍선형)로 옮기고, 와지 채움 + D8 로 상류 면적을 구한다.
바다(고도 0 이하, 빈 칸)와 창 가장자리가 출구. 내는 값: 지점 칸의 상류 면적, 지점에서 150 m, 500 m, 1 km 안의 최대 상류 면적,
지점 칸에서 물길을 따라 내려가며 만나는 상류 면적(합류 때마다), 지점이 든 표준유역 이름과 면적."""
import sys, heapq, numpy as np, rasterio, geopandas as gpd
from rasterio.warp import reproject, Resampling, transform as wt
from affine import Affine

D = sys.argv[1]; R = float(sys.argv[2]) * 1000 if len(sys.argv) > 2 else 15000.0; RES = 30.0
N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
sites = gpd.read_file(D + "/site_area.shp"); print("지점 표 열:", list(sites.columns), flush=True)
import glob
bs = [f for f in glob.glob(D + "/**/*.shp", recursive=True) if "sbsn" in f.lower() or "표준" in f]
sb = gpd.read_file(bs[0]) if bs else None
if sb is not None: print("표준유역 파일:", bs[0].split("/")[-1], "열:", list(sb.columns)[:12], flush=True)
s5 = sites.to_crs("EPSG:5187"); s4 = sites.to_crs("EPSG:4326")
src = rasterio.open(D + "/dem_clip.tif")
for i in range(len(sites)):
    name = " ".join(str(sites.iloc[i][c]) for c in sites.columns if c != "geometry")[:60]
    x, y = s5.geometry.iloc[i].x, s5.geometry.iloc[i].y; lon, lat = s4.geometry.iloc[i].x, s4.geometry.iloc[i].y
    n = int(2 * R / RES); T = Affine(RES, 0, x - R, 0, -RES, y + R)
    z = np.full((n, n), np.nan)
    reproject(rasterio.band(src, 1), z, dst_transform=T, dst_crs="EPSG:5187", resampling=Resampling.bilinear, dst_nodata=np.nan)
    sea = ~np.isfinite(z) | (z <= 0); m = ~sea; ny = nx = n
    F = np.full(z.shape, np.nan); done = np.zeros(z.shape, bool); pq = []
    edge = np.zeros(z.shape, bool); edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
    nearsea = np.zeros(z.shape, bool)
    for a, b in N8:
        sh = np.zeros(z.shape, bool); sh[max(a, 0):ny + min(a, 0), max(b, 0):nx + min(b, 0)] = sea[max(-a, 0):ny + min(-a, 0), max(-b, 0):nx + min(-b, 0)]; nearsea |= sh
    for p, q in zip(*np.where(m & (edge | nearsea))):
        F[p, q] = z[p, q]; done[p, q] = True; heapq.heappush(pq, (z[p, q], p, q))
    while pq:
        e, p0, q0 = heapq.heappop(pq)
        for a, b in N8:
            p, q = p0 + a, q0 + b
            if 0 <= p < ny and 0 <= q < nx and m[p, q] and not done[p, q]:
                done[p, q] = True; F[p, q] = max(z[p, q], e + 1e-4); heapq.heappush(pq, (F[p, q], p, q))
    Fp = np.pad(F, 1, constant_values=np.nan); best = np.zeros(z.shape); rec = -np.ones(z.shape, dtype=np.int64); ii, jj = np.indices(z.shape)
    for a, b in N8:
        nb = Fp[1 + a:1 + a + ny, 1 + b:1 + b + nx]; sl = (F - nb) / np.hypot(a, b); ok = m & np.isfinite(nb) & (sl > best)
        best[ok] = sl[ok]; rec[ok] = ((ii + a) * nx + (jj + b))[ok]
    order = np.argsort(-np.nan_to_num(F, nan=-1e9).ravel(), kind="stable"); acc = np.where(m, 1.0, 0.0).ravel(); rr = rec.ravel()
    for k in order:
        if rr[k] >= 0: acc[rr[k]] += acc[k]
    A = acc.reshape(z.shape) * RES * RES / 1e6      # km2
    ci = cj = n // 2; dist = np.hypot(ii - ci, jj - cj) * RES
    mx = [float(np.where(dist <= r, A, 0).max()) for r in (150, 500, 1000)]
    # 지점 칸에서 물길 따라 내려가기
    k = ci * nx + cj; path = []; prev = A[ci, cj]; steps = 0; filled = float(F[ci, cj] - z[ci, cj]) if m[ci, cj] else float("nan")
    while rr[k] >= 0 and steps < 20000:
        k = rr[k]; steps += 1; a_ = acc[k] * RES * RES / 1e6
        if a_ > prev * 1.5 and a_ > 0.5: path.append((round(steps * RES / 1000, 1), round(a_, 1)))
        prev = a_
    p_, q_ = divmod(k, nx); end = "바다" if nearsea[p_, q_] else ("창 가장자리" if edge[p_, q_] else "?")
    sbn = ""
    if sb is not None:
        hit = sb[sb.to_crs("EPSG:5187").contains(s5.geometry.iloc[i])]
        if len(hit): sbn = " ".join(str(hit.iloc[0][c]) for c in hit.columns if c != "geometry")[:90] + " | 면적 %.1f km2" % (hit.to_crs("EPSG:5187").area.iloc[0] / 1e6)
    print("\n[%d] %s (%.4fE %.4fN) 고도 %.0f m, 채움 깊이 %.1f m, 바다 칸 %.0f %%" % (i, name, lon, lat, z[ci, cj] if m[ci, cj] else float("nan"), filled, 100 * sea.mean()))
    print("    상류 면적 km2: 지점 칸 %.3f | 150 m 안 최대 %.2f | 500 m 안 %.2f | 1 km 안 %.2f" % (A[ci, cj], *mx))
    print("    내려가며 합류(거리 km, 상류 면적 km2): %s → 끝: %s, 끝의 상류 면적 %.1f km2, 물길 길이 %.1f km" % (path[:8], end, acc[k] * RES * RES / 1e6, steps * RES / 1000))
    print("    표준유역:", sbn, flush=True)
