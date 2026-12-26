import sys,time,numpy as np,rasterio
from rasterio.warp import reproject,Resampling,transform as wt
from rasterio.merge import merge
from affine import Affine
import scipy.ndimage as ndi
sys.path.insert(0,"/home/claude/yongneup_nb/thesis_texture_geology/code")
from region_units import fd8,split,incision_rate
t0=time.time(); RES=30.
with rasterio.open("pk/PB4Studio_v6.6.3_CHELSA21K/embedded_inputs/yongneup_exact20m/dem_20m_exact.tif") as s: T0,crs=s.transform,s.crs
mos,mT=merge([rasterio.open(n+".tif") for n in("N37E128","N38E128","N37E129")],nodata=-9999.)
xs,ys=wt("EPSG:4326",crs,[128.02,128.02,129.4,129.4],[37.35,38.75,37.35,38.75])
c0=int(np.floor((min(xs)-T0.c)/RES)); c1=int(np.ceil((max(xs)-T0.c)/RES)); r0=int(np.floor((T0.f-max(ys))/RES)); r1=int(np.ceil((T0.f-min(ys))/RES)); H,W=r1-r0,c1-c0
T=Affine(RES,0,T0.c+c0*RES,0,-RES,T0.f-r0*RES); z=np.full((H,W),np.nan)
reproject(mos[0].astype("f8"),z,src_transform=mT,src_crs="EPSG:4326",dst_transform=T,dst_crs=crs,resampling=Resampling.bilinear,src_nodata=-9999.,dst_nodata=np.nan)
low=~(z>0); lab,n=ndi.label(low); 
jj,ii=np.meshgrid(np.arange(W),np.arange(H)); lo,la=wt(crs,"EPSG:4326",(T.c+(jj+.5)*RES).ravel(),(T.f-(ii+.5)*RES).ravel()); lo=np.array(lo).reshape(H,W); la=np.array(la).reshape(H,W)
sz=np.bincount(lab.ravel()); sz[0]=0; sea=lab==sz.argmax(); land=~sea; z[land&~np.isfinite(z)]=0
coast=land&ndi.binary_dilation(sea,np.ones((3,3))); edge=np.zeros_like(land); edge[0]=edge[-1]=1; edge[:,0]=edge[:,-1]=1
src=(coast|edge)&land
F,rec,acc,order=fd8(z,land,src)
root=np.full(z.size,-1,np.int64)
for p in order: root[p]=p if rec[p]<0 else root[rec[p]]
lr=la.ravel(); cf=(coast&~edge).ravel(); ok=cf&(lr>=37.68)&(lr<=38.62); rr=root; tgt=(rr>=0)&ok[np.maximum(rr,0)]; tm=tgt.reshape(H,W)
big=[p for p in np.flatnonzero(ok&(rec<0)) if acc[p]>=1e6/900]
print("격자",z.shape,"대상",int(tm.sum()),round(tm.sum()*9e-4),"km2; 1km2 이상 유역",len(big),"| 기록 2186981, 1968, 63",round(time.time()-t0),flush=True)
np.savez("reg0.npz",z=z,tm=tm,sea=sea,la=la,lo=lo,F=F,rec=rec,acc=acc,order=order,root=root,T=np.array(T)[:6])
