"""PREREG S-v0 (A1) spatter-top metrics from raw 1 ns crown.log files (no smoothing).

    python scripts/spatter_metrics.py "X 0.25=results/T094/preview/X_L11/crown.log" "F 0.125=results/T094/cloud_F_L12/crown.log" ...

Definitions (PREREG_v0 S-v0 amendment A1, experiment clock = solver - 28 ns, observable H_any = crown.log H_um):
  rise   OLS slope of H_any over 130-440 ns (m/s); compared with 344 m/s (published) and the OLS slope of the
         digitised Fig. 4e1 points in the same window
  rmse   RMSE of H_any against the digitised points at their times, 90-640 ns (um)
  plat   OLS slope of H_any over 480-640 ns (m/s); band |slope| < 50
  pres   mean H_any over 480-640 ns minus 160 um (um)
Proposed bands (reported only): rise within +-20% of 344 m/s (275.2-412.8), rmse <= 25 um, |plat| < 50 m/s.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

OFF = 28.0
REPO = Path(__file__).resolve().parents[1]


def exp_points():
    rows = [ln.split(",") for ln in (REPO / "data/exp/paper/spatter_top_fig4e1.csv").read_text().splitlines()
            if ln and not ln.startswith("#") and not ln.startswith("t_ns")]
    t, h = np.array([[float(a), float(b)] for a, b in rows]).T
    keep = t <= 640
    return t[keep], h[keep]


def ols(t, h):
    return np.polyfit(t, h, 1)[0] * 1e3          # um/ns -> m/s


def metrics(log):
    L = np.genfromtxt(log, names=True)
    t, H = L["t_ns"] - OFF, L["H_um"]
    te, he = exp_points()
    w = (t >= 130) & (t <= 440)
    rise = ols(t[w], H[w])
    sel = (te >= 90) & (te <= 640) & (te <= t.max())
    rmse = float(np.sqrt(np.mean((np.interp(te[sel], t, H) - he[sel]) ** 2))) if sel.any() else np.nan
    wp = (t >= 480) & (t <= 640)
    plat = ols(t[wp], H[wp]) if wp.sum() > 2 else np.nan
    pres = float(H[wp].mean() - 160.0) if wp.any() else np.nan
    return rise, rmse, plat, pres, t.max()


def main(argv):
    te, he = exp_points()
    w = (te >= 130) & (te <= 440)
    print(f"digitised Fig. 4e1 OLS 130-440 ns: {ols(te[w], he[w]):.1f} m/s (published 344 m/s)")
    print("| run | rise 130-440 (m/s) | RMSE 90-640 (um) | plateau slope 480-640 (m/s) | plateau residual (um) | log end (exp ns) |")
    print("|---|---|---|---|---|---|")
    for item in argv:
        lab, path = item.split("=", 1)
        r, e, p, q, tend = metrics(path)
        print(f"| {lab} | {r:.1f} | {e:.1f} | {p:.1f} | {q:+.1f} | {tend:.0f} |")


if __name__ == "__main__":
    main(sys.argv[1:])
