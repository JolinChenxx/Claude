"""Camera branch C2 input (PREREG S-v0 amendment A1): computed liquid geometry -> rim-occlusion table.

    python scripts/spatter_occlusion.py --vof D:/sim_runs/T094/X_L12 --out results/T094/occl_X.csv

Writes the CSV read by src/lipsim/image/run.py `rim_occlusion.spatter_csv`, on the plume-image clock
(t_exp = t_solver - 28 ns):
  t_ns   experiment clock
  h_um   height of the pool-connected liquid sheet above the original face (crown.log H_conn_um)
  w_um   radial half-width of that sheet above the face: the largest r of interface points with 0 < z <= h (facets)
  d_um   0 (the occluder is measured from the original face; no crater-depth add-on, unlike C1)
Declared simplifications for Wednesday: the mask is the existing erase-type shield (it removes native radiance with
z < h and |x| < w, an upper bound on occlusion), and detached liquid pieces are treated as transparent (dilute).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

OFF = 28.0


def facet_points(path: Path):
    if not path.exists():
        return np.zeros((0, 2))
    rows = [ln.split() for ln in path.read_text().splitlines() if ln.strip()]
    return np.array([[float(a), float(b)] for a, b in rows]) if rows else np.zeros((0, 2))   # z, r


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--vof", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    log = np.genfromtxt(a.vof / "crown.log", names=True)
    rows = ["# S-v0 C2 occluder from " + str(a.vof) + " (H_conn, sheet half-width; experiment clock)", "t_ns,h_um,w_um,d_um"]
    for k in range(0, 801, 10):
        pts = facet_points(a.vof / f"facets_{k:04d}.dat")
        h = float(np.interp(k, log["t_ns"], log["H_conn_um"]))
        sel = (pts[:, 0] > 0) & (pts[:, 0] <= h + 1e-9) if len(pts) else np.zeros(0, bool)
        w = float(pts[sel, 1].max()) if sel.any() else 0.0
        rows.append(f"{k - OFF:.1f},{h:.3f},{w:.3f},0")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(rows) + "\n")
    print(f"wrote {a.out} ({len(rows) - 2} rows)")


if __name__ == "__main__":
    main()
