"""Camera branch C2 input (PREREG S-v0 amendment A1): computed liquid geometry -> rim-occlusion table.

    python scripts/spatter_occlusion.py --vof D:/sim_runs/T094/X_L12 --out results/T094/occl_X.csv

Writes the CSV read by src/lipsim/image/run.py `rim_occlusion.spatter_csv`, on the plume-image clock
(t_exp = t_solver - 28 ns):
  t_ns   experiment clock
  h_um   height of the pool-connected liquid sheet above the original face (crown.log H_conn_um)
  w_um   radial half-width of that sheet above the face: crown.log R_conn_um (largest r of the pool-connected
         liquid above the face, from the tagged cells; detached pieces excluded; astra 1215-A r2 #4)
  d_um   0 (the occluder is measured from the original face; no crater-depth add-on, unlike C1)
Declared: this is branch **C2-erase**, an illustrative upper-bound mask. The existing shield removes native radiance with
z < h and |x| < w, foreground included, instead of terminating rays at the first opaque liquid. Detached liquid pieces
are treated as transparent (dilute). The physical ray-termination branch is post-Wednesday work.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

OFF = 28.0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--vof", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    log = np.genfromtxt(a.vof / "crown.log", names=True)
    rows = ["# S-v0 C2-erase occluder from " + str(a.vof) + " (H_conn, R_conn; experiment clock)", "t_ns,h_um,w_um,d_um"]
    for k in range(0, 801, 10):
        h = float(np.interp(k, log["t_ns"], log["H_conn_um"]))
        w = float(np.interp(k, log["t_ns"], log["R_conn_um"]))
        rows.append(f"{k - OFF:.1f},{h:.3f},{w:.3f},0")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(rows) + "\n")
    print(f"wrote {a.out} ({len(rows) - 2} rows)")


if __name__ == "__main__":
    main()
