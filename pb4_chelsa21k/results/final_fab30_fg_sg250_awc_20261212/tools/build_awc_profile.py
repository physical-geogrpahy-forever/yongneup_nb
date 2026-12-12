"""격자별 토양 이용 가능 수분량(6개 깊이) 배열을 만든다.

SoilGrids 2.0 수분보유 자료(Turek et al., 2023)의 wv0010(-10 kPa)과 wv1500(-1,500 kPa)
체적수분함량(10^-3 cm3/cm3 = mm/m)의 차이를 250 m Homolosine 격자에서 구하고,
모델 30 m 격자(EPSG:5187) 중심으로 쌍선형 보간한다. 초기 토심(SoilGrids250m BDRICM)을
30 m로 쌍선형 보간한 것과 같은 방식이다.

자료: maps.isric.org WCS GetCoverage, COVERAGEID=wv0010_<depth>_mean, wv1500_<depth>_mean,
      SUBSET X(11919500,11923000) Y(4253250,4255500), EPSG:152160 (2026-12-12 받음).
      토성 확인(inputs_reference/soilgrids2_texture_basin.csv)과 같은 창이다.

사용: python build_awc_profile.py <dem_20m_exact.tif> <soilgrids2_wv 폴더> <출력 .npy>
출력: (6, nrows, ncols) float32, 깊이 0-5, 5-15, 15-30, 30-60, 60-100, 100-200 cm, 단위 mm/m.
모델은 환경변수 PB4_AWC_PROFILE_NPY로 이 파일을 받는다(PACKAGE_AWC_PER_CELL.diff).
"""
import sys
import numpy as np
import rasterio
from rasterio.warp import transform as wt

DEM, WV, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
DEPTHS = ["0-5cm", "5-15cm", "15-30cm", "30-60cm", "60-100cm", "100-200cm"]

with rasterio.open(DEM) as ds:
    shp, T, crs = ds.shape, ds.transform, ds.crs
with rasterio.open(f"{WV}/wv0010_0-5cm.tif") as g:
    gcrs, gT = g.crs, g.transform

awc = np.stack([
    rasterio.open(f"{WV}/wv0010_{d}.tif").read(1).astype(float)
    - rasterio.open(f"{WV}/wv1500_{d}.tif").read(1).astype(float)
    for d in DEPTHS
])

rows, cols = np.indices(shp)
xs, ys = rasterio.transform.xy(T, rows.ravel(), cols.ravel(), offset="center")
lon, lat = wt(crs, "EPSG:4326", xs, ys)
hx, hy = wt("EPSG:4326", gcrs, lon, lat)
fc = (np.asarray(hx) - gT.c) / gT.a - 0.5   # 화소 중심을 정수 좌표로
fr = (np.asarray(hy) - gT.f) / gT.e - 0.5
c0 = np.floor(fc).astype(int)
r0 = np.floor(fr).astype(int)
if (c0.min() < 0) or (r0.min() < 0) or (c0.max() + 1 >= awc.shape[2]) or (r0.max() + 1 >= awc.shape[1]):
    raise SystemExit("30 m 격자 일부가 내려받은 창의 보간 범위를 벗어난다")
dc, dr = fc - c0, fr - r0
out = np.empty((len(DEPTHS),) + shp, dtype="float32")
for k in range(len(DEPTHS)):
    a = awc[k]
    v = (a[r0, c0] * (1 - dr) * (1 - dc) + a[r0, c0 + 1] * (1 - dr) * dc
         + a[r0 + 1, c0] * dr * (1 - dc) + a[r0 + 1, c0 + 1] * dr * dc)
    out[k] = v.reshape(shp)
np.save(OUT, out)
print("saved", OUT, out.shape)
