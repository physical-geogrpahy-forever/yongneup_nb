"""Compiled (numba) kernels for the Pelletier geomorphology loops.

Each kernel reproduces the pure-Python loop it replaces operation by
operation, in the same order, so results are bit-identical:

* priority-flood fill: same (elevation, push counter) key ordering as the
  heapq version; the counter is unique, so the pop order is fully determined.
* D8 receivers and accumulation: same neighbour order and strict ">" test;
  the processing order (numpy argsort) is still computed by numpy.
* Freeman MFD: same neighbour order, slope ** p through libm pow, and the
  receiver-weight total summed the way numpy.sum does for <= 8 values
  (sequential below 8 values, pairwise for exactly 8).
* threshold lower envelope: same elementwise expression and an exact minimum.

Enabled only when the environment variable PB4_NUMBA=1.
"""
import math

import numpy as np
from numba import njit, prange

_SQ2 = np.sqrt(2.0)
NB_DR = np.array([-1, -1, -1, 0, 0, 1, 1, 1], dtype=np.int64)
NB_DC = np.array([-1, 0, 1, -1, 1, -1, 0, 1], dtype=np.int64)
NB_FAC = np.array([_SQ2, 1.0, _SQ2, 1.0, 1.0, _SQ2, 1.0, _SQ2], dtype=np.float64)


@njit(cache=True)
def _key_less(ke, kc, i, j):
    if ke[i] < ke[j]:
        return True
    if ke[i] > ke[j]:
        return False
    return kc[i] < kc[j]


@njit(cache=True)
def _heap_push(ke, kc, kr, kcol, size, e, cnt, r, c):
    i = size
    ke[i] = e; kc[i] = cnt; kr[i] = r; kcol[i] = c
    while i > 0:
        p = (i - 1) // 2
        if _key_less(ke, kc, i, p):
            ke[i], ke[p] = ke[p], ke[i]
            kc[i], kc[p] = kc[p], kc[i]
            kr[i], kr[p] = kr[p], kr[i]
            kcol[i], kcol[p] = kcol[p], kcol[i]
            i = p
        else:
            break
    return size + 1


@njit(cache=True)
def _heap_pop(ke, kc, kr, kcol, size):
    e = ke[0]; r = kr[0]; c = kcol[0]
    size -= 1
    if size > 0:
        ke[0] = ke[size]; kc[0] = kc[size]; kr[0] = kr[size]; kcol[0] = kcol[size]
        i = 0
        while True:
            l = 2 * i + 1
            if l >= size:
                break
            m = l
            rr = l + 1
            if rr < size and _key_less(ke, kc, rr, l):
                m = rr
            if _key_less(ke, kc, m, i):
                ke[i], ke[m] = ke[m], ke[i]
                kc[i], kc[m] = kc[m], kc[i]
                kr[i], kr[m] = kr[m], kr[i]
                kcol[i], kcol[m] = kcol[m], kcol[i]
                i = m
            else:
                break
    return e, r, c, size


@njit(cache=True)
def priority_flood(z, land, open_r, open_c, filled, pathdist, source_idx, visited):
    """In-place body of _priority_flood_fill_to_boundaries (valid_open given)."""
    nrows, ncols = z.shape
    cap = nrows * ncols + open_r.size + 1
    ke = np.empty(cap, dtype=np.float64)
    kc = np.empty(cap, dtype=np.int64)
    kr = np.empty(cap, dtype=np.int64)
    kcol = np.empty(cap, dtype=np.int64)
    size = 0
    counter = 0
    for k in range(open_r.size):
        r = open_r[k]; c = open_c[k]
        start_elev = z[r, c]
        filled[r, c] = start_elev
        pathdist[r, c] = 0.0
        source_idx[r, c] = k
        visited[r, c] = True
        size = _heap_push(ke, kc, kr, kcol, size, start_elev, counter, r, c)
        counter += 1
    while size > 0:
        elev, r, c, size = _heap_pop(ke, kc, kr, kcol, size)
        for n in range(8):
            rr = r + NB_DR[n]; cc = c + NB_DC[n]
            if rr < 0 or rr >= nrows or cc < 0 or cc >= ncols:
                continue
            if visited[rr, cc] or (not land[rr, cc]) or (not np.isfinite(z[rr, cc])):
                continue
            cell_elev = z[rr, cc]
            fill_elev = cell_elev if cell_elev >= elev else elev
            filled[rr, cc] = fill_elev
            pathdist[rr, cc] = pathdist[r, c] + NB_FAC[n]
            source_idx[rr, cc] = source_idx[r, c]
            visited[rr, cc] = True
            counter += 1
            size = _heap_push(ke, kc, kr, kcol, size, fill_elev, counter, rr, cc)


@njit(cache=True)
def d8_receivers(z_route, land, is_open, dx, receiver_row, receiver_col, slope_to_receiver):
    nrows, ncols = z_route.shape
    for r in range(nrows):
        for c in range(ncols):
            if not land[r, c] or not np.isfinite(z_route[r, c]):
                continue
            if is_open[r, c]:
                receiver_row[r, c] = -1
                receiver_col[r, c] = -1
                continue
            best_slope = 0.0
            best_r = r; best_c = c
            for n in range(8):
                rr = r + NB_DR[n]; cc = c + NB_DC[n]
                if rr < 0 or rr >= nrows or cc < 0 or cc >= ncols:
                    continue
                if not land[rr, cc] or not np.isfinite(z_route[rr, cc]):
                    continue
                slope = (z_route[r, c] - z_route[rr, cc]) / (dx * NB_FAC[n])
                if slope > best_slope:
                    best_slope = slope
                    best_r = rr; best_c = cc
            receiver_row[r, c] = best_r
            receiver_col[r, c] = best_c
            slope_to_receiver[r, c] = best_slope


@njit(cache=True)
def d8_accumulate(order, ncols, receiver_row, receiver_col, area):
    for k in range(order.size):
        idx = order[k]
        r = idx // ncols; c = idx % ncols
        rr = receiver_row[r, c]; cc = receiver_col[r, c]
        if rr < 0 or cc < 0 or (rr == r and cc == c):
            continue
        area[rr, cc] += area[r, c]


@njit(cache=True)
def mfd_accumulate(order, z, land, is_open, dx, p, area):
    nrows, ncols = z.shape
    rec_r = np.empty(8, dtype=np.int64)
    rec_c = np.empty(8, dtype=np.int64)
    w = np.empty(8, dtype=np.float64)
    for k in range(order.size):
        idx = order[k]
        r = idx // ncols; c = idx % ncols
        if is_open[r, c]:
            continue
        z0 = z[r, c]
        nw = 0
        for n in range(8):
            rr = r + NB_DR[n]; cc = c + NB_DC[n]
            if rr < 0 or rr >= nrows or cc < 0 or cc >= ncols or not land[rr, cc]:
                continue
            slope = (z0 - z[rr, cc]) / (dx * NB_FAC[n])
            if slope > 0.0:
                rec_r[nw] = rr; rec_c[nw] = cc
                w[nw] = slope ** p
                nw += 1
        if nw == 0:
            continue
        # numpy.sum of a list of <= 8 float64 values (pairwise_sum rules)
        if nw < 8:
            total_w = -0.0
            for i in range(nw):
                total_w += w[i]
        else:
            total_w = ((w[0] + w[1]) + (w[2] + w[3])) + ((w[4] + w[5]) + (w[6] + w[7]))
        if not np.isfinite(total_w) or total_w <= 0.0:
            continue
        incoming = area[r, c]
        for i in range(nw):
            area[rec_r[i], rec_c[i]] += incoming * w[i] / total_w


@njit(cache=True, parallel=True)
def threshold_envelope(values, rr, cc, dx, sc, lowered):
    # Each i is independent and the minimum is exact, so splitting i across
    # threads does not change any value.
    n = values.size
    for i in prange(n):
        env = np.inf
        for j in range(n):
            dr = (rr[i] - rr[j]) * dx
            dcol = (cc[i] - cc[j]) * dx
            v = values[j] + sc * math.hypot(dr, dcol)
            if v < env:
                env = v
        lowered[i] = values[i] if values[i] <= env else env
