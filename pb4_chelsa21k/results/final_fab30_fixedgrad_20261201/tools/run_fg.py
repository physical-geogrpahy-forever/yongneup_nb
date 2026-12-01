import sys, os, json, time
from pathlib import Path
ROOT=Path('/tmp/fg/pkg/PB4Studio_v6.6.3_CHELSA21K'); sys.path.insert(0,str(ROOT))
from pb4studio.config import RunConfig
from pb4studio import runner
ref=json.load(open('/home/claude/physical-geogrpahy-forever/yongneup_nb/pb4_chelsa21k/results/final_fab30_20261113/reference_run/run_config_CHELSA21K.json'))
txt=json.dumps(ref).replace('/home/claude/sc07/PB4Studio_v6.6.3_CHELSA21K',str(ROOT))
d=json.loads(txt)
out=Path(sys.argv[1]); d['output_dir']=str(out)
if len(sys.argv)>3: d['time']['start_ka']=float(sys.argv[2]); d['time']['end_ka']=float(sys.argv[3]); d['time']['snapshot_ka']=[t for t in d['time']['snapshot_ka'] if float(sys.argv[3])<=t<=float(sys.argv[2])]
out.mkdir(parents=True,exist_ok=True)
p=out/'run_config_input.json'; json.dump(d,open(p,'w'),indent=1)
cfg=RunConfig.from_json(p)
t0=time.time()
def prog(c,i,n,ka):
    if i%10==0 or i==n-1: print(f'{c} {i+1}/{n} {ka:.1f} ka {time.time()-t0:.0f}s',flush=True)
runner.run(cfg,progress_callback=prog)
print('FINISHED',time.time()-t0,flush=True)
