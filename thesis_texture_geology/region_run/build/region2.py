import sys,time,numpy as np,rasterio
from rasterio.warp import reproject,Resampling
from affine import Affine
import scipy.ndimage as ndi
sys.path.insert(0,"/home/claude/yongneup_nb/thesis_texture_geology/code")
from region_units import split,incision_rate
d=np.load("reg0.npz"); z,tm,sea,la,lo,rec,acc,order=[d[k] for k in("z","tm","sea","la","lo","rec","acc","order")]; H,W=z.shape; T=Affine(*d["T"]); crs="EPSG:5187"
igh="+proj=igh +lat_0=0 +lon_0=0 +datum=WGS84 +units=m +no_defs"
def rp(a,sT,sc,how):
    o=np.full((H,W),np.nan); reproject(a,o,src_transform=sT,src_crs=sc,dst_transform=T,dst_crs=crs,resampling=how,src_nodata=np.nan,dst_nodata=np.nan); return o
def near(a):
    k=~sea&np.isfinite(a); ix=ndi.distance_transform_edt(~k,return_distances=False,return_indices=True); return a[tuple(ix)],int((tm&~k).sum())
with rasterio.open("soil/bdricm.tif") as s: b=s.read(1).astype("f8"); b[(b==s.nodata)]=np.nan; dep,n1=near(rp(b/100,s.transform,s.crs,Resampling.bilinear))
D=["0-5cm","5-15cm","15-30cm","30-60cm","60-100cm","100-200cm"]; th=[5,10,15,30,40,100]
def rd(m,x):
    with rasterio.open(f"soil/{m}_{x}.tif") as s: a=s.read(1).astype("f8"); a[a<=0]=np.nan; return a,s.transform
awc=[];nf=[]
for x in D: a,sT=rd("wv0010",x); c,_=rd("wv1500",x); q,k=near(rp(a-c,sT,igh,Resampling.bilinear)); awc.append(q.astype("f4")); nf.append(k)
def cls(s,c): return np.where(~np.isfinite(s+c),np.nan,np.where(c>35,3,np.where((c<18)&(s>65),1,2)))  # FAO-UNESCO 1974
S=[rd("sand",x)[0]/10 for x in D]; C=[rd("clay",x)[0]/10 for x in D]
sm=sum(a*t for a,t in zip(S,th))/200; cm=sum(a*t for a,t in zip(C,th))/200
tex,n3=near(rp(cls(S[0],C[0]),sT,igh,Resampling.nearest))
print("빈 칸 채움 토심",n1,"유효수분",nf[0],"토성",n3,"| 기록 20502, 96659, 98933")
print("토심 m",np.percentile(dep[tm],[0,50,100]).round(2),"유효수분 중앙",[float(np.median(a[tm]).round(1)) for a in awc],"토성",dict(zip(*[u.tolist() for u in np.unique(tex[tm],return_counts=True)])))
for i,x in enumerate(D): print(x,dict(zip(*[u.tolist() for u in np.unique(near(rp(cls(S[i],C[i]),sT,igh,Resampling.nearest))[0][tm],return_counts=True)])))
o2=order[tm.ravel()[order]]; r2=rec.copy()
tr=(acc>=1e6/900)&tm.ravel(); mouth=tm.ravel()&(rec<0); 
lab=split(o2,r2,tr,6000).reshape(H,W); n=lab.max()+1; sz=np.bincount(lab[tm]); cy=ndi.mean(la,lab,np.arange(n))
small=[i for i in np.argsort(-cy) if sz[i]<3600]; new=np.arange(n); g=-1; gs=9e9
for i in small:
    if gs+sz[i]>6000: g=i; gs=0
    new[i]=g; gs+=sz[i]
u,inv=np.unique(new,return_inverse=True); cyu=np.array([np.average(cy[inv==k],weights=sz[inv==k]) for k in range(len(u))]); rk=np.empty(len(u),int); rk[np.argsort(-cyu)]=np.arange(len(u))
unit=np.where(tm,rk[inv][np.maximum(lab,0)],-1); q=np.bincount(unit[tm]); print("조각",len(q),"중앙",np.median(q),"범위",q.min(),q.max(),"| 기록 330, 6277")
jj=np.arange(W); ce=np.array([np.flatnonzero(~sea[i]).max() if (~sea[i]).any() else 0 for i in range(H)]); dist=np.maximum(ce[:,None]-jj,0)*.03
rate=incision_rate(dist); trunk=(tr|mouth).reshape(H,W); print("본류 칸",int(trunk.sum()),"하각률",rate[trunk].min().round(3),rate[trunk].max().round(3))
x0,y0,dx=127.66652654715,38.716527262949995,0.0083333333; iy=np.floor((y0-la)/dx).astype("i4"); ix=np.floor((lo-x0)/dx).astype("i4"); print("기후 색인",iy[tm].min(),iy[tm].max(),ix[tm].min(),ix[tm].max(),"(210,217)")
R,Cc=np.where(tm); s=np.s_[R.min()-2:R.max()+3,Cc.min()-2:Cc.max()+3]; T2=T*Affine.translation(Cc.min()-2,R.min()-2)
np.savez("region.npz",dem=z[s].astype("f4"),depth=dep[s].astype("f4"),texture=tex[s].astype("u1"),awc=np.stack([a[s] for a in awc]),unit=unit[s].astype("i2"),trunk=trunk[s],rate=rate[s].astype("f4"),iy=iy[s],ix=ix[s],lat=la[s].astype("f4"),area_km2=(acc.reshape(H,W)*9e-4)[s].astype("f4"),transform=np.array(T2)[:6])
