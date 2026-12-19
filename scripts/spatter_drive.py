"""Spatter v0 drive files from a finished plume run (one-way forcing: plume -> melt). Read-only on the run.

    python scripts/spatter_drive.py face  --src RUN/source/target_source.npz --key pwall_used --out drive_x   [--dt-ns 0.25]
    python scripts/spatter_drive.py face  --src F.npz --key pwall --out drive_F                               [--dt-ns 0.25]
    python scripts/spatter_drive.py field --export EXPORT_fields.npz --out drive_B [--zmax-um 240 --rmax-um 120 --dz-um 0.5]

face : wall pressure p_wall(r, t) on the target rings, excess over ambient (P_AMB = 101325 Pa, floored at 0).
       Writes <out>.npz (t [s], r [m], pwall [Pa]: for scripts/spatter_rom.py) and <out>.bin (spatter/crown.c, mode A:
       header nt nz=1 nr t0 dt z0 dz r0 dr, then values, r fastest, r and z in um, t in s).
field: PLUTO gas pressure p(z, r, t) from scripts/export_plume.py (SI arrays [t, z, r]), excess over ambient,
       resampled onto a uniform (z, r) grid and linearly in time onto a uniform axis (--dt-ns; the PLUTO output
       times are adaptive) for crown.c mode B. Solver clock.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

P_AMB = 101325.0


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_bin(path: Path, t, z_um, r_um, vals):
    nt, nz, nr = vals.shape
    hdr = np.array([nt, nz, nr, t[0], (t[-1] - t[0]) / max(nt - 1, 1), z_um[0], (z_um[-1] - z_um[0]) / max(nz - 1, 1) if nz > 1 else 1.0,
                    r_um[0], (r_um[-1] - r_um[0]) / max(nr - 1, 1)], dtype="<f8")
    with open(path, "wb") as f:
        f.write(hdr.tobytes())
        f.write(np.ascontiguousarray(vals, dtype="<f8").tobytes())


def face(a):
    d = np.load(a.src)
    t, r, p = np.asarray(d["t"], float), np.asarray(d["r"], float), np.asarray(d[a.key], float)
    if p.shape != (len(t), len(r)):
        raise ValueError(f"{a.key} shape {p.shape} != (t, r) {(len(t), len(r))}")
    tn = np.arange(t[0], t[-1] + 1e-15, a.dt_ns * 1e-9)
    pe = np.maximum(np.array([np.interp(tn, t, p[:, j]) for j in range(len(r))]).T - P_AMB, 0.0)
    # uniform r for the C reader: the target rings are uniform (np.linspace in build.py); check
    if not np.allclose(np.diff(r), r[1] - r[0], rtol=1e-9, atol=0):
        raise ValueError("ring radii are not uniform")
    out = Path(a.out)
    np.savez_compressed(out.with_suffix(".npz"), t=tn, r=r, pwall=pe)
    write_bin(out.with_suffix(".bin"), tn, np.array([0.0]), r * 1e6, pe[:, None, :])
    J = np.trapezoid(pe, tn, axis=0) if hasattr(np, "trapezoid") else np.trapz(pe, tn, axis=0)
    print(json.dumps({"src": str(a.src), "src_sha256": sha(a.src), "key": a.key, "nt": len(tn), "nr": len(r),
                      "p_max_MPa": float(pe.max() / 1e6), "J_axis_Pa_s": float(J[0]),
                      "npz_sha256": sha(out.with_suffix(".npz")), "bin_sha256": sha(out.with_suffix(".bin"))}, indent=1))


def field(a):
    d = np.load(a.export)
    t = np.asarray(d["t_ns"], float) * 1e-9
    z, r, p = np.asarray(d["z_um"], float), np.asarray(d["r_um"], float), np.asarray(d["p"], float)
    zn = np.arange(0.0, a.zmax_um + 1e-9, a.dz_um)
    rn = np.arange(0.0, a.rmax_um + 1e-9, a.dz_um)
    sp = np.empty((len(t), len(zn), len(rn)))
    for k in range(len(t)):
        tmp = np.array([np.interp(rn, r, p[k, i]) for i in range(len(z))])          # [z, rn]
        sp[k] = np.array([np.interp(zn, z, tmp[:, j]) for j in range(len(rn))]).T  # [zn, rn]
    # PLUTO output times are adaptive (irregular): resample linearly onto a uniform axis for the C reader
    order = np.argsort(t)
    t, sp = t[order], sp[order]
    keep = np.concatenate([[True], np.diff(t) > 0])
    t, sp = t[keep], sp[keep]
    tu = np.arange(t[0], t[-1] + 1e-15, a.dt_ns * 1e-9)
    k = np.clip(np.searchsorted(t, tu) - 1, 0, len(t) - 2)
    w = ((tu - t[k]) / (t[k + 1] - t[k]))[:, None, None]
    vals = np.maximum((1 - w) * sp[k] + w * sp[k + 1] - P_AMB, 0.0)
    t = tu
    write_bin(Path(a.out).with_suffix(".bin"), t, zn, rn, vals)
    print(json.dumps({"export": str(a.export), "export_sha256": sha(a.export), "nt": len(t), "nz": len(zn), "nr": len(rn),
                      "p_max_MPa": float(vals.max() / 1e6), "bin_sha256": sha(Path(a.out).with_suffix(".bin"))}, indent=1))


def gas(a):
    """Mode-C gas table from the T100 it15 pressure window: excess over ambient (floored at 0, as in field mode) on a
    uniform (t, z_P, r) grid in the PLUTO frame. astra 1216-E B1: the it15 ring wall (v1x3b: R <= r < R + max(D, 0.5),
    z_P < D, crown height 0; verified on the T100 snapshots) is masked on the NATIVE grid at each native time first.
    Space and time interpolation is then normalised over valid native samples only (p*valid and valid interpolated
    separately). Destination nodes inside the wall at the destination time are NaN. Nodes outside the native coverage
    (r > r_max, z > z_max) are NaN, never extended. r below the first native centre uses the axis symmetry (nearest
    value) and z below the first centre uses the floor value; both are declared."""
    d = np.load(a.window)
    t, z, r, p = np.asarray(d["t"], float), np.asarray(d["z"], float), np.asarray(d["r"], float), np.asarray(d["p"], float)
    cr = np.loadtxt(a.crater)
    if cr.ndim != 2 or len(cr) < 2 or not np.all(np.diff(cr[:, 0]) > 0):
        raise ValueError("crater table must have >= 2 rows with increasing time")

    def wall(tt, zz, rr):
        D = float(np.interp(tt, cr[:, 0], cr[:, 1])); R = float(np.interp(tt, cr[:, 0], cr[:, 2]))
        if D <= 0 or R <= 0:
            return np.zeros((len(zz), len(rr)), bool)
        ring = (rr >= R) & (rr < R + max(D, a.dr_wall_um))
        return (zz[:, None] < D) & ring[None, :]

    zn = np.arange(0.0, a.zmax_um + 1e-9, a.dz_um); rn = np.arange(0.0, a.rmax_um + 1e-9, a.dz_um)
    tu = np.arange(t[0], t[-1] + 1e-9, a.dt_ns)
    out = np.empty((len(tu), len(zn), len(rn)))
    k = np.clip(np.searchsorted(t, tu, side="right") - 1, 0, len(t) - 2)

    def to_grid(f2d):
        tmp = np.array([np.interp(rn, r, f2d[i]) for i in range(len(z))])
        return np.array([np.interp(zn, z, tmp[:, j]) for j in range(len(rn))]).T

    for q, tt in enumerate(tu):
        acc = np.zeros((len(zn), len(rn))); wsum = np.zeros_like(acc)
        w = (tt - t[k[q]]) / (t[k[q] + 1] - t[k[q]])
        for kk, wt in ((k[q], 1 - w), (k[q] + 1, w)):
            if wt <= 0:
                continue
            v = (~wall(t[kk], z, r)).astype(float)
            acc += wt * to_grid(np.maximum(p[kk] - P_AMB, 0.0) * v)
            wsum += wt * to_grid(v)
        with np.errstate(invalid="ignore", divide="ignore"):
            sl = np.where(wsum > 1e-9, acc / wsum, np.nan)
        sl[wall(tt, zn, rn)] = np.nan
        sl[zn > z.max(), :] = np.nan; sl[:, rn > r.max()] = np.nan
        out[q] = sl
    write_bin(Path(a.out).with_suffix(".bin"), tu * 1e-9, zn, rn, out)
    print(json.dumps({"window": str(a.window), "window_sha256": sha(a.window), "crater_sha256": sha(a.crater),
                      "nt": len(tu), "nz": len(zn), "nr": len(rn), "dz_um": a.dz_um, "dt_ns": a.dt_ns,
                      "nan_frac": float(np.isnan(out).mean()), "p_max_MPa": float(np.nanmax(out) / 1e6),
                      "bin_sha256": sha(Path(a.out).with_suffix(".bin"))}, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    f = sp.add_parser("face")
    f.add_argument("--src", required=True)
    f.add_argument("--key", required=True)
    f.add_argument("--out", required=True)
    f.add_argument("--dt-ns", type=float, default=0.25)
    g = sp.add_parser("field")
    g.add_argument("--export", required=True)
    g.add_argument("--out", required=True)
    g.add_argument("--zmax-um", type=float, default=240.0)
    g.add_argument("--rmax-um", type=float, default=120.0)
    g.add_argument("--dz-um", type=float, default=0.5)
    g.add_argument("--dt-ns", type=float, default=1.0)
    h = sp.add_parser("gas")
    h.add_argument("--window", required=True, help="results/T100/it15_p_window.npz")
    h.add_argument("--crater", required=True, help="results/T078/it15_setup/lip_tables/crater.txt")
    h.add_argument("--out", required=True)
    h.add_argument("--zmax-um", type=float, default=398.0)
    h.add_argument("--rmax-um", type=float, default=197.5)
    h.add_argument("--dz-um", type=float, default=0.5)
    h.add_argument("--dt-ns", type=float, default=2.5)
    h.add_argument("--dr-wall-um", type=float, default=0.5, help="PLUTO radial cell near the rim (v1x4 minimum width)")
    a = ap.parse_args(argv)
    {"face": face, "field": field, "gas": gas}[a.cmd](a)


if __name__ == "__main__":
    main()
