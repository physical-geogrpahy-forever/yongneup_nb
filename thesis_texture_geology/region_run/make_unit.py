"""region.npz 와 climate_region.npz 에서 조각 하나의 모형 입력을 만든다.  쓰는 법: python make_unit.py <자료 폴더> <모형 꾸러미 폴더> <조각 번호> <출력 폴더>
기후 묶음은 조각이 걸치는 1 km 칸만 잘라 넣는다. 유역 다각형은 행마다 이어진 칸을 사각형 하나로 적고, 되읽은 칸이 조각과 같은지 확인한다."""
import sys, json, shutil, numpy as np, rasterio
from affine import Affine
from rasterio.features import rasterize
D, PK, U, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; RES = 30.0
g = np.load(D + "/region.npz"); T = Affine(*g["transform"]); un = g["unit"]; m = un == U; R, C = np.where(m)
s = np.s_[R.min() - 1:R.max() + 2, C.min() - 1:C.max() + 2]; m = m[s]; T = T * Affine.translation(C.min() - 1, R.min() - 1); f = lambda k: g[k][s]
feats = []
for i in range(m.shape[0]):
    e = np.flatnonzero(np.diff(np.concatenate([[0], m[i].astype(int), [0]])))
    for a, b in zip(e[::2], e[1::2]):
        x0, x1, y0, y1 = T.c + a * RES + .5, T.c + b * RES - .5, T.f - i * RES - .5, T.f - (i + 1) * RES + .5
        feats.append({"type": "Feature", "properties": {}, "geometry": {"type": "Polygon", "coordinates": [[[x0, y0], [x0, y1], [x1, y1], [x1, y0], [x0, y0]]]}})
back = rasterize([(q["geometry"], 1) for q in feats], out_shape=m.shape, transform=T, fill=0, dtype="uint8").astype(bool)
assert (back == m).all(), "다각형이 조각과 다름"
CR = {"type": "name", "properties": {"name": "EPSG:5187"}}
if U < 0 or PK == "-": print("확인", U, int(m.sum())); sys.exit()
shutil.copytree(PK, OUT + "/pkg"); I = OUT + "/pkg/embedded_inputs/yongneup_exact20m"; z = f("dem"); tr = f("trunk") & m

def unpin(z, tr, m, sc=.7):   # 옆 칸보다 임계경사 x 칸 크기 넘게 높은 본류 칸은 고정하지 않고 보통 칸으로 둠(더 없을 때까지)
    q = 3; Z = np.pad(np.where(m, z.astype(float), np.inf), q, constant_values=np.inf); t = np.pad(tr, q); n0 = int(tr.sum())
    N = [(a, b, sc * RES * np.hypot(a, b)) for a in range(-q, q + 1) for b in range(-q, q + 1) if a or b]
    while True:
        e = Z.copy()
        while True:
            w = e.copy()
            for a, b, d in N: w = np.minimum(w, np.roll(e, (a, b), (0, 1)) + d)
            w[~np.isfinite(Z)] = np.inf; w[t] = Z[t]
            if np.array_equal(w, e): break
            e = w
        lo = np.minimum.reduce([np.roll(e, k, x) for k in (1, -1) for x in (0, 1)]); v = t & (np.where(t, Z, 0) - lo > sc * RES + 1e-6)
        if not v.any(): break
        t[v] = False
    t = t[q:-q, q:-q]; print("고정에서 뺀 본류 칸", n0 - int(t.sum())); return t
tr = unpin(z, tr, m)
json.dump({"type": "FeatureCollection", "name": f"u{U}", "crs": CR, "features": feats}, open(I + "/basin_exact20m.geojson", "w"))
from scipy.ndimage import label, binary_erosion
edge = m & ~binary_erosion(m, np.ones((3, 3)))   # 출구는 유역 가장자리 칸이어야 함
lab, nc = label(m, np.ones((3, 3))); pts = []   # 떨어진 덩어리마다 가장 낮은 본류 칸을 출구로
for q in range(1, nc + 1):
    k = np.where(tr & edge & (lab == q), z, np.inf); a, b = np.unravel_index(k.argmin(), k.shape); assert np.isfinite(k[a, b]), "본류 칸이 없는 덩어리"; pts.append((int(a), int(b), float(k[a, b])))
oi, oj, _ = min(pts, key=lambda q: q[2])
json.dump({"type": "FeatureCollection", "name": "outlet", "crs": CR, "features": [{"type": "Feature", "properties": {"boundary": "OPEN_FREE", "row": a, "col": b}, "geometry": {"type": "Point", "coordinates": [T.c + (b + .5) * RES, T.f - (a + .5) * RES]}} for a, b, _ in pts]}, open(I + "/outlet_open_free_exact20m.geojson", "w"))
for n, a in (("dem_20m_exact.tif", z), ("soil_depth_20m_exact_m.tif", f("depth")), ("soil_texture_20m_exact.tif", f("texture"))):
    with rasterio.open(I + "/" + n, "w", driver="GTiff", dtype="float32", nodata=np.nan, width=m.shape[1], height=m.shape[0], count=1, crs="EPSG:5187", transform=T) as d: d.write(a.astype("float32"), 1)
h = f("depth"); J = json.load(open(I + "/PB4STUDIO_EXACT_GRID.json"))
J.update(purpose=f"region unit {U}", shape=list(m.shape), active_cells=int(m.sum()), outlet_row_col=[int(oi), int(oj)], transform=[RES, 0.0, T.c, 0.0, -RES, T.f, 0.0, 0.0, 1.0], basin_area_ha=float(m.sum() * .09),
         initial_mean_elevation_m=float(z[m].mean()), initial_min_elevation_m=float(z[m].min()), initial_max_elevation_m=float(z[m].max()), initial_mean_soil_depth_m=float(h[m].mean()))
json.dump(J, open(I + "/PB4STUDIO_EXACT_GRID.json", "w"), indent=1)
np.save(OUT + "/awc.npy", g["awc"][(slice(None),) + s].astype("float32")); np.savez(OUT + "/trunk.npz", trunk=tr, rate_m_per_kyr=f("rate").astype("float64"))
c = np.load(D + "/climate_region.npz"); iy, ix = f("iy") - int(c["row0"]), f("ix") - int(c["col0"]); a0, a1, b0, b1 = iy[m].min(), iy[m].max() + 1, ix[m].min(), ix[m].max() + 1
np.savez(OUT + "/clim.npz", cube=c["cube"][..., a0:a1, b0:b1], vars=c["vars"], time_id=c["time_id"]); np.save(OUT + "/ci.npy", np.stack([np.clip(iy - a0, 0, a1 - a0 - 1), np.clip(ix - b0, 0, b1 - b0 - 1)]))
print("조각", U, "칸", int(m.sum()), "창", m.shape, "평균 위도 %.3f" % f("lat")[m].mean(), "기후 칸", a1 - a0, b1 - b0)
