# 최종 결과: 초기 토심 SoilGrids250m 250 m (2026-12-03)

`../final_fab30_fixedgrad_20261201`(유역 출구 고정 경사)과 모든 설정, 코드가 같고 초기 토심만 다르다.

- 이전: 유역 전체 1.94 m. 이 값은 예전 IDW 11.9 ha 유역 래스터에서 넘어온 값으로, 현재 FABDEM 유역 위치의 1 km BDRICM 값(182 cm)과 달랐다(유역 북쪽 1 km 격자 값 194 cm와 같음).
- 이번: SoilGrids250m 2017-03 `BDRICM_M_250m_ll.tif`(200 cm 절단 R층 깊이, cm)의 유역 주변 창(24 x 26 픽셀)을 ISRIC 서버에서 HTTP 범위 읽기로 가져와(`inputs_main/PROVENANCE.json`, `bdricm_window_hex.txt`, `BDRICM_M_250m_ll_yongneup_window.tif`) 30 m 격자로 쌍선형 보간하였다(`inputs_main/soil_depth_20m_exact_m.tif`). 유역 656개 격자 1.65-1.94 m(평균 1.81 m). 1 km² 유역 1.65-1.98 m(`sensitivity/basin_1km2/inputs`).
- 실행: `tools/queue.sh` (본 실행 15분, 1 km² 31분, 결빙 0 °C, 단위시간 BIOME4). 유역 출구 고정 경사 S0 0.16833(1 km²는 auto).
- 정적 지형 모델은 초기 토심이 1.65 m 이상이면 BIOME4 결과가 같아 이전과 같다.

## 주요 수치 (`tools/results_numbers/results_numbers.json`)
- 유역 평균 고도 1216.66 → 1217.08 m, 순삭박 1.26 m; 유역 출구 20.0 m 하강
- 유역 평균 토심 21 ka 1.81 m → 15.8 ka 1.61 m → 0 ka 1.80 m
- Jang et al.(2011) 정적 19/62, 동적 62/62 (1개 격자-2% 같음, 3% 39, 4% 29, 5% 19)
  - 판정: 화분대 I, III(산기슭과 사면 또는 저지대 낙엽활엽수림, 정상부 혼효림)은 온대 낙엽수림(생물군계 4)과 냉온대 혼효림(생물군계 7)이 모두 출현, II, IV는 냉온대 혼효림 출현(tools/biome_native/jang_native_sensitivity.py). 이전의 다섯 식생유형 묶음 판정과 모든 실행, 출현 기준, 비교 범위에서 결과가 같음.
  - 3,400-1,300 cal yr BP 혼효림 해석은 원문을 잘못 읽은 것이므로 삭제함(palaeo_validation/jang_interpretation_sensitivity.py 삭제).
- Park et al.(2021) 정확도(교목 PFT 그룹 4개, 112건) 정적 0.554(62/112), 동적 0.804(90/112); 3% 0.607, 4-5% 0.554
- 동적 건조 관목(PFT10, 건조 관목림) 7개 시점 1개 격자(토심 1.9-7.3 mm), 이 중 4개 시점 마황속 화분 0.08-0.35%
- 3 ka PFT7 격자 21개, 두 코어 300 m 이내 각각 9개
- 화분 분류군의 PFT 배정 체계 비교(`palaeo_validation/park_pft_schemes.py`, 민감도 부록 ⑥, 표 3, 4): Ni et al.(2010) 이름 대응 규칙 적용 0.400(56/140), 0.600(84/140); Takahara et al.(2000), Prentice et al.(1996) 모두 0.421(56/133), 0.632(84/133); 극지 관목을 PFT11에 대응 Ni 0.333/0.500, Takahara와 Prentice 0.348/0.522; Ni의 Desert 관목 PFT 모두 대응 0.333(56/168), 0.542(91/168), 1 km² 유역 동적 0.649(109/168). 모든 체계에서 두 모델의 차이는 PFT7 28건으로 같음.
  - 실행: `python3 -I park_pft_schemes.py <embedded_data> [모의 결과 폴더] [접미사]` (본 실행, `_1km2`, `_frozen0C`). 출력: `park_pft_schemes*.csv`(정확도), `_assignment*.csv`(분류군별 배정), `_members*.csv`(그룹별 배정 분류군).
  - 원문 대조: 프로젝트 문서 `claude/CITATION_FULLTEXT_FULL_KO.md`의 Takahara et al.(2000), Prentice et al.(1996) 4-6번, Ni et al.(2010) 4-5번, BIOME4 코드 8-9번, Park et al.(2021) 5번 항목.
