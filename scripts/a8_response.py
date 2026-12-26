"""P2-SR A8 target-response diagnostics (PREREG_v0 A8; astra 1212-A). Target model only: no hydro, no experiment.

Run with the PRODUCTION target source on PYTHONPATH (v1x9: the src tree the run's source was built with). The script
imports `lipsim` from PYTHONPATH and never from this repository's src/, so the target model is the production one.

  python scripts/a8_response.py --case CASE.yaml --x RUN/source/target_source.npz --F F.npz --mode MODE --out OUT.npz
      [--t-end-ns 800] [--split-ns 30]

  --x     the run's saved input/output source (t, r, trans_used, pwall_used, q_abs, mdot_bp, mdot_pe, ...)
  --F     the run's projected feedback F(x) on the same (t, r) grid (`p2sr_merit.py project RUN --out F.npz`)
  MODE    x       re-solve at the saved input x (harness check: must reproduce the saved q_abs, mdot_bp, mdot_pe)
          full    solve at y = F(x), unrelaxed (A8 same-run response)
          latep   solve at (x_trans, p) with p = x_pwall for t < split and F_pwall for t >= split
                  (late-pressure materiality counterfactual)

Prints JSON with D_qabs, D_M (A8 definitions), the ring-impulse ratio of the applied pressure against x, PE kinetic
and mass totals, and crater depth / radius at the end; writes the solved fields to --out.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import yaml
from scipy.interpolate import RegularGridInterpolator

import lipsim                            # production tree from PYTHONPATH
from lipsim import params as P
from lipsim.target import model as tm


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def canon(p) -> str:
    s = str(p).replace("\\", "/").rstrip("/")
    return s.lower() if len(s) > 1 and s[1] == ":" else s


def grid_fn(tg, rg, field, fill):
    f = RegularGridInterpolator((tg, rg), field, bounds_error=False, fill_value=fill)
    return lambda rr, tt: f(np.stack([np.full_like(rr, tt), rr], -1))  # noqa: E731


def debit_weights(t):
    """Target right-endpoint time debits: row n carries (t[n-1], t[n]]; row 0 carries nothing."""
    w = np.zeros(len(t))
    w[1:] = np.diff(t)
    return w


def trap(t):
    h = np.diff(t)
    w = np.zeros(len(t))
    w[:-1] += 0.5 * h
    w[1:] += 0.5 * h
    return w


def ratio(num, den):
    if den == 0.0:
        return 0.0 if num == 0.0 else float("inf")
    return float(num / den)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", type=Path, required=True)
    ap.add_argument("--x", type=Path, required=True)
    ap.add_argument("--F", type=Path, required=True)
    ap.add_argument("--F-record", type=Path, required=True, help="stdout JSON of `p2sr_merit.py project` for this F")
    ap.add_argument("--harness", type=Path, default=None, help="mode-x output JSON (required for full / latep)")
    ap.add_argument("--mode", choices=("x", "full", "latep"), required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--t-end-ns", type=float, default=800.0)
    ap.add_argument("--split-ns", type=float, default=30.0)
    a = ap.parse_args(argv)

    cfg = P.resolve(yaml.safe_load(a.case.read_text(encoding="utf-8")))
    num = cfg["numerics"]
    num["t_end_ns"] = max(float(num["t_end_ns"]), a.t_end_ns)
    las = tm.Laser(cfg["laser"]["energy"], cfg["laser"]["diameter_1e2"], cfg["laser"]["fwhm"], cfg["laser"].get("waveform"))
    pe_cfg = cfg.get("target", {}).get("phase_explosion", False)
    pe = pe_cfg if pe_cfg in ("near_critical", "near_critical_v2") else bool(pe_cfg)
    if not cfg.get("target", {}).get("back_pressure", False):
        raise ValueError("case has no back pressure: wall pressure would not enter the target")

    # 1212-D: bind F to its projection record and to the run that owns x; bind the target tree and case
    rec = json.loads(a.F_record.read_text())
    if rec.get("npz_sha256") != sha(a.F):
        raise ValueError("F does not match its projection record (npz_sha256)")
    run_dir = a.x.resolve().parent.parent if a.x.resolve().parent.name == "source" else a.x.resolve().parent
    if canon(rec.get("run", "")) != canon(run_dir):
        raise ValueError(f"projection record belongs to {rec.get('run')}, not to the run owning x ({run_dir})")
    ident = {"x_sha256": sha(a.x), "F_sha256": sha(a.F), "case_sha256": sha(a.case),
             "lipsim_module": str(Path(lipsim.__file__).resolve()), "parent_digest": rec.get("digest")}
    if a.mode != "x":
        if a.harness is None:
            raise ValueError("modes full / latep need --harness (the mode-x output JSON for the same x, F, case, tree)")
        h = json.loads(a.harness.read_text())
        if h.get("mode") != "x" or h.get("identity") != ident:
            raise ValueError("harness was produced for a different x / F / case / target tree")
        if any(v != 0.0 for v in h["max_abs_diff"].values()):
            raise ValueError("harness did not reproduce the saved source exactly")
    x = np.load(a.x)
    F = np.load(a.F)
    tg, rg = np.asarray(x["t"], float), np.asarray(x["r"], float)
    if not (np.array_equal(np.asarray(F["t"], float), tg) and np.array_equal(np.asarray(F["r"], float), rg)):
        raise ValueError("F grid differs from x grid")
    r = np.linspace(0.0, num["r_max_over_w"] * las.w, num["rings"])
    if not np.array_equal(r, rg):
        raise ValueError("case ring grid differs from the saved source grid (wrong case or production tree)")
    xt, xp = np.asarray(x["trans_used"], float), np.asarray(x["pwall_used"], float)
    Ft, Fp = np.asarray(F["trans"], float), np.asarray(F["pwall"], float)
    if a.mode == "x":
        yt, yp = xt, xp
    elif a.mode == "full":
        yt, yp = Ft, Fp
    else:
        late = (tg >= a.split_ns * 1e-9)[:, None]
        yt, yp = xt, np.where(late, Fp, xp)
    if not (np.isfinite(yt).all() and np.isfinite(yp).all() and (yp >= 0).all()
            and ((yt >= -1e-12) & (yt <= 1 + 1e-12)).all()):
        raise ValueError("applied fields not finite / in bounds")
    yt = np.clip(yt, 0.0, 1.0)   # round-off only (|excess| <= 1e-12); the target model clips transmission to [0, 1] anyway

    o = tm.run(las, tm.Material(), r, t_end=num["t_end_ns"] * 1e-9, dt=num["dt_ns"] * 1e-9,
               shielding=grid_fn(tg, rg, yt, 1.0), phase_explosion=pe, wall_pressure=grid_fn(tg, rg, yp, 0.0))
    if not np.array_equal(o["t"], tg):
        raise ValueError("solver time grid differs from the saved source grid")
    if pe == "near_critical_v2" and not ("Mpe_cum" in o and "Kpe_cum" in o):
        raise ValueError("target tree lacks the PE v2 cumulative outputs (not the production tree)")
    for k in ("q_abs", "mdot_bp", "mdot_pe"):
        if o[k].shape != np.asarray(x[k]).shape or not np.isfinite(o[k]).all():
            raise ValueError(f"solver output {k} has the wrong shape or non-finite values")

    A = tm.ring_area(r)
    Wd = debit_weights(tg)[:, None] * A[None, :]
    base = {k: np.asarray(x[k], float) for k in ("q_abs", "mdot_bp", "mdot_pe")}
    D_q = ratio((Wd * np.abs(o["q_abs"] - base["q_abs"])).sum(), (Wd * np.abs(base["q_abs"])).sum())
    D_M = ratio((Wd * (np.abs(o["mdot_bp"] - base["mdot_bp"]) + np.abs(o["mdot_pe"] - base["mdot_pe"]))).sum(),
                (Wd * (np.abs(base["mdot_bp"]) + np.abs(base["mdot_pe"]))).sum())
    h = trap(tg)
    J_y, J_x = (h[:, None] * yp).sum(0), (h[:, None] * xp).sum(0)
    imp = ratio((A * np.abs(J_y - J_x)).sum(), (A * np.abs(J_y)).sum())
    E = {k: float((v * A).sum()) for k, v in o["E_area"].items()}
    E_mass = {k: E.pop(k) for k in ("mass", "pe_mass") if k in E}
    res = {"mode": a.mode, "identity": ident, "D_qabs": D_q, "D_M": D_M, "ring_impulse_ratio_applied_vs_x": imp,
           "ring_impulse_applied_Pa_s": J_y.tolist(), "ring_impulse_x_Pa_s": J_x.tolist(), "E_kg": E_mass,
           "max_abs_diff": {k: float(np.abs(o[k] - base[k]).max()) for k in base},
           "E_J": E, "melt_depth_axis_end_m": float(o["melt_depth_hist"][-1][0]),
           "melt_radius_end_m": float(r[o["melt_depth_hist"][-1] > 0].max()) if (o["melt_depth_hist"][-1] > 0).any() else 0.0}
    if "Kpe_cum" in o:
        res["Kpe_total_J"] = float((o["Kpe_cum"][-1] * A).sum())
        res["Mpe_total_kg"] = float((o["Mpe_cum"][-1] * A).sum())
    np.savez_compressed(a.out, t=tg, r=rg, trans_applied=yt, pwall_applied=yp,
                        **{k: o[k] for k in ("q_abs", "mdot_bp", "mdot_pe", "mdot", "Ts", "melt_depth_hist")})
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
