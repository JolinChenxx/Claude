"""Why does the laser stay at the wall? Axial laser optics of a run during the pulse (diagnostic; PREREG 2026-11-29 'absorption front').

    python scripts/absorption_front.py <run_dir> --tables <dir> --out <csv> [--tmax 120] [--radii 0,5,10]

Per snapshot up to tmax (ns) and per radius (um), from the opt table alpha1064(rho, T, Y) (LTE, what the solver uses):
  tau_tot          optical depth of the whole column above the face (top of domain -> face)
  z_tau1_um        height where the optical depth counted from the top reaches 1 (absorption front)
  tau_above20      optical depth of the column above z = 20 um (what the laser crosses before the dense layer)
  tau_cu_above20 / tau_air_above20   the same, split by Y > 0.5 (Cu vapour) / Y <= 0.5 (air or mixture)
  zfront_um        top of the hot region (T > 10 kK) on this column
  T_mid, ne_mid, rho_mid, Y_mid    plasma state halfway between 20 um and zfront (the 'upper plume')
  alpha_mid        alpha1064 there [1/m]; L_mid = zfront - 20 um [m]
  alpha_need       1 / L_mid: absorption coefficient the upper plume would need for tau ~ 1 over its own length
Diagnostic only; nothing here enters a run.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

from lipsim.image.run import snapshot_fields
from lipsim.io import pluto
from lipsim.tables.build import read_bin


def table(path, name):
    ax, f = read_bin(path)
    axes = (ax["log10_rho"], ax["log10_T"], ax["Y_cu"])
    it = RegularGridInterpolator(axes, np.log10(np.maximum(f[name], 1e-300)), bounds_error=False, fill_value=None)  # num (log floor)
    lo, hi = [a[0] for a in axes], [a[-1] for a in axes]

    def call(rho, T, Y):
        p = np.stack([np.log10(np.maximum(rho, 1e-30)), np.log10(np.maximum(T, 1.0)), Y], -1)  # num (guards)
        return 10.0 ** it(np.clip(p, lo, hi))
    return call


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--tables", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--tmax", type=float, default=120.0)  # ns
    ap.add_argument("--radii", default="0,5,10")  # um
    a = ap.parse_args(argv)
    alpha = table(a.tables / "opt.bin", "alpha1064")
    ne_t = table(a.tables / "eos.bin", "ne")
    g = pluto.read_grid(a.run_dir / "grid.out")
    rc = 0.5 * (g.x1_edges[1:] + g.x1_edges[:-1])
    ze = g.x2_edges
    zc = 0.5 * (ze[1:] + ze[:-1])
    dz = np.diff(ze) * 1e-6  # math (um -> m)
    cols = [int(np.argmin(np.abs(rc - float(r)))) for r in a.radii.split(",")]
    rows = []
    for n, t, _, _ in pluto.read_index(a.run_dir / "dbl.out"):
        if t > a.tmax:
            break
        _, rho, T, Y = snapshot_fields(a.run_dir, n, g)
        for j in cols:
            r_, T_, Y_ = rho[:, j], T[:, j], np.clip(Y[:, j], 0, 1)
            al = alpha(r_, T_, Y_)
            dtau = al * dz
            tau_top = np.cumsum(dtau[::-1])[::-1]  # optical depth from the top down to (and including) each cell
            row = {"t_ns": t, "r_um": float(rc[j]), "tau_tot": float(tau_top[0])}
            row["z_tau1_um"] = float(zc[np.where(tau_top >= 1.0)[0].max()]) if (tau_top >= 1.0).any() else np.nan
            up = zc >= 20.0  # num (diagnostic height above the dense layer)
            row["tau_above20"] = float(dtau[up].sum())
            row["tau_cu_above20"] = float(dtau[up & (Y_ > 0.5)].sum())
            row["tau_air_above20"] = float(dtau[up & (Y_ <= 0.5)].sum())
            hot = np.where(T_ > 1.0e4)[0]
            zf = float(zc[hot.max()]) if hot.size else 0.0
            row["zfront_um"] = zf
            if zf > 25.0:  # num
                k = int(np.argmin(np.abs(zc - 0.5 * (20.0 + zf))))
                row.update(T_mid=float(T_[k]), rho_mid=float(r_[k]), Y_mid=float(Y_[k]),
                           ne_mid=float(ne_t(r_[k:k + 1], T_[k:k + 1], Y_[k:k + 1])[0]), alpha_mid=float(al[k]),
                           L_mid_m=(zf - 20.0) * 1e-6, alpha_need=1.0 / ((zf - 20.0) * 1e-6))  # math
            rows.append(row)
    d = pd.DataFrame(rows)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(a.out, index=False, float_format="%.5g")
    with pd.option_context("display.width", 220):
        print(d[d.r_um == d.r_um.min()].iloc[::max(1, len(d) // (15 * len(cols)))].to_string(index=False))


if __name__ == "__main__":
    main()
