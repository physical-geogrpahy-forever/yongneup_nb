import numpy as np, pandas as pd, rasterio, sys
from pathlib import Path
REF=Path('/home/claude/physical-geogrpahy-forever/yongneup_nb/pb4_chelsa21k/results/final_fab30_20261113')
SUB=Path('/tmp/sens/out_sub_full/model_dynamic')
cube=np.load(REF/'FINAL_STATE_CUBE.npz'); times=np.round(cube['times_ka'],1); land=cube['dynamic__land'][0].astype(bool)
def rd(t,name):
    lab=('%g'%t) if t>1e-9 else '0'
    a=rasterio.open(SUB/f'snapshot_{lab}ka'/f'{name}.tif').read(1).astype(float); a[a<-1e3]=np.nan; return a
ref=pd.read_csv(REF/'tools/biome_native/cells_biome_pft_veg.csv.gz')
rows=[]; cells=[]
for k,t in enumerate(times):
    H=rd(t,'soil_depth_m')[land]; o=rd(t,'optpft')[land]; v=rd(t,'vegetation_code')[land]; b=rd(t,'biome4_native')[land]
    br=np.nanmax(np.stack([rd(t,f'pft0{p}_npp')[land] for p in (2,3,4)]),0); co=np.nanmax(np.stack([rd(t,f'pft0{p}_npp')[land] for p in (5,6,7)]),0)
    Hr=cube['dynamic__soil_depth_m'][k][land]; orf=cube['dynamic__optpft_node'][k][land]; vr=cube['dynamic__vegetation_code'][k][land]
    r=ref[(ref.model=='dynamic')&(np.abs(ref.ka-t)<1e-9)]; br_=r.biome.values
    npp=rd(t,'npp')[land]; nppr=cube['dynamic__npp_node'][k][land]; ee=rd(t,'eemt')[land]; eer=cube['dynamic__eemt_node'][k][land]
    bb=np.where(np.isfinite(b),b,-1).astype(int)
    rows.append(dict(ka=t,H_mean=H.mean(),H_mean_ref=Hr.mean(),H_maxabs=np.nanmax(np.abs(H-Hr)),
        optpft_diff=int((o!=orf).sum()),veg_diff=int((v!=vr).sum()),biome_diff=int((bb!=br_).sum()),
        npp_mean=np.nanmean(npp),npp_mean_ref=np.nanmean(nppr),eemt_mean=np.nanmean(ee),eemt_mean_ref=np.nanmean(eer),
        pft7=int((o==7).sum()),pft7_ref=int((orf==7).sum()),b4=int((bb==4).sum()),b4_ref=int((br_==4).sum()),
        bare=int((bb==-1).sum()),bare_ref=int((br_==-1).sum())))
    for i in range(land.sum()):
        cells.append(('dynamic',t,int(bb[i]),int(o[i]),int(v[i]),br[i]/(br[i]+co[i]),H[i]))
R=pd.DataFrame(rows); R.to_csv('/tmp/sens/cmp/compare_per_time.csv',index=False)
C=pd.DataFrame(cells,columns=['model','ka','biome','optpft','veg','broad_share','H'])
S=ref[ref.model=='static']
pd.concat([S,C]).to_csv('/tmp/sens/cmp/cells_biome_pft_veg.csv.gz',index=False,compression='gzip')
print(R.describe().T[['min','max']].to_string())
