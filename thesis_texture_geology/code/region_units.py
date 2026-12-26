"""강원 동해안(고성~강릉)을 소유역 조각으로 나눠 모형 입력을 만드는 함수. 사용자 컴퓨터의 공용 커널에서 쓴 코드를 옮긴 것.
region.npz: dem, depth(m), texture, awc(6), unit(조각 번호, 밖 -1), trunk(본류와 모든 하구 칸), rate(하각률 m/kyr), iy, ix(기후 칸), area_km2, transform.
조각 = 본류 칸(상류 1 km2 이상)에서 자른 소유역. 6,000칸에 이르면 자르고, 0.6 배보다 작은 조각은 위도 순서로 묶음."""
import heapq, numpy as np
from numba import njit

@njit
def fd8(z, m, src):
    """src 칸에서 시작하는 와지 채움, 최급경사 수신 칸, 누적 칸 수, 낮은 곳부터의 순서"""
    n, c = z.shape; N = n * c; F = np.full(N, np.inf); done = np.zeros(N, np.uint8); h = [(0.0, 0)]; h.pop(); zz = z.ravel(); mm = m.ravel(); ss = src.ravel(); order = np.empty(N, np.int64); k = 0
    for p in np.flatnonzero(ss & mm): F[p] = zz[p]; done[p] = 1; heapq.heappush(h, (F[p], int(p)))
    while len(h):
        e, p = heapq.heappop(h); order[k] = p; k += 1; i = p // c; j = p % c
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                u, v = i + a, j + b
                if 0 <= u < n and 0 <= v < c:
                    q = u * c + v
                    if mm[q] and not done[q]: done[q] = 1; F[q] = max(zz[q], e + 1e-4); heapq.heappush(h, (F[q], int(q)))
    rec = np.full(N, -1, np.int64); acc = np.zeros(N)
    for x in range(k):
        p = order[x]; acc[p] = 1
        if ss[p]: continue
        i = p // c; j = p % c; bs = 0.0
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                u, v = i + a, j + b
                if (a or b) and 0 <= u < n and 0 <= v < c and done[u * c + v]:
                    s = (F[p] - F[u * c + v]) / np.sqrt(a * a + b * b)
                    if s > bs: bs = s; rec[p] = u * c + v
    for x in range(k - 1, -1, -1):
        p = order[x]
        if rec[p] >= 0: acc[rec[p]] += acc[p]
    return F, rec, acc, order[:k]

@njit
def split(order, rec, trunk, target):
    N = rec.size; sz = np.zeros(N); cut = np.zeros(N, np.uint8); lab = np.full(N, -1, np.int64)
    for x in range(order.size - 1, -1, -1):
        p = order[x]; sz[p] += 1
        if rec[p] < 0 or (trunk[p] and sz[p] >= target): cut[p] = 1
        else: sz[rec[p]] += sz[p]
    n = 0
    for x in range(order.size):
        p = order[x]
        if cut[p]: lab[p] = n; n += 1
        else: lab[p] = lab[rec[p]]
    return lab

def incision_rate(dist_coast_ew_km):
    """이광률 2023 표 3 의 12개 지점에서 구한 식. 관측 지점의 가장 먼 거리 19.1 km 를 넘으면 그 값으로 둔다."""
    return 0.1403 + 0.00887 * np.minimum(dist_coast_ew_km, 19.1)
