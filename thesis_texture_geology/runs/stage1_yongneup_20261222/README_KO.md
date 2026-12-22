# 1단계 토성 장부: 용늪 재현 시험 (2026-12-22)

## 실행
- 곳: 클라우드 작업 공간, 2코어(두 실행을 동시에, 실행마다 1코어), gfortran 16.2(conda-forge, micromamba), numpy 2.5.3.
- 패키지: `pb4_chelsa21k/model/PB4Studio_v6.6.3_CHELSA21K.zip`에 최종 결과의 세 diff(`final_fab30_fg_sg250_awc_20261212`)를 적용하고 초기 토심을 `final_fab30_fg_sg250_20261203/inputs_main/soil_depth_20m_exact_m.tif`로 바꿈(기준). 장부 실행은 여기에 `code/pelletier_geomorph_ledger.patch`, `code/runner_ledger.patch`를 적용하고 `code/texture_ledger.py`를 `pb4studio/`에 넣음.
- 명령(기준): `PB4_AWC_PROFILE_NPY=<awc_profile_bilinear.npy> PB4_OUTLET_FIXED_GRADIENT=0.16833 python3 run_any.py <패키지> <final_fab30_fg_sg250_20261203/reference_run/run_config_CHELSA21K.json> <출력>`
- 명령(장부): 위에 `PB4_TEXTURE_LEDGER=1 PB4_ROCK_SAND_RATIO=0.693` 추가.
- 의존 패키지: rasterio, geopandas, shapely, pyproj, xarray, netCDF4, scipy.
- 시간: 기준 1231초, 장부 1247초(211개 시점, 정적과 동적 모두).

## 결과
- 장부 실행과 기준 실행: 정적, 동적의 토심, 우점 PFT, 식생 코드, NPP, EEMT, 산불 일수와 동적 고도가 211개 시점 모두 최대 차이 0.
- 기준 실행과 저장된 최종 결과(`FINAL_STATE_CUBE.npz`): 같은 변수 모두 최대 차이 0.
- 장부 출력: `texture_ledger_cube.npz` (times_ka, age_kyr, tpe_kj_m2, sand_ratio, eemt_r_kj_m2_yr; 211 × 41 × 36).

| 시점 | 흙 있는 격자 | 나이 kyr (최소, 중앙, 최대) | EEMT_R MJ m⁻² yr⁻¹ | 점토 % (최소, 중앙, 최대) | 미사 % 중앙 | 모래 % 중앙 |
|---|---|---|---|---|---|---|
| 21.0 ka | 656 | 101, 154, 211 | 69.3 | 25.3, 27.6, 29.3 | 22.2 | 50.2 |
| 11.7 ka | 621 | 0.011, 146, 195 | 79.5 | 0.14, 27.3, 28.9 | 22.3 | 50.3 |
| 0 ka | 648 | 0.008, 130, 187 | 92.6 | 0.06, 26.8, 28.8 | 22.5 | 50.7 |
- 0 ka에서 흙 나이와 토심의 상관 0.84. 나이 × 현재 EEMT_R로 계산한 점토의 0 ka 중앙값 28.3 %.
- 모래 비 0.693: 임종호 1993 표 2의 48개 시료(서산 6, 정읍 3 제외)에서 모래/(모래 + 미사)의 평균(중앙값 0.767, 범위 0.13–1.00).

## 해석에 필요한 사실
- 시작 나이(토심 ÷ 그 셀의 토양 생산 속도)가 101–211 kyr로 계산 기간 21 kyr보다 훨씬 길다. 토심이 깊을수록 생산 속도가 지수적으로 줄기 때문(H0 = 0.5 m). 이 때문에 흙이 유지된 격자의 점토는 시작값이 거의 그대로 남는다.
- EEMT_R은 유역 안에서 값이 하나다(기후 입력이 유역 안에서 같음).
- Thornthwaite 식: Rasmussen et al. 2005 3쪽은 "ETp estimated using the Thornthwaite Equation (Thornthwaite, 1948)"이라고만 적음. 코드는 표준형(열지수, 낮 길이와 월 일수 보정).
- 기준 실행은 211개 시점의 출력을 모두 쓴 뒤 마무리 단계(검증 표와 그림 작성)에서 메모리 부족으로 종료됨(두 실행을 7 GB 메모리에서 동시에 돌린 탓). 비교에 쓴 시점별 출력은 두 실행 모두 완전함. 장부 실행은 끝까지 마침(전체 1410초). 다음부터 이 작업 공간에서는 한 번에 하나씩 돌릴 것.
