# [실험] 지형발달 계산 컴파일(numba) 버전 (2026-12-15)

> **실험 브랜치다.** 용늪 논문 최종본(`final` 브랜치)의 모델과 결과는 바꾸지 않았다. 논문 수치는 계속 `pb4_chelsa21k/results/final_fab30_fg_sg250_awc_20261212/`의 원래 코드 결과를 쓴다. 이 폴더는 학위논문의 유역 확장을 위해 계산 속도를 높이는 시험 기록이다.

## 목적

용늪 동적 지형 모형에서 시간이 가장 많이 드는 지형발달 계산(`pelletier_geomorph.py`)의 파이썬 반복문을 numba로 컴파일하여, 결과를 한 자리도 바꾸지 않고 실행 시간을 줄인다. 유역은 나누지 않는다.

## 바꾼 것

| 함수 | 원래 | 실험 |
|---|---|---|
| `_priority_flood_fill_to_boundaries` | heapq 우선순위 큐 | numba 이진 힙. 키(고도, 넣은 순번)가 같으므로 꺼내는 순서가 같다 |
| `d8_flow_accumulation_area_multi_boundary` | 격자 반복문 | numba. 이웃 순서와 `>` 비교가 같고, 처리 순서(`np.argsort`)는 numpy로 그대로 구한다 |
| `_mfd_flow_accumulation_area_on_routing_surface` | 격자 반복문, `np.sum(weights)` | numba. 가중치 합은 numpy.sum과 같은 규칙(8개 미만은 차례로, 8개는 짝지어 더하기)으로 구한다. 처리 순서(mergesort)는 numpy로 구한다 |
| `threshold_slope_adjustment`의 하한 포락면 | 블록 단위 numpy 행렬 | numba 병렬(`prange`). 격자마다 독립이고 최솟값이므로 나눠도 값이 같다 |

- `PB4_NUMBA=1`일 때만 켜진다. 없으면 원래 코드가 그대로 돈다.
- BIOME4 OpenMP 스레드는 실행 환경 기본값(2)에서 `BIOME4_OPENMP_THREADS=8`로 늘렸다. 격자별 독립 계산이므로 결과는 같다.
- 파일: `_geomorph_numba.py`(새 파일, `pb4studio/`에 넣는다), `NUMBA_GEOMORPH.diff`(최종 실행용으로 패치한 `pelletier_geomorph.py`에 대한 차이), `compare_state_cubes.py`(결과 비교).

## 적용과 실행

최종 결과 README(`pb4_chelsa21k/results/final_fab30_fg_sg250_awc_20261212/README_KO.md`)대로 패키지를 만들고(세 diff 적용, 초기 토심 교체) 다음을 더한다.

```
cp _geomorph_numba.py <패키지>/pb4studio/
patch <패키지>/pb4studio/pelletier_geomorph.py < NUMBA_GEOMORPH.diff
pip install numba

PB4_NUMBA=1 BIOME4_OPENMP_THREADS=8 NUMBA_NUM_THREADS=8 \
PB4_AWC_PROFILE_NPY=<awc_profile_bilinear.npy> PB4_OUTLET_FIXED_GRADIENT=0.16833 \
  python run_any.py <패키지> ../final_fab30_fg_sg250_20261203/reference_run/run_config_CHELSA21K.json <출력>

python compare_state_cubes.py <출력> <비교할 FINAL_STATE_CUBE.npz>
```

## 시험 결과

환경: Windows WSL 2(Ubuntu 26.04), 논리 프로세서 8개, WSL 메모리 15 GB, Python 3.14, numpy 2.5.5, numba 0.68.1, gfortran 16.2.0(conda-forge).

### 실행 시간 (정적과 동적 모형 함께, 최종 설정)

| 실행 | 모형 계산 | 결과 파일 쓰기 | 합계 |
|---|---|---|---|
| 클라우드, 원래 코드 (최종 결과 README 기록) | | | 18-21분 |
| WSL, 원래 코드 | 438초 (정적 107초, 동적 331초) | 약 120초 | 559초 |
| WSL, 실험 버전 | 98초 | 약 111초 | 213초 |

최대 메모리는 두 실행 모두 약 4.7-4.9 GB였다.

1 kyr(21-20 ka) 동적 모형 프로파일(원래 코드): MFD 10.4초, 임계경사 조정 4.6초, BIOME4 4.5초, 와지 채우기 3.5초, D8 2.6초(전체 27.7초).

### 결과 비교 (`compare_state_cubes.py`, 14개 배열 x 211개 시점)

- **WSL 실험 버전 vs WSL 원래 코드: 14개 배열 모두 비트 단위로 같다.**
- WSL 원래 코드 vs 클라우드 최종 결과: 9개 배열이 마지막 자리 수준에서 다르다. 정적 모형도 21 ka EEMT부터 다르므로(최대 5개 격자) 지형 코드가 아니라 기계 차이로 본다(이 PC는 AVX-512 지원, numpy의 지수와 로그 계산 경로가 달라질 수 있음).
  - 동적 토심: 개별 격자 최대 0.024 m, 유역 평균 최대 0.09 mm 차이
  - 동적 식생유형: 2.5 ka 이후 일부 시점에서 1개 격자
  - 모든 식생유형과 우점 PFT의 출현 여부(1개 격자 이상)는 211개 시점 모두 같다. Park et al.(2021) 비교 기간(3.2-0.5 ka) PFT7 격자 수도 18-21개로 같다.
  - 출현으로 판정하는 Jang, Park 검증은 바뀌지 않을 것으로 보이나, 원래 검증 스크립트로는 아직 확인하지 않았다.

## 확장 전에 남은 문제

- 임계경사 조정의 하한 포락면은 모든 격자 쌍을 비교하므로 계산량이 격자 수의 제곱으로 늘어난다. 수십만 격자에서는 같은 결과를 주는 국지 방식이 필요하다.
- 656개 격자에서도 최대 메모리가 약 4.9 GB다. 시점별 결과 저장 방식을 확인해야 한다.
- 실행 시간의 절반 이상이 이제 결과 파일(그림, 검증표) 쓰기다.
