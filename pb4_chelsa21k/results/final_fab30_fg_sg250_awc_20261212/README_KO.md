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

민감도 실행(1 km² 유역, 결빙 0 °C, 단위시간 BIOME4)은 아직 이전 수분량으로 돌린 것이다.
