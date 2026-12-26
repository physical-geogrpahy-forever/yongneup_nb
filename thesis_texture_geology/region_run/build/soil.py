import rasterio,numpy as np,urllib.request,time,os
from concurrent.futures import ThreadPoolExecutor
D=["0-5cm","5-15cm","15-30cm","30-60cm","60-100cm","100-200cm"]
t0=time.time()
with rasterio.open("/vsicurl/https://files.isric.org/soilgrids/former/2017-03-10/data/BDRICM_M_250m_ll.tif") as s:
    w=rasterio.windows.from_bounds(127.95,37.3,129.45,38.8,s.transform).round_offsets().round_lengths(); a=s.read(1,window=w)
    with rasterio.open("soil/bdricm.tif","w",driver="GTiff",dtype=a.dtype,count=1,width=a.shape[1],height=a.shape[0],crs=s.crs,transform=s.window_transform(w),nodata=s.nodata) as d: d.write(a,1)
print("bd",a.shape,time.time()-t0,flush=True)
from rasterio.warp import transform as wt
igh="+proj=igh +lat_0=0 +lon_0=0 +datum=WGS84 +units=m +no_defs"
xs,ys=wt("EPSG:4326",igh,[127.95,127.95,129.45,129.45],[37.3,38.8,37.3,38.8])
x0=np.floor(min(xs)/250)*250;x1=np.ceil(max(xs)/250)*250;y0=np.floor(min(ys)/250)*250;y1=np.ceil(max(ys)/250)*250
def g(a):
    m,d=a; o=f"soil/{m}_{d}.tif"
    u=f"https://maps.isric.org/mapserv?map=/map/{m}.map&SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID={m}_{d}_mean&FORMAT=GEOTIFF_INT16&SUBSET=X({x0:.0f},{x1:.0f})&SUBSET=Y({y0:.0f},{y1:.0f})&SUBSETTINGCRS=http://www.opengis.net/def/crs/EPSG/0/152160&OUTPUTCRS=http://www.opengis.net/def/crs/EPSG/0/152160"
    for k in range(4):
        try:
            b=urllib.request.urlopen(u,timeout=90).read(); open(o,"wb").write(b)
            with rasterio.open(o) as s: r=s.read(1); return m,d,s.shape,s.transform[:6],s.nodata,int(r.min()),int(r.max())
        except Exception as e: er=repr(e)[:120]; time.sleep(3)
    return m,d,"ERR",er,b[:200] if 'b' in dir() else ""
J=[(m,d) for m in("wv0010","wv1500","sand","silt","clay") for d in D]
with ThreadPoolExecutor(5) as ex:
    for r in ex.map(g,J): print(r,flush=True)
