"""climate.py 에 칸별 기후 격자 입력을 더한다. 사용: python patch_grid_climate.py <climate.py 경로>
스위치: PB4_CLIMATE_GRID_NPZ (cube[tasmin,tasmax,pr ; 시점 ; 월 ; 행 ; 열] uint16, vars, time_id),
        PB4_CLIMATE_GRID_INDEX_NPY (int 배열 [2, ny, nx]: 모델 칸마다 격자의 행, 열).
스위치가 없으면 기존 동작 그대로."""
import sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
if "_grid_climate_at" in s:
    print("이미 적용됨"); sys.exit(0)
HELPER = '''
_GRID_CLIMATE_CACHE: dict = {}


def _grid_climate_at(age: float):
    """칸별 CHELSA-TraCE21k 격자에서 한 시점의 월 기온(C), 월 강수, 절대 최저기온(C)을 만든다.

    계산 순서는 _load_chelsa21k_raw_wide_csv 와 같다: 기온 = 0.5*(tasmin+tasmax) - 273.15,
    강수 = pr, 최저기온 = BIOME4 회귀식(가장 추운 달 평균기온).
    """
    import os as _os
    if "cube" not in _GRID_CLIMATE_CACHE:
        z = np.load(_os.environ["PB4_CLIMATE_GRID_NPZ"])
        names = [str(v) for v in z["vars"]]
        _GRID_CLIMATE_CACHE["cube"] = z["cube"]
        _GRID_CLIMATE_CACHE["iv"] = (names.index("tasmin"), names.index("tasmax"), names.index("pr"))
        _GRID_CLIMATE_CACHE["ka"] = (20.0 - z["time_id"].astype("float64")) / 10.0
        _GRID_CLIMATE_CACHE["idx"] = np.load(_os.environ["PB4_CLIMATE_GRID_INDEX_NPY"]).astype("int64")
    cube = _GRID_CLIMATE_CACHE["cube"]; ka = _GRID_CLIMATE_CACHE["ka"]
    iy, ix = _GRID_CLIMATE_CACHE["idx"]
    i_mn, i_mx, i_pr = _GRID_CLIMATE_CACHE["iv"]
    ti = np.flatnonzero(np.isclose(ka, float(age)))
    if ti.size != 1:
        raise ValueError(f"Climate grid has no unique time slice for {age:g} ka BP.")
    t = int(ti[0])
    mn = cube[i_mn, t][:, iy, ix] / 10.0
    mx = cube[i_mx, t][:, iy, ix] / 10.0
    pr = cube[i_pr, t][:, iy, ix].astype("float64")
    if np.any(mn > mx):
        raise ValueError("Climate grid contains tasmin > tasmax.")
    temp_c = 0.5 * (mn + mx) - 273.15
    cold = temp_c.min(axis=0)
    tmin_c = 0.006 * cold * cold + 1.316 * cold - 21.9
    return temp_c, pr, tmin_c


'''
A = "def climate_arrays_for_time("
B = "    temp = np.where(land[None, :, :], temp, np.nan)\n"
assert s.count(A) == 1 and s.count(B) == 1
USE = '''    import os as _os
    if _os.environ.get("PB4_CLIMATE_GRID_NPZ"):
        if uses_lapse:
            raise ValueError("PB4_CLIMATE_GRID_NPZ cannot be combined with a non-zero lapse rate.")
        _ta, _pa, _ma = _grid_climate_at(lo_age)
        if hi_age == lo_age:
            _tg, _pg, _mg = _ta, _pa, _ma
        else:
            _tb, _pb, _mb = _grid_climate_at(hi_age)
            _tg = (1.0 - w) * _ta + w * _tb
            _pg = (1.0 - w) * _pa + w * _pb
            _mg = (1.0 - w) * _ma + w * _mb
        if _tg.shape != temp.shape:
            raise ValueError(f"Climate grid index shape {_tg.shape} does not match model grid {temp.shape}.")
        temp = _tg.astype("float32")
        prec = _pg.astype("float32")
        tmin = _mg.astype("float32") + tmin_lapse * elev_delta
'''
s = s.replace(A, HELPER.lstrip("\n") + "\n" + A, 1).replace(B, USE + B, 1)
open(p, "w", encoding="utf-8").write(s); print("적용")
