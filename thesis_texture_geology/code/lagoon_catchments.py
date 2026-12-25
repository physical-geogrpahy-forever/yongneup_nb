"""석호 지점의 석호 전체 유역.  쓰는 법: python lagoon_catchments.py <자료 폴더> <site_id,site_id,...> [반경 km=10]
수면 = 지점 칸과 이어진(8방향) 고도 thr m 이하 칸(빈 칸 제외), 지점에서 cap km 안. 수면과 바다(빈 칸, 수면 밖의 0 이하 칸)와 창 가장자리를 출구로
와지 채움 + D8 을 하고, 물길 끝이 수면에 닿는 칸을 석호 유역으로 센다."""
import sys, heapq, numpy as np, rasterio, geopandas as gpd
from rasterio.warp import reproject, Resampling
from scipy import ndimage as ndi
from affine import Affine

D = sys.argv[1]; IDS = sys.argv[2].split(","); R = float(sys.argv[3]) * 1000 if len(sys.argv) > 3 else 10000.0; RES = 30.0
N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
sites = gpd.read_file(D + "/site_area.shp"); s5 = sites.to_crs("EPSG:5187"); src = rasterio.open(D + "/dem_clip.tif")
for i in range(len(sites)):
    if str(sites.iloc[i]["site_id"]) not in IDS: continue
    x, y = s5.geometry.iloc[i].x, s5.geometry.iloc[i].y; n = int(2 * R / RES); T = Affine(RES, 0, x - R, 0, -RES, y + R)
    z = np.full((n, n), np.nan)
    reproject(rasterio.band(src, 1), z, dst_transform=T, dst_crs="EPSG:5187", resampling=Resampling.bilinear, dst_nodata=np.nan)
    ny = nx = n; ii, jj = np.indices(z.shape); ci = cj = n // 2; dist = np.hypot(ii - ci, jj - cj) * RES
    print("\n%s %s: 창 %d × %d, 빈 칸 %.0f %%, 0 이하 칸 %.0f %%, 0~0.5 m 칸 %.1f %%, 지점 고도 %.2f m" % (sites.iloc[i]["site_id"], sites.iloc[i]["site_name"], n, n, 100 * np.isnan(z).mean(), 100 * (z <= 0).mean(), 100 * ((z > 0) & (z <= 0.5)).mean(), z[ci, cj]), flush=True)
    for thr, cap in ((0.0, 1500), (0.5, 1500), (0.5, 2500), (1.0, 2500)):
        low = np.isfinite(z) & (z <= thr) & (dist <= cap); lab, _ = ndi.label(low, structure=np.ones((3, 3)))
        if lab[ci, cj] == 0:
            # 지점 칸이 수면이 아니면 150 m 안의 가장 가까운 수면 칸에서 시작
            cand = np.where(low & (dist <= 150));
            if len(cand[0]) == 0: print("  수면 기준 %.1f m, 범위 %.1f km: 지점 150 m 안에 수면 칸 없음" % (thr, cap / 1000)); continue
            j0 = np.argmin(dist[cand]); l0 = lab[cand[0][j0], cand[1][j0]]
        else: l0 = lab[ci, cj]
        lake = lab == l0; touchcap = bool((lake & (dist > cap - 60)).any())
        sea = (~np.isfinite(z) | (z <= 0)) & ~lake; out = sea | lake; m = ~out
        F = np.full(z.shape, np.nan); done = np.zeros(z.shape, bool); pq = []
        edge = np.zeros(z.shape, bool); edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
        nl = ndi.binary_dilation(lake, structure=np.ones((3, 3))) & m; ns = ndi.binary_dilation(sea, structure=np.ones((3, 3))) & m
        for p, q in zip(*np.where(m & (edge | nl | ns))):
            F[p, q] = z[p, q]; done[p, q] = True; heapq.heappush(pq, (z[p, q], p, q))
        while pq:
            e, p0, q0 = heapq.heappop(pq)
            for a, b in N8:
                p, q = p0 + a, q0 + b
                if 0 <= p < ny and 0 <= q < nx and m[p, q] and not done[p, q]:
                    done[p, q] = True; F[p, q] = max(z[p, q], e + 1e-4); heapq.heappush(pq, (F[p, q], p, q))
        Fp = np.pad(F, 1, constant_values=np.nan); best = np.zeros(z.shape); rec = -np.ones(z.shape, dtype=np.int64)
        for a, b in N8:
            nb = Fp[1 + a:1 + a + ny, 1 + b:1 + b + nx]; sl = (F - nb) / np.hypot(a, b); ok = m & np.isfinite(nb) & (sl > best)
            best[ok] = sl[ok]; rec[ok] = ((ii + a) * nx + (jj + b))[ok]
        order = np.argsort(-np.nan_to_num(F, nan=-1e9).ravel(), kind="stable"); acc = np.where(m, 1.0, 0.0).ravel(); rr = rec.ravel(); term = np.arange(ny * nx)
        for k in order:
            if rr[k] >= 0: acc[rr[k]] += acc[k]
        for k in order[::-1]:          # 낮은 칸부터: 끝 칸 물려받기
            if rr[k] >= 0: term[k] = term[rr[k]]
        tl = nl.ravel()[term] & m.ravel(); cat = tl.reshape(z.shape)
        # 수면에 닿는 끝 칸이 바다에도 닿으면 수면 쪽으로 셈(nl 우선)
        A = acc.reshape(z.shape) * RES * RES / 1e6; inflow = np.sort(A[nl])[::-1][:4]
        zc = z[cat]; edgehit = bool((cat & edge).any())
        print("  수면 기준 %.1f m, 범위 %.1f km: 수면 %.2f km2%s | 석호 유역(수면 제외) %.1f km2, 고도 %.0f~%.0f m (중앙 %.0f), 경사 0.7 넘는 이웃 쌍은 미계산 | 유입 하천 상류 면적 큰 순 km2 %s | 유역이 창 가장자리에 닿음 %s"
              % (thr, cap / 1000, lake.sum() * RES * RES / 1e6, " (범위 끝에 닿음: 바다로 샜을 수 있음)" if touchcap else "", cat.sum() * RES * RES / 1e6, zc.min() if cat.any() else float("nan"), zc.max() if cat.any() else float("nan"), np.median(zc) if cat.any() else float("nan"), np.round(inflow, 2).tolist(), edgehit), flush=True)
