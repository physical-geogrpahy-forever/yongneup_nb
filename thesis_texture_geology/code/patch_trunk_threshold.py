"""본류 칸에도 모형의 임계경사 규칙을 적용한다.  쓰는 법: python patch_trunk_threshold.py <pb4studio 폴더> (patch_trunk_incision.py 다음)
본류 칸은 고정 칸이라 threshold_slope_adjustment 가 낮추지 않는다. 옆 칸보다 Sc x 칸 크기 넘게 높은 본류 칸이 있으면 Eq.20/21 이 멈춘다.
멈춘 그 순간에만 그런 칸을 이웃 고도 + Sc x 칸 크기 - 모형의 단계 허용값으로 낮추고(낮춘 만큼 본류의 초기 고도에도 반영해 다음 시점에 되돌아가지 않음) 다시 계산한다. 멈추지 않는 조각의 계산은 비트까지 그대로."""
import sys
p = sys.argv[1].rstrip("/") + "/runner.py"; s = open(p, encoding="utf-8").read(); assert "_trunk_limit" not in s
a = "            except (FloatingPointError, OverflowError) as exc:\n"; assert s.count(a) == 1
s = s.replace(a, a + "                if _TRUNK and \"supercritical face\" in str(exc):\n                    _z, _b = _trunk_limit(cfg, z, b, h, land, boundary_cfg, dx_m, fluvial_tol)\n                    if _z is not z:\n                        z, b = _z, _b\n                        continue\n")
s += '''

def _trunk_limit(cfg, z, b, h, land, bc, dx_m, step_tol):
    from .pelletier_geomorph import threshold_slope_adjustment
    m = _TRUNK["m"]; land = np.asarray(land, dtype=bool); sc = float(cfg.hillslope_critical_slope); dx = float(dx_m)
    top = sc * dx - float(step_tol)   # 한 세부 단계에서 옆 칸이 낮아질 수 있는 최대치(모형의 단계 허용값)만큼 여유
    for _ in range(1000):
        e = np.where(land, threshold_slope_adjustment(cfg, z, b, h, land, bc, dx)[0], np.inf)
        q = np.pad(e, 1, constant_values=np.inf); lo = np.minimum(np.minimum(q[:-2, 1:-1], q[2:, 1:-1]), np.minimum(q[1:-1, :-2], q[1:-1, 2:]))
        v = m & land & (z - lo > top + 1e-9)
        if not v.any():
            return z, b
        z = np.array(z); b = np.array(b); zo = z[v]; z[v] = np.minimum(zo, lo[v] + top); _TRUNK["z0"][v] -= zo - z[v]; b[v] = z[v] - np.asarray(h)[v]
        print("[trunk] 임계경사로 낮춘 본류 칸", int(v.sum()), flush=True)
    raise RuntimeError("본류 임계경사 조정이 끝나지 않음")
'''
open(p, "w", encoding="utf-8").write(s); print("적용:", p)
