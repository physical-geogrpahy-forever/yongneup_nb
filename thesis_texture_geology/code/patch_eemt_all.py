"""세 식(P0, kd, K)에 모두 Rasmussen and Tabor (2007) 식 EEMT 를 넣는 스위치.  쓰는 법: python patch_eemt_all.py <pb4studio 폴더>
PB4_P0_EEMT_RT2007=1 과 PB4_EEMT_RT2007_ALL=1 을 함께 주면 켜짐. 주지 않으면 계산은 그대로.
근거: Pelletier et al. 2013 은 EEMT 하나를 식 (10), (15), (18)에 씀. Pelletier and Rasmussen 2009 식 (7)이 R&T 2007 식."""
import sys
p = sys.argv[1].rstrip("/") + "/pelletier_geomorph.py"; s = open(p).read()
old = "    eemt_model = np.where(np.isfinite(eemt_arr), eemt_arr, 0.0)\n"
new = old + ("    if P0_EEMT_OVERRIDE_MJ is not None and __import__(\"os\").environ.get(\"PB4_EEMT_RT2007_ALL\") == \"1\":\n"
             "        # 세 식 모두 R&T 2007 식 EEMT (Pelletier and Rasmussen 2009 식 7)\n"
             "        eemt_model = np.where(np.isfinite(P0_EEMT_OVERRIDE_MJ), P0_EEMT_OVERRIDE_MJ, 0.0)\n")
assert "PB4_EEMT_RT2007_ALL" not in s, "이미 적용됨"
assert s.count(old) == 1, "넣을 자리를 찾지 못함"
open(p, "w").write(s.replace(old, new)); print("적용:", p)
