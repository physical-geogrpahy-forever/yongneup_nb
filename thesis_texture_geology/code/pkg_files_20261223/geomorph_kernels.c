/* Compiled loops for pelletier_geomorph.py.
 * Every routine repeats the Python loop it replaces in the same order with the
 * same floating-point operations. Build without fast-math and without FMA
 * contraction:  gcc -O2 -fPIC -shared -ffp-contract=off -fno-fast-math
 */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>

static const int NDR[8] = {-1, -1, -1, 0, 0, 1, 1, 1};
static const int NDC[8] = {-1, 0, 1, -1, 1, -1, 0, 1};
static double NDF[8];
static int ndf_ready = 0;
static void init_ndf(void) {
    if (ndf_ready) return;
    const double s2 = sqrt(2.0);
    NDF[0] = s2; NDF[1] = 1.0; NDF[2] = s2; NDF[3] = 1.0;
    NDF[4] = 1.0; NDF[5] = s2; NDF[6] = 1.0; NDF[7] = s2;
    ndf_ready = 1;
}

/* numpy's float sum for n <= 8 values (sequential below 8, pairwise blocks at 8) */
static double np_sum_small(const double *a, int n) {
    if (n < 8) {
        double res = 0.0;
        for (int i = 0; i < n; i++) res += a[i];
        return res;
    }
    return ((a[0] + a[1]) + (a[2] + a[3])) + ((a[4] + a[5]) + (a[6] + a[7]));
}

/* ---- priority flood from all open cells (heap key = (elevation, counter)) ---- */
typedef struct { double e; int64_t k; int32_t r, c; } HNode;
static int hless(const HNode *a, const HNode *b) {
    if (a->e < b->e) return 1;
    if (a->e > b->e) return 0;
    return a->k < b->k;
}
static void hpush(HNode *h, int64_t *n, HNode x) {
    int64_t i = (*n)++;
    h[i] = x;
    while (i > 0) {
        int64_t p = (i - 1) / 2;
        if (hless(&h[i], &h[p])) { HNode t = h[i]; h[i] = h[p]; h[p] = t; i = p; } else break;
    }
}
static HNode hpop(HNode *h, int64_t *n) {
    HNode top = h[0];
    (*n)--;
    if (*n > 0) {
        h[0] = h[*n];
        int64_t i = 0;
        for (;;) {
            int64_t l = 2 * i + 1, r = l + 1, m = i;
            if (l < *n && hless(&h[l], &h[m])) m = l;
            if (r < *n && hless(&h[r], &h[m])) m = r;
            if (m == i) break;
            HNode t = h[i]; h[i] = h[m]; h[m] = t; i = m;
        }
    }
    return top;
}

/* ok[i] = land & isfinite(z). filled, pathdist: preset to NaN by the caller.
 * source_idx preset to -1, visited preset to 0. Returns 0, or -1 if out of memory. */
int priority_flood(const double *z, const uint8_t *ok, int nrows, int ncols,
                   const int32_t *open_r, const int32_t *open_c, int n_open,
                   double *filled, double *pathdist, int32_t *source_idx, uint8_t *visited) {
    init_ndf();
    int64_t ncell = (int64_t)nrows * ncols;
    HNode *heap = (HNode *)malloc(sizeof(HNode) * (size_t)(ncell + n_open + 8));
    if (!heap) return -1;
    int64_t hn = 0, counter = 0;
    for (int k = 0; k < n_open; k++) {
        int r = open_r[k], c = open_c[k];
        int64_t i = (int64_t)r * ncols + c;
        double e = z[i];
        filled[i] = e; pathdist[i] = 0.0; source_idx[i] = k; visited[i] = 1;
        HNode x = {e, counter, r, c};
        hpush(heap, &hn, x);
        counter++;
    }
    while (hn > 0) {
        HNode t = hpop(heap, &hn);
        int64_t i = (int64_t)t.r * ncols + t.c;
        for (int d = 0; d < 8; d++) {
            int rr = t.r + NDR[d], cc = t.c + NDC[d];
            if (rr < 0 || rr >= nrows || cc < 0 || cc >= ncols) continue;
            int64_t j = (int64_t)rr * ncols + cc;
            if (visited[j] || !ok[j]) continue;
            double ce = z[j];
            double fe = ce > t.e ? ce : t.e;   /* max(cell_elev, elev) */
            filled[j] = fe;
            pathdist[j] = pathdist[i] + NDF[d];
            source_idx[j] = source_idx[i];
            visited[j] = 1;
            counter++;
            HNode x = {fe, counter, rr, cc};
            hpush(heap, &hn, x);
        }
    }
    free(heap);
    return 0;
}

/* ---- D8 receivers ---- */
/* okr[i] = land & isfinite(z_route). is_open marks open cells. recv_r/recv_c are
 * preset to the cell's own row/col; slope preset to 0. */
void d8_receivers(const double *zr, const uint8_t *okr, const uint8_t *is_open,
                  int nrows, int ncols, double dx,
                  int64_t *recv_r, int64_t *recv_c, double *slope) {
    init_ndf();
    for (int r = 0; r < nrows; r++) {
        for (int c = 0; c < ncols; c++) {
            int64_t i = (int64_t)r * ncols + c;
            if (!okr[i]) continue;
            if (is_open[i]) { recv_r[i] = -1; recv_c[i] = -1; continue; }
            double best = 0.0;
            int br = r, bc = c;
            for (int d = 0; d < 8; d++) {
                int rr = r + NDR[d], cc = c + NDC[d];
                if (rr < 0 || rr >= nrows || cc < 0 || cc >= ncols) continue;
                int64_t j = (int64_t)rr * ncols + cc;
                if (!okr[j]) continue;
                double s = (zr[i] - zr[j]) / (dx * NDF[d]);
                if (s > best) { best = s; br = rr; bc = cc; }
            }
            recv_r[i] = br; recv_c[i] = bc; slope[i] = best;
        }
    }
}

void d8_accumulate(const int64_t *order, int64_t n_order, int ncols,
                   const int64_t *recv_r, const int64_t *recv_c, double *area) {
    for (int64_t q = 0; q < n_order; q++) {
        int64_t i = order[q];
        int64_t r = i / ncols, c = i % ncols;
        int64_t rr = recv_r[i], cc = recv_c[i];
        if (rr < 0 || cc < 0 || (rr == r && cc == c)) continue;
        area[rr * ncols + cc] += area[i];
    }
}

/* ---- Freeman MFD accumulation on a drainable surface ---- */
/* land[i] = land & isfinite(z). area preset to dx^2 on land, 0 elsewhere. */
void mfd_accumulate(const double *z, const uint8_t *land, const uint8_t *is_open,
                    int nrows, int ncols, double dx, double p,
                    const int64_t *order, int64_t n_order, double *area) {
    init_ndf();
    double w[8]; int64_t rj[8];
    for (int64_t q = 0; q < n_order; q++) {
        int64_t i = order[q];
        int r = (int)(i / ncols), c = (int)(i % ncols);
        if (is_open[i]) continue;
        double z0 = z[i];
        int n = 0;
        for (int d = 0; d < 8; d++) {
            int rr = r + NDR[d], cc = c + NDC[d];
            if (rr < 0 || rr >= nrows || cc < 0 || cc >= ncols) continue;
            int64_t j = (int64_t)rr * ncols + cc;
            if (!land[j]) continue;
            double s = (z0 - z[j]) / (dx * NDF[d]);
            if (s > 0.0) { rj[n] = j; w[n] = pow(s, p); n++; }
        }
        if (n == 0) continue;
        double tw = np_sum_small(w, n);
        if (!isfinite(tw) || tw <= 0.0) continue;
        double incoming = area[i];
        for (int k = 0; k < n; k++) area[rj[k]] += incoming * w[k] / tw;
    }
}

/* ---- sand routing with deposition ---- */
/* mode 0: q_out = q_in / (1 + g * cell / max(area, cell));  mode 1: q_out = min(q_in, max(cap, 0)).
 * qs preset to supply (m3); qt[k] preset to supply * tracer (nt tracers stacked);
 * dep, dep_t preset to 0. out[0] = exported volume, out[1] = number of pit cells. */
void sand_route(const double *zr, const uint8_t *ok, const uint8_t *is_open,
                int nrows, int ncols, double dx, double p,
                const int64_t *order, int64_t n_order,
                const double *area, int mode, double g_dep, const double *cap,
                double *qs, double *dep, int nt, double *qt, double *dep_t, double *out) {
    init_ndf();
    int64_t ncell = (int64_t)nrows * ncols;
    double cell = dx * dx;
    double exported = 0.0; double pits = 0.0;
    double w[8]; int64_t rj[8];
    for (int64_t q = 0; q < n_order; q++) {
        int64_t i = order[q];
        int r = (int)(i / ncols), c = (int)(i % ncols);
        double q_in = qs[i];
        if (q_in <= 0.0) continue;
        if (is_open[i]) { exported += q_in; continue; }
        double q_out;
        if (mode == 1) {
            double cp = cap[i] > 0.0 ? cap[i] : 0.0;
            q_out = q_in < cp ? q_in : cp;
        } else {
            double a_here = area[i] > cell ? area[i] : cell;
            q_out = q_in / (1.0 + g_dep * cell / a_here);
        }
        double z0 = zr[i];
        int n = 0;
        for (int d = 0; d < 8; d++) {
            int rr = r + NDR[d], cc = c + NDC[d];
            if (rr < 0 || rr >= nrows || cc < 0 || cc >= ncols) continue;
            int64_t j = (int64_t)rr * ncols + cc;
            if (!ok[j]) continue;
            double s = (z0 - zr[j]) / (dx * NDF[d]);
            if (s > 0.0) { rj[n] = j; w[n] = pow(s, p); n++; }
        }
        double tw = n > 0 ? np_sum_small(w, n) : 0.0;
        if (!(isfinite(tw) && tw > 0.0)) { q_out = 0.0; pits += 1.0; }
        double d_vol = q_in - q_out;
        dep[i] = d_vol / cell;
        double frac_out = q_out / q_in;
        for (int k = 0; k < nt; k++) dep_t[k * ncell + i] = qt[k * ncell + i] / q_in;
        if (q_out > 0.0) {
            for (int m = 0; m < n; m++) {
                double share = w[m] / tw;
                qs[rj[m]] += q_out * share;
                for (int k = 0; k < nt; k++)
                    qt[k * ncell + rj[m]] += qt[k * ncell + i] * frac_out * share;
            }
        }
    }
    out[0] = exported; out[1] = pits;
}

/* ---- threshold-slope lower envelope:  low[i] = min_j ( v[j] + sc * hypot(dr, dc) ) ---- */
/* Cells are the land cells in row-major order (rows[], cols[] as doubles, v[] values).
 * Exact: the minimum is over all pairs. Pairs that cannot lower the result are skipped
 * by row-block bounds (cells are sorted by row), which does not change the minimum. */
void lower_envelope(const double *rows, const double *cols, const double *v, int64_t n,
                    double dx, double sc, int64_t block, double *low) {
    if (block < 1) block = 1;
    int64_t nb = (n + block - 1) / block;
    double *bmin = (double *)malloc(sizeof(double) * (size_t)nb);
    double *brlo = (double *)malloc(sizeof(double) * (size_t)nb);
    double *brhi = (double *)malloc(sizeof(double) * (size_t)nb);
    for (int64_t b = 0; b < nb; b++) {
        int64_t j0 = b * block, j1 = j0 + block < n ? j0 + block : n;
        double m = v[j0];
        for (int64_t j = j0 + 1; j < j1; j++) if (v[j] < m) m = v[j];
        bmin[b] = m; brlo[b] = rows[j0]; brhi[b] = rows[j1 - 1];
    }
    for (int64_t i = 0; i < n; i++) {
        double best = v[i];
        double ri = rows[i], ci = cols[i];
        for (int64_t b = 0; b < nb; b++) {
            if (bmin[b] >= best) continue;
            /* smallest possible row distance to this block (blocks hold consecutive rows) */
            double gap = 0.0;
            if (ri < brlo[b]) gap = brlo[b] - ri; else if (ri > brhi[b]) gap = ri - brhi[b];
            if (gap > 0.0) {
                double lb = bmin[b] + sc * (gap * dx) * 0.999999999;
                if (lb >= best) continue;
            }
            int64_t j0 = b * block, j1 = j0 + block < n ? j0 + block : n;
            for (int64_t j = j0; j < j1; j++) {
                if (v[j] >= best) continue;
                double dr = (ri - rows[j]) * dx;
                double dc = (ci - cols[j]) * dx;
                double cand = v[j] + sc * hypot(dr, dc);
                if (cand < best) best = cand;
            }
        }
        low[i] = best;
    }
    free(bmin); free(brlo); free(brhi);
}


/* ---- 같은 하한 포락을 격자에서 구획(B x B) 최솟값으로 가지치기해 구한다 ----
 * low[i] = min( z[i], min_j ( z[j] + sc * hypot((ri-rj)*dx, (ci-cj)*dx) ) ), 후보식은 lower_envelope 와 같다.
 * zg: ny*nx, 육지가 아닌 칸은 +inf.  건너뛰는 후보는 모두 결과를 낮출 수 없는 것뿐이다:
 *   (1) 반지름 (z[i]-전체 최솟값)/(sc*dx)+2 칸 밖의 칸, (2) 구획 최솟값 + sc*최소거리 가 현재 값 이상인 구획. */
static int pb4_ck_threads(void) { const char *e = getenv("PB4_CK_THREADS"); int n = e ? atoi(e) : 1; return n < 1 ? 1 : n; }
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
    int nth = pb4_ck_threads();
    #pragma omp parallel for schedule(dynamic, 2) num_threads(nth)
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
