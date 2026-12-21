# Lorica 토성 과정과 펠레티어 모델의 충돌 여부 (2026-12-21)

원칙: 펠레티어 모델이 정하는 토양 생성량, 포행량, 하천 유출량은 그대로 둔다. 토성은 그 흙의 구성만 따라가는 장부로 붙인다. 이 원칙에 맞지 않는 과정은 넣지 않는다.

출처 코드: https://github.com/arnaudtemme/lorica_all_versions (commit 6ac5ed2ec6bdb2cf4291891050eb6c3f783d4aec, 2026-12-18)
출처 논문: Temme & Vanwalleghem 2016, Computers & Geosciences 90: 131–143; Vanwalleghem et al. 2013, JGR Earth Surface 118: 331–347 (https://doi.org/10.1029/2011JF002296); van der Meij et al. 2023, Geochronology 5: 241–261 (https://doi.org/10.5194/gchron-5-241-2023)

## 1. 기반암 풍화(토양 생성), Functions/geomorph.cs 5011행~
- 생성량은 `P0_pot_weath_rate_m_y * Math.Exp(- weatheringdepth_m / weath_k1_m)` (rockweath_method 1). 펠레티어와 같은 지수 감소 형태.
- 생성된 물질은 전부 가장 아래 층의 굵은 입자(class 0, 2 mm 초과)로 들어감: `texture_kg[row, col, lowest_soil_layer, 0] += bedrock_weathering_m[row, col] * 2700 * dx * dx;`
- 판정: 충돌 없음. 생성량은 펠레티어 값을 그대로 넣으면 됨. 단 모암에 따라 공급 입도가 달라지는 장치는 없음.

## 2. 물리적 풍화, Functions/soil.cs 30행~
- 층별, 입도 등급별로 `dt * physical_weathering_constant * (-Ctwo) / Math.Log10(upper_particle_size[k]) * layer_fraction` 비율만큼 잘게 부서짐. layer_fraction은 깊이에 따라 줄어듦(phys_weath_decay_depth_m).
- 굵은 입자 → 모래 0.975, 미사 나머지; 모래 → 미사 0.96, 점토 나머지; 미사 → 점토 전부 (`splitPrimary = { 0.975, 0.96, 1.0 }`).
- 질량 보존. 판정: 충돌 없음.
- 코드 기본값(LORICA_main.cs 4180–4197행): Physical_weath_C1 = 0.000000004, constant1(감소 깊이) = 2, constant2 = 5. 이 값들과 0.975, 0.96의 원문 근거는 아직 확인 안 함.

## 3. 화학적 풍화와 점토 생성, Functions/soil.cs 321행~
- 모래~미세점토의 일부가 녹아 빠져나감(`total_weath_mass += weathered_mass_kg;  //leached amount`). 그중 일부만 미세점토로 새로 생기고(`fraction_neoform = neoform_constant * (Math.Exp(-z_star / Cfive) - Math.Exp(-z_star / Csix))`), 나머지는 흙에서 사라짐.
- 판정: 충돌. 펠레티어 모델에서 토심은 생성과 이동으로만 바뀌는데, 이 과정은 흙의 질량을 줄임. 또 펠레티어 생성식은 암석과 토양의 밀도비(1.8)로 이미 풍화 손실을 반영하므로 이중 계산이 됨. 넣지 않음.

## 4. 포행
- Lorica의 포행은 모래보다 굵은 입자는 옮기지 않음(van der Meij et al. 2023, 243쪽).
- 판정: 펠레티어 포행량을 모래, 미사, 점토에만 나눠 주면 총량은 같음. 다만 굵은 입자가 쌓여 고운 입자가 모자랄 때의 처리를 정해야 함. 확인 필요.

## 5. 지질
- 코드에서 "litho"는 프로그램 이름(`AssemblyProduct("Hydro-, Chrono-, LithoLORICA")`)에만 나옴. 모암별 설정값을 받는 곳이 없음.
- 따라서 Lorica를 붙여도 지질은 들어가지 않음. 학위논문 주제인 지질 고려는 별도 근거가 필요함.
