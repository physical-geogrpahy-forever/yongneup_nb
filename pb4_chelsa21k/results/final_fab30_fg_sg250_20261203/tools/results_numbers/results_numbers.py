"""원고 4장(연구 결과) 수치를 실행 출력에서 직접 계산한다.
사용: python results_numbers.py <실행 출력 폴더(model_static, model_dynamic 포함)> <출력 json>
"""
import sys, json, heapq, math
import numpy as np, pandas as pd, rasterio
from pathlib import Path
from pyproj import Transformer
P = Path(sys.argv[1]); OUT = Path(sys.argv[2])
N8 = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
times = np.round(np.arange(21.0, -0.001, -0.1), 1)
def lab(t): return ('%g' % t) if t > 1e-9 else '0'
_cache = {}
def rd(mode, t, name):
    k = (mode, round(t, 1), name)
    if k not in _cache:
        a = rasterio.open(P/mode/f'snapshot_{lab(t)}ka'/f'{name}.tif').read(1).astype(float)
        a[a < -1e3] = np.nan; _cache[k] = a
    return _cache[k]
with rasterio.open(P/'model_dynamic'/'snapshot_21ka'/'elevation_m.tif') as s: TR = s.transform
z0 = rd('model_dynamic', 21.0, 'elevation_m'); land = np.isfinite(z0); NL = int(land.sum())
def flood(z):
    ny, nx = z.shape; m = np.isfinite(z); F = np.full(z.shape, np.nan); done = np.zeros(z.shape, bool); pq = []
    for i in range(ny):
        for j in range(nx):
            if m[i,j] and any(not(0<=i+a<ny and 0<=j+b<nx) or not m[i+a,j+b] for a,b in N8):
                F[i,j] = z[i,j]; done[i,j] = True; heapq.heappush(pq, (z[i,j], i, j))
    while pq:
        e, i, j = heapq.heappop(pq)
        for a, b in N8:
            p, q = i+a, j+b
            if 0<=p<ny and 0<=q<nx and m[p,q] and not done[p,q]:
                done[p,q] = True; F[p,q] = max(z[p,q], e+1e-4); heapq.heappush(pq, (F[p,q], p, q))
    return F
def acc_d8(z):
    F = flood(z); ny, nx = F.shape; d = -np.ones(F.shape, int)
    for i in range(ny):
        for j in range(nx):
            if not np.isfinite(F[i,j]): continue
            bs = 0
            for k, (a, b) in enumerate(N8):
                p, q = i+a, j+b
                if 0<=p<ny and 0<=q<nx and np.isfinite(F[p,q]):
                    s = (F[i,j]-F[p,q])/np.hypot(a, b)
                    if s > bs: bs, d[i,j] = s, k
    acc = np.where(np.isfinite(F), 1.0, 0.0)
    for k in np.argsort(-np.nan_to_num(F, nan=-1e9).ravel()):
        i, j = divmod(int(k), nx)
        if d[i,j] >= 0: a, b = N8[d[i,j]]; acc[i+a, j+b] += acc[i,j]
    return acc*900/1e4
def max_adj_slope(z):
    m = -1
    ny, nx = z.shape
    for i in range(ny):
        for j in range(nx):
            if not land[i,j]: continue
            for a, b in N8:
                p, q = i+a, j+b
                if 0<=p<ny and 0<=q<nx and land[p,q]:
                    m = max(m, abs(z[i,j]-z[p,q])/(30*math.hypot(a, b)))
    return m
def max_adj_slope4(z):
    m = -1; ny, nx = z.shape
    for i in range(ny):
        for j in range(nx):
            if not land[i,j]: continue
            for a, b in [(0,1),(1,0)]:
                p, q = i+a, j+b
                if 0<=p<ny and 0<=q<nx and land[p,q]:
                    m = max(m, abs(z[i,j]-z[p,q])/30)
    return m
def rng(v): return [float(np.min(v)), float(np.max(v))]
def runs(ts, flags):
    out = []; cur = None
    for t, f in zip(ts, flags):
        if f and cur is None: cur = [t, t]
        elif f: cur[1] = t
        elif cur is not None: out.append(cur); cur = None
    if cur is not None: out.append(cur)
    return out
R = {}
S = {m: pd.read_csv(P/f'model_{m}'/'summary_timeseries.csv', encoding='utf-8-sig').sort_values('ka_bp', ascending=False).reset_index(drop=True) for m in ('static', 'dynamic')}
D = S['dynamic']; ST = S['static']
# 1) 평균 고도
me = D.mean_elevation_m.values; ka = D.ka_bp.values
i_min = int(np.argmin(me)); i_max = int(np.argmax(me))
R['mean_elev'] = dict(t21=me[0], t0=me[-1], min=me[i_min], min_ka=ka[i_min], max=me[i_max], max_ka=ka[i_max],
                      net=me[-1]-me[0], uplift=0.08*21, denud=0.08*21-(me[-1]-me[0]), rate=(0.08*21-(me[-1]-me[0]))/21)
# 격자별 고도 변화
zE = rd('model_dynamic', 0.0, 'elevation_m'); dz = zE - z0
outlet = tuple(np.argwhere(land & (z0 == np.nanmin(z0)))[0])
R['outlet'] = dict(rc=[int(outlet[0]), int(outlet[1])], z21=float(z0[outlet]), z0=float(zE[outlet]))
A0 = acc_d8(z0)
dzl = dz[land]
R['cell_dz'] = dict(n_up=int((dzl > 0).sum()), n_down=int((dzl < 0).sum()), n_zero=int((dzl == 0).sum()), min=float(dzl.min()), max=float(dzl.max()),
                    min_rc=[int(x) for x in np.argwhere(dz == np.nanmin(dz))[0]], min_cell_area_ha=float(A0[tuple(np.argwhere(dz == np.nanmin(dz))[0])]))
R['slope'] = dict(mean21=float(D.mean_slope.iloc[0]), mean0=float(D.mean_slope.iloc[-1]), maxadj8_21=max_adj_slope(z0), maxadj8_0=max_adj_slope(zE),
                  maxadj4_21=max_adj_slope4(z0), maxadj4_0=max_adj_slope4(zE))
# 3) 토심
rows = []
HI = rd('model_dynamic', 21.0, 'soil_depth_m')[land]
R['soil_init'] = dict(min=float(HI.min()), max=float(HI.max()), mean=float(HI.mean()), median=float(np.median(HI)), n_unique=int(np.unique(np.round(HI,3)).size))
for t in times:
    H = rd('model_dynamic', t, 'soil_depth_m')[land]
    rows.append(dict(ka=t, mean=H.mean(), median=float(np.median(H)), n_lt03=int((H < 0.3).sum()), n_bare=int((H <= 1e-6).sum()),
                     n_gt194=int((H > HI+1e-6).sum()), max=float(H.max())))
T = pd.DataFrame(rows)
i = int(T['mean'].idxmin())
R['soil'] = dict(mean21=T['mean'].iloc[0], min=T['mean'].iloc[i], min_ka=T.ka.iloc[i], mean0=T['mean'].iloc[-1], median_rng=rng(T['median']),
                 lt03_max=int(T.n_lt03.max()), lt03_max_ka=T.ka[T.n_lt03 == T.n_lt03.max()].tolist(),
                 gt194_0=int(T.n_gt194.iloc[-1]), max0=float(T['max'].iloc[-1]),
                 bare_first=float(T.ka[T.n_bare > 0].max()) if (T.n_bare > 0).any() else None,
                 bare_max=int(T.n_bare.max()), bare_max_ka=T.ka[T.n_bare == T.n_bare.max()].tolist(),
                 bare_holo=rng(T.n_bare[T.ka <= 11.7]))
T.to_csv(OUT.parent/'soil_timeseries_dynamic.csv', index=False)
# 4) 0 ka 기여면적별 토심
H0 = rd('model_dynamic', 0.0, 'soil_depth_m'); AE = acc_d8(zE)
q = pd.qcut(AE[land], [0, .5, .75, .9, .95, 1.0], duplicates='drop')
g = pd.DataFrame({'A': AE[land], 'H': H0[land]}).groupby(q, observed=True).agg(n=('H', 'size'), Hmean=('H', 'mean'), Hmed=('H', 'median'), Amin=('A', 'min'), Amax=('A', 'max'))
g.to_csv(OUT.parent/'soil_depth_by_drainage_0ka.csv')
R['soil_by_area'] = g.reset_index(drop=True).to_dict(orient='records')
R['basin_area_median_ha_0ka'] = float(np.median(AE[land]))
# 5) 생물군계(식생유형) 순서: 우점 식생 코드
def biome_map(m, t):
    b = rd(f'model_{m}', t, 'biome4_native'); bb = rd(f'model_{m}', t, 'bare_bedrock') > 0.5
    return np.where(bb, 0, b)
def dom(m):
    out = []
    for t in times:
        v = biome_map(m, t)[land]; vals, cnt = np.unique(v[np.isfinite(v)], return_counts=True)
        out.append(int(vals[np.argmax(cnt)]))
    return out
R['dominant_biome'] = {m: [[float(a), float(b), c] for a, b, c in [(r[0], r[1], k) for k in sorted(set(dom(m))) for r in runs(times, [x == k for x in dom(m)])]] for m in ('static', 'dynamic')}
# 6) 식생 구성
def biome_counts(m, t):
    v = biome_map(m, t)[land]; vals, cnt = np.unique(v, return_counts=True); return dict(zip([int(x) for x in vals], [int(c) for c in cnt]))
hol = [t for t in times if t <= 11.7]
R['dynamic_biomes_present'] = sorted({b for t in times for b in biome_counts('dynamic', t)})
R['static_biomes_after_15.9'] = sorted({b for t in times if t <= 15.9 for b in biome_counts('static', t)})
nonmix = [1 - biome_counts('dynamic', t).get(7, 0)/NL for t in hol]
R['dynamic_holo_nonmixed_share'] = dict(min=min(nonmix), max=max(nonmix), mean=float(np.mean(nonmix)))
# 정적 우점 PFT
op_s = {t: rd('model_static', t, 'optpft')[land] for t in times}
first4 = max([t for t in times if (op_s[t] == 4).any()]) if any((op_s[t] == 4).any() for t in times) else None
dom4 = [t for t in times if (op_s[t] == 4).sum() > NL/2]
late = [t for t in times if t <= 4.2]
allv = np.concatenate([op_s[t] for t in late])
R['static_pft'] = dict(first_pft4=first4, pft4_majority_from=max(dom4) if dom4 else None, share_4_2_0={int(k): float((allv == k).mean()) for k in np.unique(allv)})
# 7) 온대 낙엽활엽림(생물군계 4)과 PFT7
tbdl = [biome_counts('dynamic', t).get(4, 0) for t in times]
first_tbdl = max([t for t, n in zip(times, tbdl) if n > 0]) if any(tbdl) else None
th = [n for t, n in zip(times, tbdl) if t <= 11.7]
R['tbdl'] = dict(first=first_tbdl, holo_rng=[min(th), max(th)], holo_max_ka=[float(t) for t, n in zip(times, tbdl) if t <= 11.7 and n == max(th)])
pf = []
for t in hol:
    op = rd('model_dynamic', t, 'optpft'); b = biome_map('dynamic', t); Hh = rd('model_dynamic', t, 'soil_depth_m')
    m = (op == 7) & land
    pf.append(dict(ka=t, n=int(m.sum()), all_tbdl=bool((b[m] == 4).all()) if m.any() else True,
                   H_med=float(np.median(Hh[m])) if m.any() else np.nan, H_max=float(Hh[m].max()) if m.any() else np.nan))
PF = pd.DataFrame(pf); PF.to_csv(OUT.parent/'pft7_holocene.csv', index=False)
R['pft7_holo'] = dict(all_tbdl=bool(PF.all_tbdl.all()), Hmed_rng=rng(PF.H_med.dropna()), Hmax=float(PF.H_max.max()), n_rng=rng(PF.n))
ar = {}
for t in [11.0, 10.0, 9.0, 8.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0, 0.0]:
    zt = rd('model_dynamic', t, 'elevation_m'); At = acc_d8(zt); m = (rd('model_dynamic', t, 'optpft') == 7) & land
    ar[t] = dict(pft7_med=float(np.median(At[m])) if m.any() else None, basin_med=float(np.median(At[land])))
R['pft7_area'] = ar
# 3 ka PFT7 거리
tr = Transformer.from_crs(4326, 5187, always_xy=True)
JANG = tr.transform(128+7/60+30.2/3600, 38+12/60+57.4/3600); YNC = tr.transform(128+7/60+25.1/3600, 38+12/60+54.40/3600)
def dists(t):
    m = (rd('model_dynamic', t, 'optpft') == 7) & land
    rr, cc = np.where(m); xs, ys = rasterio.transform.xy(TR, rr, cc); xs = np.array(xs); ys = np.array(ys)
    dJ = np.hypot(xs-JANG[0], ys-JANG[1]); dP = np.hypot(xs-YNC[0], ys-YNC[1])
    return dict(n=int(m.sum()), dJ=[float(dJ.min()), float(dJ.max())] if m.any() else None, dP=[float(dP.min()), float(dP.max())] if m.any() else None,
                J300=int((dJ <= 300).sum()), P300=int((dP <= 300).sum()))
R['pft7_dist_3ka'] = dists(3.0)
# Park 비교 기간 PFT7
pk = [t for t in times if 0.5 <= t <= 3.2]
R['pft7_park_period'] = rng([int(((rd('model_dynamic', t, 'optpft') == 7) & land).sum()) for t in pk])
# 8) NPP
ns = ST.mean_npp.values; nd = D.mean_npp.values; diff = ns - nd
gl = ka > 11.7
R['npp'] = dict(static21=ns[0], static0=ns[-1], diff_glacial=float(diff[gl].mean()), diff_holo=float(diff[~gl].mean()),
                diff_max=float(diff.max()), diff_max_ka=float(ka[np.argmax(diff)]))
# 9) EEMT
ed = D.mean_eemt.values; es = ST.mean_eemt.values
R['eemt'] = dict(dyn21=ed[0], dyn_min=float(ed.min()), dyn_min_ka=float(ka[np.argmin(ed)]), dyn_max=float(ed.max()), dyn_max_ka=float(ka[np.argmax(ed)]),
                 static21=es[0], static_min=float(es.min()), static_min_ka=float(ka[np.argmin(es)]), static_max=float(es.max()), static_max_ka=float(ka[np.argmax(es)]),
                 mean_static=float(es.mean()), mean_dyn=float(ed.mean()), within_range_dyn_mean=float((D.max_eemt-D.min_eemt).mean()),
                 dyn13=float(ed[np.isclose(ka, 13.0)][0]), dyn11_7=float(ed[np.isclose(ka, 11.7)][0]))
json.dump(R, open(OUT, 'w'), indent=1, ensure_ascii=False, default=float)
print(json.dumps(R, indent=1, ensure_ascii=False, default=float))
