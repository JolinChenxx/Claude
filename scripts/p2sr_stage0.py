"""P2-SR Stage 0 (PREREG_v0 P2-SR, A2/A3/A7): compare the legacy wall-pressure feedback with the read-only per-step
observation (LIP_OBS_SOURCE=1, obs_source_<rank>.txt) of the SAME hydro run, against that run's own saved input.

Usage: python scripts/p2sr_stage0.py RUN_DIR [--source NPZ] [--out report.md]
  RUN_DIR   hydro run with surftrans_<rank>.txt, obs_source_<rank>.txt, grid.out and source/target_source.npz
  --source  the input NPZ when the run keeps no copy (replays); must be byte-identical to the run's own copy if it
            has one. Either way the NPZ is bound to the deployed lip_tables/target_source.bin (axes and all fields).

Fields on the target (t, r) grid of the input:
  A  legacy feedback (analysis cadence), projected exactly as p2sr_merit.score / build.py (no support fill here:
     nodes outside the feedback support are unsupported);
  B  observation of the accepted step ENDING at each analysis time (the legacy writer retains the pre-source sample
     of that step on an exposed floor), joined by t0 + dt within print precision; unique match required, else
     unsupported; then projected like A;
  C  observation at full cadence: each step value held over [t0, t0 + dt], averaged over each target cell
     [midpoint edges; half cells at the ends] by time overlap, requiring >= 99.9 % interval coverage, then linear in
     radius WITHIN each time row (even extension at the axis, both bracketing columns finite, nothing beyond the last
     column).
Cover attribution is carried through each field's own interpolation / overlap weights: a node is exposed-only when
every contributor with nonzero weight was exposed, covered-only when every one was covered, otherwise mixed. A's
own cover flag is not written by the legacy writer; B's matched-step class is used as a labelled proxy.

The A2 re-declaration trigger is evaluated on ONE common mask (A, C and x finite) with annulus-area x trapezoid-time
weights: if the mask carries < 95 % of the weight the result is INCONCLUSIVE; otherwise the trigger fires when
2 sum w (C - A)^2 > sum w (A - x)^2. No experimental data are read. Nothing is written except --out.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import p2sr_merit as pm  # noqa: E402

P_090 = 202.85e6   # p_sat(0.9 Tc), Pa (registry, review 1211-K)
P_STAR = pm.P_STAR  # p_sat(0.999 Tc), Pa
T_SPLIT = 30e-9    # early/late split (s), as in results/T081/pwall_defect_split.md
SUPPORT_MIN = 0.95
OBS_NAME = re.compile(r"obs_source_(\d{3})\.txt")


# --------------------------------------------------------------------------------------------- observation input
def load_obs(run: Path, radii: np.ndarray) -> dict:
    """Per-column validated step histories {r_index: (t0, dt, p, cov)} sorted by t0."""
    files = sorted(run.glob("obs_source_*.txt"))
    bad = [f.name for f in files if not OBS_NAME.fullmatch(f.name)]
    if bad:
        raise ValueError(f"{run}: unexpected observer files {bad}")
    if not files:
        raise FileNotFoundError(f"{run}: no obs_source_<rank>.txt")
    rows = []
    for f in files:
        a = np.loadtxt(f, ndmin=2)
        if a.size == 0:
            continue
        if a.shape[1] != 7:
            raise ValueError(f"{f.name}: expected 7 columns, got {a.shape[1]}")
        rows.append(a)
    ob = np.concatenate(rows)
    if not np.isfinite(ob[:, [0, 1, 2]]).all():
        raise ValueError("observer t0/dt/r not finite")
    t0, dt, r, p, cov = ob[:, 0], ob[:, 1], ob[:, 2], ob[:, 4], ob[:, 6]
    if (dt <= 0).any() or (t0 < 0).any():
        raise ValueError("observer steps must have t0 >= 0 and dt > 0")
    if not np.isin(cov, (0.0, 1.0)).all():
        raise ValueError("observer covered flag not 0/1")
    ru = np.unique(r)
    if len(ru) != len(radii) or np.any(np.abs(ru - radii) > pm.PRINT_REL * np.abs(radii) + 1e-15):
        raise ValueError("observer radii do not match the feedback radii (grid.out centres) one-to-one")
    out, gaps = {}, {}
    for k, rk in enumerate(ru):
        m = r == rk
        a, w, v, c = t0[m], dt[m], p[m], cov[m]
        o = np.lexsort((w, a))
        a, w, v, c = a[o], w[o], v[o], c[o]
        same = (np.diff(a) == 0)
        if same.any():
            i = np.nonzero(same)[0]
            conflict = (w[i] != w[i + 1]) | ~((v[i] == v[i + 1]) | (np.isnan(v[i]) & np.isnan(v[i + 1]))) | (c[i] != c[i + 1])
            if conflict.any():
                raise ValueError(f"column {k}: conflicting duplicate observer steps at t0 = {a[i[conflict][0]]:.9e} s")
            keep = np.concatenate([[True], ~same])
            a, w, v, c = a[keep], w[keep], v[keep], c[keep]
        tol = 1e-6 * w[:-1] + 2e-9 * a[1:] + 1e-18
        end = a[:-1] + w[:-1]
        if np.any(a[1:] < end - tol):
            j = int(np.argmax(a[1:] < end - tol))
            raise ValueError(f"column {k}: overlapping observer steps at t0 = {a[j + 1]:.9e} s")
        gaps[k] = int(np.sum(a[1:] > end + tol))
        if (np.isfinite(v) & (v < 0)).any():
            raise ValueError(f"column {k}: negative observed pressure")
        out[k] = (a, w, v, c)
    return {"cols": out, "gaps": gaps, "n_rows": len(ob)}


RUN_INPUT_NOTES: list[str] = []


V1X9_FIELDS = {"mdot", "Tv", "rhov", "uv", "Ts", "A", "mdot_pe", "T_pe", "Mpe_cum", "Kpe_cum"}
REDERIVABLE = {"Mpe_cum", "Kpe_cum"}   # v1x9 re-export of a pre-v1x9 NPZ derives these; only their ABSENCE is allowed


def run_input(run: Path, source: Path | None = None, allow: tuple[str, ...] = (),
              source_sha256: str | None = None) -> Path:
    """The run's saved input: source/target_source.npz (build.py layout), target_source.npz at the run root, or, for
    a replay that keeps no copy, the explicit --source NPZ. Whatever is used must be the input the hydro actually read:
    the deployed lip_tables/target_source.bin must have identical axes and every field equal to the NPZ's. When the
    run has its own copy, --source must be byte-identical to it. Fields named in `allow` (--allow-rederived, for an
    exporter that re-derived them) may differ; every difference is listed in the report."""
    cands = [p for p in (run / "source" / "target_source.npz", run / "target_source.npz") if p.is_file()]
    if len(cands) == 2 and pm.sha(cands[0]) != pm.sha(cands[1]):
        raise ValueError(f"{run}: source/target_source.npz and target_source.npz differ")
    if cands and source is not None and pm.sha(source) != pm.sha(cands[0]):
        raise ValueError(f"--source is not byte-identical to the run's own {cands[0].name}")
    if not cands and source is None:
        raise FileNotFoundError(f"{run}: no source/target_source.npz or target_source.npz; pass --source")
    if not cands:
        # 1212-D: pwall_used (x_p) is not in the deployed binary, so an external NPZ must be bound independently
        if not source_sha256 or pm.sha(source) != source_sha256.lower():
            raise ValueError("an external --source needs --source-sha256 from the replay's own record, and must match it")
    if set(allow) - REDERIVABLE:
        raise ValueError(f"only {sorted(REDERIVABLE)} may be declared re-derived")
    npz = cands[0] if cands else Path(source)
    binf = run / "lip_tables" / "target_source.bin"
    if not binf.is_file():
        raise FileNotFoundError(f"{run}: no deployed lip_tables/target_source.bin to bind the input to")
    axes, fields = pm.read_bin(binf)
    if set(fields) != V1X9_FIELDS:
        raise ValueError(f"{run}: deployed binary fields {sorted(fields)} are not the v1x9 PE v2 set")
    z = np.load(npz)
    if list(axes) != ["t", "r"] or not (np.array_equal(axes["t"], np.asarray(z["t"], float))
                                         and np.array_equal(axes["r"], np.asarray(z["r"], float))):
        raise ValueError(f"{run}: deployed binary axes differ from {npz.name}")
    diffs = {}
    for k, v in fields.items():
        if k not in z.files:
            diffs[k] = "absent from the NPZ"
        elif not np.array_equal(np.asarray(z[k], float), v):
            zk = np.asarray(z[k], float)
            if zk.shape != v.shape:
                diffs[k] = f"shape {zk.shape} vs {v.shape}"
            else:
                d = np.abs(zk - v)
                diffs[k] = (f"max |diff| {d.max():.4g}, max rel {float((d / np.maximum(np.abs(zk), 1e-300)).max()):.4g}, "
                            f"{int((d > 0).sum())}/{d.size} nodes")
    bad = {k: m for k, m in diffs.items() if not (k in allow and m == "absent from the NPZ")}
    if bad:
        raise ValueError(f"{run}: deployed binary differs from {npz.name}: "
                         + "; ".join(f"{k}: {m}" for k, m in diffs.items()))
    RUN_INPUT_NOTES[:] = [f"declared re-derived binary field {k}: {m}" for k, m in diffs.items()]
    return npz


# --------------------------------------------------------------------------------------------- fields
def classify(frac):
    """0 exposed-only, 1 covered-only, 2 mixed, -1 unsupported, from the covered weight fraction."""
    cls = np.full(frac.shape, -1, int)
    ok = np.isfinite(frac)
    cls[ok & (frac <= 1e-12)] = 0
    cls[ok & (frac >= 1 - 1e-12)] = 1
    cls[ok & (frac > 1e-12) & (frac < 1 - 1e-12)] = 2
    return cls


def project_nan(t, r, field, tg, rg):
    """build.py projection (bilinear, r clamped to r[0]). NaN propagates from any stencil contributor (conservative:
    such nodes are counted as unsupported, never filled)."""
    f = RegularGridInterpolator((t, r), field, bounds_error=False, fill_value=np.nan)
    T, R = np.meshgrid(tg, np.maximum(rg, r[0]), indexing="ij")
    return f(np.stack([T, R], -1))


def field_B(fb_t, ru, obs):
    """Observation of the step ending at each analysis time (unique match within print precision), and its flag."""
    pB = np.full((len(fb_t), len(ru)), np.nan)
    cB = np.full((len(fb_t), len(ru)), np.nan)
    n_amb = 0
    tol = 0.5 * pm.ulp6(fb_t) + 2e-9 * fb_t + 1e-18
    for k, (a, w, v, c) in obs["cols"].items():
        e = a + w
        lo = np.searchsorted(e, fb_t - tol - 1e-6 * w.max(), side="left")
        hi = np.searchsorted(e, fb_t + tol + 1e-6 * w.max(), side="right")
        for n in range(len(fb_t)):
            cand = np.arange(lo[n], hi[n])
            cand = cand[np.abs(e[cand] - fb_t[n]) <= tol[n] + 1e-6 * w[cand]]
            if len(cand) == 1:
                pB[n, k], cB[n, k] = v[cand[0]], c[cand[0]]
            elif len(cand) > 1:
                n_amb += 1
    return pB, cB, n_amb


def hold_average(a, w, vals, edges):
    """Time-overlap integrals of step-held values over [edges[n], edges[n+1]] and the covered duration."""
    good = np.isfinite(vals)
    cum = np.concatenate([[0.0], np.cumsum(np.where(good, vals * w, 0.0))])
    cov = np.concatenate([[0.0], np.cumsum(np.where(good, w, 0.0))])

    def integ(c, x, weighted):
        i = np.clip(np.searchsorted(a, x, side="right") - 1, 0, len(a) - 1)
        part = np.clip(x - a[i], 0.0, w[i])
        before = x < a[0]
        inc = np.where(good[i], part * (vals[i] if weighted else 1.0), 0.0)
        return np.where(before, 0.0, c[i] + np.where(np.isfinite(inc), inc, 0.0))
    return np.diff(integ(cum, edges, True)), np.diff(integ(cov, edges, False))


def radial_rows(field, ru, rg):
    """Linear in radius within each row, even extension (r < ru[0] -> ru[0]); exact nodes use one column; NaN beyond
    ru[-1] or where a nonzero-weight neighbour is NaN."""
    rr = np.maximum(rg, ru[0])
    i = np.clip(np.searchsorted(ru, rr, side="right") - 1, 0, len(ru) - 1)
    out = np.full((field.shape[0], len(rg)), np.nan)
    for j, (x, ii) in enumerate(zip(rr, i)):
        if x > ru[-1]:
            continue
        if x == ru[ii]:
            out[:, j] = field[:, ii]
            continue
        f = (x - ru[ii]) / (ru[ii + 1] - ru[ii])
        out[:, j] = (1 - f) * field[:, ii] + f * field[:, ii + 1]
    return out


def field_C(obs, ru, tg, rg):
    edges = np.concatenate([[tg[0]], 0.5 * (tg[1:] + tg[:-1]), [tg[-1]]])
    span = np.diff(edges)
    pC = np.full((len(tg), len(ru)), np.nan)
    fC = np.full((len(tg), len(ru)), np.nan)
    for k, (a, w, v, c) in obs["cols"].items():
        I, C = hold_average(a, w, v, edges)
        Ic, _ = hold_average(a, w, np.where(np.isfinite(v), c, np.nan), edges)
        ok = (C >= 0.999 * span) & (span > 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            pC[:, k] = np.where(ok, I / C, np.nan)
            fC[:, k] = np.where(ok, Ic / C, np.nan)
    return radial_rows(pC, ru, rg), radial_rows(fC, ru, rg)


# --------------------------------------------------------------------------------------------- metrics
def weighted(d2, W, m):
    return float((W * np.where(m, d2, 0.0)).sum())


def stats(F, x, W, m, tg, cls):
    """Weighted defect ratio, early/late, and squared-defect shares by cover class, on mask m."""
    d2 = np.where(m, (F - x) ** 2, 0.0)
    F2 = np.where(m, F ** 2, 0.0)
    early = (tg < T_SPLIT)[:, None] & m
    late = (tg >= T_SPLIT)[:, None] & m
    tot = weighted(d2, W, m)
    out = {"weight": float(W[m].sum() / W.sum()),
           "rel_w": float(np.sqrt(tot / max(weighted(F2, W, m), 1e-300))),
           "rel_w_early": float(np.sqrt(weighted(d2, W, early) / max(weighted(F2, W, early), 1e-300))),
           "rel_w_late": float(np.sqrt(weighted(d2, W, late) / max(weighted(F2, W, late), 1e-300))),
           "rms_over_pstar": float(np.sqrt(tot / max(float(W[m].sum()), 1e-300)) / P_STAR),
           "frac_above_0.9Tc": float((W * (m & (np.where(m, F, 0) > P_090))).sum() / max(W[m].sum(), 1e-300)),
           "frac_above_0.999Tc": float((W * (m & (np.where(m, F, 0) > P_STAR))).sum() / max(W[m].sum(), 1e-300))}
    for name, c in (("exposed", 0), ("covered", 1), ("mixed", 2), ("unattributed", -1)):
        out[f"share_{name}"] = weighted(d2, W, m & (cls == c)) / max(tot, 1e-300)
    return out


def analyse(run: Path, source: Path | None = None, allow: tuple[str, ...] = (),
            source_sha256: str | None = None) -> tuple[dict, list[str]]:
    RUN_INPUT_NOTES.clear()
    own = run_input(run, source, allow, source_sha256)
    tg, rg, _, xp = pm.load_source(run, own)
    fb = pm.strict_feedback(run)
    nrank = len([f for f in run.glob("surftrans_*.txt") if f.stem.split("_", 1)[1].isdigit()])
    pm.check_history(run, fb["t"], nrank)   # 1212-D: a missing analysis time must not be bridged by interpolation
    ru = fb["r"]
    obs = load_obs(run, ru)

    FA_raw = project_nan(fb["t"], ru, fb["pwall"], tg, rg)
    FA_score, outA = pm.project(fb, "pwall", tg, rg)
    FA_score = np.where(outA, 0.0, FA_score)
    pB, cB, n_amb = field_B(fb["t"], ru, obs)
    FB = project_nan(fb["t"], ru, pB, tg, rg)
    clsB = classify(project_nan(fb["t"], ru, cB, tg, rg))
    FC, fracC = field_C(obs, ru, tg, rg)
    clsC = classify(fracC)

    W = pm.trap_dt(tg)[:, None] * pm.ring_area(rg)[None, :]
    finite_x = np.isfinite(xp)
    M = np.isfinite(FA_raw) & np.isfinite(FC) & finite_x
    support = float(W[M].sum() / W.sum())
    S_CA = weighted((FC - FA_raw) ** 2, W, M)
    S_Ax = weighted((FA_raw - xp) ** 2, W, M)
    if support < SUPPORT_MIN:
        verdict = f"INCONCLUSIVE (common support {support:.4f} < {SUPPORT_MIN})"
    else:
        verdict = ("TRIGGER: observation error dominates; re-declare per A2" if 2 * S_CA > S_Ax
                   else "no trigger: the defect is not explained by the observation convention/cadence")
    MB = M & np.isfinite(FB)
    res = {"support_common": support, "S_CA": S_CA, "S_Ax": S_Ax, "ratio_2SCA_over_SAx": 2 * S_CA / max(S_Ax, 1e-300),
           "verdict": verdict, "score_pwall_rel_l2_A": pm.scaled_rel_l2(FA_score - xp, FA_score),
           "B_ambiguous_matches": n_amb, "B_support_on_M": float(W[MB].sum() / max(W[M].sum(), 1e-300)),
           "observer_rows": obs["n_rows"], "observer_gaps": int(sum(obs["gaps"].values())),
           "A": stats(FA_raw, xp, W, M, tg, clsB), "B": stats(FB, xp, W, MB, tg, clsB),
           "C": stats(FC, xp, W, M, tg, clsC),
           "max_abs_A_minus_B_MPa": float(np.nanmax(np.abs(np.where(MB, FA_raw - FB, np.nan)))) / 1e6 if MB.any() else float("nan"),
           "max_abs_B_minus_C_MPa": float(np.nanmax(np.abs(np.where(MB, FB - FC, np.nan)))) / 1e6 if MB.any() else float("nan")}

    keys = ["weight", "rel_w", "rel_w_early", "rel_w_late", "rms_over_pstar", "share_exposed", "share_covered",
            "share_mixed", "share_unattributed", "frac_above_0.9Tc", "frac_above_0.999Tc"]
    lines = ["# P2-SR Stage 0: pressure observation replay", "",
             f"Run `{run}`; input `{own}`, bound to the deployed binary (sha256 `{pm.sha(own)[:16]}…`). "
             f"x_p = pwall_used. Weights: annulus area × trapezoid time. Early/late split at {T_SPLIT * 1e9:.0f} ns.", "",
             f"**A2 trigger:** {verdict}. Common support {support:.4f}; 2Σw(C−A)² / Σw(A−x)² = {res['ratio_2SCA_over_SAx']:.4g}.", "",
             "| field | " + " | ".join(keys) + " |", "|---|" + "---:|" * len(keys)]
    for name, lab in (("A", "A legacy feedback (cover class: B proxy)"), ("B", "B obs, step ending at analysis time"),
                      ("C", "C obs, full cadence")):
        lines.append(f"| {lab} | " + " | ".join(f"{res[name][k]:.4g}" for k in keys) + " |")
    lines += [""] + [f"- {n}" for n in RUN_INPUT_NOTES] + [f"- score-style pwall_rel_l2 of A (with the score's support fill): {res['score_pwall_rel_l2_A']:.6f}",
              f"- B: ambiguous joins {n_amb}; B weight on the common mask {res['B_support_on_M']:.4f}",
              f"- observer rows {obs['n_rows']}; gaps between consecutive steps {res['observer_gaps']}",
              f"- max |A−B| = {res['max_abs_A_minus_B_MPa']:.4g} MPa (sampled cell / convention); "
              f"max |B−C| = {res['max_abs_B_minus_C_MPa']:.4g} MPa (cadence)", ""]
    return res, lines


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("--source", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--allow-rederived", default="", help="Mpe_cum,Kpe_cum only: allowed to be ABSENT from the NPZ")
    ap.add_argument("--source-sha256", default=None, help="required with an external --source (from the replay record)")
    a = ap.parse_args(argv)
    allow = tuple(k for k in a.allow_rederived.split(",") if k)
    _, lines = analyse(pm.run_path(a.run), a.source, allow, a.source_sha256)
    txt = "\n".join(lines)
    print(txt)
    if a.out:
        a.out.write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
