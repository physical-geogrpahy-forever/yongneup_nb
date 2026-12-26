import os,sys,time,numpy as np,rasterio,json
from rasterio.windows import Window
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",GDAL_HTTP_MAX_RETRY="5",GDAL_HTTP_RETRY_DELAY="2",CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",GDAL_CACHEMAX="64",VSI_CACHE="FALSE",GDAL_HTTP_TIMEOUT="60")
B="/vsicurl/https://os.zhdk.cloud.switch.ch/chelsav1/chelsa_trace/"
def one(a):
    v,t,m=a; o=f"clim/{v}_{t}_{m}.npy"
    if os.path.exists(o): return None
    e=None
    for mm,tt,vv in [(str(m),str(t),"V1.0")]+([("07","-013","V.1.0")] if (t,m)==(-13,7) and v!="pr" else []):
      for _k in range(3):
        try:
            with rasterio.open(f"{B}{v}/CHELSA_TraCE21k_{v}_{mm}_{tt}_{vv}.tif") as s:
                r0,c0=s.index(127.67+1/240,38.72-1/240); w=Window(c0,r0,217,210) if False else Window(c0,r0,NC,NR)
                x=s.read(1,window=w); np.save(o+".tmp.npy",x); os.rename(o+".tmp.npy",o)
                return (mm,tt,str(x.dtype),s.scales,s.offsets,tuple(s.window_transform(w))[:6],x.min(),x.max())
        except Exception as ex: e=repr(ex)[:150]
    return ("ERR",a,e)
NR,NC=210,217
if __name__=="__main__":
    J=[(v,t,m) for t in range(20,-191,-1) for v in ("tasmin","tasmax","pr") for m in range(1,13)]
    if sys.argv[1]=="t":
        t0=time.time()
        for a in [("tasmin",20,1),("pr",-190,12),("tasmax",-13,7)]: print(a,one(a),round(time.time()-t0,1))
    else:
        n=int(sys.argv[1]); lim=int(sys.argv[2]); t0=time.time(); k=0; err=0
        with ThreadPoolExecutor(n) as ex:
            for r in ex.map(one,J[:lim]):
                k+=1
                if r and r[0]=="ERR": err+=1; print(r,flush=True)
                if k%200==0: print(k,err,round(time.time()-t0),flush=True)
        print("DONE",k,err,round(time.time()-t0),flush=True)
