"""계산 간격마다 BIOME4를 다시 실행한 결과와 최종 실행(고정 경사 유출구) 비교.
사용: python compare_fg.py <substep 실행 출력> <작업 폴더>
"""
import numpy as np, pandas as pd, rasterio, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; REF=HERE.parents[1]
SUB=Path(sys.argv[1])/'model_dynamic'; OUT=Path(sys.argv[2]); OUT.mkdir(parents=True,exist_ok=True)
cube=np.load(REF/'FINAL_STATE_CUBE.npz'); times=np.round(cube['times_ka'],1); land=cube['dynamic__land'][0].astype(bool)
def rd(t,name):
    lab=('%g'%t) if t>1e-9 else '0'
    a=rasterio.open(SUB/f'snapshot_{lab}ka'/f'{name}.tif').read(1).astype(float); a[a<-1e3]=np.nan; return a
ref=pd.read_csv(REF/'tools/biome_native/cells_biome_pft_veg.csv.gz')
rows=[]; cells=[]
for k,t in enumerate(times):
    H=rd(t,'soil_depth_m')[land]; o=rd(t,'optpft')[land]; v=rd(t,'vegetation_code')[land]; b=rd(t,'biome4_native')[land]
    br=np.nanmax(np.stack([rd(t,f'pft0{p}_npp')[land] for p in (2,3,4)]),0); co=np.nanmax(np.stack([rd(t,f'pft0{p}_npp')[land] for p in (5,6,7)]),0)
    Hr=cube['dynamic__soil_depth_m'][k][land]; orf=cube['dynamic__optpft_node'][k][land]
    r=ref[(ref.model=='dynamic')&(np.abs(ref.ka-t)<1e-9)]; br_=r.biome.values
    npp=rd(t,'npp')[land]; nppr=cube['dynamic__npp_node'][k][land]
    bb=np.where(np.isfinite(b),b,-1).astype(int)
    rows.append(dict(ka=t,H_mean=H.mean(),H_mean_ref=Hr.mean(),H_maxabs=np.nanmax(np.abs(H-Hr)),optpft_diff=int((o!=orf).sum()),
        npp_mean=np.nanmean(npp),npp_mean_ref=np.nanmean(nppr),b4=int((bb==4).sum()),b4_ref=int((br_==4).sum())))
    for i in range(land.sum()):
        cells.append(('dynamic',t,int(bb[i]),int(o[i]),int(v[i]),br[i]/(br[i]+co[i]),H[i]))
R=pd.DataFrame(rows); R.to_csv(OUT/'compare_per_time.csv',index=False)
C=pd.DataFrame(cells,columns=['model','ka','biome','optpft','veg','broad_share','H'])
pd.concat([ref[ref.model=='static'],C]).to_csv(OUT/'cells_biome_pft_veg.csv.gz',index=False,compression='gzip')
a=pd.read_csv(SUB/'summary_timeseries.csv').set_index('ka_bp'); b=pd.read_csv(REF/'reference_run/model_dynamic/summary_timeseries.csv').set_index('ka_bp')
dz=(a.mean_elevation_m-b.mean_elevation_m).abs(); dh=(a.mean_soil_depth_m-b.mean_soil_depth_m).abs(); dn=(a.mean_npp-b.mean_npp).abs()
s=a[a.index>0]
hol=R[R.ka<=11.7]
print(dict(elev_max=dz.max(),elev_ka=dz.idxmax(),soil_max=dh.max(),soil_ka=dh.idxmax(),npp_max=dn.max(),npp_ka=dn.idxmax(),npp_ref_at=b.mean_npp[dn.idxmax()],
   steps=s.geomorph_accepted_substeps_to_next.sum(),dtmin=s.geomorph_min_dt_kyr_to_next.min()*1000,dtmax=s.geomorph_max_dt_kyr_to_next.max()*1000,
   pft_diff_times=int((R.optpft_diff>0).sum()),pft_diff_mean=R.optpft_diff.mean(),pft_diff_frac=R.optpft_diff.sum()/(len(R)*land.sum()),pft_diff_max=int(R.optpft_diff.max()),pft_diff_max_ka=float(R.ka[R.optpft_diff.idxmax()]),
   holo_b4=(int(hol.b4.min()),int(hol.b4.max())),holo_b4_ref=(int(hol.b4_ref.min()),int(hol.b4_ref.max())),cellmax=R.H_maxabs.max(),cellmax_ka=float(R.ka[R.H_maxabs.idxmax()])))
