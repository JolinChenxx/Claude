"""Export the gas fields of a finished PLUTO run for the molten-Cu spatter project (read-only; nothing is rerun).

    python scripts/export_plume.py <run_dir> --out <dir> [--t0 0] [--t1 800] [--rmax-um 200] [--zmax-um 400]
                                    [--subset 300 700] [--tables <dir with eos.bin, opt.bin>]

Writes into <dir>:
  <name>_fields.npz          every original output frame with t0 <= t <= t1 (solver clock, actual time stamps)
  <name>_fields_300_700.npz  the same fields for the --subset window only (smaller fallback)
  <name>.zip                 the npz files + grid.out, dbl.out, pluto.ini, budget.csv, droplets.csv,
                             source/target_source.npz, source/source_meta.json, surface_transmission.npz,
                             lip_tables/eos.bin, lip_tables/opt.bin (whichever exist) + MANIFEST.json
  MANIFEST.json              keys, units, formulas, crop, coverage, SHA-256 of every file and of the zip

Crop: the cells whose lower edge lies below rmax (from the axis) and zmax (from the target face), plus one more cell
in each direction. The original cell edges are kept (no interpolation).

Arrays are [time, z, r], float64, SI units:
  rho  [kg/m^3] = rho_code * 1           (UNIT_DENSITY 1e-3 g/cm^3 = 1 kg/m^3)
  vr   [m/s]    = vx1_code * 1e3         (UNIT_VELOCITY 1e5 cm/s = 1 km/s)
  vz   [m/s]    = vx2_code * 1e3
  p    [Pa]     = prs_code * 1e6         (code pressure unit rho_u v_u^2 = 1 MPa)
  T    [K]      = uservar T as written by the solver: the temperature from the table EOS inversion
                  T(rho, p, Y) made in the source step (lip_glue.c T_cell). Not recomputed here.
  Y_cu [-]      = clip(tr1, 0, 1)        (gas-phase Cu mass fraction; tr1 is the passive tracer rho*Y / rho)
  tr1_raw [-]   = tr1 unclipped (for exactness; rounding can put it slightly outside [0, 1])
  T_valid [t]   = True where every exported T is finite and > 0 (the initial frame is written before the first
                  source step and may carry no temperature)
Coordinates: r_edges_um, z_edges_um (cell edges), r_um, z_um (cell centres), t_ns, nfile (PLUTO output number).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lipsim.io import pluto  # noqa: E402

EXTRA = ("grid.out", "dbl.out", "pluto.ini", "budget.csv", "droplets.csv", "source/target_source.npz",
         "source/source_meta.json", "surface_transmission.npz")
UNITS = {"rho": "kg/m^3", "vr": "m/s", "vz": "m/s", "p": "Pa", "T": "K", "Y_cu": "1", "tr1_raw": "1",
         "T_valid": "bool[t]", "t_ns": "ns (solver clock)", "nfile": "PLUTO output number", "r_edges_um": "um",
         "z_edges_um": "um", "r_um": "um", "z_um": "um"}
SCALE = {"rho": 1.0, "vx1": 1.0e3, "vx2": 1.0e3, "prs": 1.0e6}  # math (code -> SI, definitions.h units)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def crop_n(edges: np.ndarray, top: float) -> int:
    n = int(np.searchsorted(edges[:-1], top, side="left"))  # cells with lower edge < top
    return min(n + 1, len(edges) - 1)                          # one more cell


def collect(run: Path, g, frames, nr, nz):
    out = {k: [] for k in ("rho", "vr", "vz", "p", "T", "Y_cu", "tr1_raw")}
    for n in frames:
        v = pluto.read_snapshot(run, n, g).vars
        out["rho"].append(v["rho"][:nz, :nr] * SCALE["rho"])
        out["vr"].append(v["vx1"][:nz, :nr] * SCALE["vx1"])
        out["vz"].append(v["vx2"][:nz, :nr] * SCALE["vx2"])
        out["p"].append(v["prs"][:nz, :nr] * SCALE["prs"])
        out["T"].append(v["T"][:nz, :nr] if "T" in v else np.full((nz, nr), np.nan))
        out["tr1_raw"].append(v["tr1"][:nz, :nr])
        out["Y_cu"].append(np.clip(v["tr1"][:nz, :nr], 0.0, 1.0))
    a = {k: np.ascontiguousarray(np.stack(x)) for k, x in out.items()}
    a["T_valid"] = np.array([bool(np.all(np.isfinite(T)) and np.all(T > 0.0)) for T in a["T"]])
    return a


def write_npz(path, a, t, nf, g, nr, nz):
    np.savez_compressed(path, **a, t_ns=np.asarray(t), nfile=np.asarray(nf, dtype=np.int32),
                        r_edges_um=g.x1_edges[:nr + 1], z_edges_um=g.x2_edges[:nz + 1], r_um=g.x1[:nr], z_um=g.x2[:nz])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--name", default="T055_high_u_G0wr_it2")
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--t1", type=float, default=800.0)
    ap.add_argument("--rmax-um", type=float, default=200.0)
    ap.add_argument("--zmax-um", type=float, default=400.0)
    ap.add_argument("--subset", type=float, nargs=2, default=(300.0, 700.0))
    ap.add_argument("--tables", type=Path, default=None, help="dir with eos.bin/opt.bin (default <run>/lip_tables)")
    a = ap.parse_args(argv)
    run, o = a.run_dir, a.out
    o.mkdir(parents=True, exist_ok=True)
    g = pluto.read_grid(run / "grid.out")
    nr, nz = crop_n(g.x1_edges, a.rmax_um), crop_n(g.x2_edges, a.zmax_um)
    idx = [(n, t) for n, t, _, names in pluto.read_index(run / "dbl.out") if a.t0 - 1e-6 <= t <= a.t1 + 1e-6]
    if not idx:
        raise SystemExit("no output frame in the requested window")
    frames, times = [n for n, _ in idx], [t for _, t in idx]
    arr = collect(run, g, frames, nr, nz)
    main_npz = o / f"{a.name}_fields.npz"
    write_npz(main_npz, arr, times, frames, g, nr, nz)
    lo, hi = a.subset
    sel = [k for k, t in enumerate(times) if lo - 1e-6 <= t <= hi + 1e-6]
    sub_npz = o / f"{a.name}_fields_{int(lo)}_{int(hi)}.npz"
    write_npz(sub_npz, {k: v[sel] for k, v in arr.items()}, [times[k] for k in sel], [frames[k] for k in sel], g, nr, nz)
    tables = a.tables or run / "lip_tables"
    files = {main_npz.name: main_npz, sub_npz.name: sub_npz}
    missing = []
    for rel in EXTRA:
        p = run / rel
        (files.__setitem__(rel, p) if p.exists() else missing.append(rel))
    for nm in ("eos.bin", "opt.bin"):
        p = tables / nm
        (files.__setitem__(f"lip_tables/{nm}", p) if p.exists() else missing.append(f"lip_tables/{nm}"))
    dt = np.diff(times)
    man = {
        "source_run": str(run), "description": __doc__.split("\n\n")[0],
        "array_order": "[time, z, r]", "dtype": "float64", "units": UNITS,
        "conversions": {"rho": "rho_code * 1", "vr": "vx1_code * 1e3", "vz": "vx2_code * 1e3", "p": "prs_code * 1e6",
                        "T": "solver uservar T (EOS inversion T(rho, p, Y)), unchanged", "Y_cu": "clip(tr1, 0, 1)"},
        "crop": {"rmax_um_requested": a.rmax_um, "zmax_um_requested": a.zmax_um, "n_r": nr, "n_z": nz,
                 "r_extent_um": [float(g.x1_edges[0]), float(g.x1_edges[nr])],
                 "z_extent_um": [float(g.x2_edges[0]), float(g.x2_edges[nz])],
                 "full_grid_cells": [len(g.x1), len(g.x2)]},
        "coverage": {"frames": len(times), "t_first_ns": times[0], "t_last_ns": times[-1],
                     "dt_ns_min_max": [float(dt.min()), float(dt.max())] if dt.size else None,
                     "subset": {"file": sub_npz.name, "frames": len(sel),
                                "t_first_ns": times[sel[0]] if sel else None, "t_last_ns": times[sel[-1]] if sel else None},
                     "T_invalid_frames_ns": [times[k] for k in np.where(~arr["T_valid"])[0]]},
        "files_missing": missing,
        "sha256": {k: sha(p) for k, p in files.items()},
        "bytes": {k: p.stat().st_size for k, p in files.items()},
    }
    (o / "MANIFEST.json").write_text(json.dumps(man, indent=1, ensure_ascii=False))
    zpath = o / f"{a.name}.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as z:
        for k, p in files.items():
            z.write(p, k)
        z.write(o / "MANIFEST.json", "MANIFEST.json")
    man["zip"] = {"file": zpath.name, "sha256": sha(zpath), "bytes": zpath.stat().st_size}
    (o / "MANIFEST.json").write_text(json.dumps(man, indent=1, ensure_ascii=False))
    print(json.dumps({"zip": man["zip"], "crop": man["crop"], "coverage": man["coverage"], "missing": missing}, indent=1))


if __name__ == "__main__":
    main()
