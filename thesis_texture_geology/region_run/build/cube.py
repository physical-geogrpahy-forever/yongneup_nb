import numpy as np
g=np.load("region.npz"); m=g["unit"]>=0; a0,a1,b0,b1=g["iy"][m].min(),g["iy"][m].max()+1,g["ix"][m].min(),g["ix"][m].max()+1
V=["tasmin","tasmax","pr"]; t=np.arange(20,-191,-1); c=np.empty((3,211,12,a1-a0,b1-b0),"u2")
for i,v in enumerate(V):
    for j,x in enumerate(t):
        for k in range(12): c[i,j,k]=np.load(f"clim/{v}_{x}_{k+1}.npy")[a0:a1,b0:b1]
np.savez_compressed("rr/climate_region.npz",cube=c,vars=np.array(V),time_id=t,row0=a0,col0=b0)
q=c[:,:,:,g["iy"][m][:1]-a0,0]; print(c.shape,"빈 값",[int((c[i]>=65535).sum()) for i in range(3)],"tmin>tmax",int((c[0]>c[1]).sum()),"0값",[int((c[i][:,:,g['iy'][m]-a0,g['ix'][m]-b0]==0).sum()) for i in (0,1)])
# 용늪 지점 대조
import csv
r=list(csv.reader(open("/home/claude/yongneup_nb/pb4_chelsa21k/data/YONGNEUP_CHELSA_TRACE21k_ENVICLOUD_RAW_WIDE.csv"))); iy=int((38.716527262949995-38.2153)/0.0083333333); ix=int((128.1236-127.66652654715)/0.0083333333); e=0
for x in r[1:]:
    for k in range(12):
        for i,v in enumerate(V):
            a=float(x[3+3*k+i]); b=np.load(f"clim/{v}_{int(float(x[2]))}_{k+1}.npy")[iy,ix]*(0.1 if i<2 else 1); e=max(e,abs(a-b))
print("용늪 표와 최대 차",e)
