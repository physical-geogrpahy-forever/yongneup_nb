import os,time,rasterio
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",GDAL_HTTP_MAX_RETRY="5",CPL_VSIL_CURL_CHUNK_SIZE="4194304",GDAL_CACHEMAX="300")
Z="/vsizip//vsicurl/https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/N30E120-N40E130_FABDEM_V1-2.zip/"
t=time.time()
for n in ("N37E128","N38E128","N37E129","N38E129"):
    try:
        with rasterio.open(Z+n+"_FABDEM_V1-2.tif") as s:
            a=s.read(1); p=s.profile; p.update(driver="GTiff",compress="deflate",tiled=True,blockxsize=512,blockysize=512)
            with rasterio.open(n+".tif","w",**p) as d: d.write(a,1)
            print(n,a.shape,s.nodata,a.min(),a.max(),(a==0).mean(),s.transform[:6],round(time.time()-t),flush=True)
    except Exception as e: print(n,repr(e)[:200],round(time.time()-t),flush=True)
