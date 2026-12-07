# 코드 안내 (용늪 식생-토양-지형발달모델)

이 저장소의 코드가 각각 무엇을 하는지 적은 안내이다. 모델 본체는 `pb4_chelsa21k/model/PB4Studio_v6.6.3_CHELSA21K.zip`(BIOME4와 Pelletier et al.(2013) 지형발달모델을 결합한 PB4Studio)이며, 아래 스크립트 대부분은 이 압축본을 풀어 실행하거나, 그 출력으로 검증, 그림, 원고 수치를 만든다. `results/*/tools` 아래에는 실행할 때의 스크립트를 그 결과와 함께 보관한 사본이 있어 같은 파일이 여러 폴더에 있다. 아래 목록에서 [n]은 같은 내용의 사본 수이다.

## 1. 모델 복원과 최종 실행
| 파일 | 내용 |
|---|---|
| `pb4_chelsa21k/reconstruct_pb4.py` | 모델 압축본(PB4Studio_v6.6.3_CHELSA21K.zip)을 풀어 실행 가능한 상태로 복원한다. |
| `pb4_chelsa21k/tools/finalize_integrated_pb4.py` | 후보 모델(Reich LAI-변재 AGB)을 기준 모델과 합쳐 최종 통합본을 만들고 전 기간 실행으로 확인한다. |
| `pb4_chelsa21k/tools/finalize_native_climate.py` | CHELSA-TraCE21k 원 기후를 쓰는 최종본을 만들고 이전 결과와 회귀 비교한다. |
| `pb4_chelsa21k/tools/promote_u008_final.py` | U008 설정을 최종 실행으로 올리고 기준 실행(U020)과 PFT 출현을 비교한다. |
| `pb4_chelsa21k/tools/export_all_outputs.py` | 실행의 전체 출력을 내보낸다. |
| `pb4_chelsa21k/tools/build_full_export_distribution_v2.py` | 요약 시계열과 스냅샷 요약을 포함한 배포용 출력 묶음을 만든다. |
| `pb4_chelsa21k/tools/audit_fix_package_v4.py` | 배포본을 과학 식은 바꾸지 않고 점검하고 고친다(전국 검증, Jang et al.(2011) 검증 표). |
| `results/final_fab30_20261113/tools/build_fabdem_basin_grid.py` [3] | 코어 주변 2 km x 2 km 범위에서 FABDEM 30 m 유역 격자를 만든다. |
| `results/final_fab30_20261113/tools/make_state_cube.py` [3] | 시기별 고도와 토심 래스터를 하나의 상태 자료로 묶는다. |
| `results/final_fab30_fg_sg250_20261203/tools/run_fg.py` [2], `run_any.py` [2], `queue.sh` | 최종 실행(고정 경사 유출구, SoilGrids 250 m)과 임의 설정 실행, 실행 대기열. |

## 2. AGB(지상부 생체량) 후보 비교
모두 모델 압축본을 풀어 해당 AGB 식으로 바꾼 후보를 만들고, 전 기간 실행 뒤 검증 결과를 비교한다.

| 파일 | 후보 |
|---|---|
| `tools/run_pelletier_agb_candidate.py`, `run_pelletier_agb_eq5_candidate.py`, `package_pelletier_agb_eq5_candidate.py` | Pelletier et al.(2013)의 AGB 식(식 5 포함) |
| `tools/run_jules_lai_agb_candidate.py`, `run_jules_lai_bdt_agb_candidate.py`, `run_jules_lai_ipcccf_agb_candidate.py`, `run_jules_lai_ndt_agb_candidate.py` | JULES 방식 LAI 기반 AGB(활엽수, 침엽수, IPCC 탄소비 변형) |
| `tools/run_pft_ibis_agb_candidate.py` | IBIS 방식 PFT별 AGB |
| `tools/run_reich_lai_sapwood_agb_candidate.py` | Reich LAI-변재 관계 AGB(최종 채택) |
| `tools/audit_agb_bridge.py` | 모델과 AGB 변환 연결부의 일관성 점검 |
| `manuscript/BIOME4_LUYSSAERT_FORC_REPRODUCE_20261005.py` | ForC 자료로 NPP와 AGB 관계를 재현하는 진단(모델 매개변수는 바꾸지 않음) |
| `manuscript/audit_ise2010_applicability.py`, `ise2010_static_agb.py` | Ise et al.(2010) 계수를 옮겨 쓸 수 있는지 진단하고 평형 생체량을 계산(진단 전용) |
| `scripts/patch_direct_agb_v2.py` | 직접 AGB 계산 패치 |

## 3. PFT와 초본 관련 시험
| 파일 | 내용 |
|---|---|
| `tools/audit_pft_coverage_21ka.py`, `audit_pft_coverage_u008_21ka.py` | 21 ka 전 기간 PFT 출현 시계열 점검(기본, U008) |
| `tools/run_pft8_full_threshold_compare.py`, `run_pft8_lai3_candidate.py`, `run_pft8_th270_detailed.py`, `test_pft8_threshold_full.py` | PFT8 문턱값과 LAI 조건 비교 |
| `tools/sweep_pft8_shallow_competition.py`, `test_pft8_shallow_canopy_candidate.py` | 얕은 토양에서 PFT8 경쟁과 수관 조건 시험 |
| `tools/test_temperate_grass_root_refinement.py` | 온대 초본 뿌리 깊이 세분화(Jackson 생활형) 시험 |
| `results/herbaceous_cause_20261006/source_snapshot/` | 초본 우점 원인 분석 당시의 BIOME4 원 코드(`biome4_original_4_2b2.f`), 배치 백엔드(`biome4_backend.py`), 기후 결합(`climate.py`) 사본 |
| `results/final_fire_wetness_20261112/abcd/B_generated_fortran.f` | 산불과 습윤도 조건 시험용으로 생성한 BIOME4 Fortran |

## 4. 화분 검증(Jang et al., 2011; Park et al., 2021)
| 파일 | 내용 |
|---|---|
| `palaeo_validation/validate_rules.py` [3] | 출현 기준별 검증(1개 격자, 유역 1~5%, 거리 가중 1/d, 1/d², 화분 기준) |
| `palaeo_validation/park_validation_1pct.py` [3] | Park et al.(2021) PFT 검증, 유역 1% 기준과 민감도 |
| `palaeo_validation/park_variants.py` [3] | 처리 선택별 정확도(버드나무속 포함 여부, 화분 기준값) |
| `palaeo_validation/park_reference_scheme.py` | 문헌 체계를 그대로 따른 Park 검증 |
| `palaeo_validation/park_method_checks.py` | 화분합과 분류군 배정을 하나씩 바꾼 점검 |
| `palaeo_validation/park_pft_schemes.py` | 화분 분류군-PFT 배정 체계 비교(중국, 일본 등) |
| `palaeo_validation/jang_interpretation_sensitivity.py` [2] | Jang et al.(2011) 검증의 해석과 연대 민감도 |
| `tools/biome_native/biome_native.py` [3] | BIOME4 원래 생물군계 코드 집계(진단 출력 추가 재실행) |
| `tools/biome_native/biome_crosstab.py` [3] | 생물군계, 우점 PFT, 검증 식생유형 교차표와 혼효림 51% 규칙 |
| `tools/biome_native/jang_native.py` [3], `jang_native_sensitivity.py` | Jang 검증의 51% 규칙 적용과 원래 생물군계 기준 비교 |
| `tools/biome_native/park_native.py` [3] | Park 검증을 원래 BIOME4 출력으로 다시 확인 |
| `tools/biome_native/native_validation_1km2.py` | 유역 1 km² 실행의 동일성 확인과 Jang, Park 검증 |
| `tools/biome_native/pollen_distance_domains.py` | 화분 공급원 거리로 비교 범위를 정한 검증 |

## 5. 점검과 민감도
| 파일 | 내용 |
|---|---|
| `tools/eemt_check/check_eemt.py` [3] | EEMT의 부호, 범위, 월 기후 재계산 값과의 차이, 영하 달 처리 점검 |
| `tools/firedays_check/build.py`, `run.py`, `sens.py`, `snowrun.py` [각 3] | 산불 일수 계산 점검과 민감도(적설 포함) |
| `sensitivity/substep_biome4/run_sens.py`, `compare.py`, `compare_fg.py` [2] | 계산 간격마다 BIOME4를 다시 실행한 결과와 최종 실행 비교 |

## 6. 원고 수치와 그림
| 파일 | 내용 |
|---|---|
| `tools/results_facts/results_facts.py` [3] | 결과 절 작성을 위한 수치 정리 |
| `tools/results_numbers/results_numbers.py` [2] | 원고 4장 수치를 실행 출력에서 직접 계산 |
| `plots/plot_manuscript_set.py` | 원고 그림 세트 |
| `plots/plot_basin_analysis.py` | 유역(FABDEM 30 m), 유역 출구, D8 상부유역면적 |
| `plots/plot_chelsa_climate.py` | CHELSA-TraCE21k 연평균기온과 연강수량(21 ka-현재) |
| `plots/plot_fao_soil_texture_triangle.py` | FAO-UNESCO(1974) 세 토성 구분(BIOME4 토성 등급) |
| `plots/plot_mean_timeseries.py` | 유역 평균 고도, 토심, NPP 시간 변화(동적, 정적 지형 모델) |
| `plots/plot_soil_pft7_maps.py` | 0 ka 토심 분포와 3 ka PFT7 우점 격자, 코어 위치 |
| `plots/thesis_style.py` | 그림 공통 형식 |
| `tools/patch_package_chelsa_plots.py` | 배포 묶음의 시계열 그림 교체 |

## 7. 원고 조판(대한지리학회지 hwpx)
| 파일 | 내용 |
|---|---|
| `tools/build_kgs_hwpx.py` | 본문 md를 대한지리학회지 양식 hwpx로 만든다. |
| `tools/build_kgs_supplement_hwpx.py` | 민감도분석 부록 md를 같은 양식 hwpx로 만든다. |
| `tools/check_references.py` | 본문 인용과 참고문헌 목록 대조 |

## 8. 기타
| 파일 | 내용 |
|---|---|
| `diagnostics/prepare_age_input_extracted.py`, `run_geomorph_step_extracted.py`, `make_comparison_plots_extracted.py` | 이전 TREED-Pelletier 결합 실험에서 뽑아 둔 입력 준비, 지형 단계 실행, 비교 그림 |
| `pb4_chelsa21k/education/*.ipynb`, `education/tests/test_lab4_notebook.py` | 수업용 경관진화모델링 실습 노트북(120 ka 기후 등)과 그 시험 |

파일 경로에서 `tools/`, `plots/`, `manuscript/`, `education/`은 `pb4_chelsa21k/` 아래, `palaeo_validation/`, `sensitivity/`, `tools/biome_native/` 등 사본이 여러 개인 것은 `pb4_chelsa21k/results/final_fab30_*/` 아래에 있다. 최종 원고에 쓴 실행은 `results/final_fab30_fg_sg250_20261203`이다.
