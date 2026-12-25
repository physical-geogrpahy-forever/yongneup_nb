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


def final_table(Ld, runs, g=None, ka=0.0):
    """ka 시점의 요약: 토심 0 칸 수, 하도의 사면에 대한 하강 속도(m/kyr), 식생 없는 칸."""
    g = g or setup(Ld); A = g['A']; ch, hs, dist, bas = g['ch'], g['hs'], g['dist'], g['bas']
    cls = [('10~100 ha', bas & (A >= 10) & (A < 100)), ('1~10 km2', bas & (A >= 100) & (A < 1000)), ('10 km2 이상', bas & (A >= 1000))]
    far = hs & (dist > 90)
    print('열: 토심 0 칸(하도 / 사면 90 m 이내 / 사면 90 m 초과 / 유역 전체 %%) | 하도의 먼 사면에 대한 하강 속도 m/kyr (%s) | 본류(1 km2 이상) 토심 중앙, 토심 0 %% | 토심 5 m 넘는 칸 | 식생 유형 칸 수' % ', '.join(n for n, _ in cls))
    out = {}
    for label, names in runs:
        S = snaps(Ld, names)
        if ka not in S:
            print('%-22s %.1f ka 없음 (최신 %.1f ka)' % (label, ka, min(S) if S else float('nan'))); continue
        k0 = max(S); h = rd(S[ka], 'soil_depth_m'); dz = rd(S[ka], 'elevation_m') - rd(S[k0], 'elevation_m'); b = h <= 1e-6; p = rd(S[ka], 'optpft').astype(int)
        ref = float(np.median(dz[far])); T = k0 - ka
        inc = [-(float(np.median(dz[c])) - ref) / T for _, c in cls]
        u, n = np.unique(p[bas], return_counts=True)
        print('%-22s %4d / %4d / %4d / %4.1f %% | %s | %.2f m, %4.1f %% | %4d | %s' % (label, (b & ch).sum(), (b & hs & (dist <= 90)).sum(), (b & far).sum(), 100 * (b & bas).sum() / bas.sum(), ', '.join('%+.2f' % x for x in inc), float(np.median(h[g['main']])), 100 * (b & g['main']).mean() * bas.size / max(g['main'].sum(), 1) if False else 100 * (b & g['main']).sum() / g['main'].sum(), (bas & (h > 5)).sum(), dict(zip(u.tolist(), n.tolist()))))
        out[label] = dict(h=h, dz=dz, pft=p)
    return out


def rock_table(Ld, runs, g=None, ka=0.0, uplift=0.08, ratio=1.8):
    """암석 기준 값(m/kyr). 하도 하강 = uplift − 하도 칸 고도 변화 중앙/기간 (단구 하각률과 같은 정의: 융기하는 암석에 대한 하상의 하강).
    유역 삭박률 = uplift − (기반암면 변화 + 토심 변화/ratio)의 유역 평균/기간 (풍화 때 암석 1 이 흙 ratio 가 되는 것을 암석 두께로 되돌림)."""
    g = g or setup(Ld); A = g['A']; bas, hs, dist = g['bas'], g['hs'], g['dist']
    cls = [('10~100 ha', bas & (A >= 10) & (A < 100)), ('1~10 km2', bas & (A >= 100) & (A < 1000)), ('10 km2 이상', bas & (A >= 1000)), ('먼 사면', hs & (dist > 90))]
    print('열: 암석 기준 하강 속도 m/kyr (%s) | 유역 삭박률(암석 두께) | 예전 식 (%.2f − 평균 고도 변화/기간) | 유역 평균 토심 변화 m' % (', '.join(n for n, _ in cls), uplift))
    out = {}
    for label, names in runs:
        S = snaps(Ld, names)
        if ka not in S: print(label, '없음'); continue
        k0 = max(S); T = k0 - ka
        dz = rd(S[ka], 'elevation_m') - rd(S[k0], 'elevation_m'); dh = rd(S[ka], 'soil_depth_m') - rd(S[k0], 'soil_depth_m')
        inc = [uplift - float(np.median(dz[c])) / T for _, c in cls]
        den = uplift - float((dz[bas] - dh[bas] + dh[bas] / ratio).mean()) / T; old = uplift - float(dz[bas].mean()) / T
        print('%-24s %s | %.3f | %.3f | %+.2f' % (label, ', '.join('%.2f' % x for x in inc), den, old, float(dh[bas].mean())))
        out[label] = (inc, den)
    return out
