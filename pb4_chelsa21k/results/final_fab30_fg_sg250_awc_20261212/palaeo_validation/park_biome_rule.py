"""Park et al.(2021) 검증의 모델 쪽 출현 판정을 '격자의 생물군계를 정의하는 PFT'로 바꾸어 다시 계산.
생물군계 정의(Kaplan, 1999; BIOME4 v4.2b2):
  냉온대 혼효림(7): PFT4와 PFT6 중 하나가 우점하고 다른 하나가 생육 -> PFT4, PFT6
  온대 낙엽수림(4): PFT7 우점, PFT4 부우점 -> PFT7, PFT4 / PFT4 우점(PFT6, PFT3 생육 불가) -> PFT4
  그 밖(건조 관목림 21, 무식생 -1): 교목 PFT 없음
그룹: TBD(PFT4), BDE(PFT7), CON(PFT5, 6), TBE(PFT3). 화분은 park_reference_scheme_obs_pct*.csv(0.5%).
모델 출현 기준: 1개 격자, 식생 격자의 1-5%.
사용: python park_biome_rule.py <cells csv(.gz)> <obs_pct csv> <라벨>
"""
import sys
import pandas as pd

cells_p, obs_p, label = sys.argv[1:4]
C = pd.read_csv(cells_p)
C["ka"] = C.ka.round(1)
O = pd.read_csv(obs_p, encoding="utf-8-sig")
O["ka"] = O.ka.round(1)
G = ["TBD", "BDE", "CON", "TBE"]


def counts(cc):
    b, o = cc.biome.values, cc.optpft.values
    mixed = b == 7
    tdf7 = (b == 4) & (o == 7)
    tdf4 = (b == 4) & (o == 4)
    return {"TBD": int((mixed | tdf7 | tdf4).sum()), "BDE": int(tdf7.sum()), "CON": int(mixed.sum()), "TBE": 0}


rows = []
checks = []
for m in sorted(C.model.unique()):
    for t in O.ka:
        cc = C[(C.model == m) & (C.ka == t)]
        if cc.empty:
            continue
        # 점검: PFT7 우점 격자는 모두 온대 낙엽수림인가, 교목 PFT가 우점인데 4, 7 이외 생물군계인 격자가 있는가
        o7_not4 = int(((cc.optpft == 7) & (cc.biome != 4)).sum())
        tree_other = int((cc.optpft.isin([3, 4, 5, 6, 7]) & ~cc.biome.isin([4, 7])).sum())
        k = counts(cc)
        nveg = int((cc.optpft > 0).sum())
        checks.append(dict(model=m, ka=t, o7_not_tdf=o7_not4, tree_dom_other_biome=tree_other, nveg=nveg, **{f"n_{g}": k[g] for g in G}))
        r = O[O.ka == t].iloc[0]
        for thr in ["1개 격자", 1, 2, 3, 4, 5]:
            need = 1 if thr == "1개 격자" else max(1e-9, thr / 100 * nveg)
            for g in G:
                obs = bool(r[g] >= 0.5)
                mod = k[g] >= need and k[g] > 0
                rows.append(dict(model=m, rule=str(thr) if thr == "1개 격자" else f"{thr}%", ka=t, group=g, obs=obs, mod=mod))
D = pd.DataFrame(rows)
S = (D.assign(ok=D.obs == D["mod"]).groupby(["rule", "model"]).ok.agg(["sum", "count"]).reset_index())
S["accuracy"] = (S["sum"] / S["count"]).round(3)
per = (D[D.rule == "1개 격자"].assign(ok=lambda x: x.obs == x["mod"]).groupby(["model", "group"]).ok.sum().unstack())
K = pd.DataFrame(checks)
print(label)
print(S.to_string(index=False))
print(per.to_string())
print("PFT7 우점인데 온대 낙엽수림이 아닌 격자:", int(K.o7_not_tdf.sum()), "/ 교목 PFT 우점인데 4, 7 이외 생물군계:", int(K.tree_dom_other_biome.sum()))
print("CON(혼효림) 격자 최소:", K.groupby("model").n_CON.min().to_dict(), "/ 식생 격자 5%:", (0.05 * K.groupby("model").nveg.max()).round(1).to_dict())
S.to_csv(f"park_biome_rule_{label}.csv", index=False, encoding="utf-8-sig")
K.to_csv(f"park_biome_rule_counts_{label}.csv", index=False, encoding="utf-8-sig")
