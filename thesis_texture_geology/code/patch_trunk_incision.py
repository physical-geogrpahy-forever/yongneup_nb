"""큰 하천 칸을 관측 하각률로 낮아지는 기준면 칸(OPEN_FREE)으로 두는 스위치.  쓰는 법: python patch_trunk_incision.py <pb4studio 폴더>
PB4_TRUNK_INCISION_NPZ=<npz>(trunk: 참/거짓, rate_m_per_kyr)를 주면 켜짐. 없으면 계산은 그대로.
본류 고도 = 초기 고도 + (융기율 - 하각률) x 지난 시간. 바다 높이 0 m 아래로는 내리지 않음. 본류 칸의 토심과 식생은 해석하지 않는다."""
import sys, re
p = sys.argv[1].rstrip("/") + "/runner.py"; s = open(p, encoding="utf-8").read()
assert "PB4_TRUNK_INCISION_NPZ" not in s, "이미 적용됨"
m = re.findall(r"            z, b, h, geomorph_stats = _advance_geomorph_interval_adaptive\(\n                geomorph_cfg, z, b, h, igrid\.land, (boundary_cfg|_bc_t), eemt, agb,\n", s)
assert len(m) == 1, "넣을 자리를 찾지 못함"
old = "            z, b, h, geomorph_stats = _advance_geomorph_interval_adaptive(\n                geomorph_cfg, z, b, h, igrid.land, %s, eemt, agb,\n" % m[0]
new = ("            _bc_u = %s\n            if os.environ.get(\"PB4_TRUNK_INCISION_NPZ\"):\n"
       "                z, b, _bc_u = _trunk_apply(float(ka), z, b, h, %s, float(geomorph_cfg.uplift_m_per_kyr))\n" % (m[0], m[0])) + old.replace(m[0], "_bc_u")
helper = '''

_TRUNK = {}


def _trunk_apply(ka, z, b, h, base, uplift):
    import dataclasses
    from .boundary import BoundaryType
    if not _TRUNK:
        d = np.load(os.environ["PB4_TRUNK_INCISION_NPZ"]); _TRUNK.update(m=d["trunk"].astype(bool), r=d["rate_m_per_kyr"], z0=np.array(z, dtype="float64"), ka0=ka)
    m = _TRUNK["m"]; z0 = _TRUNK["z0"]
    zt = np.maximum(z0 + (uplift - _TRUNK["r"]) * (_TRUNK["ka0"] - ka), np.minimum(z0, 0.0))
    z = np.array(z, dtype="float64"); b = np.array(b, dtype="float64"); z[m] = zt[m]; b[m] = zt[m] - np.asarray(h)[m]
    bt = np.array(base.boundary_type, dtype=np.uint8, copy=True); bt[m] = int(BoundaryType.OPEN_FREE)
    return z, b, dataclasses.replace(base, boundary_type=bt)
'''
open(p, "w", encoding="utf-8").write(s.replace(old, new) + helper); print("적용:", p)
