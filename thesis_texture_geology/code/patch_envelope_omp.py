"""임계경사 계산(lower_envelope_grid)의 칸별 반복을 여러 코어로 돌린다. 칸마다 독립 계산이라 결과는 같다.
쓰는 법: python patch_envelope_omp.py <pb4studio 폴더>.  코어 수는 환경변수 PB4_CK_THREADS (없으면 1)."""
import sys
from pathlib import Path
d = Path(sys.argv[1])
p = d / "geomorph_kernels.c"; s = p.read_text(encoding="utf-8")
if "pb4_ck_threads" not in s:
    a = "void lower_envelope_grid("
    assert s.count(a) == 1
    s = s.replace(a, 'static int pb4_ck_threads(void) { const char *e = getenv("PB4_CK_THREADS"); int n = e ? atoi(e) : 1; return n < 1 ? 1 : n; }\n' + a)
    b = "    for (int32_t r = 0; r < ny; r++) for (int32_t cidx = 0; cidx < nx; cidx++) {\n        double vi = zg[(int64_t)r * nx + cidx];\n        low[(int64_t)r * nx + cidx] = vi;"
    assert s.count(b) == 1
    s = s.replace(b, "    int nth = pb4_ck_threads();\n    #pragma omp parallel for schedule(dynamic, 2) num_threads(nth)\n" + b)
    if "#include <stdlib.h>" not in s:
        s = "#include <stdlib.h>\n" + s
    p.write_text(s, encoding="utf-8")
p = d / "ckernels.py"; s = p.read_text(encoding="utf-8")
if '"-fopenmp"' not in s:
    a = '"-fno-fast-math", str(src)'
    assert s.count(a) == 1
    p.write_text(s.replace(a, '"-fno-fast-math", "-fopenmp", str(src)'), encoding="utf-8")
print("patch_envelope_omp: 적용됨", d)
