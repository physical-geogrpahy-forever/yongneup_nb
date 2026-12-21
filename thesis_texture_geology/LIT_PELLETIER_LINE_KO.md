# 펠레티어 후속 연구: 토성과 지질 (2026-12-21, 원문 PDF 대조)

## 1. Shepard, Schaap, Pelletier, Rasmussen 2017, SOIL 3: 67–82
링크: https://doi.org/10.5194/soil-3-67-2017 (공개)

- 핵심 변수: TPE(total pedogenic energy) = EEMT × 시간. 우리 모델이 이미 계산하는 EEMT를 그대로 씀.
- 자료(3–4쪽): 연대가 정해진 토양 연대계열 44개, 단면 405개. 모암은 화성암, 변성암, 퇴적암으로 구분.
- 결과(7쪽): "The model effectively predicted maximum clay content regardless of parent material with r2 of 0.61 (RMSE = 14.4 %), 0.56 (RMSE = 12.0 %), and 0.59 (RMSE = 16.8 %), for igneous, metamorphic, and sedimentary parent materials, respectively."
- 모래, 미사(7쪽): "with little to no relationship between TPE and silt content". 표 3(11쪽) Spearman 상관: 최대 점토 0.80, 깊이가중 점토 0.75, 깊이가중 모래 −0.57, 깊이가중 미사 0.23.
- 펠레티어 모델과의 결합(5–6쪽): "The approach utilized soil depth and residence time output from a process-based numerical soil depth model (Pelletier and Rasmussen, 2009a)." / "The process-based numerical soil depth model is used to predict soil depth, which is used to predict soil residence time. The topographically resolved EEMT model is used to calculate TPE using the soil residence time and EEMT values. The probabilistic model is used to calculate DWT clay contents using the TPE values, and mass per area clay is calculated using predicted DWT clay and predicted soil depth values."
- 지질(10–11쪽): "The geomorphic soil depth model assumed a uniform weathering rate based on the granitic soils" / "Inclusion of differential weathering rates for varying lithologies within the geomorphic model would likely lead to better prediction of clay contents, but in areas of complex lithology this would require detailed information about distributions of differing lithologies."
- 지질(10쪽): "by including soil depth, differences due to lithology or climate were partly incorporated in the model prediction."
- 한계(12쪽): "a lack of consideration of parent material influences" / 점토 크기 입자가 비토양생성 과정으로 많이 생긴 모재에는 적용이 제한됨.

## 2. Pelletier 2017, Earth Surface Dynamics 5: 479–492
링크: https://doi.org/10.5194/esurf-5-479-2017 (공개)

- 잠재 토양 생성 속도(Pr)에 모암이 영향을 주는지 검정(3쪽): "I test the hypotheses that climate, lithology, and local fault density also influence Pr values."
- 결과(8쪽): 풍화에 강한 암석(화강암, 회장암, Mount Lowe 관입암) 시료와 나머지(편암, 편마암 포함)의 잔차 평균 차이: "the null hypothesis ... cannot be rejected (t = 0.21)."
- 판정: 펠레티어 자신의 후속 연구에서도 모암에 따른 토양 생성 속도 차이는 통계적으로 확인되지 않음. 화강암과 편마암에 같은 풍화 계수를 쓰는 기존 판단과 맞음.

## 3. Shepard 2017 전문 대조로 추가 확인 (사용자 제공 PDF)
- 체류 시간(4쪽): "mean residence time (MRT) was calculated as MRT = h/E, where h is soil depth (m) and E is erosion rate (m yr−1) (Pelletier and Rasmussen, 2009b)". Pelletier and Rasmussen 2009b = Lithosphere 1: 73–80, https://doi.org/10.1130/L3.1
- TPE(2–3쪽): "EEMT multiplied by the age of the soil system, i.e., EEMT×t". EEMT 자료는 Rasmussen et al. 2011 전지구 지도(New et al. 1999 기후, 0.5°).
- TPE 단위: 본문(2, 3쪽)은 J m−2, 그림 4 축은 kJ m−2. 표 2의 log10 TPE 평균 8.69와 본문의 EEMT 범위(2235 ~ 200 000 kJ m−2 yr−1, 3쪽), 연대 범위(10년 ~ 4.35 Myr)를 함께 보면 kJ m−2이어야 성립함(J이면 평균 연대가 수십 년이 됨).
- 표 2(7쪽) 매개변수: 깊이가중 점토(제곱근 변환) µ = 3.66, σ = 2.12, ρ = 0.73; TPE(log10) µ = 8.69, σ = 1.30 (n = 405). 조건부 평균 식 6, 분산 식 7.
- 면적당 점토 질량(4쪽, 식 8): (ρb)(h)(µ/100)(1 − RF%/100), ρb = 1500 kg m−3로 가정.
- 경사지 적용(7–8쪽): 깊이가중 점토를 직접 비교하면 r2 = 0.26, 면적당 점토 질량으로 바꾸면 r2 = 0.81, 펠레티어 토심 모델과 결합한 Marshall Gulch에서 r2 = 0.74.
- 모재(12쪽): "Refining the current approach would require normalization of soil to the particle size distribution of the soil parent material."

## 4. 우리 모델과의 대응
- 우리 모델 EEMT(pb4studio/climate.py 784–829행): Eppt = cw·ΔT·Peff, Ebio = NPP·hbio, 단위 MJ m−2 yr−1. Rasmussen 계열 같은 식. Shepard의 kJ 단위로 바꾸려면 ×1000.
- 확인 필요: 퇴적 격자(E ≤ 0)에서 MRT = h/E가 정의되지 않음. Shepard의 결합 적용지는 침식 사면.

## 5. 펠레티어 연구 목록(CV 2025판)에서 확장 문제와 맞는 논문
CV: https://geo.arizona.edu/sites/default/files/pelletier_cv_25.pdf

| 확장 문제 | 논문 | 상태 |
|---|---|---|
| 토성(점토) | Shepard, Schaap, Pelletier, Rasmussen 2017, SOIL 3: 67–82 | 원문 대조 끝 (1, 3절) |
| 지질과 토양 생성 속도 | Pelletier 2017, ESurf 5: 479–492 | 원문 대조 끝 (2절) |
| 30 m 격자의 지형 반영 EEMT | Rasmussen, Pelletier, Troch, Swetnam, Chorover 2015, Vadose Zone Journal 14, doi:10.2136/vzj2014.07.0102 | 미확인 |
| 넓은 지역(북한 포함) 토심, 골짜기와 저지 퇴적층 두께 | Pelletier et al. 2016, JAMES 8: 41–65, doi:10.1002/2015MS000526 (자료: https://doi.org/10.3334/ORNLDAAC/1304) | 자료 안내서만 확인: 사면과 골짜기 바닥은 등고선 곡률로 구분, 저지는 지질도의 퇴적층(마이오세 이후)으로 구분, 골짜기 바닥 퇴적층 두께는 양쪽 사면이 지하에서 V자로 이어진다고 보고 계산 |
| 넓은 격자의 흐름 경로 계산 | Prescott, Pelletier, Chataut, Ananthanarayan 2025, ESurf 13: 239–256, doi:10.5194/esurf-13-239-2025 | 미확인 |
| 고기후에서 TPE | Shepard, Pelletier, Schaap, Rasmussen 2018, GRL 45: 11147–11153, doi:10.1029/2018GL078583 | 초록만: 토양 연대가 궤도 주기 간격으로 보존됨. 방법 자료는 아님 |
| 퇴적 격자의 체류 시간 | 펠레티어 계열에 해당 논문 없음. Shepard 2017이 인용한 Yoo et al. 2007(JGR 112, F02013), Almond et al. 2007(JGR 112, F03S17) | 미확인 |
