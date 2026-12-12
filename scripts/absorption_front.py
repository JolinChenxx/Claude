"""E4 absorption-front diagnostic (review_1203; PREREG 1203 'E4'; diagnostic only, nothing enters a run).

    python scripts/absorption_front.py <run_dir> --tables <dir with eos.bin, opt.bin> --out <csv> [--tmax 150] [--rmax-um 10]

For each snapshot with t <= tmax (solver clock, ns), on the near-axis column (r < rmax, volume-weighted), along z:
  - the 1064 nm absorption coefficient alpha (table alpha1064, LTE, the solver's own table) and the electron density ne;
  - the laser optical depth from the top, tau(z) = integral_z^top alpha dz, and the heights z(tau = 0.1, 1, 3);
  - in the shocked-air layer (Y_Cu < 0.5 between the Cu contact and the shock, p > 1.2 p_amb), the maximum alpha and the
    electron density at that point;
  - ne_req: the electron density that would give alpha_req = 1 / L_req (L_req = 50 um, the absorption length that would put
    the front 100-200 um up in 50-80 ns) at the same T, from inverse bremsstrahlung scaling alpha ~ ne^2 (ne_req = ne
    sqrt(alpha_req / alpha)); ratio = ne_req / ne.
Reading (pre-declared): if the minimum ratio over 30-110 ns is <= 10, pre-register a pre-ionisation bracket; otherwise an
absorption-front rise is not reachable by modest pre-ionisation and is reported as excluded at this level.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lipsim.io import pluto  # noqa: E402
from lipsim.tables.build import read_bin  # noqa: E402

L_REQ_UM = 50.0  # num (declared absorption length for a detached front)


def tab(path, name):
    ax, f = read_bin(path)
    axes = (ax["log10_rho"], ax["log10_T"], ax["Y_cu"])
    it = RegularGridInterpolator(axes, np.log10(np.maximum(f[name], 1e-300)), bounds_error=False, fill_value=None)
    lo, hi = [a[0] for a in axes], [a[-1] for a in axes]

    def call(rho, T, Y):
        p = np.stack([np.log10(np.maximum(rho, 1e-30)), np.log10(np.maximum(T, 1.0)), np.clip(Y, 0, 1)], -1)
        return 10.0 ** it(np.clip(p, lo, hi))
    return call


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--tables", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--tmax", type=float, default=150.0)
    ap.add_argument("--rmax-um", type=float, default=10.0)
    a = ap.parse_args(argv)
    alpha, ne_t = tab(a.tables / "opt.bin", "alpha1064"), tab(a.tables / "eos.bin", "ne")
    g = pluto.read_grid(a.run_dir / "grid.out")
    re_, ze = g.x1_edges, g.x2_edges
    nr = max(int(np.searchsorted(re_, a.rmax_um, "right")) - 1, 1)
    w = np.diff(re_[:nr + 1] ** 2)
    zc, dz = g.x2, np.diff(ze) * 1e-6
    rows = []
    for n, t, _, _ in pluto.read_index(a.run_dir / "dbl.out"):
        if t > a.tmax:
            break
        v = pluto.read_snapshot(a.run_dir, n, g).vars
        rho, T, Y, p = (v[k][:, :nr] for k in ("rho", "T", "tr1", "prs"))
        Y = np.clip(Y, 0, 1)
        al = (alpha(rho, T, Y) * w).sum(1) / w.sum()
        ne = (ne_t(rho, T, Y) * w).sum(1) / w.sum()
        Yc, Tc, pc = (Y * w).sum(1) / w.sum(), (T * w).sum(1) / w.sum(), (p * w).sum(1) / w.sum()
        tau = np.cumsum((al * dz)[::-1])[::-1]
        def zt(x):
            k = np.where(tau >= x)[0]
            return float(zc[k.max()]) if k.size else 0.0
        p0 = float(p[-1, -1])
        cu = np.where(Yc >= 0.5)[0]
        ztop = float(zc[cu.max()]) if cu.size else 0.0
        air = (Yc < 0.5) & (pc > 1.2 * p0) & (zc > ztop)
        r = {"t_ns": t, "z_tau0.1_um": zt(0.1), "z_tau1_um": zt(1.0), "z_tau3_um": zt(3.0), "tau_total": float(tau[0]),
             "z_cu_contact_um": ztop}
        if air.any():
            k = np.where(air)[0][np.argmax(al[air])]
            areq = 1.0 / (L_REQ_UM * 1e-6)
            r.update({"air_alpha_max_per_m": float(al[k]), "air_z_um": float(zc[k]), "air_T_K": float(Tc[k]), "air_ne_m3": float(ne[k]),
                      "ne_req_m3": float(ne[k] * np.sqrt(areq / max(al[k], 1e-30))), "ratio_ne_req": float(np.sqrt(areq / max(al[k], 1e-30)))})
        rows.append(r)
    d = pd.DataFrame(rows)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(a.out, index=False, float_format="%.4g")
    win = d[(d.t_ns >= 30) & (d.t_ns <= 110)]
    print(d.to_string(index=False, float_format=lambda x: f"{x:.3g}"))
    if "ratio_ne_req" in win and win.ratio_ne_req.notna().any():
        print(f"min ne_req/ne over 30-110 ns: {win.ratio_ne_req.min():.3g}")


if __name__ == "__main__":
    main()
