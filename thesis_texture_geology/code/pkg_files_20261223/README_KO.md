# 패키지에 덮어쓸 파일 (2026-12-23 상태)
PB4Studio_v6.6.3_CHELSA21K.zip 을 푼 뒤 이 폴더의 .py 를 pb4studio/ 에 덮어쓰고, embedded_inputs/yongneup_exact20m/soil_depth_20m_exact_m.tif 를
pb4_chelsa21k/results/final_fab30_fg_sg250_20261203/inputs_main/soil_depth_20m_exact_m.tif 로 바꾸면 클라우드에서 쓴 패키지와 같다.
geomorph_kernels.c 와 ckernels.py 도 pb4studio/ 에 둔다(반복문을 컴파일된 코드로 실행, PB4_CKERNEL=0 이면 끔, 컴파일러는 환경변수 CC 또는 gcc).
들어 있는 변경: 용늪 논문 최종 실행의 3개 diff, 토성 기록(PB4_TEXTURE_LEDGER), P0의 EEMT 바로잡기(PB4_P0_EEMT_RT2007), 퇴적 계수 안(PB4_FLUVIAL_G), 모래 운반 제한 안(PB4_FLUVIAL_KAPPA). 스위치를 주지 않으면 모두 꺼짐.
