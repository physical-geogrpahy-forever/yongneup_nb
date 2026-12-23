"""추가 C 셋째 안(DESIGN_STAGE2C_COUPLED_KO.md)을 pb4studio 폴더에 넣는다.
쓰는 법: python patch_coupled.py <pb4studio 폴더>
스위치: PB4_FLUVIAL_COUPLED=1 과 PB4_FLUVIAL_KAPPA > 0, 자기 칸 고도에 대한 음해법은 PB4_FLUVIAL_IMPLICIT=1 (토성 기록 PB4_TEXTURE_LEDGER=1 필요, 컴파일된 반복문 필요).
스위치를 주지 않으면 계산은 그대로다.
"""
import sys
from pathlib import Path

d = Path(sys.argv[1])

C_NEW = r'''
/* ---- 기반암 하도와 충적 하도의 전환 (Pelletier 2008 Coupled1D 의 규칙, 모래에 적용) ----
 * qs: 들어온 모래(0 으로 시작), sup: 이 칸에서 깎이면 나올 모래, cap: 운반 능력 (모두 m3).
 * cap >= qin + sup: 모두 깎고 모두 내려보냄(phi = 1).  qin < cap < qin + sup: phi = (cap - qin)/sup, 나가는 양 = cap.
 * cap <= qin: 깎지 않음(phi = 0), qin - cap 이 쌓임, 나가는 양 = cap.
 * implicit = 1 이면 위 양을 자기 칸 고도에 대한 음해법으로 구한다(z: 실제 지표, capk: 경사 1 당 능력, lowm: phi = 1 일 때 낮아지는 깊이 m).
 * qts: 이 칸의 공급이 싣고 가는 값(부피 곱), qt: 들어온 흐름의 값(0 으로 시작). */
void sand_route_coupled(const double *zr, const uint8_t *ok, const uint8_t *is_open,
                        int nrows, int ncols, double dx, double p,
                        const int64_t *order, int64_t n_order,
                        const double *cap, const double *sup,
                        double *qs, double *dep, double *phi,
                        int nt, const double *qts, double *qt, double *dep_t, double *out,
                        int implicit, const double *z, const double *capk, const double *lowm) {
    init_ndf();
    int64_t ncell = (int64_t)nrows * ncols;
    double cell = dx * dx;
    double exported = 0.0, pits = 0.0, entr = 0.0;
    double w[8]; int64_t rj[8];
    for (int64_t q = 0; q < n_order; q++) {
        int64_t i = order[q];
        int r = (int)(i / ncols), c = (int)(i % ncols);
        double q_in = qs[i], s_here = sup[i];
        if (q_in + s_here <= 0.0) continue;
        if (is_open[i]) { exported += q_in + s_here; entr += s_here; continue; }
        double cp = cap[i] > 0.0 ? cap[i] : 0.0;
        double z0 = zr[i];
        int n = 0; double smax = 0.0, lst = dx;
        for (int dd = 0; dd < 8; dd++) {
            int rr = r + NDR[dd], cc = c + NDC[dd];
            if (rr < 0 || rr >= nrows || cc < 0 || cc >= ncols) continue;
            int64_t j = (int64_t)rr * ncols + cc;
            if (!ok[j]) continue;
            double s = (z0 - zr[j]) / (dx * NDF[dd]);
            if (s > 0.0) { rj[n] = j; w[n] = pow(s, p); n++; if (s > smax) { smax = s; lst = dx * NDF[dd]; } }
        }
        double tw = n > 0 ? np_sum_small(w, n) : 0.0;
        int pit = !(isfinite(tw) && tw > 0.0);
        if (pit) { cp = 0.0; pits += 1.0; }
        double f, q_out, d_vol;
        if (!implicit || pit) {
            if (cp >= q_in + s_here) { f = 1.0; q_out = q_in + s_here; d_vol = 0.0; }
            else if (cp > q_in) { f = (cp - q_in) / s_here; q_out = cp; d_vol = 0.0; }
            else { f = 0.0; q_out = cp; d_vol = q_in - cp; }
        } else {
            /* 자기 칸 고도에 대한 음해법: 칸이 dz 만큼 오르내리면 능력이 capk*dz/lst 만큼 변한다(nt = 1).
             * 와지를 채운 면 아래에 있는 칸(zr > z)은 채워질 때까지 경사가 변하지 않는다. */
            double kl = capk[i] / lst;
            double head = zr[i] - z[i]; if (head < 1e-9) head = 0.0;
            double ce = cp - q_in;
            double drop = head > 0.0 ? 0.0 : kl * lowm[i];
            if (ce >= s_here + drop) { f = 1.0; q_out = q_in + s_here; d_vol = 0.0; }
            else if (ce > 0.0) {
                double x = head > 0.0 ? ce : ce / (1.0 + kl * lowm[i] / s_here);
                f = x / s_here; q_out = q_in + x; d_vol = 0.0;
            } else {
                double d_exp = -ce, fill = head * cell;
                d_vol = d_exp <= fill ? d_exp : fill + (d_exp - fill) / (1.0 + kl / cell);
                f = 0.0; q_out = q_in - d_vol;
            }
        }
        phi[i] = f;
        dep[i] = d_vol / cell;
        entr += f * s_here;
        double keep = d_vol > 0.0 ? q_out / q_in : 1.0;
        if (d_vol > 0.0) for (int k = 0; k < nt; k++) dep_t[k * ncell + i] = qt[k * ncell + i] / q_in;
        if (q_out > 0.0) {
            for (int m = 0; m < n; m++) {
                double share = w[m] / tw;
                qs[rj[m]] += q_out * share;
                for (int k = 0; k < nt; k++)
                    qt[k * ncell + rj[m]] += (qt[k * ncell + i] * keep + f * qts[k * ncell + i]) * share;
            }
        }
    }
    out[0] = exported; out[1] = pits; out[2] = entr;
}
'''

PY_NEW = '''
def fluvial_sand_coupled(cfg, z, land, boundary_cfg, dx_m, sand_supply_m, capacity_m3, tracer_fields=None, implicit=False, capacity_per_slope_m3=None, lowering_m=None):
    """기반암 하도와 충적 하도의 전환 (설계서 DESIGN_STAGE2C_COUPLED_KO.md).

    운반 능력은 Pelletier 2012 ESPL 식 (9)-(10), 전환은 Pelletier 2008 Coupled1D 73-84줄의 규칙.
    sand_supply_m: Pelletier 2013 식으로 깎으면 이 칸에서 나올 모래(토양 두께 환산, m).
    돌려주는 값: 퇴적 깊이(m), {이름: 퇴적물의 값}, 감사용 dict, 깎는 비율 phi(0~1).
    """
    land = np.asarray(land, dtype=bool)
    route, _, _, _, open_cells = _routing_surface_to_boundaries(
        z=z, land=land, boundary_cfg=boundary_cfg, dx_m=dx_m,
        sink_fill_enabled=bool(getattr(cfg, "sink_fill_enabled", True)),
    )
    zr = _as_float_array(route)
    ok = land & np.isfinite(zr)
    nrows, ncols = zr.shape
    open_set = {(int(r), int(c)) for r, c in open_cells}
    cell = float(dx_m) ** 2
    p = float(getattr(cfg, "mfd_slope_exponent", 1.10))
    _L = _ck.lib()
    if _L is None:
        raise RuntimeError("PB4_FLUVIAL_COUPLED=1 은 컴파일된 반복문(PB4_CKERNEL)이 있어야 한다")
    sup = np.ascontiguousarray(np.where(ok, np.maximum(_as_float_array(sand_supply_m), 0.0), 0.0) * cell, dtype=np.float64)
    cap = np.ascontiguousarray(np.where(ok, np.maximum(_as_float_array(capacity_m3), 0.0), 0.0), dtype=np.float64)
    names = list(tracer_fields.keys()) if tracer_fields else []
    _nt = len(names)
    qts = np.ascontiguousarray(np.stack([sup * np.where(ok, _as_float_array(tracer_fields[k]), 0.0) for k in names]), dtype=np.float64) if _nt else np.zeros(1)
    qt = np.zeros((_nt,) + zr.shape, dtype=np.float64) if _nt else np.zeros(1)
    dt_ = np.zeros((_nt,) + zr.shape, dtype=np.float64) if _nt else np.zeros(1)
    qs = np.zeros(zr.shape, dtype=np.float64)
    dep = np.zeros(zr.shape, dtype=np.float64)
    phi = np.ones(zr.shape, dtype=np.float64)
    valid = np.flatnonzero(ok.ravel())
    order = valid[np.argsort(zr.ravel()[valid], kind="mergesort")[::-1]]
    _zr = _ck.f64(zr)
    _okc = _ck.u8(ok)
    _om = _ck.open_mask(zr.shape, open_set)
    _ord = _ck.i64a(order)
    _out = np.zeros(3, dtype=np.float64)
    _zs = np.ascontiguousarray(np.where(ok, _as_float_array(z), 0.0), dtype=np.float64)
    _capk = np.ascontiguousarray(np.where(ok, np.maximum(_as_float_array(capacity_per_slope_m3), 0.0), 0.0), dtype=np.float64) if implicit else np.zeros(1)
    _lowm = np.ascontiguousarray(np.where(ok, np.maximum(_as_float_array(lowering_m), 0.0), 0.0), dtype=np.float64) if implicit else np.zeros(1)
    _L.sand_route_coupled(_ck.ptr(_zr), _ck.ptr(_okc), _ck.ptr(_om), nrows, ncols, float(dx_m), p,
                          _ck.ptr(_ord), _ord.size, _ck.ptr(cap), _ck.ptr(sup),
                          _ck.ptr(qs), _ck.ptr(dep), _ck.ptr(phi),
                          _nt, _ck.ptr(qts), _ck.ptr(qt), _ck.ptr(dt_), _ck.ptr(_out),
                          1 if implicit else 0, _ck.ptr(_zs), _ck.ptr(_capk), _ck.ptr(_lowm))
    exported = float(_out[0])
    entr = float(_out[2])
    depv = float(np.sum(dep)) * cell
    resid = abs(entr - depv - exported)
    rel = resid / entr if entr > 0.0 else 0.0
    a = FLUVIAL_SAND_AUDIT
    a["calls"] += 1
    a["max_rel_residual"] = max(a["max_rel_residual"], rel)
    a["entrained_m3"] += entr
    a["deposited_m3"] += depv
    a["exported_m3"] += exported
    a["pit_cells"] += int(_out[1])
    a["alluvial_cells"] = a.get("alluvial_cells", 0) + int(np.count_nonzero(ok & (phi < 1.0)))
    return dep, {k: dt_[i] for i, k in enumerate(names)}, {"entrained_m3": entr, "deposited_m3": depv, "exported_m3": exported, "rel_residual": rel}, phi

'''

OLD_CALL = '''        sand_dep, _dep_t, _c_audit = fluvial_sand_deposition(
            cfg, z_state, land, boundary_cfg, dx_m, area_m2, _supply, _g_dep,
            tracer_fields={"age_kyr": ledger.age_kyr * _w, "tpe_kj_m2": ledger.tpe_kj_m2 * _w},
            capacity_m3=_cap,
        )
'''
NEW_CALL = '''        if _kappa > 0.0 and os.environ.get("PB4_FLUVIAL_COUPLED", "0").strip() == "1":
            # 셋째 안: 운반 능력이 모자란 칸은 깎는 양(e_reg, e_bed)을 비율 phi 로 줄인다.
            _imp = os.environ.get("PB4_FLUVIAL_IMPLICIT", "0").strip() == "1"
            if _imp and _nt != 1.0:
                raise ValueError("PB4_FLUVIAL_IMPLICIT=1 은 nt = 1 일 때만 쓴다")
            sand_dep, _dep_t, _c_audit, _phi = fluvial_sand_coupled(
                cfg, z_state, land, boundary_cfg, dx_m, _supply, _cap,
                tracer_fields={"age_kyr": ledger.age_kyr * _w, "tpe_kj_m2": ledger.tpe_kj_m2 * _w},
                implicit=_imp,
                capacity_per_slope_m3=np.where(land & np.isfinite(_kappa * _a ** _pt * _wd), _kappa * _a ** _pt * _wd * float(dt_kyr), 0.0),
                lowering_m=e_reg + e_bed,
            )
            _phi = np.where(land, _phi, 1.0)
            e_reg = e_reg * _phi
            e_bed = e_bed * _phi
            h_new = h_after_hillslope - e_reg
        else:
            sand_dep, _dep_t, _c_audit = fluvial_sand_deposition(
                cfg, z_state, land, boundary_cfg, dx_m, area_m2, _supply, _g_dep,
                tracer_fields={"age_kyr": ledger.age_kyr * _w, "tpe_kj_m2": ledger.tpe_kj_m2 * _w},
                capacity_m3=_cap,
            )
'''

def once(s, old, new, what):
    if s.count(old) != 1:
        raise SystemExit("자리를 찾지 못함: " + what + " (%d곳)" % s.count(old))
    return s.replace(old, new)

p = d / "geomorph_kernels.c"; s = p.read_text(encoding="utf-8")
if "sand_route_coupled" not in s:
    p.write_text(s.rstrip("\n") + "\n" + C_NEW, encoding="utf-8")
p = d / "ckernels.py"; s = p.read_text(encoding="utf-8")
if "sand_route_coupled" not in s:
    s = once(s, "    L.sand_route.restype = None\n",
             "    L.sand_route.restype = None\n    L.sand_route_coupled.argtypes = [P, P, P, i32, i32, d, d, P, i64, P, P, P, P, P, i32, P, P, P, P, i32, P, P, P]\n    L.sand_route_coupled.restype = None\n", "ckernels sand_route")
    p.write_text(s, encoding="utf-8")
p = d / "pelletier_geomorph.py"; s = p.read_text(encoding="utf-8")
if "fluvial_sand_coupled" not in s:
    s = once(s, "\nP0_EEMT_OVERRIDE_MJ = None\n", PY_NEW + "\nP0_EEMT_OVERRIDE_MJ = None\n", "P0_EEMT_OVERRIDE_MJ")
    s = once(s, OLD_CALL, NEW_CALL, "fluvial_sand_deposition 호출")
    p.write_text(s, encoding="utf-8")
print("patch_coupled: 적용됨", d)
