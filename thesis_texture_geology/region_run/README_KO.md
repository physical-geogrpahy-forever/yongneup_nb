# 강원 동해안(고성~강릉) 전체 실행: GitHub 서버

- 실행: `jobs.json` 을 고쳐 이 브랜치에 올리면 `.github/workflows/thesis-region-run.yml` 이 돈다. 한 줄이 서버 한 대. n = 동시에 돌리는 조각 수, units = 조각 번호(0~335), yn = 용늪 논문 실행을 기준 결과와 비교, ynfast = 빠른 BIOME4 로 같은 비교.
- 결과: 칸 값은 실행 화면의 artifact `region-<id>`(u 번호별 npz, 1 ka 간격 22시점, 90일 보관), 요약은 `summary/<id>/*.json`.
- 모형: 용늪 꾸러미 + `code/pkg_files_20261223` + `patch_trunk_incision` + `patch_biome4_speed` + `patch_dallmeyer_limits` + `patch_trunk_threshold`. 하천 퇴적 스위치는 켜지 않음(Pelletier et al. 2013 그대로). 설정 `cfg_region.json` 은 용늪 설정에서 저장 시점만 1 ka 간격. 융기 0.08 m/kyr.
- 입력 만들기: `build/` (지형 dem.py, region.py, 토양 soil.py, region2.py, 기후 clim.py, two.py, cube.py). 조각 입력은 실행할 때 `make_unit.py` 가 만듦.
  - 지형 FABDEM V1-2, 토심 SoilGrids250m BDRICM, 유효수분 SoilGrids 2.0 wv0010 - wv1500, 구름 Beyer et al. 2020(북위 38도 이상 용늪 칸, 아래는 128.75E 37.75N 칸).
  - 토성 등급: SoilGrids 2.0 모래, 점토의 표토(0-5, 5-15 cm)를 FAO-UNESCO(1974) 구분으로 나누면 대상 전체가 2등급. 모형은 2등급만 받음(climate.py build_soil_arrays 가 다른 등급이면 멈춤). 0-200 cm 평균으로 나누면 10개 조각 2,959칸이 3등급이 되어 멈춤: 쓰지 말 것. 데스크톱의 BIOME4_Texture_250m.tif 로 돌린 송지호가 이 검사에 걸리지 않았으므로 그 자료도 2등급임. 원래 파일과 전체 대조는 아직 못함.
  - 기후 CHELSA-TraCE21k 7,596장. 옛 서버(os.zhdk.cloud.switch.ch/chelsav1)에 없는 tasmin, tasmax 7월 시점 -13 은 공식 새 서버 https://zhc-c.s3.cloud.switch.ch/chelsa01/chelsa_trace21k/global/centennial/<변수>/CHELSA_TraCE21k_<변수>_07_-013_V.1.0.tif 에 있음.
- 확인: 용늪 지점 기후는 논문 입력 표와 차 0(반올림), 용늪 구름 차 0. 대상 2,227,386칸(2,005 km2), 336조각. 사용자 컴퓨터에서 만든 것은 2,186,981칸(1,968 km2), 330조각이라 조각 번호가 서로 다르다.
- 메모리: 조각 하나 약 240 MB(기후를 조각에 필요한 칸만 잘라 넣음). 묶음 전체를 조각마다 읽게 하지 말 것.
- 막혔던 점: 용늪 비교 실행은 검증 그림을 그리므로 matplotlib 이 필요함(requirements.txt 에 넣음).
- 막혔던 점: 떨어진 덩어리가 여럿인 조각(24개)은 덩어리마다 출구가 있어야 함. 또 출구는 유역 가장자리 칸이어야 함(안쪽이면 boundary.py validate 가 멈춤). make_unit.py 가 덩어리마다 가장자리 본류 칸 가운데 가장 낮은 칸을 출구로 넣음. 336조각 모두 validate 통과(build/chk.py).
- 막혔던 점: 고정 칸인 본류가 옆 칸보다 21 m(Sc 0.7 x 30 m) 넘게 높은 곳이 있으면 첫 단계에서 'materially supercritical face' 로 멈춤. `make_unit.py` 의 unpin 이 그런 칸(9개 조각, 조각마다 몇 칸)만 고정에서 빼고 보통 칸으로 계산함. 고정한 채 임계경사까지만 낮추면 단계가 잘게 쪼개져 4~5배 느려지니 쓰지 말 것(`patch_trunk_threshold.py` 는 도중에 같은 일이 생길 때의 안전장치로만 남김). 다른 조각은 빼는 칸이 0. 해당 조각은 `unpin_*` 작업 결과를 씀.
- 전체 실행 51891919438 에서 옛 출구 규칙으로 멈춘 조각은 `fix_*` 작업으로 다시 돌림.
- 전체 실행: `jobs_full.json` 을 `jobs.json` 에 복사해 올리면 시작(83개 작업, 이미 끝난 7조각 제외).

## 시험 결과 (2026-12-26)
- 용늪 논문 실행을 서버에서 다시 돌린 결과: 211시점, 656칸의 우점 식생, 토심, 생물군계, 생산량, EEMT 가 기준 결과와 차 0(빠른 BIOME4 도 차 0). 조각 3 은 AMD 와 Intel 서버의 결과가 같음.
- 시간: 칸당 0.39~0.58초(4개 동시), 메모리 최대 425 MB.
- 산지 조각의 삭박률(암석 환산, 본류 뺌, mm/ka): 318 번 381, 237 번 254, 332 번 188. 저지 조각: 3 번 66, 46 번 36, 245 번 22, 275 번 14. 관측 42~116(Kim et al. 2016). 산지는 첫 1천 년에 임계경사 0.7 을 넘는 칸이 깎이며 평균 1.4~2.8 m 낮아지고, 그 뒤에도 114~320 mm/ka. 0 ka 토심 0 칸은 산지 15~28 %, 저지 0~6 %.
