"""Time-resolved first-principles 1064 nm laser-energy closure & absorption-deficit audit.

Reconciles independent beam-attenuation integration through saved PLUTO snapshots against solver
`qlas` and cumulative `budget.csv` (`E_inc`, `E_gas_abs`, `E_targ_abs`, `E_esc`), and quantifies
radial spot coverage (`r_opaque`, intensity-weighted optical depth, Cu mass inside beam spot) to
diagnose why T060 absorbs ~44% vs ~28.2% in P1/PE runs. Zero free parameters; diagnostic only.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

from lipsim.image.run import snapshot_fields
from lipsim.io import pluto
from lipsim.tables.build import read_bin


def _read_ini_params(ini_path: Path) -> dict[str, float]:
    out = {}
    for line in ini_path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*([A-Z0-9_]+)\s+([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s*$", line)
        if m:
            out[m.group(1)] = float(m.group(2))
    return out


def _interp_opt(opt_path: Path, field: str):
    ax, f = read_bin(opt_path)
    axes = (ax["log10_rho"], ax["log10_T"], ax["Y_cu"])
    v = f[field]
    lg = bool(np.all(v > 0))
    it = RegularGridInterpolator(axes, np.log10(v) if lg else v, bounds_error=False, fill_value=None)
    lo = [float(a[0]) for a in axes]
    hi = [float(a[-1]) for a in axes]

    def ev(rho, T, Y):
        pts = np.clip(np.stack([np.log10(np.maximum(rho, 1e-30)), np.log10(np.maximum(T, 1.0)), Y], -1), lo, hi)
        r = it(pts)
        return 10.0 ** r if lg else r

    return ev


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--tables", type=Path, default=None, help="Table dir (defaults to <run_dir>/lip_tables)")
    ap.add_argument("--tmax", type=float, default=300.0)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)

    tdir = a.tables if a.tables is not None else (a.run_dir / "lip_tables")
    ini = _read_ini_params(a.run_dir / "pluto.ini")
    E_pulse = ini["E_PULSE"]
    D_beam = ini["D_BEAM"]
    w_beam = 0.5 * D_beam
    fwhm = ini["FWHM"]
    t_peak = ini["T_PEAK"]
    sig_t = fwhm / (2.0 * np.sqrt(np.log(2.0)))  # 1/e half-width of Gaussian power pulse P(t) = P0 exp(-((t-tp)/sig_t)^2)

    g = pluto.read_grid(a.run_dir / "grid.out")
    r_m = g.x1_edges * 1e-6
    z_m = g.x2_edges * 1e-6
    rc_m = 0.5 * (r_m[1:] + r_m[:-1])
    zc_m = 0.5 * (z_m[1:] + z_m[:-1])
    dr_area = np.pi * np.diff(r_m ** 2)
    dz_m = np.diff(z_m)
    dV = dr_area[None, :] * dz_m[:, None]

    alpha_fn = _interp_opt(tdir / "opt.bin", "alpha1064")
    rad_w = (2.0 / (np.pi * w_beam ** 2)) * np.exp(-2.0 * (rc_m / w_beam) ** 2) * dr_area
    # Normalize discrete radial weights to 1.0 inside domain (exact Gaussian truncation)
    rad_w_sum = float(rad_w.sum())

    bud = pd.read_csv(a.run_dir / "budget.csv")
    bt = bud["t_ns"].to_numpy(float)

    rows = []
    for n, t_ns, *_ in pluto.read_index(a.run_dir / "dbl.out"):
        if t_ns > a.tmax + 1e-6:
            break
        t_s = t_ns * 1e-9
        P_inc = (E_pulse / (np.sqrt(np.pi) * sig_t)) * np.exp(-((t_s - t_peak) / sig_t) ** 2)
        s = pluto.read_snapshot(a.run_dir, n, g)
        _, rho, T, Y = snapshot_fields(a.run_dir, n, g, str(tdir))
        T = np.maximum(T, 300.0)
        alpha = alpha_fn(rho, T, Y)
        # Optical depth integrated top-down along each radial column
        dtau = alpha * dz_m[:, None]
        tau_col = dtau.sum(axis=0)
        abs_frac_col = -np.expm1(-tau_col)
        # Weighted by incident beam power per radial ring
        P_ring = P_inc * rad_w
        P_gas_indep = float(np.sum(P_ring * abs_frac_col))
        P_surf_indep = float(np.sum(P_ring * np.exp(-tau_col)))
        qlas = s.vars.get("qlas")
        P_qlas = float(np.sum(qlas * dV)) if qlas is not None else np.nan
        # Spatial diagnostics inside beam spot (r <= w_beam)
        in_spot = rc_m <= w_beam
        f_opaque = float(np.sum(rad_w[tau_col >= 1.0]) / max(rad_w_sum, 1e-300))
        r_opaque_um = float(rc_m[tau_col >= 1.0].max() * 1e6) if np.any(tau_col >= 1.0) else 0.0
        # Axis tau=1 height (from top down)
        tau_cum_ax = np.cumsum(dtau[::-1, 0])
        if tau_cum_ax[-1] >= 1.0:
            j_hit = len(zc_m) - 1 - int(np.searchsorted(tau_cum_ax, 1.0))
            z_tau1_ax_um = float(zc_m[j_hit] * 1e6)
        else:
            z_tau1_ax_um = 0.0
        M_cu_spot = float(np.sum((rho * Y * dV)[:, in_spot]))
        T_max_spot = float(T[:, in_spot].max())
        # Interpolate budget cumulative energies at t_ns
        k_b = int(np.argmin(np.abs(bt - t_ns)))
        rows.append({
            "t_ns": t_ns,
            "P_inc_W": P_inc * rad_w_sum,
            "P_gas_indep_W": P_gas_indep,
            "P_qlas_solver_W": P_qlas,
            "P_surf_indep_W": P_surf_indep,
            "f_abs_indep": P_gas_indep / max(P_inc * rad_w_sum, 1e-300),
            "f_abs_qlas": P_qlas / max(P_inc * rad_w_sum, 1e-300) if np.isfinite(P_qlas) else np.nan,
            "tau_axis": float(tau_col[0]),
            "tau_w_mean": float(np.sum(rad_w * np.minimum(tau_col, 1e3)) / max(rad_w_sum, 1e-300)),
            "f_beam_opaque_tau1": f_opaque,
            "r_opaque_um": r_opaque_um,
            "z_tau1_axis_um": z_tau1_ax_um,
            "M_cu_spot_kg": M_cu_spot,
            "T_max_spot_K": T_max_spot,
            "E_inc_bud_J": float(bud["E_inc"].iloc[k_b]),
            "E_gas_abs_bud_J": float(bud["E_gas_abs"].iloc[k_b]),
            "E_targ_abs_bud_J": float(bud["E_targ_abs"].iloc[k_b]),
            "E_esc_bud_J": float(bud["E_esc"].iloc[k_b]),
        })

    df = pd.DataFrame(rows)
    t_s_arr = df["t_ns"].to_numpy(float) * 1e-9
    # Cumulative integrals of independent and qlas powers
    def _cumtrapz(y):
        out = np.zeros_like(y)
        if len(y) > 1:
            out[1:] = np.cumsum(0.5 * (y[:-1] + y[1:]) * np.diff(t_s_arr))
        return out

    df["E_inc_indep_J"] = _cumtrapz(df["P_inc_W"].to_numpy(float))
    df["E_gas_indep_J"] = _cumtrapz(df["P_gas_indep_W"].to_numpy(float))
    df["E_qlas_int_J"] = _cumtrapz(df["P_qlas_solver_W"].fillna(0.0).to_numpy(float))
    df["E_surf_indep_J"] = _cumtrapz(df["P_surf_indep_W"].to_numpy(float))

    a.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(a.out, index=False, float_format="%.6g")

    last = df.iloc[-1]
    print(f"[laser_audit] {a.run_dir} (to {last['t_ns']:.1f} ns): "
          f"E_inc(indep/bud)={last['E_inc_indep_J']*1e6:.2f}/{last['E_inc_bud_J']*1e6:.2f} uJ | "
          f"E_gas(indep/qlas/bud)={last['E_gas_indep_J']*1e6:.2f}/{last['E_qlas_int_J']*1e6:.2f}/{last['E_gas_abs_bud_J']*1e6:.2f} uJ "
          f"({100*last['E_gas_abs_bud_J']/max(last['E_inc_bud_J'],1e-30):.2f}%) | "
          f"max r_opaque={df['r_opaque_um'].max():.1f} um (w={w_beam*1e6:.1f} um), "
          f"max f_opaque={df['f_beam_opaque_tau1'].max():.3f}")


if __name__ == "__main__":
    main()
