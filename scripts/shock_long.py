"""Long-time shock: front position, speed, Mach number and overpressure from t = 0 to the far field (PREREG 2026-11-30
'long-time shock', T054). Diagnostic only; nothing here enters a run.

    python scripts/shock_long.py --fine <run_dir> --far <run_dir> [--far <run_dir> ...] --tables <dir> --out <dir>

For every snapshot, along the axis (first radial column, z direction) and along the face (first row, r direction):
  R_um     front = outermost cell with p > p_amb (1 + eps), eps = 0.002 (declared; p_amb = far corner)
  R12_um   the same with p > 1.2 p_amb (the shock_track.py criterion, for continuity with T048 / Fig. 3d)
  dp       peak overpressure max(p / p_amb - 1) over [0.7 R, R] (the blast-wave front)
  v_ms     dR/dt from a local linear fit over 5 consecutive snapshots of the same run [m/s]
  M_v      v / c0, c0 the isentropic sound speed of the ambient gas from the EOS table (finite differences)
  M_rh     Mach number from the Rankine-Hugoniot pressure jump with gamma_eff = rho c0^2 / p_amb
Rows before t0_offset_shock (plume-clock zero) are dropped: no shock exists yet.
Summary: the first time (solver clock and plume clock = solver - t0_offset_shock) at which M_v and M_rh fall below
1.5/1.2/1.1/1.05/1.02 and dp below 0.5/0.2/0.1/0.05/0.02/0.01, plus the speed at early times and its maximum.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from lipsim import params as P
from lipsim.io import pluto
from lipsim.tables.build import read_bin

EPS = 0.002  # num (front criterion, declared PREREG T054)
M_LEVELS = (1.5, 1.2, 1.1, 1.05, 1.02)  # num (reporting levels)
DP_LEVELS = (0.5, 0.2, 0.1, 0.05, 0.02, 0.01)  # num (reporting levels)
NFIT = 5  # num (snapshots per local fit)


def rays(run_dir):
    """Yield (t_ns, z_c, p_axis, r_c, p_face) per snapshot; reads only the pressure plane (memory-mapped)."""
    g = pluto.read_grid(run_dir / "grid.out")
    n1, n2 = len(g.x1), len(g.x2)
    zc = 0.5 * (g.x2_edges[1:] + g.x2_edges[:-1])
    rc = 0.5 * (g.x1_edges[1:] + g.x1_edges[:-1])
    for n, t, endian, names in pluto.read_index(run_dir / "dbl.out"):
        f = run_dir / f"data.{n:04d}.dbl"
        if not f.exists():
            continue
        mm = np.memmap(f, dtype="<f8" if endian.startswith("little") else ">f8", mode="r")
        k = names.index("prs")
        p = mm[k * n1 * n2:(k + 1) * n1 * n2].reshape(n2, n1)
        yield t, zc, np.array(p[:, 0]), rc, np.array(p[0, :])
        del mm


def front(x, p, pa):
    hi = np.where(p > pa * (1 + EPS))[0]
    h12 = np.where(p > 1.2 * pa)[0]  # num (shock_track criterion)
    R = float(x[hi.max()]) if hi.size else np.nan
    R12 = float(x[h12.max()]) if h12.size else np.nan
    if np.isfinite(R):
        w = (x >= 0.7 * R) & (x <= R)  # num (front window)
        dp = float(p[w].max() / pa - 1)
    else:
        dp = np.nan
    return R, R12, dp


def c0_from_table(tables, rho0, T0):
    ax, f = read_bin(tables / "eos.bin")
    from scipy.interpolate import RegularGridInterpolator as RGI
    axes = (ax["log10_rho"], ax["log10_T"], ax["Y_cu"])
    ip = {k: RGI(axes, np.log10(f[k])) for k in ("p", "e")}

    def q(k, rho, T):
        return 10.0 ** float(ip[k]([np.log10(rho), np.log10(T), 0.0])[0])
    h = 1e-3  # num (relative finite-difference step)
    dpdr = (q("p", rho0 * (1 + h), T0) - q("p", rho0 * (1 - h), T0)) / (2 * h * rho0)
    dpdT = (q("p", rho0, T0 * (1 + h)) - q("p", rho0, T0 * (1 - h))) / (2 * h * T0)
    dedT = (q("e", rho0, T0 * (1 + h)) - q("e", rho0, T0 * (1 - h))) / (2 * h * T0)
    c2 = dpdr + T0 * dpdT ** 2 / (rho0 ** 2 * dedT)
    return float(np.sqrt(c2)), q("p", rho0, T0)


def speed(t, R):
    v = np.full_like(R, np.nan)
    h = NFIT // 2
    for i in range(len(t)):
        a, b = max(0, i - h), min(len(t), i + h + 1)
        ok = np.isfinite(R[a:b])
        if ok.sum() >= 3:
            v[i] = np.polyfit(t[a:b][ok], R[a:b][ok], 1)[0] * 1e3  # math (um/ns -> m/s)
    return v


def first_below(t, y, lev):
    ok = np.isfinite(y)
    t, y = t[ok], y[ok]
    above = np.where(y >= lev)[0]
    if not above.size:
        return np.nan
    i = above.max()
    if i + 1 >= len(y):
        return np.nan  # never fell below within the record
    return float(np.interp(lev, [y[i + 1], y[i]], [t[i + 1], t[i]]))


def plot(d, c0, off, out, exp_csv):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    runs = [r for r in d.run.unique() if r != "fine"]
    col = {"fine": "#2a6fdb", runs[0] if runs else "FF": "#d9480f"}
    for k, r in enumerate(runs[1:]):
        col[r] = ["#7b3fbf", "#2b8a3e"][k % 2]
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6), constrained_layout=True)
    for (run, ray), q in d.groupby(["run", "ray"], sort=False):
        ls = "-" if ray == "axis" else "--"
        lab = f"{run}, {'axis (z)' if ray == 'axis' else 'face (r)'}"
        t = q.t_ns.values * 1e-3  # math (ns -> us)
        ax[0].plot(t, q.R_um.values * 1e-3, ls, color=col[run], lw=1.6, label=lab)
        ax[1].plot(t, q.v_ms.values, ls, color=col[run], lw=1.6, label=lab)
        ax[2].plot(t, q.dp.values, ls, color=col[run], lw=1.6, label=lab)
    if exp_csv is not None and exp_csv.exists():
        e = pd.read_csv(exp_csv, comment="#")
        e = e[e.fluence == "high"]
        ax[0].plot((e.t_ns + off) * 1e-3, e.R_um * 1e-3, "o", ms=4, color="#444", mfc="none", label="exp. Fig. 3d (+28 ns)")
    ax[1].axhline(c0, color="#666", lw=1, ls=":")
    ax[1].annotate(f"c0 = {c0:.0f} m/s", (0.02, c0 * 1.08), xycoords=("axes fraction", "data"), color="#444")
    ax[2].axhline(0.01, color="#666", lw=1, ls=":")
    for a_, yl, tt in ((ax[0], "front position R [mm]", "Shock front"), (ax[1], "front speed [m/s]", "Front speed"),
                       (ax[2], "peak overpressure dp/p0", "Overpressure at the front")):
        a_.set_xscale("log"); a_.set_yscale("log"); a_.set_xlabel("t [us] (solver clock; plume clock = t - 0.028 us)")
        a_.set_ylabel(yl); a_.set_title(tt); a_.grid(True, which="both", color="#e6e6e6", lw=0.6)
    ax[0].legend(fontsize=8, frameon=False)
    fig.savefig(out, dpi=150)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--fine", type=Path, required=True)
    ap.add_argument("--far", type=Path, action="append", default=[])
    ap.add_argument("--labels", default=None, help="comma list for the far runs (default: dir names)")
    ap.add_argument("--tables", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    off = float(P.get("t0_offset_shock"))
    labels = a.labels.split(",") if a.labels else [d.parent.name if d.name.startswith("it") else d.name for d in a.far]
    a.out.mkdir(parents=True, exist_ok=True)
    rows = []
    pa = None
    for tag, d in [("fine", a.fine)] + list(zip(labels, a.far)):
        for t, zc, pz, rc, pr in rays(d):
            if pa is None:
                pa = float(pz[-1])
            for ray, x, p in (("axis", zc, pz), ("face", rc, pr)):
                R, R12, dp = front(x, p, pa)
                rows.append({"run": tag, "ray": ray, "t_ns": t, "R_um": R, "R12_um": R12, "dp": dp})
    d = pd.DataFrame(rows)
    d = d[d.t_ns >= off].copy()  # before the plume-clock zero there is no shock yet (the criterion picks up face compression)
    # ambient sound speed from the table at the fine run's undisturbed state
    s = pluto.read_snapshot(a.fine, pluto.read_index(a.fine / "dbl.out")[0][0])
    rho0, T0 = float(s.vars["rho"][-1, -1]), float(s.vars["T"][-1, -1])
    c0, p_tab = c0_from_table(a.tables, rho0, T0)
    g_eff = rho0 * c0 ** 2 / (pa * 1e6)  # math (code pressure 1e6 Pa)
    out = []
    for (run, ray), q in d.groupby(["run", "ray"], sort=False):
        q = q.sort_values("t_ns").copy()
        q["v_ms"] = speed(q.t_ns.values, q.R_um.values)
        q["v12_ms"] = speed(q.t_ns.values, q.R12_um.values)
        q["M_v"] = q.v_ms / c0
        q["M_rh"] = np.sqrt(1 + (g_eff + 1) / (2 * g_eff) * np.maximum(q.dp, 0))
        out.append(q)
    d = pd.concat(out)
    d["t_plume_ns"] = d.t_ns - off
    d.to_csv(a.out / "shock_long.csv", index=False, float_format="%.6g")
    lines = [f"# Long-time shock summary (T054)", "", f"c0 = {c0:.1f} m/s (EOS table, rho0 = {rho0:.4g} kg/m^3, T0 = {T0:.1f} K); "
             f"gamma_eff = {g_eff:.4f}; eps = {EPS}; plume clock = solver - {off:g} ns", ""]
    for run in d.run.unique():
        if run == "fine":
            continue
        for ray in ("axis", "face"):
            q = pd.concat([d[(d.run == "fine") & (d.ray == ray)], d[(d.run == run) & (d.ray == ray)]]).sort_values("t_ns")
            q = q[~((q.run == "fine") & (q.t_ns >= d[d.run == run].t_ns.min()))]
            t = q.t_ns.values
            lines.append(f"## fine + {run}, {ray}")
            early = q[q.run == "fine"]
            vmax = early.v12_ms.max()
            lines.append(f"- max front speed (thr 1.2, fine run): {vmax:.0f} m/s at t = {early.t_ns.values[np.nanargmax(early.v12_ms.values)]:.1f} ns (solver)")
            for tt in (30, 40, 50, 60, 80, 100, 150, 200, 300, 500, 800, 1000, 2000, 3000, 5000, 10000, 20000, 40000, 80000):  # num (report times)
                if tt > q.t_ns.max() + 1:
                    break
                r = q.iloc[(q.t_ns - tt).abs().argmin()]
                lines.append(f"  - t = {r.t_ns:.1f} ns: R = {r.R12_um:.1f} um, v = {r.v12_ms:.0f} m/s (thr 1.2); v_eps = {r.v_ms:.0f} m/s, dp = {r.dp:.3g}")
            for lev in M_LEVELS:
                lines.append(f"- M_v < {lev}: t = {first_below(t, q.M_v.values, lev):.0f} ns;  M_rh < {lev}: t = {first_below(t, q.M_rh.values, lev):.0f} ns")
            for lev in DP_LEVELS:
                tb = first_below(t, q.dp.values, lev)
                rb = float(np.interp(tb, t, q.R_um.values)) if np.isfinite(tb) else np.nan
                lines.append(f"- dp < {lev}: t = {tb:.0f} ns (R = {rb:.0f} um)")
            lines.append("")
    (a.out / "shock_long_summary.md").write_text("\n".join(lines))
    from lipsim.batch import REPO
    plot(d, c0, off, a.out / "shock_long.png", REPO / "data/exp/curves/fig3d_shock.csv")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
