"""허용오차 0.0125 m 동적 실행과 최종 실행(0.025 m) 비교. compare_fg.py와 같은 방식.
사용: python compare_tol.py <0.0125 실행 출력> <작업 폴더>
"""
import numpy as np, pandas as pd, rasterio, sys, json
from pathlib import Path
REF = Path('/home/claude/yongneup_nb/pb4_chelsa21k/results/final_fab30_fg_sg250_awc_20261212')
SUB = Path(sys.argv[1]) / 'model_dynamic'; OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
cube = np.load(REF / 'FINAL_STATE_CUBE.npz'); times = np.round(cube['times_ka'], 1); land = cube['dynamic__land'][0].astype(bool)
def rd(t, name):
    lab = ('%g' % t) if t > 1e-9 else '0'
    a = rasterio.open(SUB / f'snapshot_{lab}ka' / f'{name}.tif').read(1).astype(float); a[a < -1e3] = np.nan; return a
ref = pd.read_csv(REF / 'tools/biome_native/cells_biome_pft_veg.csv.gz')
rows = []; cells = []
for k, t in enumerate(times):
    H = rd(t, 'soil_depth_m')[land]; z = rd(t, 'elevation_m')[land]
    o = rd(t, 'optpft')[land]; v = rd(t, 'vegetation_code')[land]; b = rd(t, 'biome4_native')[land]
    br = np.nanmax(np.stack([rd(t, f'pft0{p}_npp')[land] for p in (2, 3, 4)]), 0)
    co = np.nanmax(np.stack([rd(t, f'pft0{p}_npp')[land] for p in (5, 6, 7)]), 0)
    Hr = cube['dynamic__soil_depth_m'][k][land]; orf = cube['dynamic__optpft_node'][k][land]
    r = ref[(ref.model == 'dynamic') & (np.abs(ref.ka - t) < 1e-9)]; br_ = r.biome.values
    bb = np.where(np.isfinite(b), b, -1).astype(int)
    rows.append(dict(ka=t, H_mean=H.mean(), H_mean_ref=Hr.mean(), H_maxabs=np.nanmax(np.abs(H - Hr)),
                     H_meanabs=np.nanmean(np.abs(H - Hr)), optpft_diff=int((o != orf).sum()),
                     biome_diff=int((bb != br_).sum()), b4=int((bb == 4).sum()), b4_ref=int((br_ == 4).sum()),
                     pft7=int((o == 7).sum()), pft7_ref=int((orf == 7).sum())))
    for i in range(land.sum()):
        cells.append(('dynamic', t, int(bb[i]), int(o[i]), int(v[i]), br[i] / (br[i] + co[i]), H[i]))
R = pd.DataFrame(rows); R.to_csv(OUT / 'compare_per_time.csv', index=False)
C = pd.DataFrame(cells, columns=['model', 'ka', 'biome', 'optpft', 'veg', 'broad_share', 'H'])
pd.concat([ref[ref.model == 'static'], C]).to_csv(OUT / 'cells_biome_pft_veg.csv.gz', index=False, compression='gzip')
a = pd.read_csv(SUB / 'summary_timeseries.csv', encoding='utf-8-sig').set_index('ka_bp')
b = pd.read_csv(REF / 'reference_run/model_dynamic/summary_timeseries.csv', encoding='utf-8-sig').set_index('ka_bp')
dz = (a.mean_elevation_m - b.mean_elevation_m).abs(); dh = (a.mean_soil_depth_m - b.mean_soil_depth_m).abs(); dn = (a.mean_npp - b.mean_npp).abs()
s = a[a.index > 0]; sr = b[b.index > 0]
hol = R[R.ka <= 11.7]
res = dict(elev_mean_maxdiff_m=float(dz.max()), elev_ka=float(dz.idxmax()), soil_mean_maxdiff_m=float(dh.max()), soil_ka=float(dh.idxmax()),
           npp_mean_maxdiff=float(dn.max()), npp_ka=float(dn.idxmax()),
           cell_H_maxabs_m=float(R.H_maxabs.max()), cell_H_maxabs_ka=float(R.ka[R.H_maxabs.idxmax()]), cell_H_meanabs_max_m=float(R.H_meanabs.max()),
           steps=int(s.geomorph_accepted_substeps_to_next.sum()), steps_ref=int(sr.geomorph_accepted_substeps_to_next.sum()),
           dtmin_yr=float(s.geomorph_min_dt_kyr_to_next.min() * 1000), dtmax_yr=float(s.geomorph_max_dt_kyr_to_next.max() * 1000),
           pft_diff_times=int((R.optpft_diff > 0).sum()), pft_diff_frac=float(R.optpft_diff.sum() / (len(R) * land.sum())),
           pft_diff_max=int(R.optpft_diff.max()), pft_diff_max_ka=float(R.ka[R.optpft_diff.idxmax()]),
           biome_diff_times=int((R.biome_diff > 0).sum()), biome_diff_max=int(R.biome_diff.max()),
           holo_b4=(int(hol.b4.min()), int(hol.b4.max())), holo_b4_ref=(int(hol.b4_ref.min()), int(hol.b4_ref.max())),
           park_pft7=(int(R[R.ka <= 3.2].pft7.min()), int(R[R.ka <= 3.2].pft7.max())), park_pft7_ref=(int(R[R.ka <= 3.2].pft7_ref.min()), int(R[R.ka <= 3.2].pft7_ref.max())),
           final_elev=float(a.mean_elevation_m[0.0]), final_elev_ref=float(b.mean_elevation_m[0.0]),
           final_H=float(a.mean_soil_depth_m[0.0]), final_H_ref=float(b.mean_soil_depth_m[0.0]))
json.dump(res, open(OUT / 'compare_summary.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(res, ensure_ascii=False, indent=1))
