# 운반 제한과 분리 제한을 함께 다루는 틀 (2026-12-21, 원문 대조)

출발점: Pelletier 2012(ESPL 37, 3쪽)가 입자 크기에 따라 두 조건을 함께 다루는 모델로 SIBERIA, CAESAR, EROS(Davy and Crave 2000; Davy and Lague 2009)를 듦.

## Shobe, Tucker, Barnhart 2017, Geosci. Model Dev. 10: 4577–4604 (SPACE 1.0, 공개, https://doi.org/10.5194/gmd-10-4577-2017)
- 6쪽 식 (5): 하상 퇴적층 두께 H의 보존 ∂H/∂t = (Ds − Es)/(1 − φ). 식 (6): 기반암 ∂R/∂t = U − Er.
- 7쪽 식 (7): 퇴적물 연행 Es = (Ks q S^n − ωcs)(1 − e^(−H/H∗)). 8쪽 식 (8): 기반암 침식 Er = (Kr q S^n − ωcr) e^(−H/H∗).
- 9쪽 식 (11): 퇴적 Ds = cs V = (Qs/Q) V, "V is not the still-water particle settling velocity but is the net effective settling velocity after accounting for the upward effects of turbulence."
- 11쪽: "V/r > 1 gives transport-limited behavior and V/r < 1 results in detachment-limited behavior (Davy and Lague, 2009)."
- 10쪽: q/V는 "the average travel distance of sediment grains from entrainment to redeposition" (Davy and Lague 2009).
- 11쪽 식 (31): 격자 안 국지 해 Qs_out = [Qs_in + (1 − φ)Es dx² + (1 − Ff)Er dx²] / [1 + V dx²/(rA)].

## Pelletier 2013과의 관계 (판정)
- Pelletier 2013 식 (16)은 레골리스가 있으면 큰 K, 없으면 K/F로 바꾸는 분리 제한 유수 침식(프로젝트 원문 기록 751쪽). SPACE에서 V = 0이면 퇴적 항이 사라져 분리 제한이 되고, 레골리스와 기반암의 두 침식계수를 H/H∗로 부드럽게 잇는 꼴이 됨. 즉 Pelletier 2013은 SPACE의 V = 0인 경우에 해당.
- V > 0이면 운반 제한 쪽으로 옮겨 가고, 입자 크기는 V(유효 침강 속도)로 들어감. Pelletier 2012가 Rouse 수로 본 미사-모래 경계의 부유-하상 운반 전환과 같은 물리.

## 아직 필요한 근거
- 입자 크기 등급별 V 값의 근거: Davy and Lague 2009(JGR 114, F03007, https://doi.org/10.1029/2008JF001146). HAL 공개본은 스크립트 접근이 막힘.
- 여러 입자 크기를 동시에 다루는 erosion-deposition 적용 사례(예: Carretier et al. 2016 CIDRE)의 원문 확인.

## Davy and Lague 2009, JGR 114, F03007 (사용자 제공 PDF, 17쪽; https://doi.org/10.1029/2008JF001146)
- 4쪽 식 (6)–(8): 퇴적 d = c*S vS = d* cS vS, "ξ(q) = q/(d* vS) = vh/(d* vS)" (travel, or saltation, length). vS는 "the net settling velocity after turbulent upward momentum is accounted for; it depends on grain size, shear velocity, etc."
- 5쪽 [21]: "If ξ is large enough to make the deposition flux much smaller than erosion ... typical for the so-called detachment-limited (DL) equation".
- 6쪽 [33]: "taking either ξ = ∞ for detachment-limited, or ξ ≪ 1 and equation (12) for transport-limited".
- 11쪽 [55]: "(1) For small rivers and large particles, most of the entrainment mechanism is bed load, d* is much larger than 1 and the disequilibrium length ξ is small." "(2) Conversely, if the Rouse number of large rivers (or of small particle) is small, d* is close to 1 and the disequilibrium length is defined by the simple relationship ξ = q/vS." Figure 6 caption: "d* is always larger than 1 and smaller than 3 for Rouse numbers Z smaller than 0.1."
- 11쪽 식 (19): d*는 Rouse 농도 분포와 로그 유속 분포로 계산하며 Rouse 수 Z = vS/(κu*)에 따름. 침강 속도는 Dietrich (1982).
- 12쪽 Figure 5: 입경 1, 0.25, 0.125, 0.062, 0.03, 0.016 mm(조사~중립 미사)에 대해 ξ 계산. 점토는 그림에 없음.
- 15쪽 [77]: 무차원 계수는 "about 1 for small Rouse number (Zo < 0.1), but can become very small for larger Zo."

## 후속 연구 (원문 대조)
- Carretier et al. 2016, ESurf 4: 237–251 (https://doi.org/10.5194/esurf-4-237-2016): 5쪽 식 (7)–(8) ε = K q^m S^n, L = ξq, "ξ [T/L] is a factor depending on particle size and density." 단 6쪽: 수송 플럭스는 "a time average over an implicit distribution of the grain size (this is a volume of transported sediment without specifying its size)"이고, 크기는 개별 역(clast)의 이탈 확률에만 들어감. 9쪽: "Selective deposition could be simply included by allowing the deposition probability to depend on clast size." 즉 입경별 플럭스 모델이 아님.
- Le Minor, Lague, Howarth, Davy 2025, ESurf 13: 1229–1248 (https://doi.org/10.5194/esurf-13-1229-2025), LM2022 개선판: 2쪽 "LM2022 is a multi-grain-size total load sediment transport model ... based on the erosion–deposition formalism using a transport length". 6쪽 식 (10) ξi = hs,i vs,i / ws,i, 침강 속도는 Ferguson and Church (2004). 식 (15) ėi = Fi ke,i (τ − τr,i). 바닥 전단응력, 수심, 평균 유속이 필요한 수리 규모 식이며 수로 실험 자료로 검증.
- Yuan et al. 2019, JGR Earth Surface 124: 1346–1365 (https://doi.org/10.1029/2018JF004867): Davy and Lague 식의 O(N) 음해법. 원문 미대조.
- Guerit et al. 2019, Geology (HAL hal-02397925): 무차원 퇴적 계수 G를 실험 29개, 자연 68개 유역에서 추정. 원문 미대조.

## 판정 (2026-12-21)
- 경관 규모(stream power 변수)에서 입경별 플럭스를 따로 굴리는 erosion-deposition 모델은 아직 원문으로 확인하지 못함. SPACE, Yuan 2019, Guerit 2019는 대표 입경 하나의 V(또는 G).
- 입경별 확장의 근거는 Davy and Lague 2009 식 (8) ξi = q/(d*i vS,i). vS,i는 입경 함수(Dietrich 1982 또는 Ferguson and Church 2004). 미사, 점토는 d* ≈ 1(Z < 0.1)이라 ξ = q/vS로 닫힘. 모래는 d*가 Rouse 수, 곧 전단 속도 u*에 따르므로 수심이 필요함. Pelletier 2013은 수심을 계산하지 않음: 남은 구멍.

## Yuan, Braun, Guerit, Rouby, Cordonnier 2019, JGR Earth Surface 124: 1346–1365 (사용자 제공 PDF; https://doi.org/10.1029/2018JF004867)
- 1349쪽 식 (9): "Lf = qw/(d* vs) = ... = p̃A/(WG), with G = d* vs/p0", "G is a dimensionless deposition coefficient, which is a function of the sediment concentration ratio in transport, the settling velocity of sediment, and the mean precipitation rate."
- 1349쪽 식 (11): ∂h/∂t = U − Kf p̃^m A^m S^n + (G/(p̃A)) ∫A (U − ∂h/∂t) dA.
- 1350쪽: "this modified SPL formulation is constructed by considering fluxes, and, therefore, it does not specifically consider the effect of grain size. However, the mathematical definition of G in (9) makes it related to the size of the sediments in transport through the settling velocity vs. In this work, we consider G = d* vs/p0 as a whole".
- 1350쪽: 퇴적물로 덮인 곳은 Kfs, 기반암은 Kfb (h > hbase 여부로 전환).
- 1351쪽: "if the value of the deposition coefficient G is null ... the new algorithm is identical to the basic FastScape algorithm". 수렴 조건 "converge unconditionally at least when G/p̃ ≤ 1". 흐름 방향은 최급경사 단일 방향(receiver).
- 1354쪽: "the value of G/p̃ = 1 corresponds to the transition from detachment-limited to transported-limited behavior."
- 1360쪽: "the model is built in fluxes and it does not account for grain-size distribution (i.e., the eroded material behaves as a single grain-size material). ... Multiple grain sizes can be incorporated into the model framework by splitting the flux into different loads associated with different deposition coefficients. This would also require to track grain size, which is not trivial to perform in Davy and Lague's (2009) flux-based formulation."
- 코드: https://github.com/fastscape-lem/fastscapelib-fortran

## Guerit et al. 2019, Geology 47(9): 853–856 (사용자 제공 HAL 원고; https://doi.org/10.1130/G46356.1)
- 원고 5–6쪽 식 (4), (8): G = 1/(Pζ), 산지와 선상지 경계의 하천 경사로 G = SF^n/(SR^n − SF^n).
- 원고 9쪽 이하(자연 68개): "ranges from ∼0 to 3.1"; "About 1/3 of the natural systems studied here show a G lower than 0.4 ... close to a pure DL mode"; "we propose that G > 0.4 indicates a system tending toward a TL mode."
- 원고 11쪽: ζ = 1/(d* vs)인데 "The estimated values of ζ for the natural systems lead to unrealistic low settling velocities of maximum 10^-8 m/s. When measured from natural topography, the apparent scaling factor thus appears to be overestimated." 원인 후보로 형성 당시 강수의 과소평가, 강우의 간헐성.
- 원고 9쪽: 같은 지역 안에서 암상 차이가 "differences in Kf and in grain sizes"를 낳을 수 있다고 언급.

## 판정 (2026-12-21, 추가)
- Pelletier 2013 유수 침식 Ef = K(A/w)|∇z|, w = gA^(1/2)은 K A^(1/2) S/g로, Yuan 2019 식 (11)에서 m = 0.5, n = 1, G = 0인 경우와 같은 꼴. 레골리스 K와 기반암 K/F의 전환은 Yuan의 Kfs, Kfb 전환과 대응. 따라서 Yuan 2019 식 (11)이 Pelletier와 충돌하지 않는 뼈대.
- 입경별 G는 Yuan 2019가 구조만 제안(유량을 입경별로 나누고 각기 다른 G)했고 실제 구현과 값은 없음. Guerit 2019는 물리적 침강 속도로 계산한 G가 자연 지형과 맞지 않음을 보임. 따라서 입경별 G를 침강 속도로 직접 계산하는 것은 근거 없음.
- 남은 확인 대상(입경 여러 개를 실제로 굴린 경관 모델): Gasparini 박사논문(MIT, CHILD), Guerit et al. EGU2017 초록(FastScape 다입경, 예비), Carretier et al. 2023 CIDRE(입경별 퇴적 확률), Wild et al. 2025 GravelScape(자갈 세립화). 우리 모델의 흐름 방향 방식(단일 또는 다중)이 Yuan 해법과 맞는지도 확인 필요.

## 여러 입경을 실제로 굴린 경관 모델 (2026-12-21 확인)
- Gasparini 2003 MIT 박사논문 "Equilibrium and Transient Morphologies of River Networks: Discriminating Among Fluvial Erosion Models" (https://dspace.mit.edu/handle/1721.1/29755; 스크립트 접근 405, WebFetch로 본문 구절 확인, 쪽 번호 없음): 3.3절 "In all cases we consider only two grain sizes." 3.2절 "All equations given here refer to bedload transport; suspended load transport will not be discussed." 수송식은 Meyer-Peter Müller(Komar hiding), Wilcock sand-gravel. 운반 제한 전제. 예시 입경 123 mm와 71 mm, 자갈 40 mm. 학술지판: Gasparini, Tucker, Bras 2004, ESPL 29: 401–421, https://doi.org/10.1002/esp.1031.
- Carretier et al. 2023 CIDRE V2.0 (GMD 16: 6741–6755, https://doi.org/10.5194/gmd-16-6741-2023): 2016판처럼 개별 입자를 추적하는 방식(우주기원 핵종 농도), 흙의 흐름 자체는 입경 구분 없음.
- Wild et al. 2025 GravelScape (ESurf 13: 875, 889): FastScape와 Yuan 2019 위에 Fedele and Paola 2007의 자갈 세립화 모델을 얹음. 자갈만 다룸.
- Guerit et al. EGU2017-12896: FastScape 다입경 예비 작업 초록뿐.

## 우리 모델(PB4Studio v6.6.3) 유수 침식 구현 확인
- pelletier_geomorph.py 948–978행: 경사는 D8 receiver 경사(slope_to_recv), A/w는 Pelletier 2010 식 (32)의 Freeman MFD 기여면적(지수 1.1). 침식은 명시적 계산 e_potential = (K0/EEMT)·(A/w)·S·dt, 레골리스 먼저 깎고 남는 양을 bedrock_erosion_resistance(F)로 나눠 기반암 침식.

## 판정 (2026-12-21, 최종)
- 점토, 미사, 모래를 각기 다른 이동 규칙으로 굴리는 경관 규모(수천 년, stream power 변수) 모델은 원문으로 찾지 못함. 있는 것은 자갈-모래 하상 수송(Gasparini), 자갈 세립화(GravelScape), 개별 입자 추적(CIDRE), 수리 규모 다입경(Le Minor).
- 유수 수송은 Yuan 2019 식 (11)을 뼈대로 하되 G는 대표값 하나(벌크). G = 0이면 현재 Pelletier 2013 구현과 같음.
- 토성: 퇴적되는 흙의 토성은 상류에서 들어온 흙의 토성 비율을 그대로 따름(입경 선택성 없음). 입경 선택 수송은 경관 규모 근거가 없어 한계로 명시.
- 남은 구현 문제 두 가지: (1) Yuan의 퇴적 항은 상류 흙 흐름의 합과 같은 기여면적 A를 써야 하는데, 우리 모델은 면적은 MFD, 경사는 D8임. 흙 흐름을 어느 방향망으로 보낼지 정해야 함. (2) 우리 모델은 명시적 계산, Yuan은 음해법(G/p̃ ≤ 1이면 무조건 수렴). 명시적 계산에서 퇴적 항의 안정 조건 확인 필요.

## fastscapelib-fortran 원본 코드 대조 (https://github.com/fastscape-lem/fastscapelib-fortran, 커밋 45f9036, 2024-11-07, GPL-3.0)
- src/StreamPowerLaw.f90 `StreamPowerLaw` (기본, 다중 방향): 퇴적 항 `elev=ht+(dh-(ht-hp))*g*dx*dy/a`. dh(상류 순침식 누적)는 `dh(ijr)=dh(ijr)+dh(ijk)*mwrec(k,ijk)`로 MFD 가중치를 따라 하류로 보냄. Gauss-Seidel 반복, `if (maxval(g).lt.tiny(g)) err=0.d0`(G = 0이면 반복 없음).
- src/FlowRouting.f90 `FlowAccumulation`: `a=dx*dy*precip` 후 `a(mrec(k,ijk))=a(mrec(k,ijk))+a(ijk)*mwrec(k,ijk)`. 곧 기여면적과 흙 흐름이 같은 MFD 가중치로 누적됨.
- `find_mult_rec`: 가중치 = (경사)^p 정규화; p < 0이면 p = 0.5 + 0.6·평균경사.
- docs/api.adoc: "`p` :: slope exponent for multi-direction flow; the distribution of flow among potential receivers ... is proportional to local slope to power `p`"; "`p = 10.d0` (equivalent to `p` = infinity) corresponds to single direction flow". "`g` :: bedrock dimensionless deposition/transport coefficient"; "`gsed` :: sediment dimensionless deposition/transport coefficient"; 기반암과 퇴적물 구분은 "deposited sediment thickness is less than 1 meter" 기준. "When `g > 0`, the algorithm requires that Gauss-Seidel iterations ... (from 1 when `g` is near 0 to 20 when `g` is near 1)."
- C++ 판 fastscapelib(커밋 b85cc6b, 2025-06-25)의 eroders(spl.hpp, diffusion_adi.hpp)에는 퇴적 계수 항이 없음.

## 판정 (2026-12-21, 구현 방향)
- 방향망 문제 해결: 흙 흐름을 기여면적과 같은 Freeman MFD 가중치(우리 모델 지수 1.1, fastscapelib의 p = 1.1과 같은 규칙)로 하류에 보내면 Yuan 식 (11)의 A와 상류 흙 흐름 합이 일치함. fastscapelib 기본 해법이 이 방식.
- fastscapelib을 통째로 쓰지 않음: 침식 항이 수신 셀별 (a·w)^m/l로 Pelletier 2010 식 (32)의 A/w와 다르고, 흙/기반암 구분이 퇴적층 1 m 기준 전환이라 Pelletier 2013의 "흙 먼저, 남는 힘/F로 기반암" 구조와 다름. Yuan 식 (11)의 퇴적 항만 논문 식에서 직접 구현(GPL 코드 복사 없음).
- G는 기반암(g)과 퇴적물(gsed) 두 값까지 원본에 있음. 입경별 값은 없음.
- 계산 방식: Yuan과 fastscapelib의 반복은 침식을 음해법으로 풀기 때문에 필요함. 우리 모델은 침식을 명시적으로 계산하므로, 상류에서 하류 순서로 셀마다 SPACE 식 (31)과 같은 국지 해를 쓰는 한 번의 통과로 풀 수 있는지 확인이 필요(SPACE 식 (31)이 근거 후보). 시간 간격 안정성은 계산으로 확인해야 하는 미확인 항목.

## 떠서 가지 않는 흙의 수송과 퇴적 (2026-12-22)
### Pelletier, Nichols, Nearing 2016, ESurf 4: 471–488 (https://doi.org/10.5194/esurf-4-471-2016, PDF 확인)
- 8쪽: "A transport-limited condition applies to landscapes in which most of the sediment is transported as bed-material load and sediment is readily deposited when the shear stress by flowing water declines". 식 (3) E = (1/ε0)∂qs/∂x − D∇²z. 식 (7) (1/ε0)Qs = kQs A^p, kQs와 p는 Lucky Hills 5개 소유역의 수십 년 유사량(Nearing et al.)으로 보정(9, 11쪽). 식 (8) 하폭 w = kw A^l, kw = 0.023 m^0.32, l = 0.34(Miller 1995).
- 판정: 입경 구분 없는 벌크 운반 제한식. 평형 수계 밀도를 푸는 데 쓰였고 지형 발달 계산은 아님. 비부유 입경별 수송 규칙의 근거는 되지 않음.

### Welivitiya, Willgoose, Hancock 2019, ESurf 7: 591–607, SSSPAM (https://doi.org/10.5194/esurf-7-591-2019, PDF 확인)
- 594쪽: "a transport-limited model is incorporated into the soil grading evolution model SSSPAM". 식 (1) Tc = (K1 Q^δ1 S^δ2 d50a^δ3) ω (Zhang et al. 경험식, d50a는 흐름 속 흙의 중앙 입경), 식 (2) Q = r Ac / ω.
- 595쪽: "The mass of deposited material is the difference between Lin and Tc." 퇴적 질량을 입경별로 나누는 식 (5) Φ = ψin J / Σ(Jz,z ψz) · D + K.
- 596쪽 식 (9): Jz,z = hct(z)/Hf (Hf ≥ hct(z)), 1 (Hf < hct(z)); hct는 임계 침강 깊이. 597쪽 식 (10) Stokes 침강 속도, 식 (11)–(16) Manning 식(n = 0.034 d50^(1/6), Coon 1998)으로 수심 Hf = (Ac r n / (ω S^(1/2)))^(3/5).
- 601쪽: "Since larger particles have a higher probability of depositing first, coarse material preferentially deposits". 604쪽: "the difference between the transport capacity and the sediment load of the flow is always deposited regardless of the settling velocities".
- 시험은 1차원 가상 사면(평탄 상부, 급경사 중부, 평탄 저지).
- 판정: 입경별 퇴적 배분을 침강 속도와 수심으로 정하는 방법은 있음. 그러나 침식 전체가 운반 제한(Pelletier 2013 분리 제한과 충돌), Tc는 급경사 지표류 실험 경험식, 수심 계산에 초과 유출 r과 Manning 계수가 필요. 그대로 쓰면 Pelletier 구조와 부딪힘. 비부유 입경 안에서 어느 입경이 먼저 쌓이는지 배분하는 부분(식 5, 9)만 참고 가능.

### 종합 판정
- 비부유 입경의 수송 규칙을 펠레티어 계열에서 찾지 못함(Pelletier 2012 JGR은 부유 하중만, 2016은 벌크).
- 권고 유지: Pelletier 2012 JGR 식 (6)으로 부유와 비부유를 나누고, 부유분은 G = 0(Pelletier 2013), 비부유분은 Yuan 2019 퇴적 항. 비부유분 안의 입경별 배분은 하나의 G를 쓰면 생기지 않으므로, 필요하면 SSSPAM 식 (5), (9)의 침강 속도 기반 배분을 검토.

## 하도가 거의 기반암으로 남는 문제 (2026-12-22)
- 현상: 용늪 최종 원고 본문 294행 "기반암 노출 격자는 19.9 ka 이후 1-42개로 나타났다", 부록 183행 "곡지에서 나타난 NPP 감소와 EEMT 증가는 하도의 기반암 노출에 기인". 확대 지역(큰 하천)에서는 하도 대부분이 기반암으로 남음.
- 원인(Shobe et al. 2017, GMD 10, 4580쪽): "Any of the formulations for bedrock erosion detailed here are insufficient on their own for modeling bedrock–alluvial channels, as there is no mass conservation of sediment and therefore no development of an alluvial layer." Pelletier 2013 식 (16)은 하도의 흙 질량 보존(퇴적)이 없으므로 충적층이 생길 수 없음.
- 해결 틀: SPACE 1.0 (4578쪽) "a new channel evolution model intended to simulate the long-term evolution of bedrock–alluvial channels at the landscape scale"; 4599쪽 "transition not only between transport-limited and detachment-limited behavior ... but also between fully alluviated, mixed bedrock–alluvial, and pure bedrock states". 같은 계열로 Lague (2010), Zhang et al. (2015) 언급(4581, 4600쪽).
- 피복 방식(4584쪽): 지수형 전환(식 7, 8)이 "more stable and more realistic than models in which the existence of any alluvium fully covers the bedrock (implying a perfectly smooth, planar bedrock surface)". Pelletier 2013의 "흙 먼저, 남는 힘/F로 기반암"은 후자(H* → 0)에 해당.
- 정상 상태 충적층 두께(식 21): H = −H* ln[1 − V/(Ks r/Kr + V)]. V = 0이면 H = 0(현 모델). Ks/Kr는 우리 모델의 F(= 10)에 대응. H는 H*에 비례하므로 H* → 0(Pelletier식 급전환)이면 정상 상태 두께도 0에 가까워짐.
- H* 값: 4589쪽 시험값 "H∗ = 1.0 m"(가상 시험용, 현장 보정값 아님). 코드: https://github.com/cmshobe/pub_shobe_etal_GMD, Landlab Space 구성요소.
- 판정: 기반암 하도 문제의 해결은 하도 흙의 질량 보존(퇴적 항)이며, 충적층 두께를 실제로 남기려면 H*(기반암 거칠기 길이)가 필요. 비부유분(모래 쪽)에 V > 0을 주는 계획(Pelletier 2012 JGR로 분리)이 그대로 이 해결책이 됨: 하상 충적층이 모래 쪽으로 쌓임. 남은 값은 비부유분 V(또는 G)와 H*.

## SPACE의 H*와 V를 실제 지형에서 정한 연구 (2026-12-22)
- Landlab Space 문서(https://landlab.readthedocs.io/en/latest/reference/components/space.html): 기본값 H_star = 0.1, v_s = 1.0; 예시 H_star = 1.0, v_s = 0.001. "H_star (float) – Sediment thickness required for full entrainment [L]", "v_s (float) – Effective settling velocity for chosen grain size metric [L/T]". 근거 있는 현장값 아님.
- Barnhart et al. 2020, JGR ES 125, e2018JF004963, Part 2 (https://doi.org/10.1029/2018JF004963, 공개본 https://repository.library.noaa.gov/view/noaa/52559, PDF 확인): 실제 유역(뉴욕주 West Valley, 빙하 후퇴 뒤 지형)에서 37개 모델 보정. 7쪽 "Three models failed to complete individual simulations within the constraints of Criterion 5: BasicCh (040), BasicHySa (410), and BasicChSa (440)." "Model BasicHySa is the model in which numerical stability is most sensitive to model time step, and parameter values are known to significantly affect the maximum stable timestep in this class of model (Shobe et al., 2017)." 즉 SPACE형 모델(HySa)은 실제 지형 보정에서 계산 안정성 때문에 끝나지 못함.
- Barnhart et al. 2020 Part 3 (e2019JF005287, https://repository.library.noaa.gov/view/noaa/52560, PDF 확인): 매개변수 범위 논문이나 침강 속도와 H*의 범위는 본문에서 찾지 못함(텍스트 검색 기준).
- Lague 2010, JGR 115, F02011 (https://doi.org/10.1029/2008JF001210, HAL 초록 확인): "the long-term cover effect is mainly set by the fraction of time spent in full cover, and the present-day extent of alluvial cover is not representative of long-term dynamics"; 장기 피복 효과는 유사 공급의 확률적 변동이 지배.

### 판정
- H*와 V를 현장 자료로 보정한 경관 규모 사례를 찾지 못함. 실제 지형 보정을 시도한 Barnhart 2020에서는 SPACE형이 계산 안정성 문제로 실패.
- 따라서 두 값은 우리 지역 자료로 맞춰야 함. 맞출 대상 후보: (1) Pelletier et al. 2016 JAMES 전 지구 토심-퇴적층 두께 자료(ORNL DAAC 1304)의 골짜기 바닥과 저지 퇴적층 두께(이 값 자체도 기하학적 추정치), (2) 국내 시추 자료의 하곡 충적층 두께(존재와 공개 여부 미확인).
- 계산 안정성: 퇴적 항은 명시적 계산 대신 SPACE의 셀별 국지 해석해(식 31) 또는 Yuan 2019 음해법으로 풀어야 함(Barnhart 2020 실패 사례).
