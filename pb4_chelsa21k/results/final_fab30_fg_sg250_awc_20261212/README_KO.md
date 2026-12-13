# 최종 결과: 격자별 토양 이용 가능 수분량 (2026-12-12)

`../final_fab30_fg_sg250_20261203`과 모든 설정, 코드, 입력이 같고 토양 이용 가능 수분량만 다르다.

- 이전: 용늪 지점(128.1236°E, 38.2153°N)이 속한 SoilGrids 2.0 250 m 격자 하나의 깊이별 값(237, 232, 218, 207, 198, 179 mm/m)을 모든 모델 격자에 같게 넣었다(`climate.py`의 상수).
- 이번: SoilGrids 2.0 수분보유 자료(Turek et al., 2023)의 wv0010과 wv1500 차이를 250 m 격자에서 구해 30 m 격자 중심으로 쌍선형 보간하였다. 초기 토심과 같은 방식이다.
  - 자료: `inputs_main/soilgrids2_wv/` (WCS로 받은 원래 GeoTIFF 12개, 토성 확인과 같은 창)
  - 배열: `inputs_main/awc_profile_bilinear.npy` (6 x 41 x 36, mm/m), 만든 방법 `tools/build_awc_profile.py`
  - 이전 지점 값은 유역에 걸치는 22개 격자 중 한 격자의 값과 정확히 같다. 22개 격자 사이 차이는 깊이마다 최대 12-13 mm/m이다.
  - 모델 유역 656개 격자의 보간 값: 0-5 cm 227-241, 5-15 cm 223-237, 15-30 cm 210-223, 30-60 cm 196-208, 60-100 cm 186-198, 100-200 cm 171-183 mm/m
- 모델 변경: `PACKAGE_AWC_PER_CELL.diff` (환경변수 `PB4_AWC_PROFILE_NPY`가 있으면 격자별 값을 쓴다). 나머지 패키지 변경은 이전과 같다(`PACKAGE_FIXED_GRADIENT_OUTLET.diff`, 진단 출력만 더하는 `runner_output_only.diff`).

## 실행

패키지 `../../model/PB4Studio_v6.6.3_CHELSA21K.zip`(SHA-256 dec622f7...)에 세 diff를 적용하고 초기 토심을 `../final_fab30_fg_sg250_20261203/inputs_main/soil_depth_20m_exact_m.tif`로 바꾼 뒤:

```
PB4_AWC_PROFILE_NPY=<awc_profile_bilinear.npy> PB4_OUTLET_FIXED_GRADIENT=0.16833 \
  python run_any.py <패키지> ../final_fab30_fg_sg250_20261203/reference_run/run_config_CHELSA21K.json <출력>
```

같은 환경에서 `PB4_AWC_PROFILE_NPY` 없이 돌린 기준 실행은 이전 최종 결과(`FINAL_STATE_CUBE.npz`)의 토심, 우점 PFT, NPP, EEMT와 211개 시점 모두 차이 0으로 재현되었다. 실행 시간은 각 약 18-21분(gfortran 16.2, conda-forge).

## 결과 비교 (이전 → 이번)

검증 결과는 모두 같다.
- Jang et al.(2011): 정적 19/62, 동적 62/62; 출현 기준 3% 39, 4% 29, 5% 19 (`tools/biome_native/jang_native_sensitivity.csv`)
- Park et al.(2021): 정적 0.554, 동적 0.804; 3% 0.607, 4-5% 0.554 (`palaeo_validation/park_reference_scheme_sensitivity.csv`)
- 정적 지형 모델의 생물군계, 우점 PFT 비율(PFT4 85.7%, PFT6 14.3%)은 같다.

원고 수치 중 바뀐 것 (`tools/results_numbers/results_numbers.json`):
- 홀로세 동적 지형 모델의 냉온대 혼효림 이외 격자 비율: 3.4-8.4% → 3.5-8.4% (평균 5.7% 같음)
- 온대 낙엽수림 격자 수(홀로세): 13-37개, 최대 10.1, 9.5-9.4 ka 37개 → 14-38개, 최대 10.1 ka 38개
- Jang 화분대 I, III의 온대 낙엽수림 격자: 22-31, 16-21개 → 23-31, 18-21개
- Park 기간(3.2-0.5 ka) PFT7 격자: 16-21개(2.4-3.2%) → 18-21개(2.7-3.2%); 논의, 결론의 2.4-4.7% → 2.7-4.7%
- 토심 0.3 m 미만 격자 최대 63개인 시기: 11.7-10.5 ka → 11.7-10.3 ka
- NPP 차이(정적 - 동적) 홀로세 평균: 14.1 → 14.2 gC/m²/yr (11.7 ka 이전 14.1, 최대 28.6 at 11.2 ka 같음)

그 밖의 원고 수치(고도, 순삭박, 출구 하강, 토심 범위, 곡두부와 곡지 축 토심, PFT7 토심과 상부유역면적, EEMT)는 원고에 쓰는 자릿수에서 같다.

## 원고 그림 (`manuscript_figs/`)

그림 5-9(평균시계열, 고도지도, 토심지도, 식생유형비율, 식생유형지도)를 이번 결과로 다시 그렸다. 원고 그림과 같은 스크립트를 쓴다.

```
PB4_FINAL_DIR=final_fab30_fg_sg250_awc_20261212 PB4_FIG_OUT=<출력 폴더> python plots/plot_manuscript_set.py
```

- `PB4_FIG_OUT`은 이번에 더한 환경변수다(없으면 이전처럼 `plots/manuscript_figs`).
- 지도용 시점 래스터: `snapshot_maps/`(21, 15, 10, 5, 0 ka의 고도, 토심, 생물군계)
- 생물군계 집계: `tools/biome_native/biome_native.py` → `biome_native_cells.csv`
- 이번 실행에서는 `main()` 전체가 아니라 그림 5-9 함수만 불렀다. `validation()`이 읽는 `park_native.csv`는 이전 6그룹 채점 방식이라 현재 교목 PFT 4그룹 자료에서 돌지 않는다(원고 그림이 아님).

## 민감도 실행 (`sensitivity/`, 모두 격자별 수분량)

| 실행 | 패키지 변경 | 수분량 배열 | 시간 |
|---|---|---|---|
| 1 km² 유역 | 입력을 `../final_fab30_fg_sg250_20261203/sensitivity/basin_1km2/inputs`로 교체, 설정 `../final_fab30_20261113/sensitivity/basin_1km2/run/run_config_CHELSA21K.json`, 유역 출구 경사 auto | `sensitivity/basin_1km2/inputs/awc_profile_bilinear_1km2.npy` (41 x 49, 본 유역과 겹치는 36열은 차이 0) | 41분 |
| 결빙 기준 0 °C | `sensitivity/frozen_soil_0C/biome4_frozen_0C.diff` | 본 실행과 같음 | 19분 |
| 단위시간 BIOME4 | `sensitivity/substep_biome4/runner_substep_biome4.diff`, `PB4_SUBSTEP_BIOME4=1`, 동적만 | 본 실행과 같음 | 59분 |

두 실행씩 동시에 돌렸다(2코어). 검증은 이전과 같은 스크립트로 하였다(`palaeo_validation/park_reference_scheme.py`, `park_pft_schemes.py`, `tools/biome_native/jang_native_sensitivity.py`, `native_validation_1km2.py`, `pollen_distance_domains.py`, `sensitivity/substep_biome4/compare_fg.py`). 단위시간 실행의 Park 검증은 정적 지형 모델을 본 실행 것으로 두고 돌렸다.

### 본 실행(59.0 ha)의 부록 수치 변화 (이전 → 이번)
- Park 정확도, 코어 반경 100 m: 동적 0.795(89/112) → 0.804(90/112). 1/d² 가중 2%: 0.795 → 0.804. 반경 100-1,000 m, 거리 가중 모두 0.804.
- Park 기간 PFT7 격자와 YN-C 코어의 가장 가까운 거리: 28개 시점 모두 88 m 이내(이전 부록 문장은 200 m 이내).
- 그 밖의 부록 결과(Jang 출현 기준과 비교 범위, 화분대 경계 제외, 화분 출현 기준, 습원 분류군과 포자 처리, PFT 배정 체계)는 같다(`park_method_checks.csv`, `park_pft_schemes*.csv` 이전과 같음).
- 지형 단위시간: 2,978회 → 2,989회 (1.6-15.6년 같음)

### 1 km² 유역
- Jang 1개 격자-2% 19/62, 62/62(같음); 3% 35 → 37; 4-5% 19(같음)
- 화분대 III 온대 낙엽수림 격자 24-36개, 식생 격자의 2.3-3.5%(같음); Park 기간 PFT7 격자 식생 격자의 2.3-3.4%(같음)
- Park 동적 1개 격자-2% 0.804(같음); 3% 0.589(66/112) → 0.598(67/112)
- 비교 범위: 반경 100 m와 1/d² 가중 2%에서 0.804 → 0.795(89/112), 반경 200-1,000 m와 1/d 가중은 0.804. Jang은 모든 범위에서 62/62.
- PFT 배정 체계(`park_pft_schemes_1km2.csv`): 같음
- `native_validation_1km2.py`의 Park 부분(6그룹 채점)은 현재 4그룹 자료에서 돌지 않아 Jang 부분만 썼다. Park은 `park_reference_scheme_*_1km2.csv`.

### 결빙 기준 0 °C
- Jang 62/62, 3% 38, 4% 29(모두 같음); Park 0.804, 3% 0.598(같음); PFT 배정 체계 같음
- 동적 유역 평균 토심 차이 최대 0.0003 m → 0.0010 m(3.8 ka), 평균 고도 차이 최대 0.002 m

### 단위시간 BIOME4 (`compare_per_time.csv`)
- 지형 단위시간 1.6-12.5년(같음), 2,992회 → 2,979회
- 유역 평균 고도 차이 최대 0.0003 → 0.0022 m(3.9 ka), 토심 0.0004 → 0.0011 m(17.0 ka), NPP 최대 2.8 gC/m²/yr(6.2 ka, 0.6%, 같음)
- 우점 PFT가 다른 격자: 120개 시점, 평균 1.1개(0.17%), 최대 17개(12.8 ka) → 134개 시점, 평균 1.3개(0.20%), 최대 16개(12.8 ka)
- 홀로세 온대 낙엽수림 격자: 100년마다 14-38개, 단위시간 13-39개
- Jang 62/62, 3% 40 → 39; Park 0.804, 3% 0.616(69/112) → 0.607(68/112)

## 고도 변화 기준 민감도 (`sensitivity/geomorph_tolerance_0125/`, 2026-12-14)

단위시간을 정하는 고도 변화 기준(`science.geomorph_fluvial_max_change_m`, 0.025 m)은 Pelletier et al.(2013)에 값이 없는 수치 허용오차이므로, 0.0125 m로 줄여 동적 지형 모델만 다시 모의하였다. 나머지 설정, 패키지, 환경변수(`PB4_AWC_PROFILE_NPY`, `PB4_OUTLET_FIXED_GRADIENT=0.16833`)는 본 실행과 같다. 정적 지형 모델은 이 기준과 관계없으므로 본 실행 것을 썼다.

```
PB4_AWC_PROFILE_NPY=<awc_profile_bilinear.npy> PB4_OUTLET_FIXED_GRADIENT=0.16833 python run_tol.py 0.0125 <출력>
python compare_tol.py <출력> <작업 폴더>
python ../../tools/biome_native/jang_native_sensitivity.py <작업 폴더>/cells_biome_pft_veg.csv.gz jang_native_sensitivity.csv
python ../../palaeo_validation/park_reference_scheme.py <패키지 embedded_data> <model_static(본 실행)과 model_dynamic(이번 실행)을 둔 폴더> _tol0125
```

- 실행 시간 1,044초. 단위시간 0.8-12.5년, 5,954회(본 실행 1.6-15.6년, 2,989회)
- 유역 평균 고도 차이 최대 0.00045 m(4.2 ka), 토심 차이 최대 0.00029 m, NPP 차이 최대 0.7 gC/m²/yr(14.7 ka)
- 격자별 토심 차이 최대 0.085 m(4.6 ka): 4.7 ka 무렵 토양층이 빠르게 쌓인 1개 격자에서 그 시기가 한 시점 앞당겨짐(0.0125 m / 0.025 m: 4.7 ka 0.127/0.050, 4.6 ka 0.210/0.126, 3.9 ka 0.541/0.539 m). 0.05 m 초과는 13개 시점, 시점마다 1개 격자
- 우점 PFT 차이: 77개 시점, 최대 6개 격자(4.6 ka), 전체 격자와 시점의 0.08%
- 홀로세 온대 낙엽수림 격자 13-38개(본 실행 14-38개), Park 기간 PFT7 격자 17-21개(18-21개)
- Jang: 1개 격자-2% 19/62, 62/62(같음); 3% 39 → 38; 4% 29, 5% 19(같음)
- Park: 1개 격자-2% 0.554, 0.804(같음); 3% 0.607 → 0.598(67/112)
- 부록 반영: `민감도 분석 부록 수정본 안 20261214` (⑤ 방법, ①②③ 결과, 표 1, 2, 5, 논의). 본문에는 넣지 않음.

## Park 검증의 모델 출현 판정: 생물군계를 정의하는 PFT (2026-12-14)

본문의 Park et al.(2021) 검증에서 모델 쪽 PFT 출현을 "각 격자의 생물군계를 정의하는 PFT"로 설명을 바꾸었다(Kaplan, 1999; BIOME4 v4.2b2 findbiome). 냉온대 혼효림(7) → PFT4, PFT6; 온대 낙엽수림(4) → PFT4, 또는 PFT7 우점이면 PFT7과 PFT4; 건조 관목림(21), 무식생 → 교목 PFT 없음. 이전 설명(상록 침엽수만 생육 가능, 나머지는 우점 PFT)과 결과가 같은지 `palaeo_validation/park_biome_rule.py`로 다시 계산하였다(`park_biome_rule_<run>.csv`, `park_biome_rule_counts_<run>.csv`).

- 본 실행, 단위시간 BIOME4, 결빙 기준 0 °C, 고도 변화 기준 0.0125 m: 1개 격자와 1-5% 출현 기준 모두 이전 값과 같음(본 실행 정적 0.554, 동적 0.804, 3% 0.607, 4-5% 0.554; 0 °C와 0.0125 m의 3%는 0.598)
- 점검: PFT7이 우점인데 온대 낙엽수림이 아닌 격자 0, 교목 PFT가 우점인데 냉온대 혼효림이나 온대 낙엽수림이 아닌 격자 0(비교 기간). 냉온대 혼효림 격자는 시점마다 630개 이상으로 5% 기준(33개)보다 훨씬 많음
- 1 km² 유역: 비교 기간의 냉온대 혼효림 격자 1,003개 이상, 정적 지형 모델의 온대 낙엽수림 0개(`biome_native_cells_1km2.csv`)이므로 결과 같음
- 비교 범위(반경, 거리 가중)는 이미 같은 규칙(`tools/biome_native/pollen_distance_domains.py`의 `groups`)으로 계산되어 있음
- 참고로 네 그룹 모두 우점 PFT로 판정하면 정적 0.446, 동적 0.696(침엽수가 16개 시점에서만 우점), 모두 생육 가능으로 판정하면 둘 다 0.804
