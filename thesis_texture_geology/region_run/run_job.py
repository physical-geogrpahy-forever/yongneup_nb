"""서버 한 대에서 여러 조각을 동시에 돌린다.  쓰는 법: python run_job.py <자료 폴더> <작업 폴더> <결과 폴더> <동시 수> <조각 번호 또는 yn, ynfast ...>
yn = 용늪 논문 실행(원래 한계값), 기준 결과(FINAL_STATE_CUBE.npz)와 칸마다 비교. 결과: 조각마다 u###.npz(칸 값만)와 요약 json."""
import sys, os, json, time, zipfile, subprocess, glob, platform, threading, hashlib, numpy as np, rasterio
from concurrent.futures import ThreadPoolExecutor
D, W, O, N = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]), int(sys.argv[4]); U = sys.argv[5:]; PKN = "PB4Studio_v6.6.3_CHELSA21K"
R = os.path.abspath(D + "/../.."); FN = R + "/pb4_chelsa21k/results/final_fab30_fg_sg250_awc_20261212"; os.makedirs(O, exist_ok=True)
for n in ("model_region", "model_paper"): zipfile.ZipFile(f"{D}/{n}.zip").extractall(f"{W}/{n}")
cpu = [l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")][0]
def rss(pid):
    try: return int([l for l in open(f"/proc/{pid}/status") if l.startswith("VmHWM")][0].split()[1]) / 1024
    except Exception: return 0
def one(u):
    tag = u if u.startswith("yn") else "u%03d" % int(u.rstrip("ab")); w = f"{W}/{u}"; os.makedirs(w)
    e = {k: v for k, v in os.environ.items() if not k.startswith("PB4_")}; e.update(OMP_NUM_THREADS="1", BIOME4_OPENMP_THREADS="1", PB4_CK_THREADS="1", PB4_CKERNEL_DIR=w + "/ck"); os.makedirs(w + "/ck")
    if tag.startswith("yn"):
        subprocess.check_call(["cp", "-r", f"{W}/model_paper", w + "/pkg"]); pk = w + "/pkg/" + PKN; cfg = D + "/cfg_yn.json"
        if u == "ynfast": subprocess.check_call([sys.executable, R + "/thesis_texture_geology/code/patch_biome4_speed.py", pk + "/fortran_src/biome4_original_4_2b2.f"])
        e.update(PB4_AWC_PROFILE_NPY=FN + "/inputs_main/awc_profile_bilinear.npy", PB4_OUTLET_FIXED_GRADIENT="0.16833")
    else:
        t = subprocess.check_output([sys.executable, D + "/make_unit.py", D, f"{W}/model_region/{PKN}", u.rstrip("ab"), w], text=True); print(t, flush=True); pk = w + "/pkg"; cfg = D + "/cfg_region.json"
        if float(t.split("위도 ")[1].split()[0]) < 38: subprocess.check_call(["cp", D + "/AUX_BEYER_CLOUD_SOUTH.csv", pk + "/embedded_inputs/yongneup_exact20m/AUX_BEYER_CLOUD_0_21KA.csv"])
        e.update(PB4_AWC_PROFILE_NPY=w + "/awc.npy", PB4_CLIMATE_GRID_NPZ=w + "/clim.npz", PB4_CLIMATE_GRID_INDEX_NPY=w + "/ci.npy", PB4_TRUNK_INCISION_NPZ=w + "/trunk.npz")
    if os.environ.get("RG_CFG"): cfg = os.environ["RG_CFG"]
    t0 = time.time(); p = subprocess.Popen([sys.executable, D + "/run_any.py", pk, cfg, w + "/out", "dynamic"], env=e, stdout=open(w + "/log", "w"), stderr=subprocess.STDOUT); mx = 0
    while p.poll() is None: mx = max(mx, rss(p.pid)); time.sleep(2)
    s = dict(unit=u, ok=p.returncode == 0, seconds=round(time.time() - t0), max_mb=round(mx), cpu=cpu, simultaneous=N)
    if p.returncode: s["log"] = open(w + "/log").read()[-1500:]; json.dump(s, open(f"{O}/{u}.json", "w"), ensure_ascii=False); print(s, flush=True); return s
    s["trunk_lowered"] = [l.split()[-1] for l in open(w + "/log") if "[trunk]" in l][:20]
    m = glob.glob(w + "/out/**/model_dynamic", recursive=True)[0]; sn = sorted(glob.glob(m + "/snapshot_*ka"), key=lambda q: -float(q.split("_")[-1][:-2])); ka = np.array([float(q.split("_")[-1][:-2]) for q in sn]); names = sorted(os.path.basename(q)[:-4] for q in glob.glob(sn[0] + "/*.tif")); rd = lambda q: rasterio.open(q).read(1)
    if tag.startswith("yn"):
        c = np.load(FN + "/FINAL_STATE_CUBE.npz"); L = c["dynamic__land"][0]; cmp = {}
        for a, b in (("optpft_node", "optpft"), ("soil_depth_m", "soil_depth_m"), ("vegetation_code", "vegetation_code"), ("npp_node", "npp"), ("eemt_node", "eemt")):
            X = np.stack([rd(f"{q}/{b}.tif")[L] for q in sn]).astype(float); I = [int(abs(c["times_ka"] - k).argmin()) for k in ka]; Y = c["dynamic__" + a][I][:, L].astype(float); X[X < -1e3] = np.nan; q = abs(X - Y); q[np.isnan(X) & np.isnan(Y)] = 0
            cmp[a] = dict(max=float(np.nanmax(q)), n_diff_gt_1e_6=int((~(q <= 1e-6)).sum()), n_diff_gt_1cm=int((~(q <= .01)).sum()), n=int(q.size))
        s["compare_reference"] = cmp
    else:
        un = np.load(D + "/region.npz")["unit"] == int(u.rstrip("ab")); r, k = np.where(un); un = un[r.min() - 1:r.max() + 2, k.min() - 1:k.max() + 2]; o = {}
        for n in names:
            a = np.stack([rd(f"{q}/{n}.tif")[un] for q in sn]); o[n] = a.astype("float32") if a.dtype.kind == "f" else a
        s.update(cells=int(un.sum()), times=len(ka), sha={n: hashlib.md5(o[n].tobytes()).hexdigest()[:10] for n in ("optpft", "soil_depth_m", "elevation_m", "npp") if n in o}, mean_soil_0ka=float(np.nanmean(o["soil_depth_m"][-1])), pft_0ka={int(a): int(b) for a, b in zip(*np.unique(o["optpft"][-1], return_counts=True))})
        np.savez_compressed(f"{O}/{u}.npz", times_ka=ka, row=r, col=k, **o); s["npz_mb"] = round(os.path.getsize(f"{O}/{u}.npz") / 1e6, 1)
    json.dump(s, open(f"{O}/{u}.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(s, ensure_ascii=False), flush=True); subprocess.call(["rm", "-r", w]); return s
with ThreadPoolExecutor(N) as ex: r = list(ex.map(one, U))
sys.exit(0 if all(q["ok"] for q in r) else 1)
