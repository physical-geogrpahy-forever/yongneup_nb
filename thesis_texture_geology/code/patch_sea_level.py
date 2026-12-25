"""시점별 해수면을 기준면으로 두는 경계 조건.  쓰는 법: python patch_sea_level.py <pb4studio 폴더>
PB4_SEA_LEVEL_CSV=<csv 경로>(열: age_ka, sea_level_m; 현재 해수면 기준)를 주면 켜짐. 주지 않으면 계산은 그대로.
각 시점에서 지표 고도가 그 시점 해수면 이하인 칸을 바다로 본다. 바다 칸은 고도를 해수면에 두고 고정 기준면 칸(열린 경계)으로 넣는다.
해수면이 다시 내려가 드러나면 잠기기 전의 지표 고도로 되돌린다. 식과 계수는 바꾸지 않는다(Pelletier et al. 2013 [38]의 고정 기준면 경계를 시점별로 옮김).
결과 폴더에 sea_level_log.csv(시점, 해수면, 바다 칸 수)와 sea_mask_cube.npz 를 남긴다."""
import sys
p = sys.argv[1].rstrip("/") + "/runner.py"; s = open(p).read()
assert "PB4_SEA_LEVEL_CSV" not in s, "이미 적용됨"
old = ("            z, b, h, geomorph_stats = _advance_geomorph_interval_adaptive(\n"
       "                geomorph_cfg, z, b, h, igrid.land, boundary_cfg, eemt, agb,\n")
assert s.count(old) == 1, "넣을 자리를 찾지 못함"
new = ("            _bc_t = boundary_cfg\n"
       "            if os.environ.get(\"PB4_SEA_LEVEL_CSV\"):\n"
       "                z, b, _bc_t = _sea_apply(float(ka), z, b, h, igrid.land, boundary_cfg, res_dir, uplift_m_per_kyr=float(geomorph_cfg.uplift_m_per_kyr))\n"
       "            z, b, h, geomorph_stats = _advance_geomorph_interval_adaptive(\n"
       "                geomorph_cfg, z, b, h, igrid.land, _bc_t, eemt, agb,\n")
helper = '''

# ---- 시점별 해수면 경계 (PB4_SEA_LEVEL_CSV) ----
_SEA = {"tab": None, "ground": None, "last_ka": None, "log": [], "masks": []}


def _sea_boundary(base, sea):
    """원래 경계 설정의 사본에 바다 칸을 열린 경계(OPEN_FREE)로 표시한다. 흐름, 사면, 고정 칸 계산이 모두 같은 경계를 쓴다."""
    import dataclasses
    from .boundary import BoundaryType
    bt = np.array(base.boundary_type, dtype=np.uint8, copy=True)
    bt[np.asarray(sea, dtype=bool)] = int(BoundaryType.OPEN_FREE)
    return dataclasses.replace(base, boundary_type=bt)


def _sea_level_m(ka):
    if _SEA["tab"] is None:
        t = np.genfromtxt(os.environ["PB4_SEA_LEVEL_CSV"], delimiter=",", names=True)
        o = np.argsort(t["age_ka"]); _SEA["tab"] = (np.asarray(t["age_ka"], dtype="float64")[o], np.asarray(t["sea_level_m"], dtype="float64")[o])
    a, v = _SEA["tab"]
    return float(np.interp(ka, a, v))


def _sea_apply(ka, z, b, h, land, boundary_cfg, res_dir, uplift_m_per_kyr=0.0):
    L = _sea_level_m(ka)
    z = np.array(z, dtype="float64", copy=True); b = np.array(b, dtype="float64", copy=True)
    if _SEA["ground"] is None:
        _SEA["ground"] = np.full(z.shape, np.nan)
    g = _SEA["ground"]
    if _SEA["last_ka"] is not None:                    # 잠긴 칸의 지표도 같은 융기율로 솟는다
        g += float(uplift_m_per_kyr) * (_SEA["last_ka"] - float(ka))
    _SEA["last_ka"] = float(ka)
    was = np.isfinite(g)
    ground = np.where(was, g, z)                      # 잠긴 칸은 잠기기 전 지표 고도
    sea = np.asarray(land, dtype=bool) & np.isfinite(ground) & (ground <= L)
    newly = sea & ~was; g[newly] = z[newly]           # 새로 잠김: 지표 고도 보관
    back = was & ~sea                                 # 다시 드러남: 보관한 고도로 되돌림
    if np.any(back):
        z[back] = g[back]; b[back] = z[back] - np.asarray(h)[back]; g[back] = np.nan
    if np.any(sea):
        z[sea] = L; b[sea] = L - np.asarray(h)[sea]
    _SEA["log"].append((float(ka), L, int(sea.sum()))); _SEA["masks"].append(sea.copy())
    try:
        np.savetxt(res_dir / "sea_level_log.csv", np.array(_SEA["log"]), delimiter=",", header="age_ka,sea_level_m,sea_cells", comments="", fmt="%.4f")
        np.savez_compressed(res_dir / "sea_mask_cube.npz", times_ka=np.array([r[0] for r in _SEA["log"]]), sea_level_m=np.array([r[1] for r in _SEA["log"]]), sea=np.stack(_SEA["masks"]))
    except Exception as e:  # 기록 실패가 계산을 멈추지 않게
        print("sea log 저장 실패:", e, flush=True)
    return z, b, (_sea_boundary(boundary_cfg, sea) if np.any(sea) else boundary_cfg)
'''
open(p, "w").write(s.replace(old, new) + helper); print("적용:", p)
