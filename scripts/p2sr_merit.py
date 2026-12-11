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
from lipsim.batch import merge_surftrans  # noqa: E402  (strict guards: holes / NaN / conflicting duplicates raise)

P_STAR = 337.91e6  # p_sat(0.999 Tc), Pa (registry; PREREG P2-SR)


def ring_area(rg):
    e = np.concatenate([[0.0], 0.5 * (rg[1:] + rg[:-1]), [rg[-1] + 0.5 * (rg[-1] - rg[-2])]])
    return np.pi * np.diff(e ** 2)


def project(d, key, tg, rg):
    f = RegularGridInterpolator((d["t"], d["r"]), d[key], bounds_error=False, fill_value=np.nan)
    T, R = np.meshgrid(tg, np.maximum(rg, d["r"][0]), indexing="ij")
    return f(np.stack([T, R], -1))


def evaluate(run: Path, source: Path | None = None) -> dict:
    source = source or run / "source" / "target_source.npz"
    x = np.load(source)
    tg, rg = x["t"], x["r"]
    npz = merge_surftrans(run)
    if npz is None:
        raise FileNotFoundError(f"{run}: no surftrans feedback")
    fb = np.load(npz)
    if "pwall" not in fb.files:
        raise ValueError(f"{run}: feedback has no pwall column")
    Ft, Fp = project(fb, "trans", tg, rg), project(fb, "pwall", tg, rg)
    # The coupling map F is the one target/build.py applies: outside the feedback support it uses trans=1, pwall=0.
    # Use the same map here and report how much of the target grid relies on that fill (declared in P2-SR).
    outside = ~(np.isfinite(Ft) & np.isfinite(Fp))
    Ft, Fp = np.where(np.isfinite(Ft), Ft, 1.0), np.where(np.isfinite(Fp), Fp, 0.0)
    xt = np.asarray(x["trans_used"], float)
    xp = np.asarray(x["pwall_used"], float)
    dt_, dp_ = Ft - xt, Fp - xp
    W = np.gradient(tg)[:, None] * ring_area(rg)[None, :]
    W = W / W.sum()
    rms_t = float(np.sqrt((W * dt_ ** 2).sum()))
    rms_p = float(np.sqrt((W * (dp_ / P_STAR) ** 2).sum()))
    out = {"run": str(run), "source": str(source),
           "Phi": max(rms_t, rms_p), "rms_trans_defect": rms_t, "rms_p_over_pstar": rms_p,
           "pwall_rel_l2": float(np.linalg.norm(dp_) / max(np.linalg.norm(Fp), 1.0)),
           "pwall_max_diff_Pa": float(np.abs(dp_).max()),
           "fill_fraction_annulus_time": float((W * outside).sum()),
           "feedback_t_range_s": [float(fb["t"][0]), float(fb["t"][-1])], "target_t_range_s": [float(tg[0]), float(tg[-1])]}
    cc = run / "convergence_check.json"
    if cc.exists():
        rec = json.loads(cc.read_text())
        rec = rec[-1] if isinstance(rec, list) else rec
        out["abs_diff_pct_same_run"] = rec.get("abs_diff_pct")
        out["vapour_mass_kg"] = rec.get("total_source_mass_kg")
    return out


def gate(ev: dict, prev_accepted_mass_kg: float | None) -> dict:
    """The four P2-SR tests for one evaluation (all attributed to this hydro run)."""
    g = {"pwall_rel_l2<0.10": ev["pwall_rel_l2"] < 0.10,
         "rms_trans<0.05": ev["rms_trans_defect"] < 0.05,
         "|energy|<5%": ev.get("abs_diff_pct_same_run") is not None and abs(ev["abs_diff_pct_same_run"]) < 5.0}
    m = ev.get("vapour_mass_kg")
    g["|mass change|<10%"] = (m is not None and prev_accepted_mass_kg is not None
                              and abs(m / prev_accepted_mass_kg - 1.0) < 0.10)
    g["all"] = all(g.values())
    return g


def accept(phi_base: float, phi_trial: float, alpha: float) -> bool:
    """Armijo-type sufficient decrease declared in P2-SR."""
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
