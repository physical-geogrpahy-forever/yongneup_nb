"""임계경사 조정의 하한 포락 계산을 격자 구획 가지치기 방식으로 바꾼다(결과는 같음: 같은 후보식의 최솟값).
사용: python patch_envelope_grid.py <pb4studio 폴더>
환경변수 PB4_ENVELOPE_OLD=1 이면 예전 루틴(lower_envelope)을 쓴다(대조용)."""
import sys, os
d = sys.argv[1]
c = open(d + "/geomorph_kernels.c", encoding="utf-8").read()
if "lower_envelope_grid" in c:
    print("이미 적용됨"); sys.exit(0)
C = r'''

/* ---- 같은 하한 포락을 격자에서 구획(B x B) 최솟값으로 가지치기해 구한다 ----
 * low[i] = min( z[i], min_j ( z[j] + sc * hypot((ri-rj)*dx, (ci-cj)*dx) ) ), 후보식은 lower_envelope 와 같다.
 * zg: ny*nx, 육지가 아닌 칸은 +inf.  건너뛰는 후보는 모두 결과를 낮출 수 없는 것뿐이다:
 *   (1) 반지름 (z[i]-전체 최솟값)/(sc*dx)+2 칸 밖의 칸, (2) 구획 최솟값 + sc*최소거리 가 현재 값 이상인 구획. */
void lower_envelope_grid(const double *zg, int32_t ny, int32_t nx, double dx, double sc, int32_t B, double *low) {
    if (B < 1) B = 1;
    int32_t nby = (ny + B - 1) / B, nbx = (nx + B - 1) / B;
    double *bmin = (double *)malloc(sizeof(double) * (size_t)nby * (size_t)nbx);
    double gmin = INFINITY;
    for (int32_t by = 0; by < nby; by++) for (int32_t bx = 0; bx < nbx; bx++) {
        double m = INFINITY;
        int32_t r1 = (by + 1) * B < ny ? (by + 1) * B : ny, c1 = (bx + 1) * B < nx ? (bx + 1) * B : nx;
        for (int32_t r = by * B; r < r1; r++) for (int32_t cc = bx * B; cc < c1; cc++) {
            double v = zg[(int64_t)r * nx + cc]; if (v < m) m = v;
        }
        bmin[(int64_t)by * nbx + bx] = m; if (m < gmin) gmin = m;
    }
    for (int32_t r = 0; r < ny; r++) for (int32_t cidx = 0; cidx < nx; cidx++) {
        double vi = zg[(int64_t)r * nx + cidx];
        low[(int64_t)r * nx + cidx] = vi;
        if (!(vi < INFINITY)) continue;
        double best = vi;
        double rad = (vi - gmin) / (sc * dx);
        int64_t R = (int64_t)rad + 2;
        int64_t r0 = r - R < 0 ? 0 : r - R, r1 = r + R > ny - 1 ? ny - 1 : r + R;
        int64_t c0 = cidx - R < 0 ? 0 : cidx - R, c1 = cidx + R > nx - 1 ? nx - 1 : cidx + R;
        for (int64_t by = r0 / B; by <= r1 / B; by++) for (int64_t bx = c0 / B; bx <= c1 / B; bx++) {
            double m = bmin[by * nbx + bx];
            if (!(m < best)) continue;
            int64_t br0 = by * B, br1 = br0 + B - 1 > ny - 1 ? ny - 1 : br0 + B - 1;
            int64_t bc0 = bx * B, bc1 = bc0 + B - 1 > nx - 1 ? nx - 1 : bc0 + B - 1;
            double gr = 0.0, gc = 0.0;
            if (r < br0) gr = (double)(br0 - r); else if (r > br1) gr = (double)(r - br1);
            if (cidx < bc0) gc = (double)(bc0 - cidx); else if (cidx > bc1) gc = (double)(cidx - bc1);
            if (gr > 0.0 || gc > 0.0) {
                double lb = m + sc * hypot(gr * dx, gc * dx) * 0.999999999;
                if (lb >= best) continue;
            }
            for (int64_t rr = br0; rr <= br1; rr++) for (int64_t cc = bc0; cc <= bc1; cc++) {
                double vj = zg[rr * nx + cc];
                if (vj >= best || !(vj < INFINITY)) continue;
                double dr = ((double)r - (double)rr) * dx;
                double dc = ((double)cidx - (double)cc) * dx;
                double cand = vj + sc * hypot(dr, dc);
                if (cand < best) best = cand;
            }
        }
        low[(int64_t)r * nx + cidx] = best;
    }
    free(bmin);
}
'''
open(d + "/geomorph_kernels.c", "w", encoding="utf-8").write(c + C)
k = open(d + "/ckernels.py", encoding="utf-8").read()
A = "    L.lower_envelope.restype = None\n"; assert k.count(A) == 1
k = k.replace(A, A + "    L.lower_envelope_grid.argtypes = [P, i32, i32, d, d, i32, P]\n    L.lower_envelope_grid.restype = None\n", 1)
open(d + "/ckernels.py", "w", encoding="utf-8").write(k)
g = open(d + "/pelletier_geomorph.py", encoding="utf-8").read()
OLD = '''        _rr = _ck.f64(rr)
        _cc = _ck.f64(cc)
        _vv = _ck.f64(values)
        _L.lower_envelope(_ck.ptr(_rr), _ck.ptr(_cc), _ck.ptr(_vv), n, dx, sc, 64, _ck.ptr(lowered_values))
'''
assert g.count(OLD) == 1
NEW = '''        import os as _os
        if _os.environ.get("PB4_ENVELOPE_OLD") == "1":
            _rr = _ck.f64(rr)
            _cc = _ck.f64(cc)
            _vv = _ck.f64(values)
            _L.lower_envelope(_ck.ptr(_rr), _ck.ptr(_cc), _ck.ptr(_vv), n, dx, sc, 64, _ck.ptr(lowered_values))
        else:
            _zg = np.full(z.shape, np.inf, dtype=np.float64)
            _zg[land] = values
            _low = np.empty(z.shape, dtype=np.float64)
            _L.lower_envelope_grid(_ck.ptr(_zg), int(z.shape[0]), int(z.shape[1]), dx, sc, 16, _ck.ptr(_low))
            lowered_values = _low[land]
'''
open(d + "/pelletier_geomorph.py", "w", encoding="utf-8").write(g.replace(OLD, NEW, 1)); print("적용")
