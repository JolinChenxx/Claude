"""Instrumented replay of the production target model: depth-resolved T(r, z, t) and liquid fraction (spatter v0).

Read-only diagnostics, no new physics. The production `lipsim.target.model` (on PYTHONPATH, e.g. the deployed
91561f30 tree) is loaded from its source, and exactly one hook line is inserted just before the per-step flux bookkeeping
(after the P2-PE v2 enthalpy retention). The hook copies T every --snap-ns. Everything else is the production code path. The replay of the
saved input x must reproduce the saved source exactly (q_abs, mdot_bp, mdot_pe: max |diff| == 0), otherwise it aborts.

    PYTHONPATH=<prod>/src python scripts/target_fields_replay.py --case CASE.yaml --x RUN/source/target_source.npz \
        [--F F.npz --mode full] --out fields.npz [--snap-ns 1.0] [--t-end-ns 800]

Output npz: t_snap [s], r [m], zc [m] (cell centres below the surface), dz [m], T [nsnap, nr, nz] (K, float32; the
final state of each step, after the P2-PE v2 retention), melt_indicator [nsnap, nr, nz] (T >= T_m from float64 T),
melt_depth_hist [nt, nr] (production running melt depth), Tm, Ts, mdot_bp, mdot_pe, pwall_applied, trans_applied, t [s].
The exact-reproduction gate compares every archived source array (finite, same shape, max |diff| == 0).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
import types
from pathlib import Path

import numpy as np
import yaml
from scipy.interpolate import RegularGridInterpolator

import lipsim
from lipsim import params as P

HOOK_ANCHOR = "        # book exactly the fluxes used in the last implicit solve"
# astra 1215-A B4: after the P2-PE v2 enthalpy retention (which rewrites T[keep, 0]), i.e. the final state of the step
HOOK_LINE = "        if _snap is not None: _snap(n, T)\n        # book exactly the fluxes used in the last implicit solve"
SIG_ANCHOR = "phase_explosion=False, wall_pressure=None):"
SIG_NEW = "phase_explosion=False, wall_pressure=None, _snap=None):"


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_instrumented():
    spec = importlib.util.find_spec("lipsim.target.model")
    src_path = Path(spec.origin)
    src = src_path.read_text(encoding="utf-8")
    if src.count(HOOK_ANCHOR) != 1 or src.count(SIG_ANCHOR) != 1:
        raise RuntimeError(f"{src_path}: hook anchors not found exactly once (unexpected target model version)")
    mod = types.ModuleType("lipsim.target.model_instrumented")
    mod.__file__ = str(src_path)
    mod.__package__ = "lipsim.target"
    sys.modules[mod.__name__] = mod
    exec(compile(src.replace(SIG_ANCHOR, SIG_NEW).replace(HOOK_ANCHOR, HOOK_LINE), str(src_path), "exec"), mod.__dict__)
    return mod, src_path, sha(src_path)


def grid_fn(tg, rg, field, fill):
    f = RegularGridInterpolator((tg, rg), field, bounds_error=False, fill_value=fill)
    return lambda rr, tt: f(np.stack([np.full_like(rr, tt, dtype=float), rr], -1))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", type=Path, required=True)
    ap.add_argument("--x", type=Path, required=True)
    ap.add_argument("--F", type=Path, default=None)
    ap.add_argument("--F-record", type=Path, default=None, help="stdout JSON of `p2sr_merit.py project` for --F (required in full mode)")
    ap.add_argument("--mode", choices=("x", "full"), default="x")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--snap-ns", type=float, default=1.0)
    ap.add_argument("--t-end-ns", type=float, default=800.0)
    a = ap.parse_args(argv)
    tm, src_path, src_sha = load_instrumented()
    cfg = P.resolve(yaml.safe_load(a.case.read_text(encoding="utf-8")))
    num = cfg["numerics"]
    num["t_end_ns"] = max(float(num["t_end_ns"]), a.t_end_ns)
    las = tm.Laser(cfg["laser"]["energy"], cfg["laser"]["diameter_1e2"], cfg["laser"]["fwhm"], cfg["laser"].get("waveform"))
    pe_cfg = cfg.get("target", {}).get("phase_explosion", False)
    pe = pe_cfg if pe_cfg in ("near_critical", "near_critical_v2") else bool(pe_cfg)
    x = np.load(a.x)
    tg, rg = np.asarray(x["t"], float), np.asarray(x["r"], float)
    r = np.linspace(0.0, num["r_max_over_w"] * las.w, num["rings"])
    if not np.array_equal(r, rg):
        raise ValueError("case ring grid differs from the saved source grid (wrong case or production tree)")
    yt, yp = np.asarray(x["trans_used"], float), np.asarray(x["pwall_used"], float)
    if a.mode == "full":
        if a.F is None:
            raise ValueError("--mode full needs --F (p2sr_merit.py project output)")
        if a.F_record is None or json.loads(a.F_record.read_text()).get("npz_sha256") != sha(a.F):
            raise ValueError("full mode needs --F-record whose npz_sha256 matches --F (astra 1215-A B4)")
        F = np.load(a.F)
        if not (np.array_equal(np.asarray(F["t"], float), tg) and np.array_equal(np.asarray(F["r"], float), rg)):
            raise ValueError("F grid differs from x grid")
        yt, yp = np.clip(np.asarray(F["trans"], float), 0.0, 1.0), np.asarray(F["pwall"], float)
    dt = num["dt_ns"] * 1e-9
    every = max(1, int(round(a.snap_ns * 1e-9 / dt)))
    snaps, tsn = [], []

    melt = []

    def hook(n, T):
        if n % every == 0:
            snaps.append(T.astype(np.float32).copy())
            melt.append(T >= tm_mat.Tm)          # melt indicator from float64 T (not a thermodynamic liquid fraction)
            tsn.append(n * dt)

    mat = tm.Material()
    tm_mat = mat
    o = tm.run(las, mat, r, t_end=num["t_end_ns"] * 1e-9, dt=dt, shielding=grid_fn(tg, rg, yt, 1.0),
               phase_explosion=pe, wall_pressure=grid_fn(tg, rg, yp, 0.0), _snap=hook)
    if not np.array_equal(o["t"], tg):
        raise ValueError("solver time grid differs from the saved source grid")
    keys = ["q_abs", "mdot_bp", "mdot_pe", "mdot", "Ts", "Tv", "rhov", "uv", "A", "I_inc", "q_overcap", "T_pe"]
    missing = [k for k in keys if k not in x.files or k not in o]
    if missing:
        raise RuntimeError(f"archived source / replay output lacks {missing} (astra 1215-A r2 #2: full key set required)")
    for k in keys:
        if o[k].shape != np.asarray(x[k]).shape or not np.isfinite(o[k]).all():
            raise RuntimeError(f"replay output {k}: wrong shape or non-finite values")
    diff = {k: float(np.abs(o[k] - np.asarray(x[k], float)).max()) for k in keys}
    if a.mode == "x" and any(v != 0.0 for v in diff.values()):
        raise RuntimeError(f"instrumented replay does not reproduce the saved source exactly: {diff}")
    dz = np.asarray(o["dz"], float)
    zc = np.cumsum(dz) - 0.5 * dz
    T = np.stack(snaps)
    np.savez_compressed(a.out, t_snap=np.array(tsn), r=r, zc=zc, dz=dz, T=T, melt_indicator=np.stack(melt), Tm=mat.Tm,
                        melt_depth_hist=o["melt_depth_hist"],
                        t=o["t"], Ts=o["Ts"], mdot_bp=o["mdot_bp"], mdot_pe=o["mdot_pe"],
                        pwall_applied=yp, trans_applied=yt)
    print(json.dumps({"mode": a.mode, "model_source": str(src_path), "model_sha256": src_sha,
                      "lipsim": str(Path(lipsim.__file__).resolve()), "x_sha256": sha(a.x), "case_sha256": sha(a.case),
                      "F_sha256": sha(a.F) if a.F else None, "max_abs_diff_vs_x": diff, "n_snap": len(tsn),
                      "out": str(a.out), "out_sha256": sha(a.out)}, indent=1))


if __name__ == "__main__":
    main()
