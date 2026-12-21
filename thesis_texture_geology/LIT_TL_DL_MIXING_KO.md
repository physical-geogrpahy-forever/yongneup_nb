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
