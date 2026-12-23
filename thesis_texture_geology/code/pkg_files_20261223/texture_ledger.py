"""토성 장부 (1단계). 설계: ../DESIGN_STAGE1_TEXTURE_LEDGER_KO.md

지형 상태(z, b, h)는 건드리지 않는다. 흙에 실려 다니는 세 값만 갱신한다.
  age_kyr     : 흙의 평균 나이 (Almond et al. 2007)
  tpe_kj_m2   : 누적 에너지 TPE (Shepard et al. 2017)
  sand_ratio  : 점토를 뺀 부분 중 모래의 비 (모암별 공급 토성)
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np

# Shepard et al. 2017, SOIL 3: 67-82, 표 2 (깊이 가중 점토, 제곱근 변환; TPE는 log10, kJ m-2)
SHEPARD_SQRT_CLAY_MEAN = 3.66
SHEPARD_SQRT_CLAY_SD = 2.12
SHEPARD_LOG10_TPE_MEAN = 8.69
SHEPARD_LOG10_TPE_SD = 1.30
SHEPARD_RHO = 0.73

TRACERS = ("age_kyr", "tpe_kj_m2", "sand_ratio")


@dataclass
class TextureLedger:
    age_kyr: np.ndarray
    tpe_kj_m2: np.ndarray
    sand_ratio: np.ndarray
    rock_sand_ratio: np.ndarray  # 셀별 모암의 공급 모래 비 (입력)

    def as_dict(self) -> Dict[str, np.ndarray]:
        return {k: getattr(self, k) for k in TRACERS}


def init_ledger(h0_m, production_m_per_kyr, eemt_r_kj_m2_yr, rock_sand_ratio, land) -> TextureLedger:
    """시작값: 나이 = h / 토양 생산 속도 (Shepard 2017의 평균 체류 시간과 같은 정의)."""
    h0 = np.asarray(h0_m, dtype="float64")
    p = np.asarray(production_m_per_kyr, dtype="float64")
    ok = np.asarray(land, dtype=bool) & (h0 > 0.0) & (p > 0.0)
    age = np.where(ok, h0 / np.where(ok, p, 1.0), 0.0)
    tpe = age * 1000.0 * np.asarray(eemt_r_kj_m2_yr, dtype="float64")
    rs = np.asarray(rock_sand_ratio, dtype="float64").copy()
    return TextureLedger(age, np.where(ok, tpe, 0.0), rs.copy(), rs)


def mix_production(led: TextureLedger, h_m, soil_gain_m, land) -> None:
    """새로 풍화된 흙(나이 0, 에너지 0, 모암의 모래 비)을 깊이 가중으로 섞는다."""
    h = np.maximum(np.asarray(h_m, dtype="float64"), 0.0)
    g = np.maximum(np.asarray(soil_gain_m, dtype="float64"), 0.0)
    tot = h + g
    ok = np.asarray(land, dtype=bool) & (tot > 0.0)
    w_old = np.where(ok, h / np.where(ok, tot, 1.0), 0.0)
    led.age_kyr = np.where(ok, led.age_kyr * w_old, 0.0)
    led.tpe_kj_m2 = np.where(ok, led.tpe_kj_m2 * w_old, 0.0)
    led.sand_ratio = np.where(ok, led.sand_ratio * w_old + led.rock_sand_ratio * (1.0 - w_old), led.rock_sand_ratio)


def advect_hillslope(led: TextureLedger, h_mobile_m, qx, qy, dt_kyr, dx_m, land) -> np.ndarray:
    """사면 이동. 나가는 흙은 내보내는 셀의 값을 가진다(풍상 방식).

    qx[i, j] > 0 은 (i, j) -> (i, j+1), qy[i, j] > 0 은 (i, j) -> (i+1, j) 방향
    (pelletier_geomorph.nonlinear_hillslope_change_closed_boundary 의 부호 규약).
    돌려주는 값은 이동 뒤 흙 깊이.
    """
    hm = np.maximum(np.asarray(h_mobile_m, dtype="float64"), 0.0)
    nrows, ncols = hm.shape
    f = float(dt_kyr) / float(dx_m)
    dx_depth = qx * f if ncols > 1 else None
    dy_depth = qy * f if nrows > 1 else None
    h_after = hm.copy()
    if dx_depth is not None:
        h_after[:, :-1] -= dx_depth
        h_after[:, 1:] += dx_depth
    if dy_depth is not None:
        h_after[:-1, :] -= dy_depth
        h_after[1:, :] += dy_depth
    h_after = np.where(land, np.maximum(h_after, 0.0), 0.0)
    ok = h_after > 0.0
    for name in TRACERS:
        x = getattr(led, name)
        m = x * hm
        if dx_depth is not None:
            fx = dx_depth * np.where(dx_depth >= 0.0, x[:, :-1], x[:, 1:])
            m[:, :-1] -= fx
            m[:, 1:] += fx
        if dy_depth is not None:
            fy = dy_depth * np.where(dy_depth >= 0.0, x[:-1, :], x[1:, :])
            m[:-1, :] -= fy
            m[1:, :] += fy
        empty = led.rock_sand_ratio if name == "sand_ratio" else 0.0
        setattr(led, name, np.where(ok, m / np.where(ok, h_after, 1.0), empty))
    return h_after



def mix_deposit(led: TextureLedger, h_m, deposit_m, dep_age_kyr, dep_tpe_kj_m2, land) -> None:
    """하천이 내려놓은 모래(모래 비 1, 나이와 누적 에너지는 흐름의 값)를 깊이 가중으로 섞는다."""
    h = np.maximum(np.asarray(h_m, dtype="float64"), 0.0)
    d = np.maximum(np.asarray(deposit_m, dtype="float64"), 0.0)
    tot = h + d
    ok = np.asarray(land, dtype=bool) & (d > 0.0) & (tot > 0.0)
    w_old = np.where(ok, h / np.where(ok, tot, 1.0), 1.0)
    led.age_kyr = np.where(ok, led.age_kyr * w_old + np.asarray(dep_age_kyr) * (1.0 - w_old), led.age_kyr)
    led.tpe_kj_m2 = np.where(ok, led.tpe_kj_m2 * w_old + np.asarray(dep_tpe_kj_m2) * (1.0 - w_old), led.tpe_kj_m2)
    led.sand_ratio = np.where(ok, led.sand_ratio * w_old + 1.0 * (1.0 - w_old), led.sand_ratio)


def age_step(led: TextureLedger, h_new_m, dt_kyr, eemt_r_kj_m2_yr, land) -> None:
    """단계 끝: 흙이 있는 셀은 나이와 누적 에너지를 더한다. 흙이 없는 셀은 0으로 둔다."""
    has = np.asarray(land, dtype=bool) & (np.asarray(h_new_m) > 0.0)
    led.age_kyr = np.where(has, led.age_kyr + float(dt_kyr), 0.0)
    led.tpe_kj_m2 = np.where(has, led.tpe_kj_m2 + float(dt_kyr) * 1000.0 * np.asarray(eemt_r_kj_m2_yr, dtype="float64"), 0.0)
    led.sand_ratio = np.where(has, led.sand_ratio, led.rock_sand_ratio)


def texture_percent(tpe_kj_m2, sand_ratio):
    """점토: Shepard 2017 식 (6) 조건부 평균. 나머지를 모래 비로 나눈다. (점토, 미사, 모래) %."""
    tpe = np.asarray(tpe_kj_m2, dtype="float64")
    ok = tpe > 0.0
    logt = np.log10(np.where(ok, tpe, 1.0))
    sq = SHEPARD_SQRT_CLAY_MEAN + SHEPARD_RHO * (SHEPARD_SQRT_CLAY_SD / SHEPARD_LOG10_TPE_SD) * (logt - SHEPARD_LOG10_TPE_MEAN)
    clay = np.where(ok, np.clip(sq, 0.0, 10.0) ** 2, 0.0)
    rest = 100.0 - clay
    r = np.clip(np.asarray(sand_ratio, dtype="float64"), 0.0, 1.0)
    return clay, rest * (1.0 - r), rest * r


def eemt_rasmussen2005_kj_m2_yr(temp_monthly_c, prec_monthly_mm, lat_deg):
    """Rasmussen et al. 2005 (SSSAJ) 방법의 EEMT [kJ m-2 yr-1].

    Peff = P - Thornthwaite ETp (Peff > 0 인 달만), Eppt = c_w * Peff * T (0 도 미만은 0 도),
    NPP = 3000 / (1 + exp(1.315 - 0.119 T)) * (일수/365) [g m-2] (Peff > 0 인 달만), Ebio = NPP * 22.2 kJ/g.
    주의: Thornthwaite 의 낮 길이 보정식은 표준형을 썼고 원문 대조 전이다.
    입력 모양 (12, ...).
    """
    t = np.asarray(temp_monthly_c, dtype="float64")
    p = np.asarray(prec_monthly_mm, dtype="float64")
    days = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]).reshape((12,) + (1,) * (t.ndim - 1))
    mid = np.array([15, 46, 75, 106, 136, 167, 197, 228, 259, 289, 320, 350]).reshape(days.shape)
    tp = np.maximum(t, 0.0)
    heat = np.sum((tp / 5.0) ** 1.514, axis=0)
    a = 6.75e-7 * heat**3 - 7.71e-5 * heat**2 + 1.792e-2 * heat + 0.49239
    lat = np.deg2rad(np.asarray(lat_deg, dtype="float64"))
    decl = 0.409 * np.sin(2.0 * np.pi * mid / 365.0 - 1.39)
    ws = np.arccos(np.clip(-np.tan(lat) * np.tan(decl), -1.0, 1.0))
    daylen = 24.0 / np.pi * ws
    with np.errstate(divide="ignore", invalid="ignore"):
        pet = np.where(heat > 0.0, 16.0 * (10.0 * tp / np.where(heat > 0.0, heat, 1.0)) ** a, 0.0)
    pet = pet * (daylen / 12.0) * (days / 30.0)
    peff = p - pet
    wet = peff > 0.0
    e_ppt = np.sum(np.where(wet, 4.18 * peff * tp, 0.0), axis=0)
    npp = np.sum(np.where(wet, 3000.0 / (1.0 + np.exp(1.315 - 0.119 * t)) * days / 365.0, 0.0), axis=0)
    return e_ppt + npp * 22.2
