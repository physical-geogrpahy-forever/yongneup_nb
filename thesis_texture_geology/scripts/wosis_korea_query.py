"""WoSIS(wosis_latest)에서 한반도 범위 토양 단면과 층위별 모래, 미사, 점토를 받는다.

실행 위치: 사용자 컴퓨터(Claude Science, graphql.isric.org 접속 허용 필요).
막혔던 점과 해결:
- 한 번에 받을 수 있는 수(first)는 100개까지다. 500을 주면 400 Bad Request.
- layers, sandValues, siltValues, clayValues 같은 하위 목록에도 first를 반드시 줘야 한다.
- 단면을 여러 개 묶어 하위 목록까지 받으면 질의 비용 제한에 걸리므로 단면 하나씩 받는다.
"""
import json, sys, urllib.request, urllib.error

EP = "https://graphql.isric.org/wosis/graphql"


def gql(q, v=None):
    req = urllib.request.Request(EP, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=180))
    except urllib.error.HTTPError as e:
        raise RuntimeError(e.read()[:900])
    if "errors" in r:
        raise RuntimeError(r["errors"][:2])
    return r["data"]


Q_PROF = """query($off:Int){ wosisLatestProfiles(first:100, offset:$off, filter:{
 longitude:{greaterThanOrEqualTo:124.0, lessThanOrEqualTo:131.0},
 latitude:{greaterThanOrEqualTo:33.0, lessThanOrEqualTo:43.5}}){
 profileId profileCode datasetCode countryName longitude latitude positionalUncertainty } }"""

Q_LAY = """query($id:Int!){ wosisLatestProfiles(first:1, filter:{profileId:{equalTo:$id}}){ profileId
 layers(first:30){ layerName upperDepth lowerDepth
  sandValues(first:3){valueAvg methodOptions} siltValues(first:3){valueAvg methodOptions}
  clayValues(first:3){valueAvg methodOptions} } } }"""

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "wosis_korea_layers.json"
    prof, off = [], 0
    while True:
        d = gql(Q_PROF, {"off": off})["wosisLatestProfiles"]
        prof += d
        off += 100
        if len(d) < 100:
            break
    kor = [p for p in prof if p["countryName"] and "korea" in p["countryName"].lower()]
    full = []
    for p in kor:
        d = gql(Q_LAY, {"id": p["profileId"]})["wosisLatestProfiles"][0]
        d.update({k: v for k, v in p.items() if k != "profileId"})
        full.append(d)
    json.dump(full, open(out, "w"), ensure_ascii=False)
    print(len(prof), "profiles in range;", len(kor), "Korea")
