"""부록: 곡지와 사면의 과정별 토심 변화율(풍화에 의한 토양생성, 사면 물질이동, 유수침식).

15-0 ka의 1 kyr 간격 스냅숏 상태(고도, 토심, EEMT, AGB)로 update_pelletier_strict를 0.01 kyr 한 단계 계산하고,
진단값을 m/kyr로 나누어 곡지 기반암 노출 격자, 토양층이 있는 곡지 격자, 사면 격자별로 평균한다.
곡지는 그림 5와 같은 0 ka 구분(Pelletier 2010, 원고 식 20), 유역 출구 제외.

사용법: python soil_budget_landform.py <실행 출력 폴더> <PB4Studio 패키지 폴더>
"""
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "results" / "final_fab30_fg_sg250_awc_20261212" / "landform_soil" / "soil_budget_landform.csv"


def main(run_dir: Path, pkg_dir: Path, dt: float = 0.01) -> None:
    import rasterio
    sys.path.insert(0, str(pkg_dir))
    from pb4studio.pelletier_geomorph import (PelletierStrictConfig, pelletier2010_unit_contributing_area,
                                              update_pelletier_strict)
    from pb4studio.boundary import BoundaryConfig

    pc = json.load(open(run_dir / "run_config_input.json")).get("pelletier", {})
    names = {f.name for f in dataclasses.fields(PelletierStrictConfig)}
    cfg = PelletierStrictConfig(**{k: v for k, v in pc.items() if k in names})

    def rd(t, name):
        lab = ("%g" % t) if t > 1e-9 else "0"
        a = rasterio.open(run_dir / "model_dynamic" / f"snapshot_{lab}ka" / f"{name}.tif").read(1).astype(float)
        a[a < -1e3] = np.nan
        return a

    z21 = rd(21.0, "elevation_m")
    land = np.isfinite(z21)
    outlet = tuple(np.argwhere(land & (z21 == np.nanmin(z21)))[0])
    bc = BoundaryConfig.from_legacy_single_outlet(land.shape, outlet)
    _, _, _, _, valley = pelletier2010_unit_contributing_area(
        cfg, np.nan_to_num(rd(0.0, "elevation_m"), nan=0.0), land, bc, 30.0)
    inner = land.copy()
    inner[outlet] = False
    v, hs = valley & inner, inner & ~valley

    rows = []
    for t in np.round(np.arange(15.0, -0.01, -1.0), 1):
        z = np.nan_to_num(rd(t, "elevation_m"))
        h = np.nan_to_num(rd(t, "soil_depth_m"))
        e = np.nan_to_num(rd(t, "eemt"))
        agb = np.nan_to_num(rd(t, "agb_reich_lai_sapwood"))
        _, _, hn, dg = update_pelletier_strict(cfg, z, z - h, h, land, bc, e, agb, dt, 30.0)
        bed = land & (h <= 1e-6)
        for cls, m in (("valley_bedrock", v & bed), ("valley_soil", v & ~bed), ("hill", hs & ~bed)):
            if m.sum() == 0:
                continue
            rows.append(dict(ka=t, cls=cls, n=int(m.sum()),
                             weathering=dg["bedrock_weathering_m"][m].mean() / dt,
                             production=dg["soil_production_m"][m].mean() / dt,
                             hill=dg["hillslope_dz_m"][m].mean() / dt,
                             fl_reg=dg["fluvial_regolith_erosion_m"][m].mean() / dt,
                             fl_bed=dg["fluvial_bedrock_erosion_m"][m].mean() / dt,
                             dh=(hn - h)[m].mean() / dt))
    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False)
    print(df.groupby("cls")[["n", "weathering", "production", "hill", "fl_reg", "fl_bed", "dh"]].mean().round(4))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
