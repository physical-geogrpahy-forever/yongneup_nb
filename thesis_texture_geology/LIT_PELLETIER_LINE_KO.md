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

## 6. 체류 시간, EEMT, 지형 구분, 흐름 경로 (사용자 제공 PDF와 공개 PDF 대조, 2026-12-21)

### Almond, Roering, Hales 2007, JGR 112, F03S17 (https://doi.org/10.1029/2006JF000568)
- 정의(1쪽): "The mean of this age distribution is defined as the residence time". 나이 분포는 입자가 토양에 들어온 뒤 지난 시간(2쪽).
- 사면 한 지점의 흙(2쪽): "comprising the flux of colluvial material with an age distribution determined by the transit times of individual soil particles" / "we then define the residence time as the flux-weighted average of the component transit times [Bolin and Rodhe, 1973]."
- 수렴부(7쪽): 사면의 생성-이동 평형과 달리 "sites of episodic accumulation of a thick colluvial infill, and subsequent evacuation". 이 연구는 수렴부를 분석에서 뺌(16쪽).

### Yoo, Amundson, Heimsath, Dietrich, Brimhall 2007, JGR 112, F02013 (https://doi.org/10.1029/2005JF000402)
- 5쪽 식 (19): 총 체류 시간 T_Rt = ρhΔx / Qs(x+Δx), "the time required to remove the materials in a soil box ... via soil transport out of the box".
- 5쪽 식 (20e): 1/T_Rt = 1/T_R↑ + 1/T_R→ (생성에 따른 체류 시간과 위쪽에서 들어오는 이동에 따른 체류 시간의 조합). 식 (14): T_R↑ = ρs hs / E (생성만 있을 때).
- 5쪽: "the total soil residence time is largely determined by the greater of the two mass fluxes (soil production rate versus soil transport rate)".

### Rasmussen, Pelletier, Troch, Swetnam, Chorover 2015, Vadose Zone Journal 14 (https://doi.org/10.2136/vzj2014.07.0102)
- 1쪽: EEMT(MJ m−2 yr−1)를 지형(사면 방향, 지역 물 재분배)과 식생을 반영해 계산. 6–7쪽: 지형 반영 일사량으로 기온 보정, 물 재분배는 질량 보존 습윤지수(MCWI), F = Peff − SR.
- 우리 모델 EEMT(climate.py 818행): Peff = 강수 − AET(BIOME4), 지형에 따른 물 재분배와 사면 방향 일사 보정 없음.

### Pelletier et al. 2016, JAMES 8: 41–65 (https://doi.org/10.1002/2015MS000526)
- 4쪽: 고지와 저지를 지질도(퇴적층, 마이오세 이후, 미구분 신생대)와 지형 분석으로 구분. 고지 안에서 사면(흐름이 갇히지 않음)과 골짜기 바닥(흐름이 갇힘)을 구분.
- 4쪽: "upland valley bottoms, while erosional over long time scales, can be areas of significant deposition over short time scales".

### Pelletier, Nichols, Nearing 2016, ESurf 4: 471–488 (https://doi.org/10.5194/esurf-4-471-2016)
- 8쪽: 하천과 면상 침식을 운반 제한 조건으로 둠, Ef = (1/ε0)∇·qs, ε0 = 0.56 (용적밀도 1500 kg m−3, 입자밀도 2700 kg m−3). 토성, 모암 처리는 없음.

### Prescott, Pelletier, Chataut, Ananthanarayan 2025, ESurf 13: 239–256 (https://doi.org/10.5194/esurf-13-239-2025)
- 15쪽: "MFD predicts contributing areas that are similar to those of analytic solutions for idealized cases and of the shallow-water equation solver FLO-2D for more complex landforms." 새 알고리즘 IDS는 하상과 수면 경사가 크게 다를 때를 위한 것.

## 7. Pelletier 2013의 EEMT와 우리 코드 대조 (원문: 프로젝트 문서 CITATION_FULLTEXT_FULL_KO.md의 Pelletier et al. 2013 절)
- 744쪽 [9]–[10]: EEMT = EPPT + EBIO, EPPT = ΔT·Cw·Peff (1), EBIO = NPP·hBIO (2), Peff = PPT − ET. NPP, ET 지도가 없는 곳을 위해 Chorover et al. 2011의 회귀식(지형 미기후로 보정한 기온 T, 연강수 P, VPD)을 씀(식 3).
- 752–753쪽 [37], [41]: 수치모델 한 번의 모의 안에서 EEMT는 영역 전체에 균일. 즉 Pelletier 2013 수치모델에는 격자별 지형 EEMT가 없음.
- 우리 코드(climate.py 784–829행): 식 (1), (2)를 BIOME4의 격자별 NPP와 월 AET로 직접 계산. 지형 보정 없음. 원고에 이미 밝힌 차이.
- Shepard 2017의 점토 관계식(표 2)은 Rasmussen et al. 2011의 0.5° 전지구 EEMT(지형 보정 없음)로 세운 것(3쪽 2.2절). 지형 보정 EEMT(Rasmussen et al. 2015)는 Marshall Gulch 적용에만 씀.
- 판정: 펠레티어 모델과 토성 계산에 같은 EEMT 하나(우리 모델 EEMT)를 쓰면 충돌 없음. 지형 보정 EEMT는 Pelletier 2013에도 없으므로 넣지 않음.
- 남은 확인: Rasmussen et al. 2011(Biogeochemistry 102: 15–29, https://doi.org/10.1007/s10533-010-9476-8)의 전지구 EEMT가 Peff를 무엇으로 계산했는지. 우리 모델은 강수 − AET. 관계식을 세운 EEMT와 기준이 다르면 TPE 값의 크기가 어긋남.

## 8. Rasmussen et al. 2011, Biogeochemistry 102: 15–29 (사용자 제공 전문, https://doi.org/10.1007/s10533-010-9476-8)
- 17쪽, 식 (1): EEMT = EBIO + EPPT. EPPT는 "heat influx to soil from precipitation minus evapotranspiration and surface runoff" (Arkley 1963).
- 18쪽, 식 (3): W = P − SR = ET + F + BIO. 20쪽: EPPT = F·cw·ΔT, F는 "mass flux of precipitation to base flow", ΔT = 기온 − 273 K, 영하이면 EPPT = 0.
- 실제 자료 계산: 18쪽 표 1 각주 b "Data based on global climate dataset of New et al. (1999) and calculated according to Rasmussen et al. (2005)", 23쪽 그림 2 "EEMT calculated on a monthly time scale following Rasmussen et al. (2005)". 즉 Shepard 2017이 쓴 전지구 EEMT의 실제 계산식은 Rasmussen et al. 2005(Soil Sci. Soc. Am. J. 69: 1266–1274)에 있음.
- 프로젝트 기록(FULL_REVISION_PROPOSAL_20261208_KO.md, Rasmussen and Tabor 2007 판정): Rasmussen and Tabor 2007은 Peff = P − ETp(잠재증발산)로 정의.
- 25쪽(모암): P0 = a·e^(b·EEMT)에서 "a and b are fitting parameters that vary with lithology and thereby capture geochemical variation in lithology". 값은 화강암(Riebe et al. 2004 자료)만 있음.
- 판정: Shepard 관계식의 EEMT는 월 단위, 강수 − 잠재증발산 기준으로 계산된 것으로 보임(Rasmussen 2005 원문 확인 필요). 우리 모델 EEMT는 강수 − 실제증발산이라 같은 곳에서 더 크게 나옴.

## 9. Rasmussen, Southard, Horwath 2005, SSSAJ 69: 1266–1274 (사용자 제공 전문, https://doi.org/10.2136/sssaj2003.0283)
- 1268쪽: Peff는 월 강수가 Thornthwaite(1948) 잠재증발산 이상인 달의 강수 − ETp. 영하인 달은 0 °C로 둠. 식 (2): Eppt_i = c·Peff_i·MAT_i, c = 4.18 J g−1 K−1.
- 1268–1269쪽, 식 (3): NPP_i = 3000/[1 + e^(1.315 − 0.119·MAT_i)]·(days_i/365), Peff가 있는 달만 합산. Enpp = NPP × 22.2 kJ g−1.
- 1269쪽, 식 (4): Clay = PMI × Ein. 표 2 PMI(Drever and Clow 1995): 화강암 1.0, 반려암 5.0, 현무암 5.0, 안산암 2.3, 유문암 2.3. 변성암, 퇴적암은 기원이 섞여 있어 제외.
- 판정: Shepard 2017 관계식의 EEMT(Rasmussen et al. 2011 전지구 지도)는 이 방식. 점토용 TPE는 이 식으로 따로 계산하고, 펠레티어 지형 계산의 EEMT는 그대로 둠.

## 10. Pelletier 2012, ESPL 37: 37–51 (사용자 제공 전문, https://doi.org/10.1002/esp.2187)
- 1쪽 초록: "fluvial and slope‐wash modification of soil‐mantled landscapes is best represented by a combination of transport‐limited and detachment‐limited conditions with the relative importance of each approximately equal to the ratio of sand and rock fragments to silt and clay in the eroding soil."
- 4쪽: Walnut Gulch Lucky Hills 3, 4 유역에서 전체 이동량의 76 %, 63 %가 하상 운반(bed load), 표층 토양의 모래와 암편은 82 %.
- 5쪽: Rouse 수 계산으로 부유 운반에서 하상 운반으로 바뀌는 곳이 미사와 모래 경계 부근. "Clearly more data are needed to conclude that the ratio of bed load to suspended load ... is approximately equal to the ratio of sand and rock fragments to silt and clay."
- 3쪽: 한쪽 조건이 충분히 우세하면 끝점 모델(DL 또는 TL 하나)을 지질 시간 규모에 쓰는 편이 나을 수 있음.
- 8쪽: DL 모델 식 (8), TL 모델 식 (9)–(10)을 따로 제시. 두 조건을 섞는 하나의 식은 없음.
- 12–13쪽: CONUS 토양자료(Miller and White 1998)로 비율 R(모래+암편 : 미사+점토)을 지도화. R < 0.5는 DL 우세, R > 2는 TL 우세, 그 사이는 섞임.
- Pelletier et al. 2013(프로젝트 원문 기록 751쪽 식 16)은 레골리스 유수 침식을 DL 끝점 모델로 둠.

## 11. 토성에 따른 운반 조건: 펠레티어의 실제 적용 방식
- Pelletier, Nichols, Nearing 2016, ESurf 4: 471–488, 8쪽: "Pelletier (2012) addressed the geomorphic conditions under which transport-limited vs. detachment-limited conditions are likely to occur, taking into account data for the relative proportion of sediment transported as bed-material load vs. wash load ... He concluded that among these two end-member models, WGEW is most accurately considered to be transport limited." 그 결과 Ef = (1/ε0)∇·qs (식 2), 총 침식 E = (1/ε0)∂qs/∂x − D∇²z (식 3).
- Pelletier et al. 2013(애리조나 화강암 산지)은 DL 끝점, Pelletier et al. 2016(Walnut Gulch, 표층 모래+암편 82 %)은 TL 끝점. 즉 펠레티어는 연구 지역마다 Pelletier 2012의 토성 기준으로 두 끝점 가운데 하나를 고름. 두 조건을 섞는 식은 펠레티어 논문에서 찾지 못함.
- 확인했으나 해당 없음: Abramson, Pelletier 외(광산 복원지 침식 모델 RITCH, Rillgen2D, https://papers.acg.uwa.edu.au/d/2215_76_Chataut/76_Chataut.pdf)는 피복 자갈(armour) d50을 쓰고 토양 토성은 다루지 않음. "How to build an erosionally resistant hillslope"(GSA Special Paper, CV에 in review)는 공개본을 찾지 못함.

## 12. 펠레티어 계열에서 퇴적을 다룬 것 (2026-12-22)
- Pelletier 2008, Quantitative Modeling of Earth Surface Processes, 부록 3 코드 Coupled1D ("Coupled 1D bedrock-alluvial channel evolution", https://github.com/csdms-contrib/coupled1d, coupled1d.c): 상류에서 내려온 흙의 합(totsed)과 운반 능력(transport = D·A·S)을 셀마다 비교해, 능력이 공급보다 크면(`if ((transport>(totsed+0.01))&&(i<=bedrock))`) 기반암 하천으로 보고 분리 제한 침식 c·A·S, 아니면 충적 하천으로 보고 운반 능력의 발산(D·A·S 차분)으로 침식 또는 퇴적. 1차원, 입경 구분 없음. 예시값 c = 0.1, D = 1.0.
- Pelletier 2012, JGR 117, F02028, "A spatially distributed model for the long-term suspended sediment discharge and delivery ratio of drainage basins" (https://doi.org/10.1029/2011JF002129, 공개본 https://uon.sdsu.edu/pelletier2012.pdf; 사용자 제공 PDF로 대조, 2026-12-22):
  - [18] "Sediment is routed in suspension from that pixel to the steepest downstream pixel if the Rouse number is less than 1.2 (the transition between suspended load and bed load). In every pixel of the model, the Rouse number for each grain size bin is calculated independently". "relatively steep portions of the landscape will transport all but the coarsest fractions of sediment delivered to them, while lower-gradient areas will store a larger fraction". 경로 계산은 가장 높은 화소부터 고도 순.
  - [19]–[20] 식 (4) R# = ws/(κu*), 식 (5) u* = (ghS)^(1/2), 식 (6) R# = c2 ws / S^(1/2). "it is reasonable as a first approximation to assume that shear velocity is a function of slope only" (수심 1–10 m 변동이 경사 4자릿수 변동보다 작다는 이유). "ws is computed using the formula of Ferguson and Church [2004] and c2 is a free parameter with units of s m–1 determined by calibration". "sediment is transported to the next pixel downstream if the local value of R# computed by (6) is less than 1.2, otherwise it is stored or transported as bed load."
  - [21] 0.002, 0.0625, 2, 64 mm 경계의 누적 비율을 로그 구간 18개로 선형 보간.
  - [27] 보정값 c2 = 300 s m–1 (128개 하천, 5 arcmin 격자). (같은 문단의 c1은 1.5 × 10^7과 0.15로 표기가 엇갈림.)
  - [33] 식 (6)의 경사 지수를 −0.25, −0.5, −0.75로 바꿔 본 결과 −0.5가 관측 유달률과 가장 맞음.
  - [3] "I focus on quantifying the controls on suspended load only". [2] 시간 규모는 "decades to centuries". [41] "as the model is applied using input data with finer scales of resolution, the calibration parameters will likely need to be adjusted". [39] "Colluvial processes ... are not accounted for".
  - [8] "Lithology likely influences sediment yields only insofar as it affects the availability of soil ... and the texture of that soil. For this reason, I use soil texture rather than lithology in this study as the principal variable controlling substrate erodibility."
  - [24] 저경사 하천의 경사는 해당 화소 고도를 바다까지의 하천 거리로 나눈 값과 최급경사 값 중 큰 값.
- Pelletier, Nichols, Nearing 2016 ESurf 4: 471–488: 운반 제한 끝점 Ef = (1/ε0)∇·qs로 퇴적이 발산 항에 포함(11절).
- Pelletier 2014, ESurf 2: 455–468, "Late-Quaternary fluvial-system aggradation in the Mojave Desert revisited" (https://doi.org/10.5194/esurf-2-455-2014, PDF 직접 확인): 퇴적 식 없음. 459쪽 "Primary aggradation is assumed to be initiated downstream when a small but significant portion (5 % is used here) of the source catchment area ... changes from commonness/abundance to rarity/absence of Juniperus". 식생 변화 시점으로 퇴적 시작을 정하는 규칙 모델. 463쪽 식 (1) PsAS² > τc³(Tucker and Slingerland 1997)는 수계 확장 조건.

### 판정
- 펠레티어 계열의 퇴적 처리는 (가) 운반 제한 끝점(2016), (나) 공급과 능력을 비교해 바꾸는 기반암-충적 전환(2008 Coupled1D), 두 가지. Yuan식 연속 퇴적 계수는 없음.
- 입경별로 부유하는지를 정하는 규칙은 Pelletier 2012 JGR 식 (6)과 기준 1.2(원문 대조 끝). 수심 없이 경사와 침강 속도(Ferguson and Church 2004)만 씀.
- 이 규칙은 부유와 비부유만 가름. 비부유분이 "stored or transported as bed load" 중 어느 쪽인지는 정하지 않음(논문이 부유 하중만 다룸, [3]). 지형 발달 모델에서 비부유분을 모두 저장하면 사면과 상류에도 쌓이게 되므로, 비부유분에는 별도 수송 규칙이 필요.
- 권고 구조: 부유 구간(R# < 1.2)은 G = 0(Pelletier 2013 분리 제한 그대로), 비부유 구간만 Yuan 2019 퇴적 항(G > 0). Yuan 2019 1360쪽의 "splitting the flux into different loads associated with different deposition coefficients"를 Pelletier 2012 JGR 기준으로 나누는 것.
- c2 = 300 s m–1은 5 arcmin, 수십~수백 년 보정값이고 [41]이 고해상도에서 재보정이 필요하다고 명시. 우리 격자에 그대로 쓸 근거 없음: 보정 또는 민감도 필요.
- 지질: [8]이 모암은 흙의 공급량과 토성을 통해서만 영향을 준다고 보고 토성을 씀. 학위논문에서 지질을 공급 토성으로 넣는 설계의 펠레티어 계열 근거.

## 13. TPE 단위와 점토 시작점 (Shepard et al. 2017 원문 대조, 2026-12-22, https://doi.org/10.5194/soil-3-67-2017)
- 단위: 본문 2–3쪽은 "TPE, J m−2"로 쓰지만, 3쪽 "For the chronosequence soils, EEMT values ranged from 2235 to > 200 000 kJ m−2 yr−1", 7쪽 그림 4 축 "Log (total pedogenic energy (kJ m−2))". 표 2 각주 "b Log10 transformed". 따라서 표 2의 log10 TPE(평균 8.69, 표준편차 1.30)는 kJ m−2 기준. 확정.
- 6쪽 회귀: "√MaxClay = −7.38 + 1.37 · log(TPE)".
- 시작 조건: 3쪽 "The model makes no assumptions about the initial soil-forming system, and we did not constrain the model to any particular initial condition for either parent material or geomorphic landform". 2쪽 "through TPE partially captures variation in soil property change attributable to topography and parent material".
- 모래와 미사: 10쪽 "the sand and silt fractions are dominated by resistant primary minerals (Pye, 1983) and would not change greatly in response to increased TPE or weathering".
- 판정: 점토는 공급 토성과 무관하게 Shepard 식의 조건부 평균(절대값)으로 계산(원문이 초기 조건과 모재를 가정하지 않음). 점토를 뺀 나머지는 공급 토성의 모래:미사 비로 나눔(10쪽 근거: 모래와 미사는 풍화에 강한 1차 광물이라 TPE에 따라 크게 변하지 않음). 이에 따라 지질은 모래:미사 비로만 들어감.

## 14. 모형 토심 h의 뜻과 계수의 출처 (Pelletier et al. 2013 원문, 프로젝트 문서 CITATION_FULLTEXT_FULL_KO.md)
- 749쪽 [29]: "Here we assume that the h in equation (14) is the same as the h in equation (9). This assumption is based on the relative paucity of saprolite in the granitic soils of SCM and PM. An alternative approach developed by Crouvi et al. [2013] is to use the field-measured average ratio of soil thickness to regolith thickness to scale the value of h in equation (14) to honor the fact that the average thickness of mobile regolith may be somewhat less than the thickness of all regolith."
  - 즉 모형의 h는 기반암 위 레골리스 전체(토양 + 새프롤라이트). 이동식의 h와 생성식의 h를 같게 둔 것은 연구 지역에 새프롤라이트가 적다는 가정.
  - 새프롤라이트가 있는 곳의 처리로 Pelletier 자신이 Crouvi et al. 2013(Geoderma, Predicting the thickness and aeolian fraction of soils in upland watersheds of the Mojave Desert)의 비율 조정을 지목. Crouvi 2013 원문은 아직 미확인.
- 749–750쪽 [31]: c, d는 문헌의 kd 범위에 맞춘 값. "we assume that the value of kd has a low value of approximately 0.3 m kyr−1 at the lowest elevations in the sky islands, increasing to approximately 3 m kyr−1 at the highest elevations." c = 0.033, d = 0.05.
- 752쪽 [38]: "The value of K0 was chosen to be 0.02 m2 MJ−1 (using a trial-and-error procedure)". F = 10, 10~100에서 결과 비슷.
- 752쪽 [38]: 모의는 토양 없는 저기복 지형에서 시작.
- 판정
  - 용늪 모형 토심 약 1.8 m는 레골리스 두께로 읽어야 함. 대관령 관측 5~90 cm(변종민, 성영배 2015)는 새프롤라이트 위의 토양 두께라 직접 비교 대상이 아님. 둘은 모순이 아님.
  - 따라서 c, d, K0는 건드리지 않음.
  - 남는 문제는 이동식의 h: 새프롤라이트가 두꺼운 한국 화강암, 편마암 산지에서는 [29]의 가정이 성립하지 않으므로 이동식의 h만 토양/레골리스 비로 줄이는 것이 Pelletier가 지목한 처리. 비율 값의 근거(Crouvi 2013 방법, 대관령 자료)가 필요.
  - 토성 원장의 나이(100~200 kyr)는 레골리스 전체의 평균 나이로는 성립하나, 그 전체를 한 덩이로 섞어 점토를 계산하는 것은 다시 따져야 함.

## 15. 토양과 그 아래 풍화층의 구분 (2026-12-22 추가)
### Pelletier et al. 2016 JAMES 8, 41–65 (업로드 PDF로 확인, https://doi.org/10.1002/2015MS000526)
- 1.2절(42쪽): "this high-porosity material is termed regolith and can be divided into a layer of soil above a layer of intact regolith (Figure 1a). Soil is the material that sustains life and is mobile over geologic time scales ... Intact regolith refers to the chemically altered but relatively immobile material between soil and unweathered bedrock [Holbrook et al., 2014]."
- 2.2.1절(48쪽): 사면 토양 두께는 생성(식 3, P = P0 e^(−h/h0), "h0 is a constant approximately equal to 0.5 m")과 침식(식 2, 곡률 비례)의 균형, 식 (4) h = h0 ln max(P0/(κ∇²z), 1). 여기서 h는 토양(움직이는 층).
- 2.2.2절(48–49쪽): 그 아래 풍화층 두께는 영구 지하수면 깊이로 추정(Rempe and Dietrich 2014; Fan et al. 2013). "we have less confidence in our ability to estimate regolith thickness than we have for any other variable in the data set", "regolith thicknesses are typically in the range of 10–40 m".
- 뜻: Pelletier 계열에서 생성식과 이동식의 h는 움직이는 토양. 2013 [29]는 새프롤라이트가 적어 둘이 같다고 본 것. 그 아래 풍화층은 움직이지 않는 별도 층.
### Kim and Shin 2023, Applied Sciences 13(3), 1453 (https://doi.org/10.3390/app13031453, 웹 본문으로 확인, 그림 2와 시추 주상도 판독 기준은 미확인)
- 강원도 산지, 국토지반정보 시추 자료 297지점(화성암 101, 변성암 101, 퇴적암 95). 토심 정의: "Soil depth is defined as the vertical distance from the ground surface to bedrock". 평균 2.63~3.03 m(본문의 범위 표기는 평균과 맞지 않아 원 PDF 확인 필요).
- 표 5 회귀식(토심 m): 화성암 0.626 − 0.536·STI + 0.509·TWI − 0.021·SLOPE; 변성암 4.442 − 0.702·STI + 0.228·TWI − 0.034·SLOPE; 퇴적암 4.289 − 0.667·STI + 0.242·TWI − 0.041·SLOPE.
- 뜻: 강원 산지의 기반암까지 깊이(토양 + 풍화층)는 평균 약 3 m. 대관령 토양 두께 5~90 cm(변종민, 성영배 2015)와 합치면 움직이는 토양은 풍화층 전체의 일부.
### Crouvi et al. 2013, Geoderma 195–196, 94–110 (https://doi.org/10.1016/j.geoderma.2012.11.015)
- 공개 사본 못 찾음. 원문 미확인.
### 판정 (14절 판정을 고침)
- 모형의 h는 움직이는 토양으로 읽어야 하고, 관측 토양 두께와 비교하는 것이 맞음. 14절의 "직접 비교 대상이 아님"은 철회.
- 용늪 모형은 초기값과 무관하게 h가 1.7 m 넘게 자람(runs/stage1_initdepth_20261222). 관측 5~90 cm보다 두꺼움. 원인(사면 칸의 생성, 포행 유출입, 하천 제거 중 어느 항이 안 맞는지)은 아직 계산으로 확인하지 않음.
- 구조는 2층: 움직이는 토양(Pelletier 2013 식 그대로) + 움직이지 않는 풍화층(별도 두께). 토성 원장은 토양층에만 적용.

## 16. 생성률 P0의 출처와 한국 관측 (2026-12-22 추가)
### Pelletier 2017, Earth Surf. Dynam. (토론판 원고 https://esurf.copernicus.org/preprints/esurf-2016-37/esurf-2016-37-manuscript-version6.pdf, 요약 도구로 확인. 최종판 쪽수 대조 필요)
- 서론: "The Pelletier and Rasmussen (2009) model was a useful first step but clearly not all granites are the same."
- 저자 답변서(esurf-2016-37-AC5-supplement.pdf): Pelletier and Rasmussen (2009) 모델은 반건조 기후에서 P0 약 30–300 m/Myr, 습윤 기후에서 1000 m/Myr 넘는 값을 예측(그 논문 그림 2A).
- 새 식은 San Gabriel 산지의 10Be 자료(Heimsath et al. 2012, 57점)에 맞춘 것. 평균 경사에 따른 지형 응력 항과 고도 2300 m 기준 기후 계수. 생성식의 h0는 0.32 m(경사 30° 이하), 0.37 m(30° 초과). 암석 종류 차이는 구분되지 않음. 이 기작은 "requires a regional compressive stress state", "is not likely to be equally important everywhere".
- 뜻: Pelletier 자신이 2009년 P0 식을 첫 단계로 보고, 그 뒤에는 현지 10Be 자료에 P0를 맞추는 절차를 씀.
### 한국 관측
- Byun, Heimsath, Seong, Lee 2015, ESPL (https://doi.org/10.1002/esp.3749): 대관령. 하각률 약 127 m/Myr, 유역 삭박률 약 93 m/Myr, 토양생성함수는 깊이 의존이 약함(초록). 원문 미확인.
- 변종민, 성영배 2015, 대한지리학회지 50(2): 대관령 토양 생성 평균 0.05 mm/yr (https://koreascience.kr/article/JAKO201523963899618.pdf).
- Kim, Seong, Byun, Weber, Min 2016, Geomorphology 254, 130–145: 동부 13개 유역 삭박률 평균 약 74.7 ± 25.4 mm/ka (초록).
- Kim, Seong, Weber: 태백산맥 서사면 17개 유역, 12개 소유역(29점) 삭박률 약 20~70 mm/ka, 북부가 남부의 1.6배 (초록).
- 한국에서 토양 생성 속도를 직접 잰 곳은 대관령 한 곳뿐인 것으로 보임(더 찾아야 함). 암석별 P0를 따로 맞출 자료는 없음. 유역 삭박률은 여러 유역에 있음.
### 미확인
- Pelletier and Rasmussen 2009 식 (7)(기온, 강수로 EEMT를 구하는 식)과 그림 2의 EEMT 범위. a, b는 그 식의 EEMT로 맞춘 값인데 우리 모형 EEMT(BIOME4의 NPP, AET로 직접 계산, 용늪 중앙 85.5 MJ)는 계산 방식이 다름. 같은 기후에서 두 EEMT 값이 다르면 a, b를 그대로 쓸 수 없음. 원문 https://doi.org/10.1130/L3.1 (받기 실패, 재시도 필요).

## 17. P0 계수와 EEMT 계산 방식의 불일치 (2026-12-22, 계산으로 확인)
- Pelletier and Rasmussen 2009 (Lithosphere 1(2), 73–80, 공개, https://pubs.geoscienceworld.org/gsw/lithosphere/article/1/2/73/99497/): "EEMT may be computed using an empirical function of MAT and MAP (Rasmussen and Tabor, 2007)" 뒤에 식 (7). a = 0.037, b = 0.03은 이 EEMT로 맞춘 값. (본문 페이지는 받기 실패, 검색 결과 발췌로 확인.)
- Rasmussen and Tabor 2007 (SSSAJ 71(6), https://doi.org/10.2136/sssaj2007.0051) 식: EEMT = 347,134·exp{−0.5[((MAT−21.5)/−10.1)² + ((MAP−4412)/1704)²]} kJ m−2 yr−1. 초록 쪽 발췌: "21.5°C and 4412 mm are the MAT and MAP where EEMT equals 347,134 kJ m−2 yr−1; and −10.1°C and 1704 mm are fitting parameters". 식의 꼴은 발췌에서 복원한 것이므로 원문 PDF 대조 필요.
- 용늪 계산(현행 실행의 스냅숏 기온, 강수 유역 중앙값):

| 시점 | 기온 °C | 강수 mm | 모형 EEMT MJ | 그 P0 m/Myr | R&T 식 EEMT MJ | 그 P0 m/Myr |
|---|---|---|---|---|---|---|
| 21 ka | 1.67 | 1786 | 63.3 | 247 | 15.4 | 59 |
| 11.7 ka | 3.91 | 1718 | 78.3 | 388 | 21.8 | 71 |
| 0 ka | 5.76 | 1838 | 98.0 | 700 | 32.9 | 99 |

- 전 시점에서 모형 EEMT는 R&T 식 EEMT의 3.0~4.4배.
- R&T 식 EEMT로 구한 P0 59~99 m/Myr는 대관령 관측(토양 생성 20~70 m/Myr, 변종민·성영배 2015)과 같은 크기.
- 순 제거 120 m/Myr(토양 두께 기준)에서 균형 토심 어림 h = 0.5·ln(1.8·P0/120): 모형 EEMT면 1.18 m, R&T 식이면 0.20 m. 관측 토양 두께 5~90 cm.
- 판정: P0 식의 계수는 그대로 두고, P0에 넣는 EEMT를 계수를 맞출 때 쓴 R&T 2007 식으로 계산해야 정합. 계수 수정 아님.
- 남은 확인: kd = c·EEMT + d·AGB, K = K0/EEMT의 EEMT는 Pelletier 2013이 Chorover et al. 2011 회귀식으로 구한 값. 그 범위와 우리 모형 EEMT의 관계는 미확인. 실행으로 확인한 것 아님(위 균형 토심은 손계산).

## 18. R&T 2007 식 대조 (확정안 1단계, 2026-12-23)
식: EEMT = 347,134·exp{−0.5·[((MAT − 21.5)/−10.1)² + ((MAP − 4412)/1704)²]} (kJ m−2 yr−1; MAT °C, MAP mm)
- 상수: Rasmussen and Tabor 2007 본문(https://doi.org/10.2136/sssaj2007.0051, 검색 발췌) "347,134 kJ m−2 yr−1 is the maximum EEMT at the peak of the Gaussian function; 21.5°C and 4412 mm are the MAT and MAP where EEMT equals 347,134 kJ m−2 yr−1; and −10.1°C and 1704 mm are fitting parameters". 초록: "a simplified two-dimensional Gaussian expression for estimating EEMT from mean annual temperature (MAT) and mean annual precipitation (MAP) (R2 = 0.96)".
- 식의 꼴(−0.5가 두 제곱항의 합에 곱해짐): Sheldon and Tabor 2009, Earth-Science Reviews 95, 41쪽 식 (69)와 그 역산식 (70) (공저자 Tabor, 공개 PDF https://www.smu.edu/-/media/Site/Dedman/Academics/Departments/EarthSciences/programs/Tabor-Research/pdfs/Sheldon--Tabor-2009.pdf). 식 (69)의 기온 나눗수는 추출본에서 10.5로 읽히나 같은 쪽 식 (70)과 R&T 원문은 10.1.
- 같은 꼴의 국내 인용: Korean J. Soil Sci. Fert. 43(5), 748–754 (2010) 식 (4) (https://koreascience.kr/article/JAKO201020842653691.pdf), MJ 단위 347.134, 나눗수 −10.1, 1704.
- Pelletier and Rasmussen 2009가 이 식을 쓴다는 근거: "EEMT may be computed using an empirical function of MAT and MAP (Rasmussen and Tabor, 2007)" 뒤에 347 134로 시작하는 식 (7) (ResearchGate 발췌).
- 판정: 17절에서 쓴 식과 일치. 통과. R&T 2007 원문 PDF의 식 줄 자체는 직접 보지 못함(상수 설명 문장과 두 인용 문헌으로 확인).

## 19. 피복 두께 없이 곡저 퇴적을 다루는 근거 (2026-12-23)
배경: Pelletier 2013의 "흙 먼저 깎기" 규칙을 둔 채 퇴적 항만 더하면 곡저에 흙이 남지 않음(runs/stage5_deposition_G_20261223). 피복 두께(H*)를 넣는 것은 Pelletier 2013 규칙의 교체라 쓰지 않음.

### Pelletier 2012, ESPL 37, 37–51 (업로드 PDF로 확인, https://doi.org/10.1002/esp.2187)
- 초록: "Field measurements indicate that fluvial and slope‐wash modification of soil‐mantled landscapes is best represented by a combination of transport‐limited and detachment‐limited conditions with the relative importance of each approximately equal to the ratio of sand and rock fragments to silt and clay in the eroding soil."
- 43–44쪽 식 (5), (8): 분리 제한 모형 ∂z/∂t = (ρr/ρs)U + (δ/w)D∇²z − K(a^pd S^nd − θcd), a = A/w. 하천 침식 항은 Pelletier 2013 식 (16)과 같은 꼴. δ/w 는 사면 물질이동 항에 곱함(2026-12-24 본문 추출로 바로잡음: 앞선 기록은 δ/w 를 침식 항에 붙여 적었음). 44쪽: 곡저의 곡률은 칸 크기에서 "underestimated by a factor of δ/w, assuming that the gradients of the side slopes are adequately resolved. Applying the δ/w scaling factor to Equation (7) and combining it with Equation (5) yields" 식 (8).
- 44쪽 식 (9), (10): 운반 제한 모형 ∂z/∂t = (ρr/ρs)U + (δ/w)D∇²z − ∇·qs, qs = −κ(a^pt S^nt − θct)ŝ. "both erosion and deposition are allowed in the TL model. Whether erosion or deposition occurs depends on the sign of the divergence".
- 44쪽: 정상 상태 조건에서 "pt = 1.7 to 2.2 if nt = 1". 그림 5(A) 예시값 pt = 5/3, nt = 1, κ = 0.0001 m^(2/3)/kyr, θc 평균 1 m.
- 결론부(그림 8): R = (모래 + 암편)/(미사 + 점토). R < 0.5 분리 제한 우세, R > 2 운반 제한 우세, 0.5~2는 둘이 비슷.
- 이 논문은 두 모형을 따로 돌려 비교함. 둘을 합친 식은 주지 않음. 41쪽: SIBERIA, CAESAR, EROS(Davy and Lague 2009)가 "incorporate both TL and DL conditions using a grain‐size‐dependent framework"라고 언급.
### 다른 계열의 같은 구조
- CHILD (Tucker et al.; CSDMS 강의 자료 https://csdms.colorado.edu/wiki/Labs_Landscape_Evolution_Modeling_With_Child_Part_3): 단순 혼합형은 하강 속도를 운반 능력의 남는 양과 분리 능력 중 작은 쪽으로 제한. 원 논문 미확인.
### 판정
- 후보안: 미사와 점토는 Pelletier 2013 식(분리 제한) 그대로, 모래는 Pelletier 2012 식 (9), (10)(운반 제한, 운반 능력의 발산으로 침식과 퇴적). 나누는 비율은 토성 기록의 모래 비율. 피복 두께 없음. 두 식 모두 Pelletier, 같은 A/w 틀.
- 주의: 두 식을 한 모형에서 입도별로 합치는 것은 Pelletier 2012의 결론(둘의 비중이 토성 비에 따름)에 근거한 구성이며, 그 논문이 준 식은 아님.
- 미확인: 이 구성에서 곡저에 흙이 실제로 남는지, 계산 안정성, κ 값(새로 정해야 함), 기반암이 드러난 칸의 처리.

## 20. 임계경사 Sc 와 급사면 처리 (2026-12-23)
- Pelletier et al. 2013, 4.2절 [31], [38] 뒤 민감도 설명, 표 1 (기존 기록 pb4_chelsa21k/manuscript/CITATION_EVIDENCE_KO.md "Pelletier et al., 2013" 7번): Sc = 0.7(35°), "based on the typical angle of repose for unconsolidated material". 0.9로 바꿔도 결과 차이 10 % 미만이라고 적음. Sc 는 비선형 사면 이동식의 값이고, 임계경사를 넘는 사면을 낮추는 규칙은 이 논문에 없음.
- 임계경사를 넘는 사면을 낮추는 규칙(원고 식 15)은 Campforts et al. 2017, Earth Surf. Dynam. 5: 47–66 (https://esurf.copernicus.org/articles/5/47/2017/esurf-5-47-2017.pdf) 3.4절 51쪽: "hillslopes instantaneously adjust to oversteepening by mobilizing the amount of material required". 같은 Sc 를 비선형 이동식(식 5)과 이 조정에 함께 씀. 표 1의 Sc: 0.8(합성 실험), 1, 1.2(Big Tujunga 실제 지형). 표의 열 맞춤은 읽기 도구의 판독이며 PDF 표를 직접 대조하지 않음.
- 낮아진 물질을 토층, 기반암 순서로 빼고 유역 밖으로 내보내는 처리는 용늪 논문의 구현(CITATION_EVIDENCE_KO.md "Campforts et al., 2017" 1번).
- 방태천 30 m 지형: 인접 칸 경사 최대 1.55, 0.7 초과 3.7 %. 현 규칙은 계산 첫 순간에 이 사면들을 0.7로 낮춤. 낮아지는 양은 미측정.
- 미확인: Pelletier 2013 의 연구 지역 지형이 Sc 를 넘는 곳에서 어떻게 계산되었는지.
- 측정(2026-12-23, 방태천 30 m 초기 지형 215,601칸에 식 15를 한 번 적용; 유역 칸끼리만, 거리 = 칸 중심 사이 수평 거리):

| Sc | 낮아지는 칸 | 유역 평균 낮아짐 | 낮아지는 칸의 중앙값 | 최대 | 10 m 넘게 낮아지는 칸 | 초기 토심보다 크게 낮아지는 칸 | 부피 |
|---|---|---|---|---|---|---|---|
| 0.7 | 15.4 % | 0.92 m | 4.2 m | 59 m | 3.0 % | 11.2 % | 0.179 km3 |
| 0.9 | 0.8 % | 0.02 m | 1.6 m | 22 m | 0.0 % | 0.3 % | 0.004 km3 |
| 1.2 | 0.0 % | 0.00 m | 2.1 m | 10 m | 0.0 % | 0.0 % | 0.000 km3 |

- 계산법: 기복/Sc 보다 먼 칸은 낮출 수 없으므로 그 반지름 안의 칸만 견줌(numpy, 세 값 합쳐 3초). 패키지의 threshold_slope_adjustment 와 결과가 같은지는 미대조.
- 측정(2026-12-23, 세 중권역 전체의 30 m 초기 지형; FABDEM → EPSG:5187 쌍선형, 중권역 다각형(area.shp) 안의 칸끼리만; 사용자 컴퓨터 1코어 602초, 10분 한도):

| 중권역 | 칸 수 | 기복 | 인접 칸 경사 최대 | 0.7 / 0.9 / 1.2 초과 쌍 | Sc | 낮아지는 칸 | 유역 평균 낮아짐 | 최대 | 2 m 넘게 낮아지는 칸 | 부피 |
|---|---|---|---|---|---|---|---|---|---|---|
| 인북천 | 1,034,503 | 1,483 m | 2.70 | 2.2 / 0.22 / 0.023 % | 0.7 | 9.1 % | 0.66 m | 111 m | 6.1 % | 0.610 km3 |
| | | | | | 0.9 | 0.9 % | 0.07 m | 71 m | 0.6 % | 0.063 km3 |
| | | | | | 1.2 | 0.1 % | 0.01 m | 45 m | 0.1 % | 0.006 km3 |
| 소양강 | 2,057,506 | 1,494 m | 2.70 | 2.8 / 0.18 / 0.009 % | 0.7 | 11.9 % | 0.65 m | 110 m | 7.9 % | 1.206 km3 |
| | | | | | 0.9 | 0.7 % | 0.03 m | 85 m | 0.4 % | 0.049 km3 |
| | | | | | 1.2 | 0.0 % | 0.00 m | 54 m | 0.0 % | 0.003 km3 |
| 양양남대천 | 2,058,088 | 1,698 m | 2.95 | 2.8 / 0.24 / 0.016 % | 0.7 | 미측정(10분 한도) | | | | |
| | | | | | 0.9 | 1.0 % | 0.07 m | 147 m | 0.6 % | 0.134 km3 |
| | | | | | 1.2 | 0.1 % | 0.01 m | 75 m | 0.0 % | 0.013 km3 |

- 미확인: 인접 칸 경사 2.70, 2.95 와 수십~147 m 의 국지 낮아짐이 실제 절벽인지 FABDEM 의 흠(타일 이음매, 댐, 채석장 등)인지.
- 용늪에서 Sc 0.7 대 0.9 (2026-12-23, 사용자 컴퓨터 1코어 129초; 그 밖의 설정은 out/f_k1e-4 와 같음: P0 보정, 토성 기록, κ = 0.0001, C 반복문; 설정 `.cache/led/cfg_sc09.json`, 출력 `out/f_k1e-4_sc09`; 유역 656칸):

| 항목 | Sc 0.7 | Sc 0.9 | 차 |
|---|---|---|---|
| 0 ka 유역 평균 토심 | 1.6070 m | 1.6071 m | 0.00 % (전 시점 최대 0.15 %, 6.4 ka) |
| 0 ka 유역 평균 순일차생산 | 571.49 | 575.89 | 0.77 % (전 시점 최대 1.24 %, 1.1 ka) |
| 0 ka 유역 평균 EEMT | 98.263 | 98.248 | −0.01 % (전 시점 최대 0.07 %) |
| 유역 평균 고도 변화(0 ka − 초기) | +1.174 m | +1.184 m | |
| 0 ka 토심 0 칸 | 28 | 29 | |
| 0 ka 칸별 토심 차 | | | 중앙 0.016 m, 최대 3.30 m, 5 cm 넘게 다른 칸 144 |
| 우점 식생 유형이 다른 칸 | | | 0 ka 18칸(2.7 %); 전 시점 138,416 (시점, 칸) 중 1,900(1.4 %), 211시점 중 191시점 |

- 미확인: 용늪 논문의 검증 지표(화분 대조)가 Sc 0.9 에서 달라지는지.

## 21. 운반 능력 계수 κ 와 기반암-충적 전환 (2026-12-24)
### Pelletier 2012, ESPL 37: 37–51 (업로드 PDF 본문 추출로 확인, https://doi.org/10.1002/esp.2187)
- 식 (3) 아래: "κ is a transport coefficient dependent on climate, grain size, and substrate erodibility". 같은 쪽 오른쪽 단: "the coefficients κ and θct are empirical parameters that can incorporate spatial and temporal variations in erodibility".
- 식 (10) 아래: "For steady state to be achieved in the TL model, the unit sediment flux must be proportional to the unit contributing area, implying a value for (p – 1)/n between approximately 0.35 and 0.6 ..., i.e. pt = 1.7 to 2.2 if nt = 1."
- 그림 4(A), 5(A) 설명의 예시값: DL "K = 0.005 m1/3kyr‐1, c = 0.01, θc = 10 m2/3", TL "(ρr/ρs)U = 0.1 m/kyr, D = 1 m2/kyr, κ = 0.0001 m2/3/kyr, c = 0.01". κ 의 단위는 원문 표기 그대로 m^(2/3)/kyr.
- κ 를 정하는 절차는 원문에 없음(경험 계수).
### Pelletier 2008 Coupled1D (https://github.com/csdms-contrib/coupled1d/blob/master/coupled1d.c, 원본 95줄 확인)
- 38–41줄: c = 0.1, D = 1.0, 격자 128칸(1 km), 처음 전환 위치 16 km. 73–84줄의 전환 규칙은 DESIGN_STAGE2C_COUPLED_KO.md 에 옮김.
### κ 를 맞출 관측 자료 후보 (제목과 초록만 확인, 본문 미확인)
- 김종욱 1999, 대한지리학회지, "영서 및 영동 하천의 하상 퇴적물 입경과 하도 경사에 관한 연구" (https://koreascience.or.kr/article/JAKO199911919653787.pub?orgId=kgs): 초록에 영동 하천은 퇴적물 입경과 하도 경사가 유역 면적에 따라 지수적으로 감소한다고 함.
- 박상덕 외 2010, 한국수자원학회 학술발표, "산지하천의 하상재료와 소류사의 크기" (https://koreascience.kr/article/CFKO201030533375676.pdf): 양양남대천 산지 구간 하상재료 평균입경 184.65 mm. 하상은 자갈이며 모래가 아님.
- 이광률 2007, "강원도 영동, 영서 하천의 하안단구 지형 발달" (https://koreascience.or.kr/article/JAKO200727500198819.pub?orgId=kgs): 하각 속도 자료.

## 22. 동해안 하천의 하각률 관측 (2026-12-24)
### 이광률 2014, 대한지리학회지 49(1): 1–17, "태백산맥 남부 동해안 하천 유역의 하안단구 지형 형성" (https://koreascience.or.kr/article/JAKO201409841769718.pdf, PDF 본문 추출로 1, 14, 16쪽 확인; 사용자 컴퓨터 `.cache/lit/lee2014_terrace.pdf`)
- 1쪽 초록: 울진 광천 "상류부의 구조 및 기후단구 1면은 하상비고 9~12m, 형성 시기는 MIS 2, 하각률은 0.40m/ka", "영덕 오십천 상류부의 구조 및 기후단구 1면은 하상비고 7~10m, 형성 시기는 MIS 3, 하각률은 0.10m/ka".
- 16쪽: 광천 "구조 및 기후단구 3면의 하각률은 0.39m/ka".
- 대상은 울진, 평해, 영덕(태백산맥 남부)으로 연구 유역 밖.
### 윤순옥, 황상일, 이광률 2007, 대한지리학회지 42(3): 388–404, "강원도 영동, 영서 하천의 하안단구 지형 발달" (https://koreascience.or.kr/article/JAKO200727500198819.pdf)
- 스캔 PDF 388쪽 요약을 화면으로 확인(사용자 컴퓨터 `litsheets/yoon2007_p1.png`): 내린천, 연곡천, 골지천, 오십천에서 "하안단구 2면~1면 사이와 1면~현재까지의 하각 속도는 두 시기의 기후 조건 차이로, 각각 0.13~0.22m/ka, 0.17~0.27m/ka로 다르게 나타났다." 하천별 값은 본문 표에서 확인할 것.
### 모형과의 비교 (동해안 32.1 km2, 원래 모델, 21 → 0 ka)
- 하도 칸 고도 변화 중앙 −8.8 m(상류 10~100 ha), −12.9 m(1 km2 이상), 사면 +1.1 m. 사면에 대한 하도의 하강은 약 10~14 m, 0.5~0.7 m/kyr. 관측 0.10~0.40 m/ka 의 위쪽 끝보다 1.2~1.7배.

## 23. 곡저 칸에서 사면 물질이동 항의 δ/w (2026-12-24, 확인할 것)
- Pelletier 2012 식 (8), (9)는 곡저 칸에서 사면 물질이동 항에 δ/w(칸 폭/흐름 폭)를 곱함(19절). Pelletier et al. 2013 은 프로젝트 원문 기록(CITATION_FULLTEXT_FULL_KO.md 508행 이하, [39]–[41])에 이 인자가 보이지 않음. 2013 PDF 749–753쪽에서 직접 확인할 것(이 채팅에서 출판사 누리집은 열리지 않음).
- 30 m 칸에서 δ/w: 상류 10 ha 에서 19, 1 km2 에서 6, 32 km2 에서 1.1.
- 어림(계산 확인 아님): 상류 10 ha 하도 칸에서 양쪽 사면의 물질이동 공급은 칸 평균 0.08 m/kyr 수준, δ/w 를 곱해도 1.5 m/kyr. 같은 칸의 하천 침식 잠재량 K·a·S 는 약 9 m/kyr. 이 인자만으로는 산지 하도에 흙이 남지 않을 것으로 보임.

## 24. 하천 침식 계수의 출처와 적용 범위 (2026-12-24)
### Pelletier et al. 2013, JGR Earth Surface 118: 741–758 (https://doi.org/10.1002/jgrf.20046; 프로젝트 원문 기록 CITATION_FULLTEXT_FULL_KO.md 598, 609, 634행)
- 753쪽 [38] 모형 영역: "The numerical model domain is a 10 m/pixel 101 × 201 raster grid ... thus mimicking two drainage basins separated by a central ridgeline." 영역 1 km × 2 km, 유역 하나가 약 1 km2 이하.
- [38] K0: "The value of K0 was chosen to be 0.02 m² MJ⁻¹ (using a trial-and-error procedure)". 무엇에 맞췄는지는 기록에 생략되어 있음(PDF 753쪽에서 확인할 것).
- [38] F: "was chosen to be 10 for the results presented in this paper, but quantitatively similar results were obtained for a range of values of F from 10 to 100."
- 751쪽 [33] 곡저 폭 계수: "g is a dimensionless coefficient that varies between drainage basins". g = 0.005 는 "chosen to match field measurements in SCM and PM" (유역 약 1 ha 에서 w 약 0.5 m, 약 1 km2 에서 약 5 m).
- 751쪽 [32] 식 (16)의 적용 대상: "detachment-limited erosion of regolith on hillslopes, in hillslope hollows, and in low-order valleys that generally have colluvial deposits present".
- 판정: K0, F, g 는 애리조나 두 산지의 1 km2 이하 유역에 맞춘 값이며, 원문이 F 는 10~100 범위, g 는 유역마다 다르다고 적음. 연구 지역의 관측에 맞춰 다시 정하는 것은 원문의 절차(시행착오로 맞춤)와 같은 방식. 민감도 실행의 F 20, 40 은 원문 범위 안.
### Pelletier 2007, Earth and Planetary Science Letters 259: 85–96 (https://doi.org/10.1016/j.epsl.2007.04.030; 초록만 확인, 본문 미확인)
- 산맥 규모(남부 시에라네바다)의 기반암 하도에 유수력 모형과 유사량 의존 모형 두 가지를 씀. 초록: "Cosmogenic data for upland erosion and river incision rates allow each model parameter to be uniquely constrained."
- 판정: 큰 하도에서는 계수를 침식률과 하각률 관측으로 정함. 본문의 식과 값은 확인 필요.
### 확인 후보(제목만)
- DeLong, Pelletier, Arnold 2007, GSA Bulletin 119: 157–173 (기반암 지형 발달 모형을 연대 측정과 DEM 으로 보정). McGuire and Pelletier 2016, ESPL 41: 460–472 (https://doi.org/10.1002/esp.3837, 기준면 하강과 곡 간격). Pelletier 2010, GSA Bulletin 122: 595–608 (그랜드캐니언).

## 25. 하천 침식 식을 큰 하천에 쓸 수 있는가 (2026-12-25)
### Pelletier et al. 2013 원문 (프로젝트 문서 CITATION_FULLTEXT_FULL_KO.md 589, 598, 607, 633, 634행)
- 751쪽 [32] 식 (16) Ef = K×(A/w)×|∇z|. 적용 대상: "in this paper it is used to model the detachment-limited erosion of regolith on hillslopes, in hillslope hollows, and in low-order valleys that generally have colluvial deposits present."
- 751쪽 [33] 식 (17) w = g×A^i, i = 1/2, g = 0.005. 맞춘 범위: "w ≈ 0.5 m in drainage basins with contributing areas ~10⁴ m² and w ≈ 5 m in drainage basins with contributing areas ~1 km²".
- 753쪽 [38] 모형 영역 10 m 격자 101 × 201, 경계는 "fixed at zero along non-uplifting base-level boundaries".
- 753쪽 [42] 시간 간격: "we also allowed the time step to vary dynamically such that the maximum amount of erosion or deposition was not allowed to be greater than a small threshold value during any time step." 한도 값은 원문에 숫자가 없음. 우리 모델의 0.025 m 는 원문 값이 아니라 용늪 모델의 설정.
### 식 (16)과 (17)을 합치면 (계산)
- Ef = (K/g)·A^0.5·S. 면적 지수 1/2, 경사 지수 1 의 유수력 식과 같은 꼴.
- K = K0/EEMT. K0 0.02, EEMT 77(동해안 시험 유역 하도) → 흙 5.2e-5 /yr, 기반암(F 10) 5.2e-6 /yr. EEMT 59(방태천) → 흙 6.8e-5, 기반암 6.8e-6 /yr.
- 확인: 방태천 A 1.94e8 m2 에서 흙 칸 Ef = 0.94·S m/yr. 실측 최대 29 m/kyr 는 S 약 0.03 에 해당.
### 기반암 하천의 침식 계수 문헌값
- Stock and Montgomery 1999, JGR 104: 4983–4993 (https://doi.org/10.1029/98JB02139; 초록만 확인): 면적 지수 0.4 일 때 "K varies from 10-7-10-6 m0.2/yr for granite and metamorphic rocks to 10-5-10-4 m0.2/yr for volcaniclastic rocks and 10-4-10-2 m0.2/yr for mudstones".
- 우리 기반암 값을 지수 0.4 로 바꾸면(× A^0.1, A 1 km2~1,850 km2 에서 4.0~8.4배) 2e-5~6e-5 m^0.2/yr. 화강암, 변성암 범위의 수십~수백 배. 흙 값은 그 10배. 환산은 본 기록의 계산이며 원문 본문 대조 필요.
### 펠러티어가 큰 유역을 다룬 방식
- Pelletier, Nichols, Nearing 2016, ESurf 4: 471–488 (https://esurf.copernicus.org/articles/4/471/2016/; 요약 도구로 확인): 150 km2 유역 전체가 아니라 1.6 × 1.6 km 대표 구역의 곡두 평형 모형. 운반 제한, 유사량 = kQs·A^p (p 1.44 ± 0.2), 폭 w = kw·A^l (l 0.34). 본류 충적 하도는 다루지 않음.
- Pelletier 2007, EPSL 259: 85–96 (https://doi.org/10.1016/j.epsl.2007.04.030; 초록만): 산맥 규모 기반암 하도. "Cosmogenic data for upland erosion and river incision rates allow each model parameter to be uniquely constrained." 본문 미확인.
- Lee et al. 2024, ESurf 12: 1091–1120 (https://doi.org/10.5194/esurf-12-1091-2024; 요약 도구로 확인): 울산단층대. Landlab, E = K A^m S^n, m 1.1448, n 2.2896, K 5.56e-7, 100 m 격자, 100년 간격, 퇴적 없음. K 는 현지 보정이 아니라 Harel et al. 2016 의 유사 지역 평균. 80 mm/kyr 은 태백산맥 장기 삭박에 근거한 융기 입력.
### 판정
- Pelletier 2013 의 하천 침식 식과 계수는 원문 스스로 사면, 오목 사면, 저차 곡지의 흙 침식용이라고 밝혔고, 폭 식은 1 km2 까지만 맞췄다. 수십~수백 km2 하천에 그대로 쓰는 것은 원문의 적용 범위 밖이다.
- 펠러티어 계열에 이 식을 큰 하천까지 넓힌 논문은 찾지 못했다. 큰 기반암 하도는 별도 모형(2007)에서 삭박률과 하각률 관측으로 계수를 정했다.

## 26. 25절 추가 확인 (2026-12-25)
- 25절의 "화강암 범위의 수십~수백 배"는 거친 비교임. Stock and Montgomery 1999 는 면적 지수 0.4, Harel et al. 2016(Geomorphology 268: 184–196, 공개본 https://core.ac.uk/download/158138808.pdf; 요약 도구로 확인)은 경사 지수 중앙 2.43 ± 0.15 이고 경사 지수 1 로 고정한 K 는 주지 않음. 지수가 달라 값을 바로 견줄 수 없음. 같은 논문 3.3절: 화성암은 "often associated with high slope exponents and low erodibility". 한국 항목은 본문에 없음.
- 우리 지형으로 본 값(STATE 2026-12-24 "중간 크기 하도가 빨리 낮아지는 까닭"): 동해안 시험 유역의 현재 하도 경사에서 기반암 침식은 0.08 균형의 2.5~6.6배. 흙이 있는 칸은 그 10배(F).
- 면적 문턱으로 사면 칸과 하도 칸을 나누는 선례: Hergarten and Pietrek 2023, ESurf 11: 741–755 (https://esurf.copernicus.org/articles/11/741/2023/; 요약 도구로 1절 확인): 하천 침식과 사면 과정을 모든 칸에 그대로 쓰면 "scaling problems"가 생기고, 한 방법이 "a threshold catchment size Ac"로 영역을 나누는 것이며 Campforts et al. 2017 을 그 예로 듦. Howard 1994 는 하도에 유한한 폭을 주어 칸의 일부만 깎이게 함.
- 큰 하천 칸을 영역 안에서 고정 기준면으로 둔 선례는 찾지 못함. Pelletier 2013 의 고정 기준면은 영역 경계에 있음.
- 본문을 못 읽은 것(출판사 유료): Pelletier 2007 EPSL (https://doi.org/10.1016/j.epsl.2007.04.030), McGuire and Pelletier 2016 ESPL (https://doi.org/10.1002/esp.3837), Stock and Montgomery 1999 본문.
- Pelletier 2013 [42]와 프로젝트 기록 판정(131행): 0.1 kyr 시작값, 절반씩 줄이기, 0.025 m 기준은 원문에 없음.

## 27. 해수면 변동과 동해안 석호의 형성 시기 (2026-12-25, 모두 초록 수준 확인: 본문 대조 필요)
- Lambeck et al. 2014, PNAS 111(43): 15296–15303 (https://doi.org/10.1073/pnas.1411762111, 공개 PDF https://www.pnas.org/content/pnas/111/43/15296.full.pdf). 초록: "a slow fall to -134 m from 29 to 21 ka BP", "the main phase of deglaciation occurred from ∼16.5 ka BP to ∼8.2 ka BP at an average rate of rise of 12 m⋅ka(-1)", "a progressive decrease in the rate of rise from 8.2 ka to ∼2.5 ka BP, after which ocean volumes remained nearly constant".
- Jo 1980, Geographical Review of Japan 53(5): 317–328 (https://doi.org/10.4157/grj.53.317, 공개 PDF https://www.jstage.jst.go.jp/article/grj1925/53/5/53_5_317/_pdf). 한국 동해안. 초록: "Sea-level was about -25m a. s. l, around 10, 000y. B. P. and it rose to about -10m a. s. l, around 7, 000y. B. P.. The sea nearly attained to its present level around 6000y. B. P.", 홀로세 지각 변동은 없다고 봄. 연대가 보정 연대인지 초록에 없음.
- Katsuki et al. 2017, Island Arc 26(6) (https://doi.org/10.1111/iar.12214). 매호(포매호). 초록: "sediment accumulation began prior to 8300 cal. year BP, and that the lagoon formed around 8000 cal. year BP. The salinity level of the lagoon increased until 5000 cal. year BP, and then decreased."
- Yum et al. 2015, in Earth Surface Processes and Environmental Changes in East Asia (https://doi.org/10.1007/978-4-431-55540-7_9). 화진포, 송지호 코어 HJ99, SJ99. 초록: "T-R diagram presents three cycles clearly since 7,800 14C yr BP. Highstand sea levels (transgressions) are appeared at about 7,400, 5,500, and 2,200 14C yr BP", 두 석호는 "known tectonically stable".
- Lee and Yu 2011, 지질학회지 (송지호 코어 SJ99): 코어 길이 13.5 m, 깊이 831~885 cm 구간이 약 4,500년 전 퇴적. 곧 코어 자리의 석호 퇴적층은 13.5 m 이상.
- Park et al. 2012, J. Paleolimnology 48 (https://doi.org/10.1007/s10933-012-9629-y). 순포개호. 초록: "Sea-level rise on the east coast slowed dramatically about 6,800 cal yr BP", 지난 8,000년 기록.
- 화분 기록의 기간(site_area.shp): 봉포 0~3.2 ka(Park et al. 2012, Quaternary Research 78(2): 209–216), 점봉산 0~0.97 ka, 용늪 0~5.9 ka, 송지호 0~6.84 ka(Song et al. 2018), 포매호 0~7.0 ka(Constantine et al. 2019).
- 판정: 포매호는 약 8,000 cal yr BP 에 석호가 됨(지점 문헌이 직접 줌). 송지호는 7,800 14C yr BP 부터 해침, 해퇴 기록(보정 연대 환산 필요). 봉포 습지의 형성 시기는 미확인(Park et al. 2012 QR 본문). 세 지점의 화분 기록은 모두 석호가 생긴 뒤의 기간.

## 28. 한국 해안의 해수면 변동사 연구 (2026-12-25, 초록 수준; 본문 미확인)
- Jo, W. (1980) Holocene sea-level changes on the east coast of Korea Peninsula. Geographical Review of Japan 53(5), 317-328. https://doi.org/10.4157/GRJ.53.317 (J-STAGE 무료 공개; PDF 는 자동 수집이 막혀 직접 못 받음)
  - 초록: "Sea-level was about -25m a. s. 1, around 10, 000y. B. P. and it rose to about -10m a. s. 1, around 7, 000y. B. P.." 약 6,000 y BP 에 거의 현재 수준, 이후 작은 변동. 충적층 퇴적상과 방사성탄소 연대 근거. 동해안에서 홀로세 동안 활발한 지각운동은 없다고 봄. 포항 평야 −20 m 자갈층 언급. 6,000 y BP 이후 세 번의 비교적 높은 수위 때 사빈 능선 형성.
  - 확인 안 된 것: 조사 지점 목록, 연대 표, 연대 보정 여부, 곡선 그림 값.
- 황상일, 윤순옥 (2011) 해수면 변동으로 본 한반도 홀로세 기후변화. https://koreascience.kr/article/JAKO201131537093027.page?lang=ko
  - 초록: 6,000~5,000년 전 한반도 해수면이 현재보다 0.8~1.0 m 높음, 2,000~1,800년 전 1.1~1.3 m 높음, 2,300년 전경에도 현재와 비슷한 고도. 해안충적평야의 연대, 미화석, 퇴적상 근거.
- Yum 외 (2003) 동해안 화진포 외호의 홀로세 진화: 동해 해수면 변동과 관련된 환경변화. 한국제4기학회 학술대회 39-40. https://koreascience.kr/article/CFKO200311923080767.view (초록 없음)
- Song 외 (2018) Holocene relative sea-level changes inferred from multiple proxies on the west coast of South Korea (Palaeo3): 서해안, 7~4 cal kyr BP 에 약 1~2 m 높은 수위, 홀로세 초기 약 1.4 cm/yr 상승. 서해안 자료임.
- 서해안 곡선 검토(자원환경지질 51(5), 2018, doi 10.9719/EEG.2018.51.5.463): 서해안 곡선은 모두 상대해수면이며 "현재보다 높은 적 없음" 과 "중기 홀로세에 수 m 높았음" 두 학설.
- Ryang 외 (2022) ESSD 14, 117: 마지막 간빙기 자료. 동해안은 융기 지역(해안단구 +9~+32 m), 한반도는 빙하 지각 평형 영향이 비교적 작다고 서술.
- 찾지 못한 것: 동해안에서 10,000년 전보다 오래된 시기(21~10 ka)를 복원한 해수면 곡선.

## 29. Jo (1980) 본문 확인 (2026-12-25, 사용자가 PDF 올림; 표 1 은 319쪽, 그림 6 은 323쪽 그림으로 확인)
- 조사 지역: 강릉 평야, 포항 평야, 울산 평야(318쪽). 6,000년 전 이전은 주로 포항 평야, 이후는 방어진, 강릉, 주문진의 이탄층(319쪽).
- 연대: 東北大学 측정 14C 연대(TH- 번호, 주 2). 보정에 대한 언급 없음 → 보정하지 않은 14C 연대로 봄. 패각 연대의 해양 보정 언급 없음.
- 표 1 (시료, 재료, 고도 m, 14C 연대): TH-236 포항 굴 −2, 6,020±135 / TH-237 포항 나무 −14, 7,660±160 / TH-267 포항 패각 −3, 1,980±90 / TH-268 포항 실트(패각편) −19, 7,810±160 / TH-269 포항 실트(패각편) −26, 9,820±195 / TH-331 포항 굴 0, 2,150±100 / TH-239 주문진 이탄 +1.6, 1,860±100 / TH-240 주문진 이탄 +1.0, 1,990±100 / TH-336 주문진 이탄 +1.3, 1,340±100 / TH-337 주문진 이탄질 실트 −2.3, 3,820±110 / TH-323 방어진 이탄 +0.5, 780±90 / TH-324 방어진 이탄질 실트 −1.5, 2,370±100 / TH-325 방어진 이탄질 실트 −3.5, 4,100±120 / TH-326 울산 굴 −1.0, 4,210±120 / TH-328 울산 실트(패각편) −2.5, 1,080±90 / TH-329 울산 이탄질 실트 −11, 7,240±160 / TH-332 강릉 이탄질 실트 −1.0, 1,900±100 / TH-333 강릉 이탄 +0.5, 2,530±100 / TH-334 강릉 이탄 −0.5, 4,560±120.
- 곡선(그림 6, 굵은 선 = 패각 섞인 실트와 패각의 연대와 고도를 이은 것, 322쪽): 약 10,300년 전 −27 m 에서 시작, 10,000년 전 약 −25, 8,000년 전 약 −19, 7,000년 전 약 −10, 6,000년 전 약 −2, 이후 0 m 부근(4,000년 전 무렵 약 −1.5). 현재보다 높은 구간 없음. 10,000년 전보다 오래된 구간 없음.
- 원문(322쪽): "特に資料の少ない6,000年前以前については,海水準はここに描かれた海水準変動曲線から数メートルずれる可能性もある."
- 원문(326쪽): 5~6,000년 전 해진이 현재 해수면보다 얼마나 높았는지는 "議論できない" (현재 해수면보다 높은 곳에서 자연 패각층이 발견되지 않음).
- 지반: 홀로세 급격한 융기 인정하기 어려움(322쪽), 제4기 후반 평균 융기 속도 0.5 mm/년 이하로 추정(주 4).
- Lambeck 2014 esl 과 비교(14C 연대를 달력 연대로 바꾼 값은 보정 곡선으로 계산한 것이 아니라 어림값임): 스크립트 출력 참조(STATE 에 기록).

## 30. 한국 해안 해수면 변동사 최근 연구 (2026-12-25, 검색 결과와 초록 수준; 본문 미확인)
- Holocene relative sea-level history and incised-valley fill stratigraphy of the Nakdong River Lowland, South-East Korea (2025, Geo-Marine Letters) https://link.springer.com/article/10.1007/s00367-025-00820-w : 연대 303점(새 70점) 검토, 220점 선정, 해수면 지시점 49개, 12.2~8.2 ka 평균 상승률 10.4 mm/yr. 시기별 높이 값은 못 봄(자동 수집 막힘).
- Bayhead delta succession ... Nakdong valley (Sedimentology 2024) https://onlinelibrary.wiley.com/doi/10.1111/sed.13203 : 12 ka 이후 상대해수면 상승.
- Horozal 외 (2021) Mar. Pet. Geol. 128, 105011 https://www.sciencedirect.com/science/article/abs/pii/S0264817221001148 : 동해 남동부 대륙붕 탄성파, LGM 수로가 현재보다 약 140 m 낮은 대륙붕단에서 형성되었다고 추정. 절대연대 언급 없음.
- Park 외 (2000) Last glacial sea-level changes and paleogeography of the Korea (Tsushima) Strait: LGM 약 −130 m.
- Kim 외, Anin 사구(강릉) OSL, GPR: 가장 오래된 사빈 능선 약 7.7 kyr, 당시 해수면 +2 m 로 해석. Lambeck, Jo 1980 과 어긋남.
- Song 외 (2019) Quat. Int. 503, 32: 송지호 코어. 초록 결과 값 못 봄. (이전에 Song 2018 로 적은 것은 온라인 공개 연도)
- Hwajinpo HJ02 코어(Kashima 공저): 약 8 ka 에 열린 만, 약 7.8 ka 에 사주로 반폐쇄.
- Katsuki 외 (2017): 매호 약 8,000 cal yr BP 석호 형성. Park 외 (2012): 순포개 약 6,800 cal yr BP 에 상승 급감.
- 찾지 못한 것: 강원도 동해안의 해수면 지시점으로 만든 최근 곡선, 21~12 ka 한국 동해안 곡선.

## 31. 낙동강 하류 상대해수면 (Yoon 외 2025) 값 확인 (2026-12-25)
- 사전 원고(Research Square, doi 10.21203/rs.3.rs-5887084/v1, 2025-03-25), PDF https://www.researchsquare.com/article/rs-5887084/latest.pdf . 최종 게재본은 Geo-Marine Letters 2025 (10.1007/s00367-025-00820-w), 본문은 못 봄.
- 곡선(사전 원고 초록): 12.2~8.2 ka 에 −55 → −15 m(12 mm/yr; 게재본 초록은 10.4 mm/yr), 4.5 ka 약 −3 m, 3 ka 약 −4.5 m, 이후 현재 수준으로 상승. 현재보다 높은 시기 없음.
- 압밀과 지반 침강 보정 안 함, 조석 보정 함(6, 14, 20쪽). 남해안과 동해안은 자료가 적다고 서술(2쪽). 동해안 곡선 없음.
- 표 5 의 지시점 일부(자동 추출 값이라 PDF 표와 눈으로 대조하지 않음)와 Lambeck esl 비교:
  - 12.240 ka | 낙동강 -54.5 | Lambeck -63.4 | 차이 +8.9 m
  - 10.090 ka | 낙동강 -36.7 | Lambeck -40.2 | 차이 +3.5 m
  - 9.780 ka | 낙동강 -26.8 | Lambeck -36.1 | 차이 +9.3 m
  - 8.859 ka | 낙동강 -15.1 | Lambeck -22.6 | 차이 +7.5 m
  - 7.733 ka | 낙동강 -12.5 | Lambeck -10.3 | 차이 -2.2 m
  - 4.912 ka | 낙동강 -3.1 | Lambeck -1.6 | 차이 -1.5 m
- Jo (1980) TH-269(약 11.2 ka 어림, −26 m)는 낙동강 곡선 직선 보간 −45 m 와도 어긋남.
- 화진포 HJ02 (Cho 외 2018, J. Paleolimnol., 10.1007/S10933-018-0040-1) 초록: 약 8 ka 하구에서 열린 만, 약 7.8 ka 사주로 반폐쇄, 약 6 ka 완전히 닫힌 저염 석호.
- 안인 사구 논문은 Choi 외 (2014) The Holocene, 10.1177/0959683613515728. +2 m 근거는 본문 미확인.

## 32. 석호 주변 융기율 (2026-12-25)
- Lee, Seong 외 (2015) Open Geography Journal 7, 28 (공개 PDF http://benthamopen.com/contents/pdf/TOGEOGJ/TOGEOGJ-7-28.pdf; doi 10.2174/1874923201507010028; 도구로 본문 추출, 쪽 이미지는 미대조): 아야진(고성) 0.238 m/kyr(단구 19 m, OSL 66±3, 70±4 kyr, MIS 5a 로 보고 해수면 0 m 가정; 36쪽), 안인(강릉) 0.159(23 m, 117±6, 129±8 kyr, MIS 5e 해수면 +6 m), 정동진 0.353(65 m, 10Be 170~240 kyr). 저자가 아야진 연대의 과소평가 가능성을 적음(35쪽). 결론에는 아야진 258 로 적혀 있어 본문, 초록(238)과 다름.
- 신재열, 홍성찬, 김동은, 류희경, 홍영민 (2023) 고성-속초 일대 제4기 후기 해안단구 지층서. 대한지리학회지 58(6), 657-671. doi 10.22776/kgs.2023.58.6.657 (초록만): 아야진리, 속초 대포동. MT1 약 10 m, MT2 15~35 m(약 12만 년, MIS 5e), MT3 30~60 m(약 21만 년, MIS 7). 초록에 융기율 없음. 구정선 고도는 본문 확인 필요.
- Ryang 외 (2022) ESSD 14, 117: 강릉 안인 0.189±0.031(간빙기 해수면 +3 m) / 0.166±0.030(+6 m), 동해 어달동 0.195±0.037 / 0.171±0.035 m/ka.
- Age and relative uplift of marine terraces ... eastern coast of Korea (2024, Geosciences Journal, 10.1007/s12303-024-0033-1; 초록): MIS 5e 이후 0.2~0.3 m/ka. 최성자 (2019): 강릉~부산 0.2~0.3. 최성길: 약 0.1 mm/yr(영덕).
- 지금 모형 값 0.08 m/kyr: Lee 외 (2024, esurf-12-1091) 가 태백산맥의 22 Ma 이후 장기 삭박률에 맞춘 값(용늪 논문 방법절).
- 계산(이 연구의 어림, 문헌 값 아님): 12만 년, 해수면 +3~+6 m 가정이면 단구 고도 15 m 0.075~0.10, 19 m 0.108~0.133, 25 m 0.158~0.183, 35 m 0.242~0.267 m/kyr.
- 21,000년 누적: 0.08 이면 1.7 m, 0.16 이면 3.4 m, 0.24 이면 5.0 m.
- 홀로세만의 융기율을 준 연구는 찾지 못함. Jo (1980)은 홀로세의 급격한 융기를 인정하기 어렵다고 봄(29절).

## 33. 아야진 단구 본문과 시작 지형 방법 (2026-12-25)
- 신재열 외 (2023) 본문 공개: https://journal.kgeography.or.kr/articles/xml/jw1v/ (도구로 추출, 표 이미지 미대조)
  - 아야진리 MT2 25~35 m, 시료 2003AYJ-1 고도 22 m, pIR-IRSL 119.85±5.15 ka(MIS 5e). MT1 약 10 m, MT3 40~60 m. 대포동 MT3 211.63±17.69, 227.32±27.79 ka(MIS 7).
  - 지점별 구정선 고도와 융기율은 제시하지 않음. 저자들은 과거 해수면 정보가 불충분하여 융기율 산출이 "사실상 무의미할 수 있다"고 적음. Lee 외 (2015)의 66~70 ka 는 석영 OSL 측정 상한과 비슷하다고 각주에 적음(같은 시료가 아니라 직접 비교는 어렵다고 함).
  - 이 연구의 계산(119.85 ka, MIS 5e 해수면 +3 / +6 m; 해수면 두 값은 Ryang 외 2022): 시료 22 m 0.159 / 0.134, 단구면 하한 25 m 0.184 / 0.159, 상한 35 m 0.267 / 0.242 m/kyr. 32절의 "아야진 19 m 면이 12만 년이면 0.11~0.13" 은 이 본문 값으로 바꿈.
- 해안 융기율 후보: 0.16 m/kyr. 근거: 안인 0.159(Lee 외 2015), 0.166(Ryang 외 2022, +6 m), 아야진 25 m, +6 m 계산 0.159. 범위 0.13~0.27 은 민감도 분석용.
- 시작 지형: Salles 외 (2021) Commun. Earth Environ. 2, 240, https://www.nature.com/articles/s43247-021-00311-7 방법절: "The initial paleo-surface is obtained by applying the uplift and subsidence rates backwards" (검색 결과로 본 문장, 본문 전체는 못 엶; 100만 년 모의, Badlands). Husson 외 (2022) Sci. Rep., https://www.nature.com/articles/s41598-022-23206-9 도 융기, 침강률을 거꾸로 적분해 과거 고도 복원.
  - 우리 모형에 옮기면: 시작 고도 = 현재 고도 − U × 21 kyr. 침식량은 되돌리지 않음. 잠긴 칸도 계속 U 만큼 솟게 해야 함(지금 코드는 멈춤; 고칠 것).
- 구름량: 저장소의 Beyer 자료는 용늪과 대표 지점만 있음. 송지호 0.5도 칸(128.5~129.0E, 38.0~38.5N)은 원자료(Beyer 외 2020)를 받아야 함. 송지호 경도 128.5115E 는 용늪 칸(128.0~128.5E) 경계에서 약 1 km 동쪽.

## 34. 내륙 소유역 후보 (2026-12-25, 초록과 검색 결과 수준; 결정 전)
- 용늪: 편마암(AR1), 화분 0~5.9 ka, 융기율 0.08(태백산맥 장기 삭박률). 계산 끝난 지점.
- 점봉산 습지: 쥐라기 화강암, 유역 0.60 km2. Park 외 (Geosciences Journal 2015/16, 10.1007/s12303-015-0058-6) 화분, 미세탄편, δ13C, 유기물, 입도(약 1,000년). 윤순옥 외 (2013) JB-1 약 1,700년. 주변 삭박률: Kim 외 (2022) 10.1080/04353676.2022.2121998 태백산맥 서사면 10Be 20~70 mm/ka.
- 무제치늪(울산 정족산): 백악기 화강암(주변 안산암), 해발 510~630 m, 제3늪 퇴적물 6410±50 yr BP~현재(신영호 2002, http://s-space.snu.ac.kr/handle/10371/89707: 모래 함량과 화분을 함께 분석; 침식, 퇴적 변화의 주 요인을 강수로 봄). 손명원 (2004): 제2늪은 최종빙기 암괴류가 와지 입구를 막아 생김. 융기: 남동 해안 단구 0.2~0.3 m/ka, 양산단열대 하각률(Kim, Lee 2026).
- 질뫼늪, 소황병산늪(대관령): 쥐라기 화강암, 1,060 / 1,170 m. 지형 자료는 가장 많음(Byun 외 2015 10.1002/esp.3749: 하각 약 127, 삭박 약 93 m/Myr, 토양 생성 함수). 화분은 윤순옥 (1999) 국립공원 조사, 120 cm. 연대가 엇갈림: 약 2,000 BP 이전부터(윤순옥 외 2014) / 질뫼늪 AD 1448, 소황병산늪 AD 100(임성환 외 2013).
- 상주 공검지: Yi 외 (2026) Quat. Res. 10.1017/qua.2026.10099, 17~10 ka(북방 침엽수림 → 낙엽활엽수림). 유역 면적, 지질 미확인.
- 진주(Chung 외 2006): 약 26,000년. 퇴적 환경과 유역 미확인.
- 국내 고식생 지점 목록: Kim, Byun (2025) ESSD 17, 4479; 자료 https://figshare.com/articles/dataset/Site_Inventory/28236596 (72 지점 좌표, 연대).
