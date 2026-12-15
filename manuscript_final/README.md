# 용늪 논문 최종본 (2026-12-15)

대암산 용늪 소유역에 BIOME4와 Pelletier et al.(2013)의 지형발달모형을 결합한 식생-토양-지형발달모형 논문의 최종 원고다. 본문과 부록은 별도 원고로 둔다.

## 구성

| 경로 | 내용 |
|---|---|
| `용늪논문_본문_최종.md` | 본문 원고 전문(Claude Docs "용늪 논문 원고 전문 (수정본)" rev 1277에서 내보냄) |
| `용늪논문_부록_최종.md` | 부록 원고(Claude Docs "용늪 논문 부록 (민감도 분석)" rev 249에서 내보냄) |
| `hwpx/용늪논문_본문_대한지리학회지양식.hwpx` | 본문을 대한지리학회지 원고 양식으로 옮긴 파일 |
| `hwpx/용늪논문_부록_대한지리학회지양식.hwpx` | 부록을 같은 양식으로 옮긴 파일(표지 없음, 부록에서 인용한 문헌만 참고문헌에 수록) |
| `figures/` | 본문 그림 1-10과 부록 그림 1-4(PNG 600 dpi, SVG) |
| `build/build_kgs_hwpx_v2.py` | 본문 md를 hwpx로 만드는 코드 |
| `build/build_kgs_supp_hwpx_v2.py` | 부록 md를 hwpx로 만드는 코드(본문 코드의 함수를 그대로 사용) |
| `build/make_model_diagram.py` | 그림 3(모형 구성)을 PowerPoint 도형으로 다시 그리는 코드 |
| `template/대한지리학회지_원고작성방법_양식.hwpx` | 대한지리학회지 원고 양식 |

## hwpx 다시 만들기

```bash
pip install python-hwpx lxml
cd manuscript_final
python build/build_kgs_hwpx_v2.py 용늪논문_본문_최종.md hwpx/용늪논문_본문_대한지리학회지양식.hwpx
python build/build_kgs_supp_hwpx_v2.py 용늪논문_부록_최종.md 용늪논문_본문_최종.md hwpx/용늪논문_부록_대한지리학회지양식.hwpx
```

부록의 참고문헌은 본문 원고의 참고문헌과 `pb4_chelsa21k/tools/REFERENCES_KGS.txt`에서 부록 본문에 인용된 저자와 연도만 골라 만든다. 위 명령으로 다시 만든 파일의 글자 내용은 저장된 hwpx와 같다(2026-12-15 확인).

## 그림과 자료의 출처

모의 결과는 `pb4_chelsa21k/results/final_fab30_fg_sg250_awc_20261212/`에 있다.

| 그림 | 파일 | 만든 코드 (`pb4_chelsa21k/plots/`) |
|---|---|---|
| 본문 그림 1 | `fig_basin_analysis` | `plot_basin_analysis.py` |
| 본문 그림 2 | `기후` | `plot_manuscript_set.py` |
| 본문 그림 3 | `모델구성` | `manuscript_final/build/make_model_diagram.py` |
| 본문 그림 4 | `fig_soil_texture_triangle` | `plot_fao_soil_texture_triangle.py` |
| 본문 그림 5 | `곡지사면_고도토심` | `plot_landform_soil.py` |
| 본문 그림 6-10 | `고도지도`, `토심지도`, `식생유형비율`, `식생유형지도`, `평균NPP` | `plot_manuscript_set.py` |
| 부록 그림 1, 2, 4 | `곡지사면지도`, `NPP_EEMT_곡지사면`, `EEMT지도` | `plot_appendix_landform.py` |
| 부록 그림 3 | `NPP지도` | `plot_manuscript_set.py` |

곡지와 사면의 NPP, EEMT 시계열은 `landform_soil/npp_eemt_landform.csv`, 토심과 토양 수지는 `landform_soil/` 아래 나머지 CSV에 있다. 곡지와 사면은 동적 지형 모형의 0 ka 지형에서 Pelletier(2010)의 식 20(f = A/A′ < 1.2)으로 구분하였고, 유역 출구 격자는 제외하였다(곡지 64개, 사면 591개).

## 인용 표기

내주와 참고문헌은 대한지리학회 학술지 편집 규정 제10조를 따른다. 여러 문헌을 함께 인용할 때는 국문 문헌, 구문 문헌 순으로 쓰고 각각 출간 연도순으로 쓴다. 같은 해의 문헌은 제1저자 이름순으로 쓴다. 참고문헌은 국문, 중국어, 구문 순으로 나열한다.
