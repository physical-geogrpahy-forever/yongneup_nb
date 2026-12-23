"""runner.py 에 세부 단계 기록을 더한다(계산은 바꾸지 않음). 사용: python patch_substep_log.py <runner.py 경로>
환경변수 PB4_SUBSTEP_LOG 에 파일 경로를 주면 시도마다 한 줄:
dt_kyr, 남은 kyr, 사면 안정 dt_kyr, 하천 최대 변화 m, 사면 최대 변화 m, 임계경사 조정 최대 m, 걸린 초"""
import sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
if "PB4_SUBSTEP_LOG" in s:
    print("이미 적용됨"); sys.exit(0)
A = "                    max_process_change = max(\n"
B = "                z_try, b_try, h_try, diag = update_pelletier_strict(\n"
assert s.count(A) == 1 and s.count(B) == 1
LOG = '''                    if os.environ.get("PB4_SUBSTEP_LOG"):
                        import time as _time
                        with open(os.environ["PB4_SUBSTEP_LOG"], "a") as _f:
                            _f.write("%.6g,%.6g,%.6g,%.6g,%.6g,%.6g,%.2f\\n" % (dt, remaining, stable_dt, max_fluvial_change, max_hillslope_change, max_threshold_change, _time.time() - _t_try))
'''
T = '''                import time as _time
                _t_try = _time.time()
'''
s = s.replace(B, T + B, 1).replace(A, LOG + A, 1)
assert "import os" in s
open(p, "w", encoding="utf-8").write(s); print("적용")
