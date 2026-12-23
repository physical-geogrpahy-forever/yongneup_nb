"""계산 간격 판정에서 퇴적을 따로 다루는 스위치와 세부 단계 기록의 추가 열.
쓰는 법: python patch_dep_tol.py <pb4studio 폴더>
PB4_FLUVIAL_DEP_TOL_M: 주면 퇴적 깊이는 이 값(m)과 비교하고, 침식은 원래 허용값과 비교한다. 없으면 원래대로(침식과 퇴적 가운데 큰 값을 원래 허용값과 비교).
세부 단계 기록(PB4_SUBSTEP_LOG)에 침식 최대값과 그 칸(행, 열), 퇴적 최대값과 그 칸을 덧붙인다."""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / "runner.py"; s = p.read_text(encoding="utf-8")
if "PB4_FLUVIAL_DEP_TOL_M" not in s:
    a = '''                    max_fluvial_change = (
                        float(np.nanmax(np.maximum(freg + fbed, fdep)[active])) if np.any(active) else 0.0
                    )
'''
    b = '''                    _dep_tol = os.environ.get("PB4_FLUVIAL_DEP_TOL_M", "").strip()
                    if _dep_tol:
                        # 퇴적은 따로 준 허용값에 맞춰 환산해 같은 판정식에 넣는다.
                        max_fluvial_change = (
                            float(np.nanmax(np.maximum(freg + fbed, fdep * (fluvial_tol / float(_dep_tol)))[active])) if np.any(active) else 0.0
                        )
                    else:
                        max_fluvial_change = (
                            float(np.nanmax(np.maximum(freg + fbed, fdep)[active])) if np.any(active) else 0.0
                        )
'''
    assert s.count(a) == 1; s = s.replace(a, b)
if "float(_er.ravel()[_ie])" not in s:
    a = '''                            _f.write("%.6g,%.6g,%.6g,%.6g,%.6g,%.6g,%.2f\\n" % (dt, remaining, stable_dt, max_fluvial_change, max_hillslope_change, max_threshold_change, _time.time() - _t_try))'''
    b = '''                            _er = np.where(active, freg + fbed, 0.0); _dp = np.where(active, fdep, 0.0)
                            _ie = int(np.argmax(_er)); _id = int(np.argmax(_dp)); _nc = _er.shape[1]
                            _f.write("%.6g,%.6g,%.6g,%.6g,%.6g,%.6g,%.2f,%.6g,%d,%d,%.6g,%d,%d\\n" % (dt, remaining, stable_dt, max_fluvial_change, max_hillslope_change, max_threshold_change, _time.time() - _t_try, float(_er.ravel()[_ie]), _ie // _nc, _ie % _nc, float(_dp.ravel()[_id]), _id // _nc, _id % _nc))'''
    assert s.count(a) == 1; s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("patch_dep_tol: 적용됨")
