"""sand_route_coupled (C) 를 따로 쓴 파이썬 계산과 맞춰 본다.  쓰는 법: python test_sand_route_coupled.py <pb4studio 가 든 폴더>"""
import sys, numpy as np
sys.path.insert(0, sys.argv[1])
from pb4studio import ckernels as ck
L = ck.lib(); assert L is not None
NB = [(-1,-1,2**0.5),(-1,0,1.0),(-1,1,2**0.5),(0,-1,1.0),(0,1,1.0),(1,-1,2**0.5),(1,0,1.0),(1,1,2**0.5)]
def ref(zr, ok, om, dx, p, order, cap, sup, tr, imp=False, z=None, capk=None, lowm=None):
    ny, nx = zr.shape; cell = dx*dx
    qin = np.zeros(zr.shape); tin = np.zeros(zr.shape); dep = np.zeros(zr.shape); dept = np.zeros(zr.shape); phi = np.ones(zr.shape); ex = 0.0; en = 0.0
    for i in order:
        r, c = divmod(int(i), nx); Q = qin[r,c]; S = sup[r,c]
        if Q + S <= 0: continue
        if om[r,c]: ex += Q + S; en += S; continue
        rec = [(r+a, c+b, (zr[r,c]-zr[r+a,c+b])/(dx*f)) for a,b,f in NB if 0 <= r+a < ny and 0 <= c+b < nx and ok[r+a,c+b]]
        rec = [(rr,cc,s) for rr,cc,s in rec if s > 0]
        lst = dx*[f_ for a,b,f_ in NB if (r+a,c+b) == max(rec, key=lambda t_: t_[2])[:2]][0] if rec else dx
        rec = [(rr,cc,s**p) for rr,cc,s in rec]; tw = sum(w for _,_,w in rec)
        C = max(cap[r,c], 0.0) if tw > 0 else 0.0
        if not imp or tw <= 0:
            if C >= Q + S: f, out, d = 1.0, Q + S, 0.0
            elif C > Q: f, out, d = (C - Q)/S, C, 0.0
            else: f, out, d = 0.0, C, Q - C
        else:
            kl = capk[r,c]/lst; head = zr[r,c] - z[r,c]; head = head if head >= 1e-9 else 0.0; ce = C - Q
            if ce >= S + (0.0 if head > 0 else kl*lowm[r,c]): f, out, d = 1.0, Q + S, 0.0
            elif ce > 0:
                x = ce if head > 0 else ce/(1.0 + kl*lowm[r,c]/S); f, out, d = x/S, Q + x, 0.0
            else:
                de = -ce; fill = head*cell; d = de if de <= fill else fill + (de - fill)/(1.0 + kl/cell); f, out = 0.0, Q - d
        phi[r,c] = f; dep[r,c] = d/cell; en += f*S
        if d > 0: dept[r,c] = tin[r,c]/Q
        tout = (tin[r,c]*(out/Q) if d > 0 else tin[r,c]) + f*S*tr[r,c]
        for rr,cc,w in rec:
            qin[rr,cc] += out*w/tw; tin[rr,cc] += tout*w/tw
    return dep, phi, dept, ex, en
rng = np.random.default_rng(1); worst = 0.0
for case in range(8):
    ny, nx = 40, 55; dx = 30.0; p = 1.1
    zr = (np.arange(ny)[::-1,None]*3.0 + rng.random((ny,nx))*4.0 + np.abs(np.arange(nx)-nx/2)[None,:]*1.5).astype(np.float64)
    ok = np.ones((ny,nx), bool); ok[:3,:5] = False; om = np.zeros((ny,nx), np.uint8); om[-1, nx//2] = 1
    sup = np.where(ok, rng.random((ny,nx))*5.0, 0.0); cap = rng.random((ny,nx))*[1.0, 30.0, 300.0, 1e30][case % 4]; tr = rng.random((ny,nx))*10
    valid = np.flatnonzero(ok.ravel()); order = valid[np.argsort(zr.ravel()[valid], kind="mergesort")[::-1]]
    imp = case >= 4
    zs = zr - np.where(rng.random((ny,nx)) < 0.1, rng.random((ny,nx))*0.5, 0.0); capk = cap*rng.random((ny,nx))*200.0; lowm = sup/(dx*dx)*1.5
    d0, f0, t0, ex0, en0 = ref(zr, ok, om, dx, p, order, cap, sup, tr, imp, zs, capk, lowm)
    qs = np.zeros((ny,nx)); dep = np.zeros((ny,nx)); phi = np.ones((ny,nx)); qts = np.ascontiguousarray((sup*tr)[None]); qt = np.zeros((1,ny,nx)); dt_ = np.zeros((1,ny,nx)); out = np.zeros(3)
    _zr = ck.f64(zr); _ok = ck.u8(ok); _ord = ck.i64a(order); _cap = np.ascontiguousarray(cap); _sup = np.ascontiguousarray(sup); _zs = np.ascontiguousarray(zs); _capk = np.ascontiguousarray(capk); _lowm = np.ascontiguousarray(lowm)
    L.sand_route_coupled(ck.ptr(_zr), ck.ptr(_ok), ck.ptr(om), ny, nx, dx, p, ck.ptr(_ord), _ord.size, ck.ptr(_cap), ck.ptr(_sup), ck.ptr(qs), ck.ptr(dep), ck.ptr(phi), 1, ck.ptr(qts), ck.ptr(qt), ck.ptr(dt_), ck.ptr(out), 1 if imp else 0, ck.ptr(_zs), ck.ptr(_capk), ck.ptr(_lowm))
    e = max(np.abs(dep-d0).max()/max(d0.max(),1e-30), np.abs(phi-f0).max(), np.abs(dt_[0]-t0).max()/10, abs(out[0]-ex0)/max(ex0,1e-30), abs(out[2]-en0)/max(en0,1e-30))
    bal = abs(out[2] - dep.sum()*dx*dx - out[0])/out[2]
    worst = max(worst, e, bal)
    print("case %d (%s): cap 배율 %g | phi<1 칸 %d, 퇴적 칸 %d | 파이썬 계산과의 최대 상대 차 %.2e | 총량 잔차 %.2e" % (case, "음해법" if imp else "양해법", [1.0,30.0,300.0,1e30][case%4], int((phi<1).sum()), int((dep>0).sum()), e, bal))
    if case == 3:  # 능력이 아주 크면 내려보낼 칸이 없는 칸(와지)만 예외
        zp = np.pad(np.where(ok, zr, np.inf), 1, constant_values=np.inf)
        low = np.min([zp[1+a:1+a+ny, 1+b:1+b+nx] for a, b, _ in NB], axis=0)
        pit = ok & (low >= zr) & (om == 0)
        assert ((phi < 1) <= pit).all() and ((dep > 0) <= pit).all()
        print("   와지 %d칸, 그 밖의 칸은 모두 phi = 1, 퇴적 0" % int(pit.sum()))
assert worst < 1e-10, worst
print("통과, 최대 차", worst)
