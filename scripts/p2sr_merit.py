"""P2-SR Stage 1 merit and gate for ONE hydro evaluation (PREREG_v0 §P2-SR, amendment 2026-12-11 18:40).

Usage: python scripts/p2sr_merit.py RUN_DIR [--source NPZ] [--json OUT]
  RUN_DIR  completed hydro run (surftrans_*.txt, source/target_source.npz, optional convergence_check.json)
  --source target_source.npz that drove RUN_DIR (default RUN_DIR/source/target_source.npz)

x = (trans_used, pwall_used) of the input; F(x) = the run's own surftrans feedback projected on the target grid exactly
as target/build.py does (point interpolation, even extension at the axis). d = F(x) - x. All residuals here are
attributed to this hydro run. Prints Phi, the unweighted pwall_rel_l2 (build.py definition), the annulus-time RMS
transmission defect, and copies the same-run energy mismatch from convergence_check.json when present.
No experimental data are read.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from lipsim.batch import read_surftrans  # noqa: E402  (read-only; strict guards: holes / NaN / conflicting duplicates raise)

P_STAR = 337.91e6  # p_sat(0.999 Tc), Pa (registry; PREREG P2-SR)


def ring_area(rg):
    e = np.concatenate([[0.0], 0.5 * (rg[1:] + rg[:-1]), [rg[-1] + 0.5 * (rg[-1] - rg[-2])]])
    return np.pi * np.diff(e ** 2)


def trap_dt(tg):
    """Declared quadrature (P2-SR A2): trapezoid widths on the nodal target grid, half widths at both endpoints."""
    w = np.zeros_like(tg)
    h = np.diff(tg)
    w[:-1] += 0.5 * h
    w[1:] += 0.5 * h
    return w


def _tail(p) -> tuple:
    parts = str(p).replace("\\", "/").rstrip("/").split("/")
    return tuple(parts[-2:])


def check_run(run: Path) -> dict:
    """Run validity (astra 1211-L): solver reached tstop; every rank file has the same analysis history; the radial
    axis has no missing column (uniform spacing); no segmented history."""
    ini = (run / "pluto.ini").read_text(errors="replace").split("\n")
    tstop = float(next(ln.split()[1] for ln in ini if ln.strip().startswith("tstop")))
    bud = np.genfromtxt(run / "budget.csv", delimiter=",", names=True)
    t_end = float(np.atleast_1d(bud[bud.dtype.names[0]])[-1])
    if t_end < tstop * (1 - 1e-6):
        raise ValueError(f"{run}: solver did not reach tstop ({t_end} < {tstop} ns)")
    hist = []
    for f in sorted(run.glob("surftrans_[0-9]*.txt")):
        a = np.loadtxt(f, ndmin=2)
        hist.append(np.unique(a[:, 0]) if a.size else np.array([]))
    if not hist or any(len(h) != len(hist[0]) or not np.array_equal(h, hist[0]) for h in hist):
        raise ValueError(f"{run}: rank feedback files have different analysis histories")
    return {"tstop_ns": tstop, "budget_t_end_ns": t_end, "n_rank_files": len(hist), "n_analysis": len(hist[0])}


def grid_centres_x1(run: Path) -> np.ndarray:
    """Radial cell centres (SI m) from PLUTO's grid.out (code length 1 um): first dimension block of 'i xL xR' rows."""
    rows, n, block = [], None, []
    for ln in (run / "grid.out").read_text(errors="replace").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        parts = ln.split()
        if n is None:
            n = int(parts[0])
            continue
        block.append((float(parts[1]), float(parts[2])))
        if len(block) == n:
            break
    if n is None or len(block) != n:
        raise ValueError(f"{run}: cannot parse grid.out")
    xl, xr = np.array(block).T
    return 0.5 * (xl + xr) * 1e-6


def project(d, key, tg, rg):
    f = RegularGridInterpolator((d["t"], d["r"]), d[key], bounds_error=False, fill_value=np.nan)
    T, R = np.meshgrid(tg, np.maximum(rg, d["r"][0]), indexing="ij")
    return f(np.stack([T, R], -1))


def evaluate(run: Path, source: Path | None = None) -> dict:
    source = source or run / "source" / "target_source.npz"
    x = np.load(source)
    tg, rg = x["t"], x["r"]
    validity = check_run(run)
    fb = read_surftrans(run)   # read-only: nothing in run/ is written
    if fb is None:
        raise FileNotFoundError(f"{run}: no surftrans feedback")
    if "pwall" not in fb:
        raise ValueError(f"{run}: feedback has no pwall column")
    # astra 1211-L / T082: completeness against the run's own radial grid (G0wr is deliberately non-uniform)
    rc = grid_centres_x1(run)
    if len(rc) != len(fb["r"]) or np.max(np.abs(rc - fb["r"])) > 1e-3 * np.min(np.diff(rc)):
        raise ValueError(f"{run}: feedback radii ({len(fb['r'])}) do not match grid.out centres ({len(rc)})")
    if not (np.all((fb["trans"] >= 0) & (fb["trans"] <= 1)) and np.all(fb["pwall"] >= 0)):
        raise ValueError(f"{run}: feedback out of physical bounds (0<=trans<=1, pwall>=0)")
    Ft, Fp = project(fb, "trans", tg, rg), project(fb, "pwall", tg, rg)
    # The coupling map F is the one target/build.py applies: outside the feedback support it uses trans=1, pwall=0.
    # Use the same map here and report how much of the target grid relies on that fill (declared in P2-SR).
    outside = ~(np.isfinite(Ft) & np.isfinite(Fp))
    Ft, Fp = np.where(np.isfinite(Ft), Ft, 1.0), np.where(np.isfinite(Fp), Fp, 0.0)
    xt = np.asarray(x["trans_used"], float)
    xp = np.asarray(x["pwall_used"], float)
    dt_, dp_ = Ft - xt, Fp - xp
    W = trap_dt(tg)[:, None] * ring_area(rg)[None, :]
    W = W / W.sum()
    rms_t = float(np.sqrt((W * dt_ ** 2).sum()))
    rms_p = float(np.sqrt((W * (dp_ / P_STAR) ** 2).sum()))
    out = {"run": str(run), "source": str(source), "validity": validity,
           "Phi": max(rms_t, rms_p), "rms_trans_defect": rms_t, "rms_p_over_pstar": rms_p,
           "pwall_rel_l2": float(np.linalg.norm(dp_) / max(np.linalg.norm(Fp), 1.0)),
           "pwall_max_diff_Pa": float(np.abs(dp_).max()),
           "fill_fraction_annulus_time": float((W * outside).sum()),
           "feedback_t_range_s": [float(fb["t"][0]), float(fb["t"][-1])], "target_t_range_s": [float(tg[0]), float(tg[-1])]}
    out["abs_diff_pct_same_run"] = None
    out["vapour_mass_kg"] = None
    cc = run / "convergence_check.json"
    if cc.exists():
        recs = json.loads(cc.read_text())
        recs = recs if isinstance(recs, list) else [recs]
        match = [r_ for r_ in recs if r_.get("dir") and _tail(r_["dir"]) == _tail(run)]
        if len(match) != 1:
            raise ValueError(f"{run}: convergence_check.json has {len(match)} records for this run")
        out["abs_diff_pct_same_run"] = match[0].get("abs_diff_pct")
        out["vapour_mass_kg"] = match[0].get("total_source_mass_kg")
    out["evidence_missing"] = [k for k in ("abs_diff_pct_same_run", "vapour_mass_kg") if out[k] is None]
    return out


def gate(ev: dict, prev_accepted_mass_kg: float | None) -> dict:
    """The four P2-SR tests for one evaluation (all attributed to this hydro run)."""
    g = {"pwall_rel_l2<0.10": ev["pwall_rel_l2"] < 0.10,
         "rms_trans<0.05": ev["rms_trans_defect"] < 0.05,
         "|energy|<5%": ev.get("abs_diff_pct_same_run") is not None and abs(ev["abs_diff_pct_same_run"]) < 5.0}
    m = ev.get("vapour_mass_kg")
    if prev_accepted_mass_kg is not None and not prev_accepted_mass_kg > 0:
        raise ValueError("previous accepted vapour mass must be positive")
    g["|mass change|<10%"] = (m is not None and prev_accepted_mass_kg is not None
                              and abs(m / prev_accepted_mass_kg - 1.0) < 0.10)
    g["all"] = all(g.values())
    return g


def accept(phi_base: float, phi_trial: float, alpha: float) -> bool:
    """Armijo-type sufficient decrease declared in P2-SR."""
    if not (np.isfinite(phi_base) and np.isfinite(phi_trial)):
        raise ValueError("non-finite merit")
    return phi_trial <= (1.0 - 0.1 * alpha) * phi_base


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("--source", type=Path, default=None)
    ap.add_argument("--json", type=Path, default=None)
    a = ap.parse_args(argv)
    ev = evaluate(a.run, a.source)
    txt = json.dumps(ev, indent=2)
    print(txt)
    if a.json:
        a.json.write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
