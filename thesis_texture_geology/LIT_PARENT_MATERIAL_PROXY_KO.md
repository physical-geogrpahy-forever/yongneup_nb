# 문헌 기록: 공급 토성을 어느 층에서 가져올 것인가

목적: 기반암 풍화로 공급되는 흙의 토성을 토양 자료의 어느 층에서 가져올지 근거를 찾는다.

## 1. C층(또는 BC층)이 모재를 나타낸다

- Purdue University, Soil judging manual, II. Soil and landscape properties, Parent materials
- 링크: https://www.agry.purdue.edu/soils_judging/new_manual/Ch2-parent-material.html
- 원문:
  > Often this parent material zone is in C or BC horizons because this parent material best matches the following descriptions and is most related to landforms.
  > The column labeled "C or BC horizon" lists some properties of soil materials that were changed very little during soil formation.
- 판정: 교육용 판정 지침이다. 미국 농무부 토양조사 지침(Soil Survey Manual)의 C층 정의로 보강해야 한다.

## 2. SoilGrids 예측에는 암석도가 공변량으로 들어간다

- Hengl et al.(2017), SoilGrids250m, PLOS ONE 12: e0169748
- 링크: https://pmc.ncbi.nlm.nih.gov/articles/5313206
- 원문:
  > SoilGrids provides global predictions for standard numeric soil properties (organic carbon, bulk density, Cation Exchange Capacity (CEC), pH, soil texture fractions and coarse fragments) at seven standard depths (0, 5, 15, 30, 60, 100 and 200 cm),
  > 150,000 soil profiles used for training and a stack of 158 remote sensing-based soil covariates (primarily derived from MODIS land products, SRTM DEM derivatives, climatic images and global landform and lithology maps)

## 확인된 것

- 공급 토성은 토양 단면의 C층(또는 BC층) 실측 토성으로 가져오는 것이 토양조사의 모재 개념과 맞는다.
- SoilGrids의 가장 깊은 층(100-200 cm)을 모재 토성으로 쓴 선행 연구는 찾지 못했다. 이 층은 깊이 구간이며 C층과 같지 않다.
