# 진행 상태와 막혔던 곳 (맨 위가 최신)

## 2026-12-23 CHELSA-TraCE21k 연구 범위 격자 (수집 완료, 검증 통과)
- 위치: https://os.zhdk.cloud.switch.ch/chelsav1/chelsa_trace/<변수>/CHELSA_TraCE21k_<변수>_<월>_<시점>_V1.0.tif (월 1~12, 0 채움 없음; 시점 20 ~ -200; 변수 tasmax, tasmin, pr). 예전 주소 envicloud/chelsa/chelsa_V1/chelsa_trace 는 비어 있음(404). 목록 확인: https://os.zhdk.cloud.switch.ch/chelsav1/?prefix=chelsa_trace/<변수>/
- 사용자 컴퓨터에서 allow_hosts 로 os.zhdk.cloud.switch.ch 를 열어야 함.
- 방법: rasterio 로 /vsicurl 주소를 열어 창(127.67~128.86E, 37.63~38.72N)만 읽음. GDAL 설정 GDAL_DISABLE_READDIR_ON_OPEN=EMPTY_DIR, CPL_VSIL_CURL_ALLOWED_EXTENSIONS=.tif, GDAL_HTTP_PROXY=환경변수 https_proxy.
- 서버에 없는 2장(tasmax, tasmin 의 7월, 시점 -13; 404)은 자료 폴더의 CHELSA_TraCE21k_tasmax_07_-013_V.1.0.tif, ..._tasmin_07_-013_V.1.0.tif 에서 같은 창으로 읽음.
- 결과물(사용자 컴퓨터): `$CS_WORKDIR/.cache/chelsa/<변수>_<월>_<시점>.npy` 7,596장, 묶음 `$CS_WORKDIR/.cache/chelsa_trace21k_studyarea_cube.npz` (94 MB). cube[변수(tasmin, tasmax, pr), 시점 211(-190~20), 월 12, 행 131, 열 143], uint16. 좌상단 127.66652654715E, 38.72486059624999N, 칸 0.0083333333도, EPSG:4326.
- 단위: 기온 = 값 × 0.1 K, 강수 = 값 그대로(용늪 표의 pr_raw 와 같은 단위).
- 검증: 칸 (행 61, 열 54; 중심 128.1207E, 38.2124N)의 값이 pb4_chelsa21k/data/YONGNEUP_CHELSA_TRACE21k_ENVICLOUD_RAW_WIDE.csv 와 7,596개 값 전부 일치(차 0).
- 걸린 시간: 7,465장 1,668초(평균 4.5장/초). 동시 24개로 시작, 404 를 오류로 잡아 12개로 내려감(12개에서 3.5~5.0장/초).
- 지질도 GLiM(Hartmann and Moosdorf 2012, v1.1) 수집 완료: https://www.dropbox.com/s/9vuowtebp9f1iud/LiMW_GIS%202015.gdb.zip?dl=1 (1,139 MB, 70초). www.dropbox.com 과, 그때 넘겨주는 *.dl.dropboxusercontent.com 주소(요청마다 이름이 바뀜; 넘어간 주소를 파일에 적어 두고 그 이름을 allow_hosts 로 연 뒤 받음)를 열어야 함. 읽기: geopandas + pyogrio, 층 GLiM_export, 좌표계 World_Eckert_IV, 항목 Litho, xx.
- 결과물(사용자 컴퓨터): `$CS_WORKDIR/.cache/glim/LiMW_GIS 2015.gdb`, `glim_studybox.gpkg`(연구 범위 21개 다각형), `glim_by_basin.gpkg`(세 유역으로 자른 16조각).
- 연구 유역의 암석 구분(면적 %): 산성 심성암(pa) 75.1, 변성암(mt) 21.3, 염기성 심성암(pb) 3.6. 유역별: 소양강 pa 65.7 / mt 26.2 / pb 8.0, 양양남대천 pa 71.8 / mt 27.2 / pb 1.0, 인북천 pa 100. 하위 구분(Litho 뒤 네 자리)은 전부 비어 있음. 조각 면적 중앙값 21 km2, 최대 1,274 km2.

## 2026-12-23 지질도: 한국지질자원연구원 100만분의 1 기반암 지질도 (OneGeology 제공분)
- GLiM 은 연구 유역에서 구분 3가지, 16조각뿐이라 지질 입력으로 쓰지 않음. 이 지도를 씀.
- 주소: https://data.kigam.re.kr/mgeo/geoserver/OneGeology/ows (인증키 없음, 사용자 컴퓨터에서 allow_hosts 로 data.kigam.re.kr 을 열어야 함). 이용 조건: 개인적, 비상업적 이용(OneGeology 기여분). 받은 자료는 공개 저장소에 올리지 않음.
- 도형 받기: SERVICE=WFS&VERSION=1.1.0&REQUEST=GetFeature&TYPENAME=OneGeology:KOR_KIGAM_1M_Bedrock_Geology&OUTPUTFORMAT=application/json&SRSNAME=EPSG:4326&BBOX=127.67,37.63,128.86,38.72,EPSG:4326 . 항목 iog(기호), ool_e(암석 단위 이름), pog_e(시대).
- 결과물(사용자 컴퓨터): `$CS_WORKDIR/.cache/kigam1m/kigam1m_studybox.geojson`(98개 다각형), `kigam1m_by_basin.gpkg`(세 유역으로 자른 74조각, 4,629 / 4,631 km2, 구분 13가지).
- 면적 %(소양강 / 양양남대천 / 인북천 / 전체): 편마암류 AR1 49.3 / 48.6 / 56.4 / 50.4, 쥐라기 대보화강암 Jgr 33.2 / 42.7 / 32.7 / 36.9, 반상변정질 편마암 AR3 3.8 / 4.2 / 0.4 / 3.3, 나머지 10가지 합 13.7 / 4.5 / 10.5 / 9.4.

## 2026-12-23 방태천(표준유역 101204) 30 m 입력과 첫 시간 측정
- 입력 만들기: `code/build_region_inputs.py <자료 폴더> <용늪 입력 폴더> <출력> 101204 <기후 묶음>` (사용자 컴퓨터 22초, files.isric.org 를 allow_hosts 로 열어야 함). 절차는 용늪과 같음(FABDEM → EPSG:5187 30 m 쌍선형, 와지 채움 + D8, 토심 SoilGrids250m 2017-03 쌍선형). 다른 점: FABDEM 타일에서 한 번에 30 m 로 보간(용늪은 27.4 m 투영본을 거침).
- 결과물(사용자 컴퓨터 `.cache/led/bt_inputs/`): 격자 720 × 592, 유역 215,601칸(194.0 km2), 표준유역 다각형과 99.5 % 겹침, 창 가장자리에 닿지 않음(상류 유입 없음). 출구 (행 387, 열 2) 283.1 m, 고도 283~1,432 m. 토심 1.43~2.00 m(중앙 1.89). 유역이 걸치는 1 km 기후 칸 342개.
- 자료 폴더의 BIOME4_Texture_250m.tif: 유역 전체 등급 2(빈 칸 194개). AWC_Profile_250m.tif: 용늪 격자에서 용늪 입력(awc_profile_bilinear.npy)과 깊이별 중앙값 차 0.4 mm/m 이내, 칸별 최대 차 6.4 mm/m(같은 값은 아님). 빈 칸(토성 194, 유효수분 깊이당 164)은 시험용으로 가장 가까운 값으로 채움(`*_filled`): 본 실행 전에 처리 방법을 정해야 함.
- 인접 칸 경사: 최대 1.55, 0.7(임계경사, Pelletier 2013)을 넘는 쌍이 3.7 %. 용늪은 최대 0.60 이었음.
- 실행 준비: 패키지 사본 `.cache/led/pkg_bt/`(embedded_inputs/yongneup_exact20m 을 방태천 입력으로 교체), 설정 `cfg_bt2.json`(21.0, 20.9 ka 두 시점), 환경변수 `base_env_bt.json`(PB4_OUTLET_FIXED_GRADIENT=auto), 시간 기록 `code/prof_run.py`.
- 측정(1 프로세스, 20분에서 중단, 첫 시점 21.0 ka 도 끝나지 않음):
  - 식생 계산(BIOME4) 1회 158초. 로그에 "OpenMP enabled, OMP_NUM_THREADS=2": 설정 requested_core_count = 2 가 스레드 수를 정함(환경변수 OMP_NUM_THREADS=1 은 덮어씀).
  - 지형 계산: 첫 0.1 kyr 안에서 세부 단계 112회를 돌고도 미완. 세부 단계당 약 9.3초, 그중 임계경사 조정(threshold_slope_adjustment) 8.8초(호출당 4.4초, 단계당 2회, 누적 984초). 그 밖: 하천 침식 0.35초, 와지 채움 0.14초, 기여면적 0.14초, 모래 퇴적 0.06초.
- 원인으로 확인된 것: 임계경사 조정이 전체의 95 %. 세부 단계 수가 왜 많은지(가파른 사면, 큰 기여면적의 하천 침식 중 어느 쪽인지)는 세부 단계 길이를 기록하지 않아 미확인.

## 2026-12-24 지상부 생체량이 BIOME4 유형 14 를 받도록 고침
- 패치: `code/patch_agb_pft14.py <climate.py 경로>` (적용본 `code/pkg_files_20261223/climate.py`; 사용자 컴퓨터의 pkg_ec, pkg_f 에 적용).
- 근거(모델이 쓰는 biome4_mckenzie2003_batch_instrumented.f; 원본 4.2b2 와 같은 구간): 유형 14 는 목본 우점 유형이 2, 3, 4, 5 일 때 목본 엽면적지수가 낮거나 불 일수가 많으면 붙는 혼합 우점 표시(569~646행). 그때 dom = wdom(784행)이고, 출력 직전에 npp = optnpp(dom), lai = optlai(dom) 으로 정함(826~827행). 785~786행의 (목본 + 2 × 초본)/3 은 이 두 줄에서 덮어써져 출력 LAI, NPP 에 남지 않음.
- 처리: 유형 14 칸의 생체량은 목본 우점 유형(wdom)의 식과 값으로, 기존과 같은 optLAI 로 계산. optLAI 가 그 유형의 LAI 와 0.02 넘게 다르거나 wdom 이 1~13 밖이면 멈춤.
- 실제 칸 확인: 저장된 9.6 ka 상태에서 다시 시작한 짧은 실행(`out/ec96`, 85초)에서 9.4 ka 에 유형 14 한 칸(행 119, 열 254; wdom 4, 초본 유형 8, 생물군계 16, 생체량 2.178) 통과.
- 막혔던 곳: 처음에는 785행만 보고 (목본 + 2 × 초본)/3 으로 섞는 처리를 넣어 전체 실행을 다시 돌렸고, 넣어 둔 LAI 대조에서 9.5 ka 부근에 멈춤(차 0.65; 그 칸 optLAI 2.01 = 유형 4 의 LAI, 유형 8 의 LAI 2.947). 56분 손실.
- 중간에서 다시 시작하는 법: 저장된 시점 폴더의 elevation_m.tif 와 soil_depth_m.tif 를 패키지 입력(dem_20m_exact.tif, soil_depth_20m_exact_m.tif)으로 넣고 설정의 time.start_ka 와 snapshot_ka 를 그 시점부터로 바꿈(`pkg_ec96_sc07`, `pkg_ec96_sc09`, `cfg_ec_cont_*.json`). 이어 돌린 결과는 처음부터 한 번에 돌린 것과 같다고 확인되지 않음.
- 01:07 시작: 9.6 ka 저장 상태에서 0 ka 까지 이어 돌림(`out/ec_cont_sc07`, `out/ec_cont_sc09`, 진행 기록 `out/ec_cont_progress.log`, 3시간 한도).

## 2026-12-23 동해안 유역(32.1 km2) 원래 모델 전체 실행: 9.5 ka 부근에서 오류로 중단
- 실행: `out/ec_full_sc07`, `out/ec_full_sc09` (환경변수 `base_env_ec.json`, 두 실행 동시, 각 BIOME4 4스레드 + 지형 1코어). 23:00 시작, 56분 뒤 둘 다 같은 오류로 끝남. 30분 시점 진행: 둘 다 16.0 ka.
- 오류: climate.py 의 지상부 생체량 계산이 `RuntimeError: REICH-LAI-SAPWOOD AGB candidate encountered invalid BIOME4 PFT(s): {14: 1}` (한 칸). 이 계산은 우점 식생 유형 1~13 만 받음.
- 유형 14 의 출처: BIOME4 원본(fortran_src/biome4_original_4_2b2.f 566~579행). 목본 우점이 유형 2 이고 초본이 유형 9 이면서 목본 엽면적지수 < 3.6 이거나, greendays < 270, tcm > 21, tprec < 1700 이면 optpft = 14 로 둠(목본과 초본이 함께 우점하는 상태의 표시).
- 중단 전까지의 결과(21 ka → 마지막 저장 시점; 유역 35,657칸):

| | Sc 0.7 (9.6 ka 까지, 11.4 kyr) | Sc 0.9 (9.5 ka 까지, 11.5 kyr) |
|---|---|---|
| 유역 평균 고도 변화 | −0.32 m (−0.028 m/kyr) | −0.18 m (−0.015 m/kyr) |
| 가장 많이 낮아진 칸 | 22.2 m | 21.5 m |
| 10 m 넘게 낮아진 칸 | 577 (1.62 %) | 513 (1.44 %) |
| 1 m 넘게 낮아진 칸 | 5,629 (15.8 %) | 4,701 (13.2 %) |
| 토심 중앙값 | 2.00 → 1.74 m | 2.00 → 1.77 m |
| 토심 0 칸 | 3,423 (9.6 %) | 2,967 (8.3 %) |
| 우점 식생 유형 | 21 ka: 유형 6 전 칸 → 유형 4 32,061칸, 유형 8 167칸, 유형 10 2칸, 없음 3,427칸 | 유형 4 32,526칸, 유형 8 154칸, 유형 10 5칸, 없음 2,972칸 |
| 순일차생산 평균 | 390 → 585 | 390 → 585 |

- 걸린 시간: 11.5 kyr 에 54분(세부 단계 받아들여진 것 4,500회 안팎, dt 중앙 0.0031 kyr). 설정의 융기율은 0.08 m/kyr.
- 중간 저장이 없어 이어 돌릴 수 없음.

## 2026-12-23 동해안 유역(32.1 km2) 원래 모델, 해안선 고정: 20분 측정
- 유역: 표준유역 130108(상운천 묶음) 다각형 안에서 기여면적이 가장 큰 칸(해안, 고도 0 m)의 D8 유역. 35,657칸(32.1 km2), 격자 218 × 345, 고도 0~879 m, 인접 경사 최대 1.09, 0.7 초과 0.26 %. 입력 `.cache/led/ec_inputs_130108/`(build_region_inputs.py, 11초). 식생 복원 지점은 유역 안에 없음. 같은 방식으로 130104 안 46.9 km2, 130102 안 46.7 km2 유역 입력도 만들어 둠(`ec_inputs_130104`, `ec_inputs_130102`).
- 패키지 `.cache/led/pkg_ec/`(pkg_f 사본 + 세부 단계 기록 패치, 입력 교체; 토성과 유효수분, 토심의 빈 칸은 가장 가까운 값). 설정 `cfg_ec_sc07.json`, `cfg_ec_sc09.json`(기준 설정에서 hillslope_critical_slope 와 requested_core_count 4 만 바꿈, 21 → 0 ka 전체).
- 스위치: PB4_AWC_PROFILE_NPY, PB4_CKERNEL, PB4_CLIMATE_GRID_NPZ, PB4_CLIMATE_GRID_INDEX_NPY 만. P0 보정, 토성 기록, 모래 퇴적, 출구 고정 경사 없음(출구는 초기 고도로 고정).
- 두 실행을 동시에 20분(각 BIOME4 4스레드 + 지형 1코어):

| | Sc 0.7 | Sc 0.9 |
|---|---|---|
| 20분 동안 진행 | 3.19 kyr | 3.50 kyr |
| 받아들여진 세부 단계 | 1,691회, dt 중앙 0.0016 kyr(처음 50회 0.0008, 끝 50회 0.0031) | 1,762회, 같음 |
| 한도 0.025 m 를 넘긴 시도(하천 / 사면 / 임계경사) | 1,758 / 170 / 401 | 1,879 / 76 / 47 |
| 시도당 시간 | 0.20초 | 0.18초 |
| BIOME4 1회 | 14.5초 | 14.5초 |
| 지형 계산 가운데 임계경사 조정 | 73 % | 70 % |

- 끝 구간 하천 최대 변화: dt 0.0031 kyr 에 0.016 m(약 5 m/kyr).
- 이 속도가 유지되면 21 kyr 전체는 Sc 0.7 약 2.2시간, Sc 0.9 약 2.0시간(두 실행 동시 조건). 중간 저장이 없어 처음부터 다시 돌려야 함.

## 2026-12-23 임계경사 조정의 빠른 루틴 (lower_envelope_grid)
- 패치: `code/patch_envelope_grid.py <pb4studio 폴더>` (적용본 `code/pkg_files_20261223/`). 후보식은 예전 루틴과 같고, 결과를 낮출 수 없는 칸(반지름 밖, 구획 최솟값으로 걸러지는 구획)만 건너뜀. 구획 16 × 16칸. PB4_ENVELOPE_OLD=1 이면 예전 루틴.
- 대조(사용자 컴퓨터, `.cache/led/chk_env.py`): 무작위 지형 4개 × Sc 3가지, 방태천 지형 Sc 0.7, 0.9 모두 예전 루틴과 배열 일치. 방태천 1회: 3.52 → 0.50초(Sc 0.9), 4.38 → 0.63초(Sc 0.7).
- 용늪 전체 실행(1코어 133초, out/f_k1e-4_envgrid): 기존 out/f_k1e-4 와 파일 7,188개 전부 일치.
- 사용자 컴퓨터의 pkg_f, pkg_bt 에 적용됨.

## 2026-12-23 방태천 30 m, Sc 0.9, 모래 퇴적 항 끔 (20분에서 중단)
- 설정 `cfg_bt2_sc09.json`, PB4_FLUVIAL_KAPPA 없음(나머지 스위치는 base_env_bt.json 그대로). 출력 `out/bt_2step_sc09_k0.*`.
- 시도 154회, 0.1 kyr 가운데 0.00327 kyr 진행(퇴적 항을 켠 실행 0.0032 kyr 와 같음). 받아들여진 시도 72회, dt 0.0001 kyr 에서 하천 최대 변화 0.0164 m(약 164 m/kyr), 0.0002 kyr 는 0.033 m 로 거부. 사면 0.0012 m, 임계경사 0.0015 m.
- 한도를 넘긴 시도: 하천 70, 사면 24, 임계경사 22 (154회 중; 사면과 임계경사는 처음 dt 를 줄이는 구간에서만).
- 판정: 세부 단계를 0.0001 kyr 로 묶는 것은 원래의 하천 침식(퇴적 항과 무관). 퇴적 항은 최대 변화를 164 → 231 m/kyr 로 올리지만 단계 길이(2배씩 줄이는 눈금)는 같음. 앞 절의 "세부 단계를 줄인 것은 추가 C"는 틀림.
- 첫 시도(dt 0.1 kyr)의 침식 최대 51.5 m/kyr 는 그 간격 동안 토층이 다 깎여 기반암 침식(1/F)으로 넘어간 평균값이라 순간 침식률(164 m/kyr)보다 작음. 첫 시도 값으로 단계 길이를 어림하면 안 됨.
- 미확인: 본류의 토층이 다 깎인 뒤(기반암 침식만 남은 뒤) 단계 길이가 늘어나는지. 3.3년까지만 진행해 알 수 없음.
- 시도당 7.5초 가운데 임계경사 조정 7.0초.

## 2026-12-23 방태천 30 m, 용늪 논문 설정 그대로 (20분에서 중단)
- 설정 `.cache/led/cfg_bt2_orig.json`(Sc 0.7, requested_core_count 8). 끈 스위치: PB4_P0_EEMT_RT2007, PB4_TEXTURE_LEDGER, PB4_ROCK_SAND_RATIO, PB4_FLUVIAL_KAPPA. 켠 스위치: 기후 격자, 유효수분 배열, 출구 고정 경사 auto, C 반복문. 출력 `out/bt_2step_orig.*`.
- 20분 동안 시도 125회, 0.1 kyr 가운데 0.00001 kyr 진행. dt 최소 6e-9 kyr, 끝 20회 중앙 1.4e-7 kyr.
- 한도 0.025 m 를 넘긴 시도: 사면 74, 임계경사 조정 54, 하천 11 (125회 중). 끝 시도에서도 dt 약 1e-7 kyr 에 사면 최대 변화 0.054 m.
- 첫 시도(dt 0.1 kyr)의 칸별 값: 하천 침식 최대 51.5 m/kyr(10 넘는 칸 2,022), 사면 변화 최대 19.9 m/kyr(10 넘는 칸 584), 계산 뒤 임계경사 조정 최대 29.7 m/kyr(10 넘는 칸 634).
- 같은 조건에서 견준 진행량(20분): 용늪 논문 설정 0.00001 kyr; Sc 0.9 + P0 보정 + 토성 기록 + κ 0.0001 은 0.0032 kyr.

## 2026-12-23 방태천 첫 시도(dt 0.1 kyr)의 칸별 하천 침식률과 모래 퇴적률
- 기록: runner.py 에 환경변수 PB4_DUMP_FIRST_TRIAL(첫 시도의 freg, fbed, fdep, hill, thr, a_over_w, eemt, z, h, land 를 npz 로 저장)을 사용자 컴퓨터의 pkg_bt 에만 넣음. 출력 `out/bt_dump_k1e-4.npz`(κ = 0.0001), `out/bt_dump_k0.npz`(κ = 0). 각 61초(식생 8스레드 + 지형 1회).
- 유역 215,601칸, EEMT 중앙 58.9(46.3~66.9).

| | 최대 | 중앙 | 상위 1 % | 1 m/kyr 넘는 칸 | 10 넘는 칸 | 100 넘는 칸 |
|---|---|---|---|---|---|---|
| 하천 침식률(κ 와 무관, 두 실행 같음) | 51.5 m/kyr | 0.023 | 9.7 | 19,771 (9.2 %) | 2,032 | 0 |
| 모래 퇴적률(κ = 0.0001) | 203.1 m/kyr | 0.008 | 3.8 | 10,041 (4.7 %) | 774 | 18 |

- 앞 절의 "첫 시도 하천 최대 변화 20.3 m"는 침식이 아니라 추가 C(모래 퇴적)의 퇴적량(203.1 m/kyr × 0.1 kyr). 세부 단계를 0.0001 kyr 까지 줄인 것은 추가 C.
- 침식률 상위 칸은 고도 285~326 m(출구 283 m 부근 본류)와 458~463 m 에 있음. 퇴적률 상위 칸은 고도 348~590 m.
- 주의: 이 기록의 a_over_w 를 (a·0.005)^2 로 면적으로 바꾸면 유역 면적(194 km2)보다 큰 값이 나옴. a_over_w 는 Pelletier 2010 식 32 의 값이라 그 환산은 틀림. 쓰지 말 것.

## 2026-12-23 방태천 30 m, Sc 0.9, 세부 단계 기록 (20분에서 중단)
- 설정 `.cache/led/cfg_bt2_sc09.json`(hillslope_critical_slope 0.9, requested_core_count 8), 기록 패치 `code/patch_substep_log.py`(환경변수 PB4_SUBSTEP_LOG; 계산은 바꾸지 않음), 출력 `out/bt_2step_sc09.substeps.csv`(열: dt kyr, 남은 kyr, 사면 안정 dt, 하천 최대 변화 m, 사면 최대 변화 m, 임계경사 조정 최대 m, 초).
- 식생 계산(BIOME4) 8스레드: 시점당 44.8초(2스레드 158초).
- 지형 계산: 시도 151회, 시도당 약 7.5초(임계경사 조정 2회 7.1초, 하천 침식 0.35초, 와지 채움 0.14초, 기여면적 0.14초).
- 첫 시도(dt 0.1 kyr)의 최대 변화: 하천 20.3 m, 사면 2.0 m, 임계경사 조정 2.0 m. 한도 0.025 m 를 맞추려 dt 가 약 0.0001 kyr(0.1년)까지 줄어듦. 그 dt 에서 하천 최대 변화 0.0231 m(약 231 m/kyr), 사면 0.0012 m, 임계경사 0.0015 m. 받아들여진 뒤 2배(0.0002 kyr)를 시도해 0.046 m 로 거부되는 일이 되풀이됨(시도 2회에 0.0001 kyr 전진).
- 20분 동안 0.1 kyr 가운데 0.0032 kyr 진행. 이 속도면 0.1 kyr 에 약 10시간.
- 세부 단계 길이를 묶는 것은 하천 침식 한 가지(끝 구간에서 사면과 임계경사는 한도의 1/15 이하).

## 2026-12-23 칸별 기후 격자 입력 (스위치 PB4_CLIMATE_GRID_NPZ)
- 패치: `code/patch_grid_climate.py <climate.py 경로>` (적용본 `code/pkg_files_20261223/climate.py`). 스위치 PB4_CLIMATE_GRID_NPZ = 기후 묶음 파일, PB4_CLIMATE_GRID_INDEX_NPY = 정수 배열 [2, 행, 열](모델 칸마다 기후 격자의 행, 열). 기온, 강수, 절대 최저기온만 격자에서 오고, 운량과 CO2, 시점 목록은 기존 지점 표에서 옴. 계산 순서는 지점 표 읽기와 같음.
- 용늪 확인(사용자 컴퓨터, 1코어, 실행당 130초; κ = 0.0001, C 반복문):
  - 스위치 끔: 기존 결과(out/f_k1e-4)와 모든 파일 일치(격자 파일 6,964개, 토성 기록 포함).
  - 스위치 켬(모든 칸이 기후 격자의 행 61, 열 54를 가리킴; out/g_k1e-4): 격자 출력 6,963개 전부 일치. 토성 기록 파일(float64)만 211시점 중 76시점에서 끝자리 차이(최대 상대 차 9e-15). 요약표 최대 상대 차 4e-16.
  - 모형에 들어가는 기후 배열은 5개 시점(21.0, 20.95, 13.37, 0.05, 0 ka)에서 두 방식이 완전히 같음을 직접 확인(chk_clim.py). 끝자리 차이의 원인은 못 찾음: 배열의 메모리 위치에 따른 차이라는 가설 둘(R&T 2007 식, Rasmussen 2005 식)은 시험에서 차이 0으로 기각.
- 막혔던 곳:
  - 모델 격자는 (41, 36). embedded_inputs 의 soil_depth tif 모양 (20, 23)과 다름.
  - run_any.py 의 첫 인자는 `.cache/led/pkg_f/PB4Studio_v6.6.3_CHELSA21K` (pb4studio 폴더의 바로 위).
  - 사용자 컴퓨터의 thesis_wt 는 `git pull` 로 갱신되지 않음: `git fetch origin thesis/texture-geology-20261221` 뒤 `git merge --ff-only FETCH_HEAD`.
  - 실행 환경변수: `.cache/led/base_env_grid.json` (격자 기후 켬), `base_env_c.json` (끔).

## 2026-12-23 소양강 안 표준유역 8개 (시험 구역 후보)
자료: mgnl_sbsn_bsn.shp(표준유역 850개 중 소양강 중권역 안 8개), dem_clip.tif, 하천망도(국가 + 지방 하천 다각형), 지질도.

| 코드 | 이름 | km2 | 고도 m | 하천 다각형 km2 | 칸 수 30 m | 칸 수 100 m | 암석 % |
|---|---|---|---|---|---|---|---|
| 101201 | 내린천상류 | 403 | 337~1558 | 2.9 | 447,843 | 40,305 | AR1 69, Jgr 18, PR2 5 |
| 101202 | 방내천 | 173 | 337~1201 | 1.3 | 192,651 | 17,338 | AR1 52, Jgr 25, PRgr 13 |
| 101204 | 방태천 | 194 | 283~1434 | 1.1 | 215,903 | 19,431 | AR1 44, AR3 28, Jgr 19 |
| 101203 | 내린천하류 | 63 | 281~1424 | 1.3 | 69,494 | 6,254 | AR1 50, Jgr 26, PRgr 24 |
| 101205 | 소양강상류 | 250 | 190~1502 | 4.2 | 277,724 | 24,995 | Jgr 90, AR1 6, AR3 4 |
| 101206 | 양구교수위표 | 278 | 182~1171 | 7.0 | 308,820 | 27,793 | Jgr 56, AR1 30, PR1 12 |
| 101207 | 소양강댐 | 400 | 162~1166 | 40.3 | 444,632 | 40,016 | AR1 76, 수면 7, Kgr 5 |
| 101208 | 소양강댐하류 | 89 | 69~777 | 4.1 | 98,702 | 8,883 | Jgr 50, PR2 23, PRv 18 |

- 용늪 모델의 기후 입력은 한 지점 시계열(climate.py `_load_chelsa21k_raw_wide_csv`, 고도 보정 0)이라 영역 전체에 같은 기후가 들어감. 확대 영역은 칸마다 1 km 기후 격자 값을 주도록 입력 부분을 바꿔야 함.
- 용늪의 토심은 SoilGrids250m 2017-03 BDRICM_M_250m_ll.tif(ISRIC 서버에서 창 읽기; final_fab30_fg_sg250_20261203/README_KO.md). 자료 폴더에는 1 km 판만 있음.
- 자료 폴더의 tif 목록을 낼 때 FABDEM 폴더(수백 장)는 건너뛸 것: `**/*.tif` 로 훑으면 목록만 2만 바이트가 나옴.

## 2026-12-23 지형 계산 반복문을 컴파일된 코드로 옮김
- 파일: code/pkg_files_20261223/geomorph_kernels.c, ckernels.py, pelletier_geomorph.py. 첫 호출 때 gcc로 한 번 컴파일(-O2 -ffp-contract=off -fno-fast-math). PB4_CKERNEL=0 이면 원래 파이썬 반복문. 컴파일 결과물 위치는 PB4_CKERNEL_DIR.
- 옮긴 다섯 부분: 웅덩이 메우기, D8 수용 칸과 누적, MFD 유역면적, 모래 흐름, 임계 경사 조정의 하한 포락 계산.
- 동일성: κ = 0.0001 용늪 실행에서 옮기기 전과 후가 변수 33개 × 시점 211개, 토성 기록, 보존 감사값 모두 차이 0 (클라우드에서 한 번, 사용자 컴퓨터에서 한 번 확인).
- 시간 (사용자 컴퓨터 1코어, 용늪 656칸, κ = 0.0001): 전체 327초 → 130초. 측정 장치를 붙여 잰 값: 지형 계산 284초 → 15.5초, BIOME4 94초(변화 없음, 전체의 69 %), 파일 압축 쓰기 11초.
- 주의: 임계 경사 조정은 모든 칸 쌍을 보는 계산(칸 수의 제곱)이라 원래 넓은 영역에서 돌 수 없는 구조. C 구현은 결과를 바꾸지 않는 건너뛰기(행 묶음의 최솟값으로 걸러 냄)를 넣었으나 넓은 격자에서의 시간은 아직 재지 않음.

## 2026-12-23 어디서 시간이 드는가 (용늪 656칸, 사용자 컴퓨터 1코어, κ = 0.0001, 측정 장치 포함 405초)
| 부분 | 시간 | 비율 | 호출 수 |
|---|---|---|---|
| 지형 계산 전체 (update_pelletier_strict) | 284초 | 70 % | 5126 |
| 그중 유역면적 계산 (_mfd_flow_accumulation_area_on_routing_surface, 간격마다 2번) | 118초 | 29 % | 10252 |
| 그중 임계 경사 조정 (threshold_slope_adjustment) | 56초 | 14 % | 10252 |
| 그중 웅덩이 메우기 (_priority_flood_fill_to_boundaries) | 47초 | 12 % | 20504 |
| 그중 모래 흐름 (fluvial_sand_deposition) | 39초 | 10 % | 5126 |
| 그중 D8 누적 (d8_flow_accumulation_area_multi_boundary) | 30초 | 7 % | 5126 |
| BIOME4 (포트란 일괄 실행, 시점마다 1번) | 94초 | 23 % | 211 |
- 지형 계산은 모두 칸을 하나씩 도는 파이썬 반복문. BIOME4는 이미 포트란이며 칸당, 시점당 약 0.67 ms(호출 고정 비용 포함, 분리 측정 안 함).
- 지질도는 GLiM(Hartmann and Moosdorf 2012, 공개 GIS 파일)을 쓰기로 함. KIGAM 지질도(로그인, 활용신청)는 쓰지 않음.

## 2026-12-23 사용자 컴퓨터(DESKTOP-U15KTPB)에서 실행하는 법
- 연결: 사용자가 Ubuntu 창에서 `claude remote-control --only-plugins claude-science` 실행. 그 뒤 채팅에서 폴더 claude-science 연결.
- 작업 폴더: `$CS_WORKDIR/.cache/` 아래. 저장소 `.cache/yongneup_nb`(final 브랜치), 석사논문 브랜치 작업본 `.cache/thesis_wt`(git worktree), 패키지와 출력 `.cache/led/`.
- github.com 은 allow_hosts 로 열어야 fetch 됨.
- unzip 명령이 없음: 파이썬 zipfile 로 풀 것.
- 패키지 만들기: zip 을 풀고 `thesis_texture_geology/code/pkg_files_20261223/*.py` 를 pb4studio/ 에 덮어쓰고 토심 tif 교체(그 폴더 README).
- 하위 프로세스로 모형을 돌릴 때 numpy 를 못 찾음: 환경변수 PYTHONPATH 에 커널의 sys.path 를 넣어야 함. 실행 환경변수는 `.cache/led/base_env.json`.
- 자료 폴더 C:\Users\user\Desktop\data 는 attach_folder 로 /mnt/c/Users/user/Desktop/data 를 붙임(읽기 전용).
- 속도: 용늪 2단계 실행 1코어 233초(클라우드 422초). 논리 프로세서 8, 메모리 23 GB.
- 클라우드 결과와 비트 단위로 같지는 않음: 첫 간격부터 반올림 수준(1e-12~1e-6 kyr) 차이가 생기고, 0 ka 토양 나이 차이 중앙 0.00017 kyr, 656칸 중 2칸은 1 kyr 넘게 다름(최대 33 kyr; 토양이 없어지는 문턱에 있는 칸). sand_ratio 차이 1.7e-14, EEMT 차이 0. 같은 컴퓨터 안의 결과끼리만 "차이 0"을 기대할 것.

## 자료 폴더 내용 (C:\Users\user\Desktop\data, 2026-12-23 확인)
- area.shp: 중권역 3개 인북천(931), 소양강(1851), 양양남대천(1852). 범위 127.728~128.807E, 37.688~38.669N.
- dem_clip.tif: 위 범위, 1초(약 30 m) 3887×3535, EPSG:4326. dem.tif: 120~140E, 30~50N 전체(20.7 GB). FABDEM 1도 타일.
- site_area.shp: 고식생 지점 7점(봉포 2, 점봉산, 용늪 2, 송지호, 포매호).
- BDRICM_M_1km_ll.tif(기반암 깊이, 전 지구 1 km), AWC_Profile_250m.tif(6밴드), BIOME4_Texture_250m.tif (EPSG:5179, 250 m).
- CHELSA_TraCE21k tasmax/tasmin 07월 시점 -013 두 장(전 지구 43200×20880, uint16, 512 타일, deflate, 한 장 약 122 MB).
- 하천망(국가, 지방), 대권역 21, 중권역 117, 표준유역 850, 검증 지점(55지점 193기록).
- 지질도 없음. 기후 격자 자료 없음(용늪은 저장소의 지점 표 pb4_chelsa21k/data/YONGNEUP_CHELSA_TRACE21k_ENVICLOUD_RAW_WIDE.csv).

## 자료 출처 조사 (2026-12-23)
- CHELSA-TraCE21k: https://os.zhdk.cloud.switch.ch/envicloud/chelsa/chelsa_V1/chelsa_trace/<변수>/CHELSA_TraCE21k_<변수>_<월>_<시점>_V1.0.tif, 시점 20 ~ -200 (pastclim 패키지의 파일 이름 규칙). 전체 3.5 TB. CC BY.
- 지질도: 한국지질자원연구원 지오빅데이터 오픈플랫폼. 1:25만 https://data.kigam.re.kr/data/21d4aab7-e51e-4675-8212-05676cb30738, 1:100만 https://data.kigam.re.kr/data/f4e8c444-5039-4331-9cd0-f1474ffdaed1, 1:5만은 지역별. 활용신청(로그인) 뒤 내려받기.
