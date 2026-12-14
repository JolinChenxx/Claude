"""Instrumented replay of the production target model: depth-resolved T(r, z, t) and liquid fraction (spatter v0).

Read-only diagnostics, no new physics. The production `lipsim.target.model` (on PYTHONPATH, e.g. the deployed
91561f30 tree) is loaded from its source, and exactly one hook line is inserted after the per-step temperature
update (`T = Tn`). The hook copies T every --snap-ns. Everything else is the production code path. The replay of the
saved input x must reproduce the saved source exactly (q_abs, mdot_bp, mdot_pe: max |diff| == 0), otherwise it aborts.

    PYTHONPATH=<prod>/src python scripts/target_fields_replay.py --case CASE.yaml --x RUN/source/target_source.npz \
        [--F F.npz --mode full] --out fields.npz [--snap-ns 1.0] [--t-end-ns 800]

Output npz: t_snap [s], r [m], zc [m] (cell centres below the surface), dz [m], T [nsnap, nr, nz] (K, float32),
liquid [nsnap, nr, nz] (T >= T_m, bool), Tm, Ts [nt, nr], mdot_bp, mdot_pe, pwall_applied, trans_applied, t [s].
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

HOOK_ANCHOR = "        T = Tn\n        liq = T >= mat.Tm\n"
HOOK_LINE = "        T = Tn\n        if _snap is not None: _snap(n, T)\n        liq = T >= mat.Tm\n"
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
        F = np.load(a.F)
        if not (np.array_equal(np.asarray(F["t"], float), tg) and np.array_equal(np.asarray(F["r"], float), rg)):
            raise ValueError("F grid differs from x grid")
        yt, yp = np.clip(np.asarray(F["trans"], float), 0.0, 1.0), np.asarray(F["pwall"], float)
    dt = num["dt_ns"] * 1e-9
    every = max(1, int(round(a.snap_ns * 1e-9 / dt)))
    snaps, tsn = [], []

    def hook(n, T):
        if n % every == 0:
            snaps.append(T.astype(np.float32).copy())
            tsn.append(n * dt)

    mat = tm.Material()
    o = tm.run(las, mat, r, t_end=num["t_end_ns"] * 1e-9, dt=dt, shielding=grid_fn(tg, rg, yt, 1.0),
               phase_explosion=pe, wall_pressure=grid_fn(tg, rg, yp, 0.0), _snap=hook)
    if not np.array_equal(o["t"], tg):
        raise ValueError("solver time grid differs from the saved source grid")
    diff = {k: float(np.abs(o[k] - np.asarray(x[k], float)).max()) for k in ("q_abs", "mdot_bp", "mdot_pe")}
    if a.mode == "x" and any(v != 0.0 for v in diff.values()):
        raise RuntimeError(f"instrumented replay does not reproduce the saved source exactly: {diff}")
    dz = np.asarray(o["dz"], float)
    zc = np.cumsum(dz) - 0.5 * dz
    T = np.stack(snaps)
    np.savez_compressed(a.out, t_snap=np.array(tsn), r=r, zc=zc, dz=dz, T=T, liquid=T >= mat.Tm, Tm=mat.Tm,
                        t=o["t"], Ts=o["Ts"], mdot_bp=o["mdot_bp"], mdot_pe=o["mdot_pe"],
                        pwall_applied=yp, trans_applied=yt)
    print(json.dumps({"mode": a.mode, "model_source": str(src_path), "model_sha256": src_sha,
                      "lipsim": str(Path(lipsim.__file__).resolve()), "x_sha256": sha(a.x), "case_sha256": sha(a.case),
                      "F_sha256": sha(a.F) if a.F else None, "max_abs_diff_vs_x": diff, "n_snap": len(tsn),
                      "out": str(a.out), "out_sha256": sha(a.out)}, indent=1))


if __name__ == "__main__":
    main()
