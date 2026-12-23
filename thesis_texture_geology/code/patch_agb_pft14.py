"""지상부 생체량 계산이 BIOME4 의 유형 14(목본과 초본의 혼합 우점 표시)를 받도록 한다. 사용: python patch_agb_pft14.py <climate.py 경로>
BIOME4(biome4_mckenzie2003_batch_instrumented.f, 원본 4.2b2 와 같은 구간)는 유형 14 에서 dom = wdom 으로 두고(784행),
출력 직전에 npp = optnpp(dom), lai = optlai(dom) 으로 정한다(826~827행). 곧 유형 14 칸의 출력 LAI 와 NPP 는 목본 우점 유형의 값이다.
그래서 유형 14 칸의 생체량은 목본 우점 유형(wdom)의 식과 값으로, 기존과 같은 optLAI 로 계산한다.
optLAI 가 그 유형의 LAI 와 0.02 넘게 다르면 멈춘다. 유형 14 가 없는 실행은 결과가 바뀌지 않는다.
예전 판(나무 1, 풀 2 가중)이 적용된 파일이면 그 부분을 이 판으로 바꾼다."""
import sys, re
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
if "PFT14 wdom check" in s:
    print("이미 적용됨"); sys.exit(0)
N = '''    _m14 = active & (pft_round == 14)
    if np.any(_m14):
        _wd = np.rint(np.asarray(veg["wdom_node"], dtype="float64")).astype("int16")
        if np.any(_m14 & ((_wd < 1) | (_wd > 13))):
            raise RuntimeError("PFT14 wdom check failed: woody dominant PFT outside 1..13")
        for _p in range(1, 14):
            _a = _m14 & (_wd == _p)
            if not np.any(_a):
                continue
            _pl = np.asarray(veg["pft%02d_raw_lai_node" % _p], dtype="float64")
            if np.any(np.abs(_pl[_a] - L[_a]) > 0.02):
                raise RuntimeError("PFT14 wdom check failed: optLAI differs from woody dominant LAI by %g" % float(np.max(np.abs(_pl[_a] - L[_a]))))
            agb[_a] = leaf_dry_coef * L[_a] * (leaf_months[_p] ** 0.43) + L[_a] * sapwood_present[_p]
'''
B = "    agb = np.where(bare_bedrock, 0.0, agb)\n"
assert s.count(B) == 1
if "_m14" in s:
    i = s.index("    _m14 = active & (pft_round == 14)\n"); j = s.index(B)
    s = s[:i] + N + s[j:]
else:
    A = "    valid_pft = active & (pft_round >= 1) & (pft_round <= 13)\n"; assert s.count(A) == 1
    s = s.replace(A, A.replace("<= 13", "<= 14"), 1).replace(B, N + B, 1)
open(p, "w", encoding="utf-8").write(s); print("적용")
