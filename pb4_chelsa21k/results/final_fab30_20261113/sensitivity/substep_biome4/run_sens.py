import sys, os, json, time
from pathlib import Path
ROOT=Path('/tmp/sens/pkg'); sys.path.insert(0,str(ROOT))
from pb4studio.config import RunConfig,RunMode,InputPaths,TimeConfig,ScienceConfig
from pb4studio import runner
out=Path(sys.argv[1]); start=float(sys.argv[2]); end=float(sys.argv[3])
EMB=ROOT/'embedded_inputs'/'yongneup_exact20m'
inputs=InputPaths(dem_path=str(EMB/'dem_20m_exact.tif'),climate_nc_path=str(EMB/'YONGNEUP_CHELSA_TRACE21k_ENVICLOUD_RAW_WIDE.csv'),
 soil_depth_path=str(EMB/'soil_depth_20m_exact_m.tif'),soil_texture_path=str(EMB/'soil_texture_20m_exact.tif'),
 basin_polygon_path=str(EMB/'basin_exact20m.geojson'),open_free_shp=str(EMB/'outlet_open_free_exact20m.geojson'),soil_depth_unit='m')
n=int(round((start-end)/0.1))+1
cfg=RunConfig(mode=RunMode.DYNAMIC,inputs=inputs,
 time=TimeConfig(start_ka=start,end_ka=end,interval_kyr=0.1,snapshot_ka=tuple(round(start-0.1*i,1) for i in range(n))),
 resolution_m_override=None,requested_core_count=2,
 science=ScienceConfig(biome4_variant='mckenzie2003',force_compile_biome4=True,validation_accuracy_method='per_output_time',basin_presence_min_fraction=0.01),
 output_dir=str(out))
out.mkdir(parents=True,exist_ok=True); cfg.to_json(out/'run_config.json')
t0=time.time()
def prog(c,i,n,ka):
    if i%10==0 or i==n-1: print(f'{i+1}/{n} {ka:.1f} ka {time.time()-t0:.0f}s',flush=True)
runner.run(cfg,progress_callback=prog)
print('FINISHED',time.time()-t0,flush=True)
