"""BIOME4 식물 한계값을 Dallmeyer 외 2017 표 1로 바꾼 꾸러미를 만든다.  쓰는 법: python patch_dallmeyer_limits.py <원래 꾸러미> <새 꾸러미> [PB4Studio 폴더 이름]
바꾸는 줄: PFT3 최한월 하한 2, PFT6 최난월 상한 없음과 GDD5 하한 350, PFT7 최난월 상한 없음과 GDD5 하한 350. 컴파일된 _biome4* 폴더는 지워 새로 컴파일하게 한다."""
import glob, os, shutil, sys
src, dst = sys.argv[1:3]; PKN = sys.argv[3] if len(sys.argv) > 3 else "PB4Studio_v6.6.3_CHELSA21K"
shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst); d = f"{dst}/{PKN}/fortran_src"
for b in glob.glob(d + "/_biome4*"): shutil.rmtree(b, ignore_errors=True)
f = d + "/biome4_original_4_2b2.f"; t = open(f, encoding="latin1").read()
rep = [("+-99.9,-99.9,  -8.0,  5.0,1200.0,-99.9, -99.9,-99.9,  10.0,-99.9,   !3", "+  2.0,-99.9,  -8.0,  5.0,1200.0,-99.9, -99.9,-99.9,  10.0,-99.9,   !3"),
       ("+-32.5, -2.0, -99.9,-99.9, -99.9,-99.9, -99.9,-99.9, -99.9, 21.0,   !6", "+-32.5, -2.0, -99.9,-99.9, 350.0,-99.9, -99.9,-99.9, -99.9,-99.9,   !6"),
       ("+-99.9,  5.0, -99.9,-10.0, -99.9,-99.9, -99.9,-99.9, -99.9, 21.0,   !7", "+-99.9,  5.0, -99.9,-10.0, 350.0,-99.9, -99.9,-99.9, -99.9,-99.9,   !7")]
for a, b in rep: assert t.count(a) == 1, a; t = t.replace(a, b)
open(f, "w", encoding="latin1").write(t)
