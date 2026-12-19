"""Near-face energy budget and post-pulse source (review_1202 N1; diagnostic only, nothing enters a run).

    python scripts/nearface_budget.py <run_dir> --tables <dir> --out <csv> [--tmax 300]

Per snapshot up to tmax (ns), for height layers z < 10, 10-50, 50-200 and > 200 um (all radii to 300 um):
  P_las_W     laser power deposited (qlas integrated)          P_rad_W   NEC radiative loss (qrad integrated)
  M_kg, M_Cu_kg   gas and Cu mass                              T_mw_K    mass-weighted temperature
  ne_mean     volume-mean electron density [m^-3]
  For the near-face layer (z < 10 um) also P_bb_W = sigma T_hot^4 x pi r_hot^2 (thick-limit radiative flux of its hot top,
  T_hot = max T on the axis below 10 um, r_hot = radius where T > 1e4 K at z = 5 um) and the ratio P_bb/P_las.
A second file <out>_source.csv lists the cumulative evaporated mass and energy (budget.csv M_src, E_src) and the laser
energy (E_inc, E_gas_abs) at 40/60/80/100/145/200/300/500/800 ns, plus the post-pulse share (t > T_PEAK + 1.5 FWHM).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from lipsim.image import forward as F
from lipsim.io import pluto

LAYERS = ((0.0, 10.0), (10.0, 50.0), (50.0, 200.0), (200.0, 1e9))  # um, diagnostic layers
SIGMA_SB = 5.670374419e-8  # math (Stefan-Boltzmann constant, CODATA)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--tables", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--tmax", type=float, default=300.0)  # ns
    ap.add_argument("--rmax-um", type=float, default=300.0)  # num (diagnostic extent)
    a = ap.parse_args(argv)
    tab = F.Tables(str(a.tables))
    g = pluto.read_grid(a.run_dir / "grid.out")
    re = g.x1_edges * 1e-6  # math (um -> m)
    nr = max(int(np.searchsorted(re, a.rmax_um * 1e-6, "right")) - 1, 1)  # math/num
    rc = 0.5 * (g.x1_edges[1:] + g.x1_edges[:-1])[:nr]
    zc = 0.5 * (g.x2_edges[1:] + g.x2_edges[:-1])
    vol = np.pi * np.diff(re[:nr + 1] ** 2)[None, :] * np.diff(g.x2_edges * 1e-6)[:, None]  # math (m^3)
    rows = []
    for n, t, _, _ in pluto.read_index(a.run_dir / "dbl.out"):
        if t > a.tmax:
            break
        v = pluto.read_snapshot(a.run_dir, n, g).vars
        rho, T, Y = v["rho"][:, :nr], np.maximum(v["T"][:, :nr], 1.0), np.clip(v["tr1"][:, :nr], 0, 1)
        ql, qr = v["qlas"][:, :nr], v["qrad"][:, :nr]
        ne = tab("ne", rho, T, Y)
        row = {"t_ns": t}
        for lo, hi in LAYERS:
            s = (zc >= lo) & (zc < hi)
            V, m = vol[s], (rho * vol)[s]
            key = f"{int(lo)}_{'top' if hi > 1e8 else int(hi)}"
            row[f"P_las_W_{key}"] = float((ql[s] * V).sum())
            row[f"P_rad_W_{key}"] = float((qr[s] * V).sum())
            row[f"M_kg_{key}"] = float(m.sum())
            row[f"M_Cu_kg_{key}"] = float((m * Y[s]).sum())
            row[f"T_mw_K_{key}"] = float((m * T[s]).sum() / m.sum()) if m.sum() > 0 else np.nan
            row[f"ne_mean_{key}"] = float((ne[s] * V).sum() / V.sum())
        low = zc < 10.0
        T_hot = float(T[low, 0].max())
        j5 = int(np.argmin(np.abs(zc - 5.0)))
        hot = np.where(T[j5] > 1.0e4)[0]
        r_hot = float(rc[hot.max()] * 1e-6) if hot.size else 0.0  # math
        row["T_hot_K"], row["r_hot_um"] = T_hot, r_hot * 1e6  # math
        row["P_bb_W"] = SIGMA_SB * T_hot ** 4 * np.pi * r_hot ** 2
        row["P_bb_over_P_las_0_10"] = row["P_bb_W"] / row["P_las_W_0_10"] if row["P_las_W_0_10"] > 0 else np.nan
        rows.append(row)
    d = pd.DataFrame(rows)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(a.out, index=False, float_format="%.5g")
    b = pd.read_csv(a.run_dir / "budget.csv")
    ini = {ln.split()[0]: ln.split()[1] for ln in (a.run_dir / "pluto.ini").read_text().splitlines() if len(ln.split()) >= 2}
    t_end = (float(ini["T_PEAK"]) + 1.5 * float(ini["FWHM"])) * 1e9  # math (s -> ns)
    src = []
    for tt in (40, 60, 80, 100, t_end, 200, 300, 500, 800):  # num (report times, ns)
        r = b.iloc[(b.t_ns - tt).abs().argmin()]
        src.append({"t_ns": float(r.t_ns), "M_src_kg": r.M_src, "E_src_J": r.E_src, "E_inc_J": r.E_inc, "E_gas_abs_J": r.E_gas_abs,
                    "E_rad_J": r.E_rad, "M_recondensed_kg": r.get("M_recondensed", np.nan)})
    s = pd.DataFrame(src)
    # M_src is NET (evaporation minus Hertz-Knudsen recondensation, booked as a negative source); gross = net + recondensed
    s["M_gross_kg"] = s.M_src_kg + s.M_recondensed_kg.fillna(0.0)
    fin = s.iloc[-1]
    pe = s.iloc[(s.t_ns - t_end).abs().argmin()]
    s["post_pulse_share_M"] = (fin.M_gross_kg - pe.M_gross_kg) / fin.M_gross_kg if fin.M_gross_kg > 0 else np.nan
    s["pulse_end_ns"] = t_end
    s.to_csv(a.out.with_name(a.out.stem + "_source.csv"), index=False, float_format="%.5g")
    with pd.option_context("display.width", 250):
        cols = ["t_ns", "P_las_W_0_10", "P_rad_W_0_10", "T_hot_K", "r_hot_um", "P_bb_over_P_las_0_10", "M_Cu_kg_0_10", "M_Cu_kg_10_50", "M_Cu_kg_50_200"]
        print(d[cols].iloc[::max(1, len(d) // 12)].to_string(index=False))
        print(s.to_string(index=False))


if __name__ == "__main__":
    main()
