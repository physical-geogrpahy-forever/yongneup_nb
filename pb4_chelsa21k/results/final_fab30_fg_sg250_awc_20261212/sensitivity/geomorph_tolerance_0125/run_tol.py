import sys, json, time
from pathlib import Path
ROOT = Path('/tmp/rerun/awc/PB4Studio_v6.6.3_CHELSA21K'); sys.path.insert(0, str(ROOT))
from pb4studio.config import RunConfig
from pb4studio import runner
tol = float(sys.argv[1]); out = Path(sys.argv[2])
d = json.load(open('/tmp/rerun/out_awc/run_config_input.json'))
d['output_dir'] = str(out); d['mode'] = 'dynamic'
d['science']['geomorph_fluvial_max_change_m'] = tol
out.mkdir(parents=True, exist_ok=True)
p = out / 'run_config_input.json'; json.dump(d, open(p, 'w'), indent=1)
cfg = RunConfig.from_json(p)
assert abs(cfg.science.geomorph_fluvial_max_change_m - tol) < 1e-12
t0 = time.time()
def prog(c, i, n, ka):
    if i % 10 == 0 or i == n - 1: print(f'{c} {i+1}/{n} {ka:.1f} ka {time.time()-t0:.0f}s', flush=True)
runner.run(cfg, progress_callback=prog)
print('FINISHED', time.time() - t0, flush=True)
