"""run_any.py 를 함수별 시간 기록과 함께 돌린다. 중간에 끝내도(SIGTERM) 그때까지의 기록을 남긴다.

사용: python prof_run.py <기록 파일> <run_any.py 경로> <패키지> <설정 json> <출력 폴더> <mode>
"""
import sys, cProfile, pstats, runpy, signal


def _term(*_):
    raise KeyboardInterrupt


signal.signal(signal.SIGTERM, _term)
out = sys.argv[1]
sys.argv = sys.argv[2:]
pr = cProfile.Profile()
try:
    pr.runcall(runpy.run_path, sys.argv[0], run_name="__main__")
except KeyboardInterrupt:
    print("중단됨: 그때까지의 시간 기록을 남김", flush=True)
finally:
    pr.dump_stats(out)
    st = pstats.Stats(out)
    rows = []
    for (fn, ln, name), (cc, nc, tt, ct, _callers) in st.stats.items():
        if any(k in name for k in ("run_biome4", "update_pelletier_strict", "threshold_slope", "fluvial", "hillslope", "priority_flood",
                                   "lower_envelope", "mfd", "d8_", "sand_route", "climate_arrays_for_time", "build_soil_arrays", "age_step", "write", "save")):
            rows.append((ct, tt, nc, name, fn.split("/")[-1]))
    for ct, tt, nc, name, fn in sorted(rows, reverse=True)[:22]:
        print("%9.1f초 누적 %8.1f초 자체 %7d회  %s (%s)" % (ct, tt, nc, name, fn), flush=True)
