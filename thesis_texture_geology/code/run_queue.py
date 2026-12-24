"""실행 목록을 차례로 돌린다(동시에 maxpar 개).  쓰는 법: python run_queue.py <jobs.json> <maxpar>
jobs.json: {"run_any": 경로, "out": 출력 폴더, "jobs": [{"name", "pkg", "cfg", "env": {...}}]}.  상태는 <jobs.json>.status 에 적는다."""
import json, os, subprocess, sys, time, shutil
spec = json.load(open(sys.argv[1])); maxpar = int(sys.argv[2]); O = spec["out"]
todo = list(spec["jobs"]); running = []; done = []
def status():
    json.dump({"time": time.strftime("%H:%M:%S"), "running": [j["name"] for j, _, _ in running], "waiting": [j["name"] for j in todo], "done": done}, open(sys.argv[1] + ".status", "w"), ensure_ascii=False)
while todo or running:
    for item in running[:]:
        j, p, t0 = item
        if p.poll() is not None:
            running.remove(item); done.append([j["name"], p.returncode, round(time.time() - t0)])
    while todo and len(running) < maxpar:
        j = todo.pop(0); out = O + "/" + j["name"]
        if os.path.exists(out + ".log") and "FINISHED" in open(out + ".log").read():
            done.append([j["name"], "already", 0]); continue
        shutil.rmtree(out, ignore_errors=True)
        e = dict(os.environ); e.update(j["env"])
        if "PB4_SUBSTEP_LOG" in e and os.path.exists(e["PB4_SUBSTEP_LOG"]): os.remove(e["PB4_SUBSTEP_LOG"])
        p = subprocess.Popen([sys.executable, "-W", "ignore", spec["run_any"], j["pkg"], j["cfg"], out, "dynamic"], env=e, stdout=open(out + ".log", "w"), stderr=subprocess.STDOUT)
        running.append((j, p, time.time()))
    status(); time.sleep(20)
status()
