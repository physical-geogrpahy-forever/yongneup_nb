# MILESD와 그 바탕 모델의 물리적 풍화 근거, 지질 처리 (2026-12-21, 사용자 제공 PDF 전문 대조)

## 1. Salvador-Blanes, Minasny, McBratney 2007, European Journal of Soil Science 58: 1535–1548
링크: https://doi.org/10.1111/j.1365-2389.2007.00961.x

- 토양 생성(1536쪽, 식 1): 기반암 저하 `dei = de0 exp(-b hi) dt`. 풀린 층은 같은 크기의 암편으로 시작. 원문: "At any time step i, a layer with a thickness dei composed of coarse fragments is released."
- 2 mm 이하 입자의 출발(1537쪽): "These particles are supposed not to be made of an assemblage of minerals, but of individual minerals that are all considered to have the same size (1000 µm radius)."
- 지질이 들어가는 곳(1541쪽): "Input parameters include the mineralogical properties of the rock to be weathered and mineralogical weathering pathways." 광물마다 부서짐 저항 R0(식 4)와 화학 반응 상수 kr(식 5)를 따로 줌.
- 적용 암석(1541쪽): 미국 조지아 Piedmont의 meta-gabbro 하나. 사장석 49%, 각섬석 44%, 석영 7%로 단순화.
- 표 1(1542쪽) 기본값: k1 = 8×10⁻⁴, k2 = 10⁻⁴, k3 = 6×10⁻⁵(암편 부서짐); R0 각섬석 0.7, 사장석 0.5, 석영 0.9; s1 = 0.5, s2 = 8. 화학 반응 상수만 출처 표기(White et al. 1996). R0, s1, s2, k1–k3는 출처 없음.
- 설정값의 성격(1545쪽): "The parameters of the model (Table 1) were not specifically fitted to match the properties of the soil studied, but rather to show how profiles with stone layers can be modelled in general."

## 2. Vanwalleghem, Stockmann, Minasny, McBratney 2013 (MILESD), JGR Earth Surface 118: 331–347
링크: https://doi.org/10.1029/2011JF002296

- 입도 등급(333쪽): coarse 2–10 mm, sand 0.05–2 mm, silt 0.002–0.05 mm, clay 0.0001–0.002 mm, fine clay <0.0001 mm. "The limits are derived from the USDA classification"
- 생성 물질(333쪽): "each primary mineral particle is first released into the coarse fraction size class. This equates to the hypothesis that soil formation starts from a layer of saprolite containing fractured rock."
- 토양 생성(333쪽, 식 2): `∂h/∂t = p1 e^(−b1 h)`, p1은 Heimsath et al. (2000).
- 광물 처리(334쪽): "MILESD uses a more simplified approach with only 5 size fractions and does not consider mineralogy."
- 분배 비율의 근거(334쪽): "The proportion of each of the daughter size classes is calculated as being directly proportional to the size limits of each class. One mass unit of coarse fragments will thus break up into 0.975 units of sand and 0.025 units silt. One mass unit of sand will break up into 0.96 units of silt and 0.04 units of clay." (0.975 = 1 − 0.05/2, 0.96 = 1 − 2/50)
- 물리적 풍화(334쪽, 식 3): `a_jit = k1 e^(c1 Dj) c2 / log(PDi) Δt`.
- 설정값의 근거(334쪽): "Salvador-Blanes et al. [2007] used values between 0.6 × 10⁻⁴ and 8 × 10⁻⁴ yr⁻¹, depending on the size class and the mineralogy, where a single value of 10⁻⁴ yr⁻¹ is used here" / "The values adopted here were selected so that the particle size evolution corresponds to their 'base scenario.'"
- 표 1(335쪽): k1 = 0.0001 yr⁻¹, c1 = −0.5 m⁻¹, c2 = 5. c1과 c2는 출처 칸이 비어 있음.
- 화학적 풍화(336쪽): "Chemical weathering causes direct mass losses of solid soil particles to the soil solution." 점토 생성량은 화학적 풍화로 잃은 질량에 비례(식 7).
- 시간 간격(333쪽 그림 1): 토양 생성 100년, 침식 10년.
- 지질(340쪽): 연구 지역은 "small enough to ensure that the overall climate and geology is similar".
- 지질(345쪽): "Finally, accounting for the geological and climatological variability will be necessary before this model can be taken from a conceptual form to practical application."

## 3. Lorica 코드와의 차이
- Lorica 기본값 Physical_weath_C1 = 0.000000004는 MILESD 표 1의 k1 = 0.0001과 다름. 코드에 근거 없음. 감소 깊이 2 m는 MILESD c1 = −0.5 m⁻¹과 같음.
- MILESD 식 3의 log 밑이 원문에 적혀 있지 않음. Lorica 코드는 log10.

## 4. 판정
- 펠레티어와 충돌 없는 부분: 생성(지수식, 생성 물질은 굵은 입자로 시작), 물리적 풍화(질량 보존), 분배 비율(등급 경계에서 계산).
- 충돌: 화학적 풍화와 점토 생성(흙 질량 손실).
- 모암별 설정값: 두 논문 모두 없음. MILESD는 광물을 다루지 않고 지질 차이를 앞으로 할 일로 남김. Salvador-Blanes는 광물 조성으로 지질을 넣는 틀을 주지만 광물별 부서짐 저항 R0에 출처가 없음.
- 물리적 풍화 상수 k1, c1, c2: 자료에 맞춘 값이 아니라 Salvador-Blanes의 기본 시나리오를 재현하도록 고른 값. Salvador-Blanes의 기본값도 자료에 맞춘 것이 아님.

## 5. Román-Sánchez, Temme, Willgoose, van den Berg, Gura, Vanwalleghem 2021, Geoderma 383: 114753
링크: https://doi.org/10.1016/j.geoderma.2020.114753 (사용자 제공 PDF 전문 대조)

- 자료(3–5쪽, 표 1, 2): 스페인 Sierra Morena 풍화 단면 8개(석영암 2, 편암 3, 편마암 2, 셰일 1), 36개 층의 입도. 고운 입자 경계는 0.0063, 0.063, 0.63, 2 mm(6쪽: "following the World Reference Base"). USDA 경계(0.002, 0.05 mm)와 다름.
- 방법(6쪽): 아래층 입도를 시작값으로 위층 입도를 모의. "Models were run with 1000-time steps between the down and the up-soil layer, which was assumed 10 ka of soil evolution". 모형 12개는 입자가 쪼개지는 모양(몇 조각, 어떤 크기)만 다름(표 3). 부서지는 속도는 맞추지 않음.
- 결과(12쪽): "Each of these four factors are significant determinants of model performance" / "there are also examples where several models perform almost equally well". 표 5에서 대부분 층의 NSE가 여러 모형에서 0.99 안팎으로 비슷함.
- 결론(14쪽): "At a basic level, we can claim that the mechanisms of weathering are a function of lithology." 단 편암은 단면마다 다른 범주(Sch1 fragmentation, Sch2 spallation), 셰일은 층마다 다른 범주.
- 화강암: 없음. 같은 지역 화강암은 Román-Sánchez et al. 2019a, Geoderma 352: 228–240.

## 6. 판정 (5까지 종합)
- Salvador-Blanes 2007 → MILESD 2013 → Lorica 2016 → Román-Sánchez 2021로 이어지는 문헌에 모암별 물리적 풍화 속도나 공급 입도의 수치는 없음.
- Román-Sánchez 2021은 모암에 따라 부서지는 모양이 다르다는 것만 보였고, 속도는 10 ka로 가정함. MILESD 식의 상수로 옮길 수치가 아님.
