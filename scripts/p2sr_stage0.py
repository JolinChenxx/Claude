"""P2-SR Stage 0 (PREREG_v0 2026-12-11): compare the legacy wall-pressure feedback with the read-only per-step
observation (LIP_OBS_SOURCE=1, obs_source_<rank>.txt) against the SAME saved target input.

Usage: python scripts/p2sr_stage0.py RUN_DIR SOURCE_NPZ [--out report.md]
  RUN_DIR     hydro run directory with surftrans_*.txt and obs_source_*.txt
  SOURCE_NPZ  the target_source.npz that drove the run (fields t, r, pwall_used, trans_used)

Reports, for three measured fields F_p projected onto the target grid
  (A) legacy feedback (surftrans, analysis cadence),
  (B) observation subsampled at the legacy analysis times,
  (C) observation at full cadence, step-held and projected by time overlap,
the legacy pwall_rel_l2 = ||F_p - x_p|| / max(||F_p||, 1 Pa), the annulus-time weighted RMS defect, the squared-defect
share from covered versus exposed columns, and the annulus-time fraction of F_p above p_sat(0.9 Tc) and
p_sat(0.999 Tc). No experimental data are read.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

P_090 = 202.85e6   # p_sat(0.9 Tc), Pa (registry, review 1211-K)
P_0999 = 337.91e6  # p_sat(0.999 Tc), Pa


def load_rows(run: Path, pattern: str) -> np.ndarray:
    rows = [np.loadtxt(f, ndmin=2) for f in sorted(run.glob(pattern))]
    rows = [a for a in rows if a.size]
    if not rows:
        raise FileNotFoundError(f"{run}: no {pattern}")
    return np.concatenate(rows)


def grid_field(t, r, v):
    """Rectangular (t, r) table from scattered rows; raises on holes."""
    tu, ru = np.unique(t), np.unique(r)
    out = np.full((len(tu), len(ru)), np.nan)
    out[np.searchsorted(tu, t), np.searchsorted(ru, r)] = v
    if np.isnan(out).any():
        raise ValueError("incomplete (t, r) table")
    return tu, ru, out


def to_target(tu, ru, field, tg, rg):
    """Point interpolation onto the target grid, as target/build.py does (even extension at the axis)."""
    f = RegularGridInterpolator((tu, ru), field, bounds_error=False, fill_value=np.nan)
    T, R = np.meshgrid(tg, np.maximum(rg, ru[0]), indexing="ij")
    return f(np.stack([T, R], -1))


def step_held(t0, dt, ru, rr, val, tg, rg):
    """Full cadence: each step value held over [t0, t0+dt]; averaged over each target cell [tg_n - h/2, tg_n + h/2]
    by time overlap, then linear in radius with even extension. NaN where a target cell lacks full support."""
    edges = np.concatenate([[tg[0]], 0.5 * (tg[1:] + tg[:-1]), [tg[-1]]])
    out = np.full((len(tg), len(ru)), np.nan)
    for k, rk in enumerate(ru):
        m = rr == rk
        a, w, v = t0[m], dt[m], val[m]
        o = np.argsort(a)
        a, w, v = a[o], w[o], v[o]
        b = a + w
        good = np.isfinite(v)
        # cumulative integral of the step function at arbitrary times
        cum = np.concatenate([[0.0], np.cumsum(np.where(good, v * w, 0.0))])
        cov = np.concatenate([[0.0], np.cumsum(np.where(good, w, 0.0))])

        def integ(c, x, weighted):
            i = np.clip(np.searchsorted(a, x, side="right") - 1, 0, len(a) - 1)
            part = np.clip(x - a[i], 0.0, w[i])
            inc = part * v[i] if weighted else part
            return c[i] + np.where(good[i], inc, 0.0)

        I = integ(cum, edges, True)
        C = integ(cov, edges, False)
        span = np.diff(edges)
        cc = np.diff(C)
        with np.errstate(invalid="ignore", divide="ignore"):
            out[:, k] = np.where(cc >= 0.999 * span, np.diff(I) / cc, np.nan)
        out[edges[1:] > b.max(), k] = np.nan
        out[edges[:-1] < a.min(), k] = np.nan
    f = RegularGridInterpolator((tg, ru), out, bounds_error=False, fill_value=np.nan)
    T, R = np.meshgrid(tg, np.maximum(rg, ru[0]), indexing="ij")
    return f(np.stack([T, R], -1))


def ring_area(rg):
    e = np.concatenate([[0.0], 0.5 * (rg[1:] + rg[:-1]), [rg[-1] + 0.5 * (rg[-1] - rg[-2])]])
    return np.pi * np.diff(e ** 2)


def metrics(Fp, xp, tg, rg, covered):
    ok = np.isfinite(Fp) & np.isfinite(xp)
    d = np.where(ok, Fp - xp, 0.0)
    F0 = np.where(ok, Fp, 0.0)
    rel = float(np.linalg.norm(d) / max(np.linalg.norm(F0), 1.0))
    dt = np.gradient(tg)
    W = (dt[:, None] * ring_area(rg)[None, :]) * ok
    Wn = W / W.sum()
    rms = float(np.sqrt((Wn * (d / P_0999) ** 2).sum()))
    sq = d ** 2
    cov_share = float(sq[covered & ok].sum() / max(sq[ok].sum(), 1e-300))
    return {"support": float(ok.mean()), "pwall_rel_l2": rel, "rms_over_pstar": rms,
            "sq_share_covered": cov_share, "sq_share_exposed": 1.0 - cov_share,
            "frac_above_0.9Tc": float((Wn * (np.where(ok, Fp, 0) > P_090)).sum()),
            "frac_above_0.999Tc": float((Wn * (np.where(ok, Fp, 0) > P_0999)).sum())}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("source", type=Path)
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args(argv)
    src = np.load(a.source)
    tg, rg, xp = src["t"], src["r"], np.asarray(src["pwall_used"], float)

    leg = load_rows(a.run, "surftrans_[0-9]*.txt")
    tu, ru, pleg = grid_field(leg[:, 0], leg[:, 1], leg[:, 3])
    FA = to_target(tu, ru, pleg, tg, rg)

    ob = load_rows(a.run, "obs_source_*.txt")   # t dt r trans p row covered
    t0, dts, rr, pob, cov = ob[:, 0], ob[:, 1], ob[:, 2], ob[:, 4], ob[:, 6]
    ru_o = np.unique(rr)
    # (B) observation sampled at the legacy analysis times: last step starting at or before each analysis time
    pB = np.full((len(tu), len(ru_o)), np.nan)
    cB = np.zeros((len(tu), len(ru_o)), bool)
    for k, rk in enumerate(ru_o):
        m = rr == rk
        a_, v_, c_ = t0[m], pob[m], cov[m]
        o = np.argsort(a_)
        a_, v_, c_ = a_[o], v_[o], c_[o]
        i = np.searchsorted(a_, tu, side="right") - 1
        valid = i >= 0
        pB[valid, k] = v_[i[valid]]
        cB[valid, k] = c_[i[valid]] > 0.5
    FB = to_target(tu, ru_o, pB, tg, rg)
    FC = step_held(t0, dts, ru_o, rr, pob, tg, rg)
    # covered flag on the target grid: nearest analysis sample / nearest column
    it = np.clip(np.searchsorted(tu, tg), 0, len(tu) - 1)
    ir = np.clip(np.searchsorted(ru_o, np.maximum(rg, ru_o[0])), 0, len(ru_o) - 1)
    covered = cB[it][:, ir]

    rows = {"A legacy feedback": metrics(FA, xp, tg, rg, covered),
            "B obs @ legacy cadence": metrics(FB, xp, tg, rg, covered),
            "C obs @ full cadence": metrics(FC, xp, tg, rg, covered)}
    keys = list(next(iter(rows.values())))
    lines = ["# P2-SR Stage 0 — pressure observation replay", "",
             f"Run `{a.run}`; target input `{a.source}`. Reference x_p = pwall_used of that input.", "",
             "| field | " + " | ".join(keys) + " |", "|---|" + "---:|" * len(keys)]
    for name, m in rows.items():
        lines.append(f"| {name} | " + " | ".join(f"{m[k]:.4g}" for k in keys) + " |")
    dAB = np.nanmax(np.abs(FA - FB)) / 1e6
    dBC = np.nanmax(np.abs(FB - FC)) / 1e6
    lines += ["", f"max |A−B| = {dAB:.3g} MPa (sampling convention); max |B−C| = {dBC:.3g} MPa (cadence).", ""]
    txt = "\n".join(lines)
    print(txt)
    if a.out:
        a.out.write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
