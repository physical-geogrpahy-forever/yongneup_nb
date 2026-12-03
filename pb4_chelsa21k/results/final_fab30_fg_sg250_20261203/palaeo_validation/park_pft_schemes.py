"""Park et al. (2021) 검증의 화분 분류군-PFT 배정 체계 비교: 중국(Ni et al., 2010), 일본(Takahara et al., 2000), 유럽(Prentice et al., 1996).

배정표 출처(원문 대조)
  Ni, J., Yu, G., Harrison, S.P., Prentice, I.C., 2010, Palaeogeogr. Palaeoclimatol. Palaeoecol. 289, 44-61, 표 1(48-51쪽), 표 2(51쪽).
    표 1은 pdftotext와 pdfium 두 방식으로 추출해 76개 행을 대조하였다. 아래 NI_HITS는 Park 분류군 이름이 나오는 행만 옮긴 것이다.
  Takahara, H. et al., 2000, J. Biogeogr. 27, 665-683, 표 3, 표 4(671쪽).
  Prentice, I.C. et al., 1996, Clim. Dyn. 12, 185-194, 표 1(189쪽), 표 3(190쪽).

이름 대응 규칙(세 체계에 같이 적용)
  1) Park 분류군 이름을 '/'로 나눈 각 이름을 배정표의 이름과 정확히 대응시킨다. 학명 이칭만 같은 것으로 본다
     (Poaceae=Gramineae, Asteraceae=Compositae, Brassicaceae=Cruciferae, Lamiaceae=Labiatae, Apiaceae=Umbelliferae).
  2) 배정표에 그 속 이름 자체가 없고 같은 속을 세분한 항목(예: Pinus (Haploxylon), Fraxinus excelsior-type)만 있으면 그 항목을 모두 쓴다.
     다만 미분류 항목(예: Pinus undiff.)이 있으면 그 항목만 쓴다.
     Park의 복합 이름은 배정표의 같은 복합 이름과 같은 것으로 본다(예: Juglans/Pterocarya = Juglans-Pterocarya).
     Takahara의 Quercus subgenus Lepidobalanus, Cyclobalanopsis는 각각 Park의 Quercus (deciduous), (evergreen)으로 본다.
  3) 속 이름을 과 이름 항목으로 대신하지 않는다(예: Morus를 Moraceae로 배정하지 않음). 과 항목에는 다른 생활형의 속이 함께 들어 있기 때문이다.

BIOME4 PFT 그룹 대응
  Ni: 네 성질(생활형, 잎 형태, 생물계절, 생물기후대)이 같은 PFT끼리(원고 방법).
  Takahara, Prentice: BIOME4와 같은 계열의 PFT 이름(wte, ts, ctc, bec, bs, g)으로 대응.
  열대, 극지 PFT와 광엽초본, 사초, 히스 PFT는 대응시키지 않는다(본 검증의 범위). 극지 관목은 'TUS' 그룹으로 따로 계산한다.

사용법: python park_pft_schemes.py <패키지 embedded_data 폴더> [모의 결과 폴더(기본 ../reference_run)] [출력 접미사]
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

E = Path(sys.argv[1])
HERE = Path(__file__).resolve().parent
R = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "reference_run"
SUFFIX = sys.argv[3] if len(sys.argv) > 3 else ""
T = np.round(np.arange(0.5, 3.21, 0.1), 1)
LOCAL = {"Aln", "Api", "San"}   # 습원 국지 분류군(본 검증과 같음)

NI_HITS = {
    'Pinus': ['eu.e.n.t'],
    'Abies': ['bo.e.n.t', 'c-te.e.n.t'],
    'Picea': ['bo.e.n.t', 'c-te.e.n.t'],
    'Tsuga': ['c-te.e.n.t', 'wt.e.n.t'],
    'Cupressaceae': ['eu.e.n.lhs*', 'eu.e.n.t'],
    'Platycarya': ['wt.cd.mb.t'],
    'Ephedra': ['ft.ml.lhs'],
    'Carpinus': ['te-fa.cd.mb.t', 'te-fi.cd.mb.t', 'te.cd.mb.lhs'],
    'Euonymus': ['te-fi.cd.mb.t', 'te.cd.mb.lhs', 'wt.e.mb.lhs', 'wt.e.mb.t'],
    'Acer': ['te-fi.cd.mb.t', 'te-ft.cd.mb.t', 'te.cd.mb.lhs'],
    'Quercus (deciduous)': ['te-fa.cd.mb.t', 'te-fi.cd.mb.t', 'te-ft.cd.mb.t', 'te.cd.mb.lhs'],
    'Quercus (evergreen)': ['wt.e.mb.lhs', 'wt.e.mb.t', 'wt.e.sb.lhs', 'wt.e.sb.t'],
    'Rhododendron/Ericaceae': ['ar.cd.mb.eds', 'ar.cd.mb.pds', 'bo.cd.mb.lhs', 'bo.e.mb.lhs', 'di.sl.lhs', 'te.cd.mb.lhs', 'wt.e.mb.lhs'],
    'Fraxinus/Oleaceae': ['te-di.lv*', 'te-fa.cd.mb.t', 'te-fi.cd.mb.t', 'te-ft.cd.mb.t', 'te.cd.mb.lhs', 'tr-di.lv', 'tr-m.dd.mb.t', 'tr.e.mb.lhs', 'tr.e.mb.t', 'tr.e.sb.t', 'wt.e.mb.lhs', 'wt.e.mb.t', 'wt.e.sb.lhs', 'wt.e.sb.t'],
    'Juglans/Pterocarya': ['te-fi.cd.mb.t', 'wt.cd.mb.t'],
    'Tilia': ['te-fi.cd.mb.t', 'te-ft.cd.mb.t', 'te.cd.mb.lhs'],
    'Castanea': ['te-fi.cd.mb.t'],
    'Ulmus/Zelkova': ['te-fa.cd.mb.t', 'te-fi.cd.mb.t', 'te-ft.cd.mb.t', 'te.cd.mb.lhs', 'tr-m.dd.mb.t', 'tr.e.mb.t', 'wt.cd.mb.lhs', 'wt.cd.mb.t'],
    'Ilex': ['te.cd.mb.lhs', 'wt.e.mb.lhs', 'wt.e.mb.t', 'wt.e.sb.lhs', 'wt.e.sb.t'],
    'Celtis/Aphananthe': ['te-fa.cd.mb.t', 'te-fi.cd.mb.t', 'te.cd.mb.lhs', 'wt.cd.mb.lhs', 'wt.cd.mb.t'],
    'Buxus': [],
    'Vitis': ['te-di.lv*'],
    'Camellia': ['wt.e.mb.lhs', 'wt.e.mb.t'],
    'Fagus': ['te-fi.cd.mb.t'],
    'Betula': ['ar.cd.mb.eds', 'bo.cd.mb.lhs', 'bo.cd.mb.t', 'te-ft.cd.mb.t', 'te.cd.mb.lhs'],
    'Salix': ['ar.cd.mb.eds', 'ar.cd.mb.pds', 'ar.e.mb.eds', 'ar.e.mb.pds', 'bo.cd.mb.lhs', 'bo.cd.mb.t', 'te-fa.cd.mb.t', 'te-fi.cd.mb.t', 'te-ft.cd.mb.t', 'te.cd.mb.lhs'],
    'Corylus': ['te-ft.cd.mb.t', 'te.cd.mb.lhs'],
    'Morus': ['te-fa.cd.mb.t', 'te-fi.cd.mb.t', 'te.cd.mb.lhs', 'wt.cd.mb.lhs', 'wt.cd.mb.t'],
    'Lonicera': ['te-di.lv*', 'te-fi.cd.mb.t', 'te-ft.cd.mb.t', 'te.cd.mb.lhs', 'wt.cd.mb.lhs', 'wt.e.mb.lhs'],
    'Myrica': ['wt.cd.mb.t', 'wt.e.mb.lhs', 'wt.e.mb.t'],
    'Carya': ['te-fi.cd.mb.t', 'wt.cd.mb.t'],
    'Sambucus': ['te-fa.cd.mb.t', 'te-fi.cd.mb.t', 'te.cd.mb.lhs', 'wt.cd.mb.lhs', 'wt.cd.mb.t'],
    'Viburnum': ['ar.cd.mb.lhs', 'bo.cd.mb.lhs', 'te.cd.mb.lhs', 'wt.e.mb.lhs'],
    'Rhamnaceae': ['eu-m.dd.mb.lhs*', 'eu-x.dd.mb.lhs', 'te-di.lv*', 'te-fa.cd.mb.t', 'te.cd.mb.lhs', 'wt.cd.mb.lhs', 'wt.cd.mb.t', 'wt.e.mb.lhs', 'wt.e.mb.t', 'wt.e.sb.lhs', 'wt.e.sb.t'],
    'Rosaceae': ['ar.cd.mb.eds', 'ar.cd.mb.pds', 'ar.e.mb.pds', 'te-di.lv*', 'te-dt.fb', 'te-fa.cd.mb.t', 'te-fi.cd.mb.t', 'te-ft.cd.mb.t', 'te.cd.mb.lhs', 'wt.cd.mb.lhs', 'wt.cd.mb.t'],
    'Rhus': ['te-fa.cd.mb.t', 'te.cd.mb.lhs', 'wt.cd.mb.lhs', 'wt.cd.mb.t'],
    'Artemisia': ['ar.fb', 'eu-m.dd.mb.lhs*', 'eu-x.dd.mb.lhs', 'te-di.fb*', 'te-dt.fb', 'tr-di.fb*', 'wt-di.fb*'],
    'Asteraceae subf Aster.': ['ar.fb', 'eu-m.dd.mb.lhs*', 'eu-x.dd.mb.lhs', 'rcfb', 'te-di.fb*', 'te-di.lv*', 'te-dt.fb', 'tr-di.fb*', 'wt-di.fb*'],
    'Asteraceae subf Cich.': ['ar.fb', 'eu-m.dd.mb.lhs*', 'eu-x.dd.mb.lhs', 'rcfb', 'te-di.fb*', 'te-di.lv*', 'te-dt.fb', 'tr-di.fb*', 'wt-di.fb*'],
    'Brassicaceae': ['ar.fb', 'eu-x.dd.mb.lhs', 'te-di.fb*', 'te-dt.fb', 'tr-di.fb*', 'wt-di.fb*'],
    'Galium/Rubiaceae': ['eu-m.dd.mb.lhs*', 'eu-x.dd.mb.lhs', 'man*', 'te-di.c*', 'te-di.fb*', 'tr-di.c*', 'tr-di.fb*', 'tr-dt.lv', 'tr-m.dd.mb.t', 'tr-x.dd.mb.t', 'tr.e.mb.lhs', 'tr.e.mb.t', 'wt-di.fb*', 'wt.e.mb.lhs', 'wt.e.mb.t'],
    'Lamiaceae': ['ar.fb', 'eu-m.dd.mb.lhs*', 'te-di.fb*', 'te-dt.fb', 'te-fa.cd.mb.t', 'te.cd.mb.lhs', 'tr-di.fb*', 'wt-di.fb*'],
    'Euphorbia': ['eu-m.dd.mb.lhs*', 'eu-x.dd.mb.lhs', 'ssuc', 'te-di.fb*', 'tr-di.fb*', 'wt-di.fb*'],
    'Poaceae (<37 μm)': ['g'],
    'Poaceae (>37, <40 μm)': ['g'],
    'Alnus': ['bo.cd.mb.lhs', 'bo.cd.mb.t', 'te-ft.cd.mb.t', 'te.cd.mb.lhs', 'wt.cd.mb.t'],
    'Amaranthaceae': ['te-di.c*', 'te-di.fb*', 'te-dt.fb', 'tr-di.c*', 'tr-di.fb*', 'wt-di.fb*'],
}

# Takahara et al. (2000) 표 3 (671쪽)
TAKAHARA = {
    "aa": ["Betula", "Pinus subgenus Haploxylon", "Salix"],
    "af": ["Artemisia", "Caryophyllaceae", "Compositae", "Cruciferae", "Gentiana", "Geranium", "Leguminosae", "Liliaceae", "Polygonaceae", "Polygonum undiff.", "Polygonum bistorta-type", "Ranunculaceae", "Rosaceae", "Stellaria", "Thalictrum", "Umbelliferae"],
    "ax": ["Selaginella selaginoides"],
    "bec": ["Abies", "Picea", "Pinus subgenus Haploxylon"],
    "bf": ["Aconitum", "Allium", "Artemisia", "Caryophyllaceae", "Compositae", "Cruciferae", "Epilobium", "Gentiana", "Geranium", "Leguminosae", "Liliaceae", "Polygonaceae", "Polygonum undiff.", "Polygonum bistorta-type", "Ranunculaceae", "Rosaceae", "Rumex", "Sanguisorba", "Scabiosa", "Scheuchzeria", "Stellaria", "Thalictrum", "Umbelliferae"],
    "bs": ["Alnaster", "Alnus", "Betula", "Salix"],
    "bsc": ["Larix"],
    "ctc1": ["Abies", "Pinus subgenus Haploxylon", "Tsuga"],
    "ctc2": ["Abies", "Cryptomeria", "Pinus subgenus Diploxylon", "Sciadopitys", "Tsuga"],
    "ec": ["Cupressaceae-type", "Pinus undiff."],
    "g": ["Gramineae"],
    "h": ["Ericaceae", "Ericales", "Rhododendron"],
    "s": ["Cyperaceae"],
    "tf": ["Aconitum", "Allium", "Artemisia", "Cardamine", "Caryophyllaceae", "Chenopodiaceae", "Chenopodiaceae-Amaranthaceae", "Cichorioideae", "Compositae", "Coptis", "Cruciferae", "Epilobium", "Filipendula", "Gentiana", "Geranium", "Humulus", "Hygrophila", "Impatiens", "Labiatae", "Leguminosae", "Liliaceae", "Lysimachia", "Patrinia", "Plantago", "Polygonaceae", "Polygonum undiff.", "Ranunculaceae", "Reynoutria", "Rosaceae", "Rumex", "Sanguisorba", "Scabiosa", "Stellaria", "Thalictrum", "Umbelliferae", "Urticaceae"],
    "ts": ["Acanthopanax", "Acer", "Alnus", "Betula", "Carpinus", "Carpinus-Ostrya", "Celastraceae", "Clematis", "Cleyera", "Corylus", "Cornus", "Euonymus", "Fraxinus", "Hamamelis", "Juglans-Pterocarya", "Juglandaceae", "Leguminosae", "Moraceae", "Prunus", "Quercus subgenus Lepidobalanus", "Rhus", "Rosaceae", "Salix", "Sorbus", "Symplocos", "Ulmus-Zelkova", "Ulmus", "Viburnum", "Vitis", "Weigela"],
    "ts0": ["Fagus", "Fagus japonica"],
    "ts1": ["Cercidiphyllum", "Fagus", "Fagus crenata", "Myrica", "Phellodendron", "Pterocarya", "Tilia"],
    "ts2": ["Aesculus", "Araliaceae", "Carpinus tschonoskii", "Castanea", "Castanea-Castanopsis", "Ilex", "Parthenocissus"],
    "ts3": ["Alnaster", "Celtis-Aphananthe", "Celtis", "Diospyros", "Elaegnus", "Ilex", "Ligustrum", "Mallotus", "Platycarya", "Rhamnus", "Ulmus-Zelkova", "Zelkova"],
    "wtc": ["Podocarpus"],
    "wte": ["Araliaceae", "Aucuba", "Camellia", "Castanopsis", "Castanea-Castanopsis", "Celastraceae", "Euphorbiaceae", "Ilex", "Illicium", "Ligustrum", "Moraceae", "Myrica", "Quercus subgenus Cyclobalanopsis", "Skimmia", "Symplocos"],
    "wte1": ["Ilex", "Skimmia", "Viscum"],
}
# Prentice et al. (1996) 표 1 (189쪽)
PRENTICE = {
    "bec": ["Abies", "Picea", "Pinus (Haploxylon)"],
    "bs": ["Alnus", "Betula", "Larix", "Populus", "Salix"],
    "ctc": ["Abies"],
    "ctc1": ["Cedrus", "Taxus"],
    "ec": ["Juniperus", "Pinus (Diploxylon)"],
    "ts": ["Acer", "Alnus", "Fraxinus excelsior-type", "Populus", "Quercus (deciduous)", "Salix"],
    "ts1": ["Carpinus", "Corylus", "Fagus", "Frangula", "Tilia", "Ulmus"],
    "ts2": ["Castanea", "Fraxinus ornus", "Juglans", "Ostrya", "Platanus", "Rhamnus", "Vitis"],
    "wte": ["Quercus (evergreen)"],
    "wte1": ["Buxus", "Hedera", "Ilex"],
    "wte2": ["Olea", "Phillyrea", "Pistacia"],
    "sf": ["Artemisia", "Chenopodiaceae"],
    "df": ["Ephedra"],
    "aa": ["Alnus", "Betula", "Salix"],
    "g": ["Poaceae"],
    "s": ["Cyperaceae"],
    "h": ["Ericales"],
}

GROUP = {
    "ni": {"TBD": ["te-ft.cd.mb.t", "te-fa.cd.mb.t", "te-fi.cd.mb.t", "wt.cd.mb.t"], "BDE": ["bo.cd.mb.t", "bo.cd.n.t"],
           "CON": ["bo.e.n.t", "c-te.e.n.t", "te.e.n.t", "wt.e.n.t", "eu.e.n.t"], "TBE": ["wt.e.sb.t", "wt.e.mb.t"], "GRS": ["g"],
           "DWD": ["ft.ml.lhs"], "TUS": ["ar.e.n.lhs", "ar.e.mb.lhs", "ar.cd.mb.lhs", "ar.e.mb.eds", "ar.cd.mb.eds", "ar.e.n.pds", "ar.e.mb.pds", "ar.cd.mb.pds"]},
    "takahara": {"TBD": ["ts", "ts0", "ts1", "ts2", "ts3"], "BDE": ["bs", "bsc"], "CON": ["bec", "ctc1", "ctc2", "ec"],
                 "TBE": ["wte", "wte1"], "GRS": ["g"], "DWD": [], "TUS": ["aa"]},
    "prentice": {"TBD": ["ts", "ts1", "ts2"], "BDE": ["bs"], "CON": ["bec", "ctc", "ctc1", "ec"], "TBE": ["wte", "wte1"],
                 "GRS": ["g"], "DWD": ["df"], "TUS": ["aa"]},
}
NI_DESE_SHRUBS = ["ft.ml.lhs", "dt.sl.lhs", "eu-x.dd.mb.lhs", "cs"]   # Ni 표 2의 Desert(DESE) 관목 PFT
SYN = {"Poaceae (<37 μm)": ["Poaceae", "Gramineae"], "Poaceae (>37, <40 μm)": ["Poaceae", "Gramineae"],
       "Asteraceae subf Aster.": ["Compositae", "Asteraceae"], "Asteraceae subf Cich.": ["Compositae", "Asteraceae", "Cichorioideae"],
       "Brassicaceae": ["Cruciferae", "Brassicaceae"], "Lamiaceae": ["Labiatae", "Lamiaceae"], "Apiaceae": ["Umbelliferae", "Apiaceae"],
       "Quercus (deciduous)": ["Quercus (deciduous)", "Quercus subgenus Lepidobalanus"], "Quercus (evergreen)": ["Quercus (evergreen)", "Quercus subgenus Cyclobalanopsis"],
       "Cupressaceae": ["Cupressaceae", "Cupressaceae-type"], "Humulus type": ["Humulus"], "Rhododendron/Ericaceae": ["Rhododendron", "Ericaceae", "Ericales"]}


def table_pfts(table, park_name):
    """규칙 1-3으로 Park 분류군 이름을 배정표(PFT -> 분류군 목록)의 PFT 목록으로 바꾼다."""
    names = SYN.get(park_name) or park_name.split("/")
    names = list(names) + [park_name.replace("/", "-")]
    all_taxa = {t for v in table.values() for t in v}
    hits = set()
    for n in names:
        if n in all_taxa:
            hits |= {p for p, v in table.items() if n in v}
        elif " " not in n and "-" not in n:   # 규칙 2: 속을 세분한 항목만 있는 경우
            sub = [t for t in all_taxa if t.startswith(n + " ") or t.startswith(n + "-")]
            sub = [t for t in sub if t != park_name.replace("/", "-") and ("type" in t or "(" in t or "subgenus" in t or "undiff" in t or t.split(" ")[1][0].islower())]
            undiff = [t for t in sub if t == n + " undiff." or t == n + " undiff"]
            if undiff:   # 미분류 항목이 있으면 그것만 쓴다(Park의 속 이름은 미분류이므로)
                sub = undiff
            hits |= {p for p, v in table.items() for t in sub if t in v}
    return sorted(hits)


def assignments():
    cnt = pd.read_csv(E / "yongneup_park2021_ync_pollen_counts.csv", encoding="utf-8-sig")
    names = cnt[cnt.park2021_group.isin(["A", "B"])][["taxon_code", "taxon_name", "park2021_group"]].drop_duplicates()
    rows = []
    for _, r in names.iterrows():
        rows.append({"taxon_code": r.taxon_code, "taxon_name": r.taxon_name, "park_group": r.park2021_group,
                     "ni": ";".join(NI_HITS.get(r.taxon_name, NI_HITS.get(r.taxon_name.split(" (")[0], []))),
                     "takahara": ";".join(table_pfts(TAKAHARA, r.taxon_name)),
                     "prentice": ";".join(table_pfts(PRENTICE, r.taxon_name))})
    return cnt, pd.DataFrame(rows)


def groups_of(asg, scheme, group_map):
    out = {g: [] for g in group_map}
    for _, r in asg.iterrows():
        pfts = [p for p in str(r[scheme]).split(";") if p]
        for g, gp in group_map.items():
            if set(pfts) & set(gp):
                out[g].append(r.taxon_code)
    return out


def observed(cnt, G):
    c = cnt[cnt.park2021_group.isin(["A", "B"]) & ~cnt.taxon_code.isin(LOCAL)].copy()
    c["ka"] = c.age_cal_bp / 1000
    rows = []
    for t in T:
        w = c[(c.ka >= t - 0.05) & (c.ka < t + 0.05)]
        s = w["count"].sum()
        rows.append({"ka": t, **{g: 100 * w[w.taxon_code.isin(v)]["count"].sum() / s for g, v in G.items()}})
    return pd.DataFrame(rows).set_index("ka")


def model_cells():
    out = {}
    for m in ("static", "dynamic"):
        d = pd.read_csv(R / f"model_{m}" / "pft_model_cells_per_output_time.csv", encoding="utf-8-sig").set_index("ka_bp")
        out[m] = {"TBD": d["optpft_p04"], "BDE": d["optpft_p07"], "CON": (d["potential_p05"].combine(d["potential_p06"], max)),
                  "TBE": d["optpft_p03"], "GRS": d["optpft_p08"], "DWD": d["optpft_p10"], "TUS": d["optpft_p11"]}
    return out


def score(p, mc, groups):
    res = {}
    for m in ("static", "dynamic"):
        tp = den = 0
        per = {}
        for g in groups:
            o = (p[g] >= 0.5).values
            mo = np.array([mc[m][g].loc[t] >= 1 for t in p.index])
            per[g] = f"{int((o & mo).sum())}/{int(o.sum())}"
            tp += int((o & mo).sum()); den += int(o.sum())
        res[m] = {"TP": tp, "n_obs": den, "recall": tp / den if den else np.nan, **per}
    return res


cnt, asg = assignments()
asg.to_csv(HERE / f"park_pft_schemes_assignment{SUFFIX}.csv", index=False, encoding="utf-8-sig")
mc = model_cells()
BASE = ["TBD", "BDE", "CON", "TBE", "GRS", "DWD"]
cases = []
# 본 검증(원고 현행): Ni 배정, 물푸레나무속/물푸레나무과는 Fraxinus 행만, 회양목속은 Buxaceae 행으로 배정
cur = {"TBD": ["Pla", "Car", "Ace", "QueL", "Fra", "Jug", "Til", "Cas", "Ulm", "Cel", "Fag", "Cor", "Mor", "Carya", "Rhu", "Lon", "Sam", "Ros", "Euo", "Rha", "Myr", "Bet", "Sal"],
       "BDE": ["Bet", "Sal"], "CON": ["Pin", "Abi", "Pic", "Tsu", "Cup"], "TBE": ["QueC", "Ile", "Bux", "Cam", "Euo", "Rha", "Myr"],
       "GRS": ["Poa", "Poa37"], "DWD": ["Eph"]}
cases.append(("Ni et al.(2010), 본 검증", cur, BASE))
G = groups_of(asg, "ni", GROUP["ni"]); cases.append(("Ni et al.(2010), 이름 대응 규칙 적용", G, BASE))
gm = dict(GROUP["ni"]); gm["DWD"] = NI_DESE_SHRUBS
cases.append(("Ni et al.(2010), 이름 대응 규칙 적용, 건조 관목에 Desert 관목 PFT 모두 대응", groups_of(asg, "ni", gm), BASE))
cases.append(("Ni et al.(2010), 이름 대응 규칙 적용, 극지 관목 포함", G, BASE + ["TUS"]))
G = groups_of(asg, "takahara", GROUP["takahara"])
cases.append(("Takahara et al.(2000)", G, [g for g in BASE if g != "DWD"]))
cases.append(("Takahara et al.(2000), 극지 관목 포함", G, [g for g in BASE if g != "DWD"] + ["TUS"]))
G = groups_of(asg, "prentice", GROUP["prentice"])
cases.append(("Prentice et al.(1996)", G, BASE))
cases.append(("Prentice et al.(1996), 극지 관목 포함", G, BASE + ["TUS"]))
rows, members = [], []
for name, G, groups in cases:
    p = observed(cnt, G)
    r = score(p, mc, groups)
    for m in ("static", "dynamic"):
        rows.append({"case": name, "model": m, **r[m],
                     **{f"obs_{g}": f"{p[g].min():.2f}-{p[g].max():.2f}" for g in groups}})
    members.append({"case": name, **{g: ",".join(x for x in G[g] if x not in LOCAL) for g in groups}})
res = pd.DataFrame(rows)
res.round(3).to_csv(HERE / f"park_pft_schemes{SUFFIX}.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(members).to_csv(HERE / f"park_pft_schemes_members{SUFFIX}.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
print(res[["case", "model", "TP", "n_obs", "recall"] + [g for g in BASE + ["TUS"] if g in res]].round(3).to_string(index=False))
