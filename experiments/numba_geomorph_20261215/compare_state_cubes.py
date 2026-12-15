"""Build a state cube from a PB4Studio output folder and compare it with another.

    python3 compare_state_cubes.py <run_output_dir> <reference_cube.npz> [<save_cube.npz>]

The cube layout is the same as tools/make_state_cube.py of the final results
(14 arrays: static and dynamic land mask, firedays, optpft, soil depth,
vegetation code, NPP and EEMT at 211 snapshots from 21 to 0 ka).
Prints, for each array that differs, the first differing snapshot, the most
cells that differ in one snapshot and the largest absolute difference, and
whether the presence (>= 1 cell) of any vegetation code or dominant PFT
differs at any snapshot.
"""
import os
import sys

import numpy as np
import rasterio

FIELDS = [("firedays_node", "firedays"), ("optpft_node", "optpft"), ("soil_depth_m", "soil_depth_m"),
          ("vegetation_code", "vegetation_code"), ("npp_node", "npp"), ("eemt_node", "eemt")]


def make_cube(run_dir):
    times = np.round(np.arange(21.0, -0.001, -0.1), 1)
    cube = {"times_ka": times}
    for mode, sub in [("static", "model_static"), ("dynamic", "model_dynamic")]:
        arrs = {k: [] for k, _ in FIELDS}
        land = None
        for t in times:
            lab = ("%g" % abs(t)) if abs(t) > 1e-9 else "0"
            d = os.path.join(run_dir, sub, f"snapshot_{lab}ka")
            for k, f in FIELDS:
                with rasterio.open(os.path.join(d, f + ".tif")) as s:
                    a = s.read(1).astype("float32")
                    a[a < -1e3] = np.nan
                    arrs[k].append(a)
            if land is None:
                with rasterio.open(os.path.join(d, "soil_depth_m.tif")) as s:
                    hh = s.read(1)
                land = np.isfinite(hh) & (hh > -1e3)
        cube[f"{mode}__land"] = np.repeat(land[None], len(times), 0)
        for k, v in arrs.items():
            cube[f"{mode}__{k}"] = np.stack(v)
    return cube


def compare(a, b):
    t = a["times_ka"]
    ndiff = 0
    for k in sorted(a):
        if k == "times_ka":
            continue
        x, y = a[k].astype(float), b[k].astype(float)
        diff = ~((x == y) | (np.isnan(x) & np.isnan(y)))
        if not diff.any():
            continue
        ndiff += 1
        per_t = diff.reshape(len(t), -1).sum(1)
        first = int(np.argmax(per_t > 0))
        print(f"{k:28s} first diff {t[first]:5.1f} ka, max cells/snapshot {per_t.max()}, "
              f"max|d| {np.nanmax(np.abs(x - y)):.4g}")
    print(f"{ndiff} of {len(a) - 1} arrays differ")
    for mode in ("static", "dynamic"):
        land = a[f"{mode}__land"][0]
        for var in ("vegetation_code", "optpft_node"):
            x, y = a[f"{mode}__{var}"][:, land], b[f"{mode}__{var}"][:, land]
            codes = set(np.unique(x[np.isfinite(x)])) | set(np.unique(y[np.isfinite(y)]))
            flips = [(int(c), [float(t[i]) for i in np.flatnonzero(((x == c).sum(1) > 0) != ((y == c).sum(1) > 0))])
                     for c in sorted(codes)]
            flips = [f for f in flips if f[1]]
            print(f"{mode} {var}: presence differs for {flips if flips else 'no code at any snapshot'}")


if __name__ == "__main__":
    cube = make_cube(sys.argv[1])
    if len(sys.argv) > 3:
        np.savez_compressed(sys.argv[3], **cube)
    compare(cube, dict(np.load(sys.argv[2])))
