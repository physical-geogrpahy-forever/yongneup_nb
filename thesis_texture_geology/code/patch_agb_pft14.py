"""지상부 생체량 계산이 BIOME4 의 유형 14(목본과 초본의 혼합 우점)를 받도록 한다. 사용: python patch_agb_pft14.py <climate.py 경로>
BIOME4 원본(biome4_original_4_2b2.f 782~783행)은 유형 14 에서 lai = (woodylai + 2*grasslai)/3, npp = (woodnpp + 2*grassnpp)/3 으로 섞는다.
같은 가중으로 생체량을 섞는다: AGB = (AGB(목본 우점 유형, 그 LAI) + 2*AGB(초본 유형, 그 LAI)) / 3. 유형별 식과 값은 기존 그대로.
유형 14 가 없는 실행은 결과가 바뀌지 않는다."""
import sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
if "_m14" in s:
    print("이미 적용됨"); sys.exit(0)
A = "    valid_pft = active & (pft_round >= 1) & (pft_round <= 13)\n"
B = "    agb = np.where(bare_bedrock, 0.0, agb)\n"
assert s.count(A) == 1 and s.count(B) == 1
N = '''    _m14 = active & (pft_round == 14)
    if np.any(_m14):
        _wd = np.rint(np.asarray(veg["wdom_node"], dtype="float64")).astype("int16")
        _gp = np.rint(np.asarray(veg["grasspft_node"], dtype="float64")).astype("int16")
        _wl = np.zeros(shape); _gl = np.zeros(shape)
        _wm = np.zeros(shape); _gm = np.zeros(shape); _ws = np.zeros(shape); _gs = np.zeros(shape)
        for _p in range(1, 14):
            _pl = np.asarray(veg["pft%02d_raw_lai_node" % _p], dtype="float64")
            _a = _m14 & (_wd == _p)
            _wl[_a] = _pl[_a]; _wm[_a] = leaf_months[_p]; _ws[_a] = sapwood_present[_p]
            _b = _m14 & (_gp == _p)
            _gl[_b] = _pl[_b]; _gm[_b] = leaf_months[_p]; _gs[_b] = sapwood_present[_p]
        _mix = (_wl + 2.0 * _gl) / 3.0
        if np.any(np.abs(_mix[_m14] - L[_m14]) > 0.02):
            raise RuntimeError("PFT14 LAI mix check failed: max |(woody+2*grass)/3 - optLAI| = %g" % float(np.max(np.abs(_mix[_m14] - L[_m14]))))
        _tree = leaf_dry_coef * _wl * (_wm ** 0.43) + _wl * _ws
        _grass = leaf_dry_coef * _gl * (_gm ** 0.43) + _gl * _gs
        agb[_m14] = ((_tree + 2.0 * _grass) / 3.0)[_m14]
'''
s = s.replace(A, A.replace("<= 13", "<= 14"), 1).replace(B, N + B, 1)
open(p, "w", encoding="utf-8").write(s); print("적용")
