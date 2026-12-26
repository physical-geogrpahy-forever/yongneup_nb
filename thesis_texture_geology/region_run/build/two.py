import rasterio,numpy as np
from rasterio.windows import Window
for v in("tasmin","tasmax"):
    with rasterio.open(f"/vsicurl/https://zhc-c.s3.cloud.switch.ch/chelsa01/chelsa_trace21k/global/centennial/{v}/CHELSA_TraCE21k_{v}_07_-013_V.1.0.tif") as s:
        r0,c0=s.index(127.67+1/240,38.72-1/240); x=s.read(1,window=Window(c0,r0,217,210)); t=s.window_transform(Window(c0,r0,217,210))
        np.save(f"clim/{v}_-13_7.npy",x); r,c=s.index(128.1236,38.2153); print(v,x.dtype,x.shape,t[:6],s.scales,"용늪",x[r-r0,c-c0])
