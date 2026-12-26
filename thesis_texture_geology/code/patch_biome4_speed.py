"""BIOME4 를 같은 결과로 빠르게 하는 고침.  쓰는 법: python patch_biome4_speed.py <biome4 원본 .f>
1) 침투량 w**4 를 배정도 곱셈으로 2) 물수지 2년째에 1년째의 같은 날 증발산을 재사용(상록, 하록) 3) 광합성의 기온 항을 같은 입력이면 재사용."""
import sys, re
f = sys.argv[1]; raw = open(f, "rb").read().decode("latin-1"); s = raw.replace("\r\n", "\n")
assert "aetsav" not in s, "이미 적용됨"
def rep(t, a, b, n=1):
    assert t.count(a) == n, (a[:50], t.count(a)); return t.replace(a, b)
def sub(t, name):
    i = re.search(r"\n\s+subroutine " + name, t, re.I).start() + 1; return t[i:i + re.search(r"\n\s+end[ \t]*\n", t[i:]).end()]
H = sub(s, "hydrology")
h = rep(H, "perc = k(1)*w(1)**4.", "perc = k(1)*real((dble(w(1))*dble(w(1)))**2)")
h = rep(h, "       gsurf = gc + gmin \n", "       gsurf = gc + gmin \n       if (twice.eq.2.and.phentype.le.2) then\n        aet = aetsav(d)\n       else\n")
h = rep(h, "        alfa  = 0.\n        aet   = 0.\n       end if\n", "        alfa  = 0.\n        aet   = 0.\n       end if\n        aetsav(d) = aet\n       end if\n")
h = rep(h, "       implicit none\n", "       implicit none\n       real aetsav(365)\n"); s = s.replace(H, h)
P = sub(s, "photosynthesis"); v = "sx1,sx2,sl,sst,sko,skc,sta"
p = re.sub(r"       implicit none *\n", "       implicit none\n       real " + v + "\n       integer spf\n       save " + v + ",spf\n!$omp threadprivate(" + v + ",spf)\n", P, count=1)
p = rep(p, "       parameter(tune=1.0)\n", "       parameter(tune=1.0)\n       data spf /-1/\n")
a1 = re.search(r"       leafcost =\(age/12\.\)\*\*0\.25 *\n", p)[0]; a2 = re.search(r"        mintemp=t0\(pft\).*?tstress=0\.0\s*\n\s+endif *\n", p, re.S)[0]
a3 = [re.search(r"       " + x + r" *= *[^\n]*\n", p)[0] for x in ("ko", "kc", "tao")]
blk = "       if (pft.eq.spf.and.temp.eq.sx1.and.age.eq.sx2) then\n        leafcost=sl\n        tstress=sst\n        ko=sko\n        kc=skc\n        tao=sta\n       else\n" + a1 + a2 + "".join(a3) + "        spf=pft\n        sx1=temp\n        sx2=age\n        sl=leafcost\n        sst=tstress\n        sko=ko\n        skc=kc\n        sta=tao\n       end if\n"
p = rep(p, a1, "")
for x in a3: p = rep(p, x, "")
s = s.replace(P, rep(p, a2, blk)); open(f, "wb").write(s.encode("latin-1")); print("patch_biome4_speed: 적용됨")
