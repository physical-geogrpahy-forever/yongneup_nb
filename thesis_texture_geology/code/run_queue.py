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
    def busy():
        # 이 컴퓨터에서 돌고 있는 run_any.py 전체 수(다른 대기열이 띄운 것 포함)
        r = subprocess.run("pgrep -af run_any.py", shell=True, capture_output=True, text=True).stdout.strip().split("\n")
        return sum(1 for l in r if "/tools/run_any.py" in l and "pgrep" not in l)
    while todo and max(len(running), busy()) < maxpar:
        j = todo.pop(0); out = O + "/" + j["name"]
        if os.path.exists(out + ".log") and "FINISHED" in open(out + ".log").read():
            done.append([j["name"], "already", 0]); continue
        shutil.rmtree(out, ignore_errors=True)
        e = dict(os.environ); e.update(j["env"])
        if "PB4_SUBSTEP_LOG" in e and os.path.exists(e["PB4_SUBSTEP_LOG"]): os.remove(e["PB4_SUBSTEP_LOG"])
        p = subprocess.Popen([sys.executable, "-W", "ignore", spec["run_any"], j["pkg"], j["cfg"], out, "dynamic"], env=e, stdout=open(out + ".log", "w"), stderr=subprocess.STDOUT)
        running.append((j, p, time.time()))
        time.sleep(30)  # 동시에 시작하면 BIOME4 라이브러리 컴파일이 겹쳐 실패함(undefined symbol: biome4_)
    status(); time.sleep(20)
status()
