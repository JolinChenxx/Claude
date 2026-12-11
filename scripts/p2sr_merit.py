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


def _canon(p) -> str:
    return str(p).replace("\\", "/").rstrip("/").lower()


def check_run(run: Path, record: dict | None) -> dict:
    """Run validity (astra 1211-L r2): recorded solver exit 0; finite budget history ending at tstop; rank files
    numbered 0..N-1 with identical analysis histories equal to the budget analysis times (seconds); radial coverage
    checked separately against grid.out."""
    if record is None or record.get("returncode") != 0:
        raise ValueError(f"{run}: no matching convergence record with returncode 0")
    ini = (run / "pluto.ini").read_text(errors="replace").split("\n")
    tstop = float(next(ln.split()[1] for ln in ini if ln.strip().startswith("tstop")))
    bud = np.genfromtxt(run / "budget.csv", delimiter=",", names=True)
    if bud.dtype.names[0] != "t_ns":
        raise ValueError(f"{run}: budget.csv first column is {bud.dtype.names[0]!r}, expected t_ns")
    tb = np.atleast_1d(bud["t_ns"]).astype(float)
    if not np.all(np.isfinite(tb)) or abs(tb[-1] - tstop) > 1e-6 * tstop:
        raise ValueError(f"{run}: budget history not finite or does not end at tstop ({tb[-1]} vs {tstop} ns)")
    files = sorted(f for f in run.glob("surftrans_[0-9]*.txt") if f.stem.split("_", 1)[1].isdigit())
    ids = [int(f.stem.split("_", 1)[1]) for f in files]
    if ids != list(range(len(ids))) or not ids:
        raise ValueError(f"{run}: rank feedback files are not 0..N-1 ({ids[:5]}...)")
    hist = [np.unique(np.loadtxt(f, ndmin=2)[:, 0]) for f in files]
    if any(len(h) != len(hist[0]) or not np.array_equal(h, hist[0]) for h in hist):
        raise ValueError(f"{run}: rank feedback files have different analysis histories")
    # every budget analysis time at or after the first feedback time must appear in the feedback (print precision)
    tf = hist[0]
    need = tb[tb * 1e-9 >= tf[0] * (1 - 1e-6)] * 1e-9
    j = np.clip(np.searchsorted(tf, need), 0, len(tf) - 1)
    jm = np.clip(j - 1, 0, len(tf) - 1)
    near = np.minimum(np.abs(tf[j] - need), np.abs(tf[jm] - need))
    if np.any(near > 1e-6 * np.maximum(need, 1e-12)):
        raise ValueError(f"{run}: {int((near > 1e-6 * np.maximum(need, 1e-12)).sum())} budget analysis times missing from feedback")
    return {"tstop_ns": tstop, "budget_t_end_ns": float(tb[-1]), "n_rank_files": len(files), "n_analysis": len(tf)}


def ledger(run: Path) -> dict:
    """Named conservation checks (PREREG P2-SR A3), evaluated at the last budget row."""
    bud = np.genfromtxt(run / "budget.csv", delimiter=",", names=True)
    last = {k: float(np.atleast_1d(bud[k])[-1]) for k in bud.dtype.names}
    def ratio(a, b):
        if a not in last or b not in last:
            return None
        return 0.0 if last[b] == 0.0 and last[a] == 0.0 else (abs(last[a]) / last[b] if last[b] > 0 else float("inf"))
    out = {"Cu_closure": None if "M_Cu" not in last or "M_src" not in last or last["M_src"] <= 0
           else abs(last["M_Cu"] - last["M_src"]) / last["M_src"],
           "pe_mass_unplaced": ratio("M_pe_unplaced", "M_pe"),
           "pe_ekin_unplaced": ratio("Ekin_pe_unplaced", "Ekin_pe")}
    out["pass"] = all(v is not None and v < 0.01 for v in out.values())
    return out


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


def _record(run: Path):
    cc = run / "convergence_check.json"
    if not cc.exists():
        return None
    recs = json.loads(cc.read_text())
    recs = recs if isinstance(recs, list) else [recs]
    match = [r_ for r_ in recs if r_.get("dir") and _canon(r_["dir"]) == _canon(run)]
    if len(match) != 1:
        raise ValueError(f"{run}: convergence_check.json has {len(match)} records whose dir is this run")
    return match[0]


def evaluate(run: Path, source: Path | None = None) -> dict:
    if source is not None and _canon(source) != _canon(run / "source" / "target_source.npz"):
        raise ValueError("acceptance scoring uses the run's own source/target_source.npz only")
    source = run / "source" / "target_source.npz"
    x = np.load(source)
    tg, rg = np.asarray(x["t"], float), np.asarray(x["r"], float)
    xt = np.asarray(x["trans_used"], float)
    xp = np.asarray(x["pwall_used"], float)
    if not (np.all(np.diff(tg) > 0) and np.all(np.diff(rg) > 0)):
        raise ValueError(f"{source}: target axes not strictly increasing")
    if xt.shape != (len(tg), len(rg)) or xp.shape != xt.shape:
        raise ValueError(f"{source}: field shapes {xt.shape}/{xp.shape} do not match axes")
    if not (np.isfinite(xt).all() and np.isfinite(xp).all() and (xt >= 0).all() and (xt <= 1).all() and (xp >= 0).all()):
        raise ValueError(f"{source}: driving fields non-finite or out of bounds")
    rec = _record(run)
    validity = check_run(run, rec)
    fb = read_surftrans(run, strict=True)   # read-only: nothing in run/ is written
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
    dt_, dp_ = Ft - xt, Fp - xp
    W = trap_dt(tg)[:, None] * ring_area(rg)[None, :]
    W = W / W.sum()
    rms_t = float(np.sqrt((W * dt_ ** 2).sum()))
    rms_p = float(np.sqrt((W * (dp_ / P_STAR) ** 2).sum()))
    if not (np.isfinite(rms_t) and np.isfinite(rms_p)):
        raise ValueError(f"{run}: non-finite merit components")
    out = {"run": str(run), "source": str(source), "validity": validity, "ledger": ledger(run),
           "Phi": max(rms_t, rms_p), "rms_trans_defect": rms_t, "rms_p_over_pstar": rms_p,
           "pwall_rel_l2": float(np.linalg.norm(dp_) / max(np.linalg.norm(Fp), 1.0)),
           "pwall_max_diff_Pa": float(np.abs(dp_).max()),
           "fill_fraction_annulus_time": float((W * outside).sum()),
           "feedback_t_range_s": [float(fb["t"][0]), float(fb["t"][-1])], "target_t_range_s": [float(tg[0]), float(tg[-1])]}
    out["abs_diff_pct_same_run"] = rec.get("abs_diff_pct")
    out["vapour_mass_kg"] = rec.get("total_source_mass_kg")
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
    g["ledger"] = bool(ev.get("ledger", {}).get("pass"))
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
