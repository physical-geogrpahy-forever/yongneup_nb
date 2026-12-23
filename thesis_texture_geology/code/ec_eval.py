"""동해안 130108 유역 실행 결과 요약.  쓰는 법: ec_eval.summary(led 폴더, [출력 폴더 이름...], [ka...])
하도 칸 = 초기 지형 상류 면적 10 ha 이상, 사면 칸 = 그 밖. 거리 = 하도 칸까지 직선거리."""
import os, re, glob, numpy as np, rasterio, geopandas as gpd
from rasterio.features import rasterize
from scipy import ndimage as ndi

def setup(Ld):
    EC = Ld + '/ec_inputs_130108'
    with rasterio.open(EC + '/dem_20m_exact.tif') as s:
        z0 = s.read(1).astype('f8'); T = s.transform
    bas = rasterize([(g, 1) for g in gpd.read_file(EC + '/basin_exact20m.geojson').geometry], out_shape=z0.shape, transform=T, fill=0).astype(bool)
    A = np.load(Ld + '/ec_area_slope.npz')['A_ha']
    ch = bas & (A >= 10); hs = bas & (A < 10); dist = ndi.distance_transform_edt(~ch) * 30.0
    return dict(z0=z0, bas=bas, A=A, ch=ch, hs=hs, dist=dist, main=bas & (A >= 100))

def snaps(Ld, names):
    d = {}
    for nm in names:
        for f in glob.glob(Ld + '/out/' + nm + '/model_dynamic/snapshot_*ka/soil_depth_m.tif'):
            d[round(float(re.findall(r'snapshot_(\d+(?:\.\d+)?)ka', f)[0]), 3)] = os.path.dirname(f)
    return d

def rd(dd, v):
    return rasterio.open(dd + '/' + v + '.tif').read(1).astype('f8')

def row(g, S, ka):
    h = rd(S[ka], 'soil_depth_m'); z = rd(S[ka], 'elevation_m'); k0 = max(S); dz = z - rd(S[k0], 'elevation_m'); b = h <= 1e-6
    ch, hs, dist, main = g['ch'], g['hs'], g['dist'], g['main']
    return (ka, int((b & ch).sum()), int((b & hs & (dist <= 90)).sum()), int((b & hs & (dist > 90)).sum()),
            float(np.median(h[ch])), float(np.median(h[main])), float(h[g['bas']].max()), float(np.median(dz[ch])), float(np.median(dz[main])),
            float(dz[g['bas']].min()), float(dz[g['bas']].max()), float(np.median(h[hs & (dist > 90)])))

def summary(Ld, runs, kas, g=None):
    g = g or setup(Ld)
    print('칸 수: 하도 %d (그중 1 km2 이상 본류 %d), 사면 90 m 이내 %d, 사면 90 m 초과 %d' % (g['ch'].sum(), g['main'].sum(), (g['hs'] & (g['dist'] <= 90)).sum(), (g['hs'] & (g['dist'] > 90)).sum()))
    print('열: ka | 토심 0 칸: 하도, 사면 90 m 이내, 사면 90 m 초과 | 토심 중앙: 하도, 본류 | 토심 최대 | 고도 변화 중앙: 하도, 본류 | 고도 변화 최소, 최대 | 먼 사면 토심 중앙')
    for label, names in runs:
        S = snaps(Ld, names); print(label, '(저장 시점 %d개, %.1f → %.1f ka)' % (len(S), max(S), min(S)) if S else '(없음)')
        for ka in kas:
            if ka in S:
                r = row(g, S, ka); print('  %5.1f | %5d %5d %5d | %.2f %.2f | %5.1f | %+6.2f %+6.2f | %+6.1f %+5.1f | %.2f' % r)
    return g
