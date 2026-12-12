import sys, os, json, time
from pathlib import Path
ROOT=Path(sys.argv[1]); sys.path.insert(0,str(ROOT))
from pb4studio.config import RunConfig
from pb4studio import runner
base=sys.argv[2]; out=Path(sys.argv[3]); mode=sys.argv[4] if len(sys.argv)>4 else None
ref=json.load(open(base))
old=ref['inputs']['dem_path'].split('/embedded_inputs/')[0]
d=json.loads(json.dumps(ref).replace(old,str(ROOT)))
d['output_dir']=str(out)
if mode: d['mode']=mode
out.mkdir(parents=True,exist_ok=True)
p=out/'run_config_input.json'; json.dump(d,open(p,'w'),indent=1)
cfg=RunConfig.from_json(p)
t0=time.time()
def prog(c,i,n,ka):
    if i%10==0 or i==n-1: print(f'{c} {i+1}/{n} {ka:.1f} ka {time.time()-t0:.0f}s',flush=True)
runner.run(cfg,progress_callback=prog)
print('FINISHED',time.time()-t0,flush=True)
