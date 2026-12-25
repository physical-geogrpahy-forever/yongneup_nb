# 소유역을 하천망으로 이은 대유역 모형: 문헌과 안 (2026-12-26, 승인 전, 모형 실행 없음)

## 안
1. 상류 면적 1 km2 를 넘는 하천을 본류로 떼어 낸다. 1 km2 는 Pelletier 2013 하폭 식의 현장 확인 범위(LIT_PELLETIER_LINE_KO.md, STATE 의 "큰 유역" 절).
2. 나머지는 상류 소유역과, 본류로 바로 흘러드는 사면으로 나눈다(빈 곳 없이 덮음). 안에서는 용늪 모형 그대로(30 m, 식과 계수 변경 없음).
3. 본류는 소유역의 출구 고도만 준다. 본류 하각률은 단구 관측값. 본류 칸은 토심과 식생을 내지 않고 하천으로 표시.
4. 소유역이 내보낸 흙(양, 토성)을 0.1 kyr 마다 저장. 본류의 운반과 퇴적은 2단계(선택).

## 왜 잘라도 되는가
- Pelletier 2013 의 하천 침식은 퇴적이 없음. 하류가 상류에 주는 것은 출구 고도뿐. 상류 면적은 소유역 안에서 닫힘.
- 유출구 비교(STATE 맨 위): 계산 범위를 3~10배로 넓혀도 석호 유역 안 결과가 거의 같음.

## 왜 필요한가 (저장된 결과에서 읽음)
- sjL_dynamic 10 ka, 상류 면적별 토심 1 cm 미만 칸: 0.01 km2 이하 1 %, 0.1~0.5 11 %, 0.5~1 19 %, 1~2 37 %, 2~5 52 %, 5 이상 77 %.
- 동해안 32.1 km2: 원래 모형의 하도 90 m 이내 사면 토심 0 칸 2,420. 하도 하각이 느린 실행(pt 5/3, κ 1e-4)은 305. 본류 하각이 옆 사면 토심을 좌우한다는 간접 근거(그 실행은 퇴적도 있어 하각만의 효과는 아님).

## 문헌 (요약 도구와 검색 결과로 확인, 원문 쪽 대조 전)
- Czuba et al. 2017 JGR ES 122: 1090-1120 https://efi.eng.uci.edu/papers/efg_185.pdf : 하천을 구간(link)으로 나눠 모래를 운반, 능력 초과분은 저장. 9,200 km2, 600년. 공급은 유사 수지로 넣음. 기반암 하각 없음, 범람원 교환 없음.
- Czuba and Foufoula-Georgiou 2014 WRR 50: 3826 https://doi.org/10.1002/2013WR014227
- D-CASCADE, Tangi et al. 2022 https://re.public.polimi.it/retrieve/2bd7440d-039e-4097-8568-5efd9e6174fb/11311-1206474_Tangi.pdf : 구간별, 입경별 운반. 사면 공급은 외부 입력.
- Landlab NetworkSedimentTransporter https://www.theoj.org/joss-papers/joss.02341/10.21105.joss.02341.pdf
- DAC, Goren et al. 2014 https://onlinelibrary.wiley.com/doi/abs/10.1002/esp.3514 : 하천은 성긴 격자 수치해, 사면과 저차 하천은 격자 안 해석해.
- CAESAR, Petit lac d'Annecy https://www.researchgate.net/publication/229071287 : 유역을 소유역으로 나눠 계산(주로 속도 때문).
- Badlands, Salles and Hardiman 2016 https://doi.org/10.1016/j.softx.2016.08.005 : 하천망으로 이어진 소유역 단위 병렬. 본문은 받지 못함, 초록과 검색 결과만.
- RHESSys, Tague and Band 2004 https://cdr.lib.unc.edu/downloads/cn69md83w : patch 는 가장 작은 칸. 논문에서는 "소유역"으로 부를 것.
- 식생(BIOME4)-토양-지형 모형을 소유역별로 돌려 하천망으로 이은 연구는 이번 검색에서 찾지 못함(없다고 단정 못 함).

## 확인 시험 (승인 뒤)
1. 32.1 km2 유역을 자르고, 전체 실행의 본류 고도 변화를 출구에 그대로 줌 -> 전체 실행의 토심, 식생이 재현되는지.
2. 본류만 관측 하각률로 바꿈 -> 본류 옆 사면의 토심 0 칸이 줄어드는지.
3. 1이 재현되지 않으면 이 방식을 쓰지 않음.

## 한계
- 본류 하각률을 넣어 주므로 본류 지형은 예측 결과가 아님. 하각률의 시기별 변화 자료 없음.
- 본류 곡저의 충적층과 식생은 1단계에서 나오지 않음.
- 2단계의 운반식은 수백 년 규모에서 쓰인 것이라 21,000년에 쓸 근거를 따로 찾아야 함.
- 화분 비교 지점이 늘지는 않음.

## 지형학 선례 (2026-12-26 추가). 연구의 정체성은 식생모형과의 결합이므로 소유역 분할은 지형학 선례를 따름 (사용자)
- **Barnhart et al. 2020, JGR ES 125, e2018JF004961** (https://doi.org/10.1029/2018JF004961, 공개본 https://gfzpublic.gfz.de/rest/items/item_5000724_4/component/file_5002625/content?download=true ; PDF 직접 대조). 뉴욕주 West Valley, 4.82 km2 소유역(8쪽), 13 ka~현재. 14쪽: "The time-variable rate of downcutting on Buttermilk Creek (Figure 2) serves as the model domain boundary condition." 하각 이력은 단구 연대(14C, OSL)에서 옴(2, 8쪽), 평균 약 4 m/kyr(8쪽). 큰 하천의 하각을 출구 조건으로 준 직접 선례.
- Barnhart et al. 2020, JGR ES, 앞으로 10,000년 예측(https://doi.org/10.1029/2020JF005795 ; 요약 도구): 같은 소유역, 출구 하각률 0.002, 0.004, 0.007 m/yr 세 가지를 줌.
- **Mudd and Furbish 2007, JGR ES 112, F03S18** (https://doi.org/10.1029/2006JF000516 ; 초록과 검색 결과, 본문은 받지 못함): 하도 하각률 변화가 토심, 토양 생성에 전해지는 시간. 사면 아래 경계를 하각률로 줌.
- **Welsh et al. 2009, The Holocene 19: 785-798** (요약 도구, 쪽 미대조): Petit lac d'Annecy 170.4 km2 를 소유역으로 나누고 Ire 21.6, Tamie 24.4 km2 를 따로 실행. 하류 범람원은 계산하지 않음.
- **Coulthard et al. 2005, Geomorphology 69: 222-241** (https://www.sciencedirect.com/science/article/abs/pii/S0169555X05000322 ; 초록, 본문 일부): Yorkshire Ouse 의 네 지류를 같은 조건으로 따로 9,000년 실행.
- 셋을 한꺼번에 한 논문(분할 + 본류 하각 경계 + 다시 이어 붙임)은 찾지 못함. 요소별 선례로 말할 것.
- 차이: West Valley 는 빙하 퇴적물, 하각 4 m/kyr. 우리는 0.13~0.27 m/kyr. 방법의 선례이지 수치의 근거가 아님.
