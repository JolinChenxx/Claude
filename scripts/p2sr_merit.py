"""P2-SR acceptance tool (PREREG_v0 §P2-SR, amendments A1–A7). Read-only on run directories.

Subcommands
  dispatch RUN SEED ALPHA   verify a trial input BEFORE its hydro run (exact blend x + alpha (F(x) - x) of the seed,
                            strict seed feedback, field validity, NPZ == deployed binary) and print a dispatch manifest
                            (hashes of target_source.npz, target_source.bin, lip_tables/target_source.bin, pluto.ini).
  score RUN [--manifest M]  validate a completed hydro evaluation and print its merit record (JSON on stdout).
                            With --manifest, the run's input files must still match the dispatch hashes.
  invalid RUN --manifest M --reason R   record a dispatched trial whose hydro completed unusably (counts, rejected).
  decide CHAIN.json         apply the declared decision logic to a chain file (see decide()).

Nothing is ever written anywhere; output goes to stdout only (redirect it into results/).
No experimental data are read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from lipsim.batch import read_surftrans  # noqa: E402
from lipsim.tables.build import read_bin  # noqa: E402

P_STAR = 337.91e6                 # p_sat(0.999 Tc), Pa (registry; PREREG P2-SR)
ALPHAS = (0.5, 0.25, 0.125, 0.0625)
EVAL_CAP = 12
# A7: the chain's seed is the declared reference evaluation (T078 r3 it15, v1x9), bound by run path and state digest.
SEED_RUN = "d:/sim_runs/t078/pe2_thin_g0wr_v1x9_r3/it15"
SEED_DIGEST = "2f9c711ac3e17bee8aa105217e1f45d65d4b53e7ddeab3f5a63d85a20343651a"
PRINT_REL = 5e-7                  # %.6e print precision (relative)


# ----------------------------------------------------------------------------------------------- helpers
def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run_path(p) -> Path:
    """CLI run path resolved to absolute (records must already be absolute)."""
    return Path(p).resolve()


def canon(p) -> str:
    """Canonical absolute path string (drive-letter paths compared case-insensitively)."""
    s = str(p).replace("\\", "/").rstrip("/")
    drive = len(s) > 1 and s[1] == ":"
    if not (s.startswith("/") or drive):
        raise ValueError(f"path is not absolute: {p}")
    return s.lower() if drive else s


def real_array(a, name, ndim):
    a = np.asarray(a)
    if a.dtype.kind not in "fiu" or a.ndim != ndim:
        raise ValueError(f"{name}: expected real {ndim}-D array, got {a.dtype} ndim {a.ndim}")
    a = a.astype(float)
    if not np.isfinite(a).all():
        raise ValueError(f"{name}: non-finite values")
    return a


def ulp6(x):
    """One unit in the last printed digit of %.6e."""
    x = np.abs(np.asarray(x, float))
    return np.where(x > 0, 10.0 ** (np.floor(np.log10(np.where(x > 0, x, 1.0))) - 6), 1e-300)


def trap_dt(tg):
    tg = np.asarray(tg, float)
    w = np.zeros(len(tg), float)
    h = np.diff(tg)
    w[:-1] += 0.5 * h
    w[1:] += 0.5 * h
    return w


def ring_area(rg):
    e = np.concatenate([[0.0], 0.5 * (rg[1:] + rg[:-1]), [rg[-1] + 0.5 * (rg[-1] - rg[-2])]])
    return np.pi * np.diff(e ** 2)


def scaled_rel_l2(d, F):
    """||d|| / max(||F||, 1 Pa), evaluated with a common scale to avoid overflow (same value as build.py)."""
    s = max(float(np.abs(F).max()), float(np.abs(d).max()), 1.0)
    return float(np.linalg.norm(d / s) / max(np.linalg.norm(F / s), 1.0 / s))


def load_source(run: Path, npz: Path | None = None):
    """Driving input x of a run: run/source/target_source.npz (or an explicit npz path), validated."""
    x = np.load(npz if npz is not None else run / "source" / "target_source.npz")
    tg = real_array(x["t"], "t", 1)
    rg = real_array(x["r"], "r", 1)
    if not (np.all(np.diff(tg) > 0) and np.all(np.diff(rg) > 0) and tg[0] >= 0 and rg[0] >= 0):
        raise ValueError(f"{run}: target axes must be non-negative and strictly increasing")
    xt = real_array(x["trans_used"], "trans_used", 2)
    xp = real_array(x["pwall_used"], "pwall_used", 2)
    if xt.shape != (len(tg), len(rg)) or xp.shape != xt.shape:
        raise ValueError(f"{run}: field shapes {xt.shape}/{xp.shape} do not match axes")
    if not ((xt >= 0).all() and (xt <= 1).all() and (xp >= 0).all()):
        raise ValueError(f"{run}: driving fields out of physical bounds")
    return tg, rg, xt, xp


def project(fb, key, tg, rg):
    """Exactly the v1x9 build.py map: linear (t, r) interpolation, r clamped to the first feedback radius (even
    extension); returns the values and the mask of nodes outside the feedback support (filled by the caller)."""
    f = RegularGridInterpolator((fb["t"], fb["r"]), fb[key], bounds_error=False, fill_value=np.nan)
    T, R = np.meshgrid(tg, np.maximum(rg, fb["r"][0]), indexing="ij")
    v = f(np.stack([T, R], -1))
    return v, ~np.isfinite(v)


def grid_centres_x1(run: Path) -> np.ndarray:
    rows, n = [], None
    for ln in (run / "grid.out").read_text(errors="replace").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        p = ln.split()
        if n is None:
            n = int(p[0])
            continue
        rows.append((int(p[0]), float(p[1]), float(p[2])))
        if len(rows) == n:
            break
    if n is None or len(rows) != n:
        raise ValueError(f"{run}: cannot parse grid.out")
    ids, xl, xr = (np.array(c) for c in zip(*rows))
    if not (np.isfinite(xl).all() and np.isfinite(xr).all() and np.all(xr > xl)
            and np.allclose(xl[1:], xr[:-1], rtol=1e-12, atol=0) and np.array_equal(ids, np.arange(ids[0], ids[0] + n))):
        raise ValueError(f"{run}: grid.out faces not finite, ordered and contiguous")
    return 0.5 * (xl + xr) * 1e-6   # code length 1 um -> m


def strict_feedback(run: Path):
    if any(run.glob("surftrans_seg[0-9][0-9][0-9][0-9][0-9][0-9]_*.txt")) or any(run.glob("budget.seg[0-9][0-9][0-9][0-9][0-9][0-9].csv")):
        raise ValueError(f"{run}: segmented (restarted) history present")
    fb = read_surftrans(run, strict=True)
    if fb is None or "pwall" not in fb:
        raise ValueError(f"{run}: no 4-column surftrans feedback")
    for k in ("t", "r", "trans", "pwall"):
        fb[k] = real_array(fb[k], k, 1 if k in ("t", "r") else 2)
    if not (np.all((fb["trans"] >= 0) & (fb["trans"] <= 1)) and np.all(fb["pwall"] >= 0)):
        raise ValueError(f"{run}: feedback out of physical bounds")
    rc = grid_centres_x1(run)
    if len(rc) != len(fb["r"]) or np.any(np.abs(rc - fb["r"]) > PRINT_REL * np.abs(rc) + 1e-15):
        raise ValueError(f"{run}: feedback radii do not match grid.out centres one-to-one")
    return fb


def ini_value(run: Path, key: str) -> list[str]:
    for ln in (run / "pluto.ini").read_text(errors="replace").splitlines():
        p = ln.split()
        if p and p[0] == key:
            return p[1:]
    raise ValueError(f"{run}: pluto.ini has no {key}")


def record_for(run: Path) -> dict:
    recs = json.loads((run / "convergence_check.json").read_text())
    recs = recs if isinstance(recs, list) else [recs]
    match = [r for r in recs if isinstance(r.get("dir"), str) and canon(r["dir"]) == canon(run)]
    if len(match) != 1:
        raise ValueError(f"{run}: {len(match)} convergence records with an absolute dir equal to this run")
    r = match[0]
    if type(r.get("returncode")) is not int or r["returncode"] != 0:
        raise ValueError(f"{run}: recorded returncode is not integer 0")
    for k in ("abs_diff_pct", "total_source_mass_kg"):
        if type(r.get(k)) not in (int, float) or not math.isfinite(r[k]):
            raise ValueError(f"{run}: record field {k} missing or not a finite number")
    if type(r.get("procs")) is not int or r["procs"] < 1:
        raise ValueError(f"{run}: record has no integer procs")
    ini_rec = r.get("ini_sha256")
    if not isinstance(ini_rec, str) or len(ini_rec) < 16 or not sha(run / "pluto.ini").startswith(ini_rec):
        raise ValueError(f"{run}: pluto.ini hash does not match the record's ini_sha256")
    return r


def check_history(run: Path, fb_t: np.ndarray, procs: int) -> dict:
    """Both directions: the budget covers the declared analysis cadence up to tstop; feedback times equal the budget
    times one-to-one (only the initial budget row may precede feedback); rank files are exactly 0..procs-1, each with
    the merged history."""
    tstop = float(ini_value(run, "tstop")[0])
    dta = float(ini_value(run, "analysis")[0])
    if not (math.isfinite(tstop) and tstop > 0 and math.isfinite(dta) and dta > 0):
        raise ValueError(f"{run}: tstop/analysis cadence invalid")
    files = sorted(f for f in run.glob("surftrans_*.txt") if f.stem.split("_", 1)[1].isdigit())
    if [int(f.stem.split("_", 1)[1]) for f in files] != list(range(procs)):
        raise ValueError(f"{run}: rank files are not exactly 0..{procs - 1}")
    for f in files:
        a = np.loadtxt(f, ndmin=2)
        if not np.array_equal(np.unique(a[:, 0]), fb_t):
            raise ValueError(f"{run}: {f.name} analysis history differs from the merged history")
    bud = np.genfromtxt(run / "budget.csv", delimiter=",", names=True)
    if bud.dtype.names[0] != "t_ns":
        raise ValueError(f"{run}: budget.csv first column is not t_ns")
    tb = real_array(np.atleast_1d(bud["t_ns"]), "budget t_ns", 1)
    if not np.all(np.diff(tb) > 0):
        raise ValueError(f"{run}: budget history not strictly increasing")
    if f"{tb[-1]:.6e}" != f"{tstop:.6e}":
        raise ValueError(f"{run}: budget ends at {tb[-1]:.6e} ns, tstop {tstop:.6e} ns")
    # PLUTO scheduler (main.c): analysis is written at the time t of the step whose [t, t+dt] crosses a cadence boundary
    # k*dta, plus forced calls at initialisation (t = 0) and at the end (t = tstop). With dt < dta every boundary
    # k = 1..N is crossed by exactly one step, whose row satisfies (k-1)*dta < t <= k*dta, i.e. ceil(t/dta) = k.
    if tb[0] != 0.0:
        raise ValueError(f"{run}: budget has no initial t = 0 row")
    if len(tb) < 3 or f"{tb[-1]:.6e}" != f"{tstop:.6e}":
        raise ValueError(f"{run}: budget lacks the forced final row at tstop")
    N = int(round(tstop / dta))
    if abs(N * dta - tstop) > 1e-9 * tstop:
        raise ValueError(f"{run}: tstop is not a multiple of the analysis cadence (unsupported)")
    mid = tb[1:-1]
    bins = np.ceil(mid / dta - 1e-12).astype(int)
    if len(mid) != N or not np.array_equal(bins, np.arange(1, N + 1)):
        raise ValueError(f"{run}: budget crossing rows do not cover cadence boundaries 1..{N} exactly once "
                         f"({len(mid)} rows; assumes dt < {dta} ns)")
    # feedback is written at every analysis except the initial t = 0 call (no source step yet)
    ft_ns = fb_t * 1e9
    bt = tb[1:]
    if len(bt) != len(ft_ns) or np.any(np.abs(bt - ft_ns) > np.maximum(ulp6(bt), ulp6(ft_ns)) * (1 + 1e-9)):
        raise ValueError(f"{run}: feedback times do not match the budget analysis times one-to-one")
    if f"{ft_ns[-1]:.6e}" != f"{tstop:.6e}":
        raise ValueError(f"{run}: last feedback at {ft_ns[-1]:.6e} ns, tstop {tstop:.6e} ns")
    return {"tstop_ns": tstop, "analysis_dt_ns": dta, "n_budget": len(tb), "n_feedback": len(ft_ns), "procs": procs}


def eval_digest(run: Path) -> str:
    """Digest of an evaluation's driving source and its raw rank feedback (binds a child to the exact parent state)."""
    h = hashlib.sha256()
    h.update(Path(run / "source" / "target_source.npz").read_bytes())
    for f in sorted(f for f in run.glob("surftrans_*.txt") if f.stem.split("_", 1)[1].isdigit()):
        h.update(f.name.encode())
        h.update(f.read_bytes())
    return h.hexdigest()


def record_sum(rec: dict) -> str:
    """Checksum over a complete score or invalid-trial record (every field except the checksum itself)."""
    core = {k: v for k, v in rec.items() if k != "record_sha256"}
    return hashlib.sha256(json.dumps(core, sort_keys=True).encode()).hexdigest()


def verify_record(rec: dict, where: str) -> None:
    """A7: decide uses only records whose checksum matches (a transcription error into CHAIN.json fails closed)."""
    if rec.get("record_sha256") != record_sum(rec):
        raise ValueError(f"{where}: record checksum mismatch (edited or transcribed by hand; paste score output verbatim)")
    if "invalid" in rec:
        return
    comps = (rec["rms_trans_defect"], rec["rms_p_over_pstar"])
    if not all(isinstance(c, float) and math.isfinite(c) and c >= 0 for c in comps) or rec["Phi"] != max(comps):
        raise ValueError(f"{where}: Phi is not the maximum of its components")


def binding(m: dict) -> str:
    core = {k: m[k] for k in ("run", "seed", "alpha", "hashes", "parent_digest")}
    if m.get("diagnostic"):
        core["diagnostic"] = True
    return hashlib.sha256(json.dumps(core, sort_keys=True).encode()).hexdigest()


def ledger(run: Path) -> dict:
    bud = np.genfromtxt(run / "budget.csv", delimiter=",", names=True)
    last = {k: float(np.atleast_1d(bud[k])[-1]) for k in bud.dtype.names}

    def ratio(a, b, signed=False):
        if a is None or b is None or not (math.isfinite(a) and math.isfinite(b)) or b < 0 or (not signed and a < 0):
            return None
        if b == 0.0:
            return 0.0 if a == 0.0 else math.inf
        return abs(a) / b

    dcu = last["M_Cu"] - last["M_src"] if ("M_Cu" in last and "M_src" in last) else None
    out = {"Cu_closure": ratio(dcu, last.get("M_src"), signed=True),
           "pe_mass_unplaced": ratio(last.get("M_pe_unplaced"), last.get("M_pe")),
           "pe_ekin_unplaced": ratio(last.get("Ekin_pe_unplaced"), last.get("Ekin_pe"))}
    out["pass"] = all(v is not None and v < 0.01 for v in out.values())
    return out


# ------------------------------------------------------------------------------------------- subcommands
def dispatch(run: Path, seed: Path, alpha: float, chain: dict | None = None, diagnostic: bool = False) -> dict:
    """With diagnostic=True any 0 < alpha <= 1 is verified (same blend and field checks); the manifest is marked
    diagnostic and its scores can never enter a chain (decide rejects them)."""
    if diagnostic:
        if not (0.0 < alpha <= 1.0):
            raise ValueError("diagnostic alpha must lie in (0, 1]")
    elif alpha not in ALPHAS:
        raise ValueError(f"alpha must be one of {ALPHAS}")
    if alpha == ALPHAS[-1] and not diagnostic:
        d = decide(chain) if chain is not None else {}
        if not (d.get("status") == "dispatch alpha" and d.get("alpha") == alpha and d.get("authorised")
                and canon(d["path"][-1]) == canon(seed)):
            raise ValueError("alpha 1/16 requires chain authorisation (1/2, 1/4, 1/8 complete and rejected)")
        if d.get("base_digest") != eval_digest(seed):
            raise ValueError("parent state changed since the chain was scored; re-score it before dispatching 1/16")
    if canon(run) == canon(seed):
        raise ValueError("a trial cannot be its own parent")
    tg, rg, xt, xp = load_source(seed)
    fb = strict_feedback(seed)
    Ft, outt = project(fb, "trans", tg, rg)
    Fp, outp = project(fb, "pwall", tg, rg)
    Ft, Fp = np.where(outt, 1.0, Ft), np.where(outp, 0.0, Fp)
    yt_, yr_, yt, yp = load_source(run)
    if not (np.array_equal(yt_, tg) and np.array_equal(yr_, rg)):
        raise ValueError("trial target axes are not identical to the seed axes")
    et = np.abs(yt - (xt + alpha * (Ft - xt)))
    ex = xp + alpha * (Fp - xp)
    ep = np.abs(yp - ex)
    bad_t, bad_p = int((et > 1e-12).sum()), int((ep > 1e-3 + 1e-9 * np.abs(ex)).sum())
    if bad_t or bad_p:
        raise ValueError(f"blend check FAIL: {bad_t} trans / {bad_p} pwall nodes out of tolerance "
                         f"(max {et.max():.3e}, {ep.max():.3e} Pa)")
    meta = json.loads((run / "source" / "source_meta.json").read_text())
    files = {"npz": run / "source" / "target_source.npz", "bin": run / "source" / "target_source.bin",
             "deployed_bin": run / "lip_tables" / "target_source.bin", "ini": run / "pluto.ini"}
    h = {k: sha(p) for k, p in files.items()}
    if not (h["bin"] == h["deployed_bin"] == meta.get("bin_sha256")):
        raise ValueError("target_source.bin, deployed lip_tables copy and source_meta bin_sha256 disagree")
    axes, fields = read_bin(files["bin"])
    z = np.load(files["npz"])
    if list(axes) != ["t", "r"] or not (np.array_equal(axes["t"], yt_) and np.array_equal(axes["r"], yr_)):
        raise ValueError("binary axes are not exactly (t, r) of the NPZ")
    required = ("mdot", "Tv", "rhov", "uv", "Ts", "A", "mdot_pe", "T_pe", "Mpe_cum", "Kpe_cum")   # v1x9 PE v2 source
    if set(fields) != set(required):
        raise ValueError(f"binary fields {sorted(fields)} != required v1x9 PE v2 set {sorted(required)}")
    for k, v in fields.items():
        if not np.isfinite(v).all():
            raise ValueError(f"binary field {k} non-finite")
        if k in ("mdot", "Tv", "rhov", "Ts", "mdot_pe", "T_pe", "Mpe_cum", "Kpe_cum") and (v < 0).any():
            raise ValueError(f"binary field {k} negative")
        if k == "A" and ((v < 0) | (v > 1)).any():
            raise ValueError("binary absorptance out of [0, 1]")
        if k not in z.files or not np.array_equal(np.asarray(z[k], float), v):
            raise ValueError(f"NPZ field {k} differs from the deployed binary")
    m = {"run": canon(run), "seed": canon(seed), "alpha": alpha, "hashes": h, "parent_digest": eval_digest(seed),
         "max_err_trans": float(et.max()), "max_err_pwall_Pa": float(ep.max())}
    if diagnostic:
        m["diagnostic"] = True
    m["binding"] = binding(m)
    return m


def score(run: Path, manifest: dict | None = None) -> dict:
    if manifest is not None:
        if canon(manifest["run"]) != canon(run):
            raise ValueError("manifest belongs to a different run")
        now = {"npz": sha(run / "source" / "target_source.npz"), "bin": sha(run / "source" / "target_source.bin"),
               "deployed_bin": sha(run / "lip_tables" / "target_source.bin"), "ini": sha(run / "pluto.ini")}
        if now != manifest["hashes"]:
            raise ValueError("run inputs changed since dispatch")
        if manifest.get("binding") != binding(manifest):
            raise ValueError("manifest fields were edited after dispatch (binding mismatch)")
    tg, rg, xt, xp = load_source(run)
    rec = record_for(run)
    fb = strict_feedback(run)
    hist = check_history(run, fb["t"], rec["procs"])
    Ft, outt = project(fb, "trans", tg, rg)
    Fp, outp = project(fb, "pwall", tg, rg)
    outside = outt | outp
    Ft, Fp = np.where(outt, 1.0, Ft), np.where(outp, 0.0, Fp)
    dt_, dp_ = Ft - xt, Fp - xp
    W = trap_dt(tg)[:, None] * ring_area(rg)[None, :]
    if not (np.all(W >= 0) and W.sum() > 0):
        raise ValueError("invalid quadrature weights")
    W = W / W.sum()
    rms_t = float(np.sqrt((W * dt_ ** 2).sum()))
    rms_p = float(np.sqrt((W * (dp_ / P_STAR) ** 2).sum()))
    if not (math.isfinite(rms_t) and math.isfinite(rms_p)):
        raise ValueError("non-finite merit components")
    ident = {"seed": True} if manifest is None else {"parent": canon(manifest["seed"]), "alpha": manifest["alpha"],
                                                       "parent_digest": manifest["parent_digest"],
                                                       "input_hashes": manifest["hashes"]}
    if manifest is not None and manifest.get("diagnostic"):
        ident["diagnostic"] = True
    out = {"run": canon(run), "digest": eval_digest(run), "identity": ident, "history": hist, "ledger": ledger(run),
           "Phi": max(rms_t, rms_p), "rms_trans_defect": rms_t, "rms_p_over_pstar": rms_p,
           "pwall_rel_l2": scaled_rel_l2(dp_, Fp), "pwall_max_diff_Pa": float(np.abs(dp_).max()),
           "fill_fraction_annulus_time": float((W * outside).sum()),
           "abs_diff_pct_same_run": float(rec["abs_diff_pct"]), "vapour_mass_kg": float(rec["total_source_mass_kg"])}
    out["record_sha256"] = record_sum(out)
    return out


def invalid(run: Path, manifest: dict, reason: str, evidence: Path) -> dict:
    """A7: a dispatched trial whose hydro run completed unusably (crash, failed validation). It counts towards the cap
    and is a rejected step length (not a ledger stop). The manifest must bind to the run and must not be diagnostic;
    terminal evidence (the job's exit record / log) is hashed into the record; and `score` must actually fail on the run
    (a scoreable run, including one with a ledger failure, can never be recorded invalid)."""
    if canon(manifest["run"]) != canon(run) or manifest.get("binding") != binding(manifest):
        raise ValueError("manifest does not bind to this run")
    if manifest.get("diagnostic"):
        raise ValueError("a diagnostic manifest cannot produce a chain record")
    if not reason.strip():
        raise ValueError("an invalid-trial record needs a reason")
    if not Path(evidence).is_file() or Path(evidence).stat().st_size == 0:
        raise ValueError("invalid needs a non-empty terminal evidence file (exit record or solver log)")
    try:
        score(run, manifest)
    except (ValueError, FileNotFoundError, OSError, KeyError) as e:
        score_error = f"{type(e).__name__}: {e}"
    else:
        raise ValueError("the run scores successfully; it cannot be recorded invalid")
    out = {"run": canon(run), "invalid": reason.strip(), "score_error": score_error,
           "evidence": {"path": str(evidence), "sha256": sha(evidence)},
           "identity": {"parent": canon(manifest["seed"]), "alpha": manifest["alpha"],
                        "parent_digest": manifest["parent_digest"], "input_hashes": manifest["hashes"]}}
    out["record_sha256"] = record_sum(out)
    return out


def project_out(run: Path, out: Path) -> dict:
    """A8 helper: F(x) projected exactly as score() does (fill: trans 1, pwall 0), written to `out` (the only write)."""
    tg, rg, _, _ = load_source(run)
    fb = strict_feedback(run)
    check_history(run, fb["t"], record_for(run)["procs"])
    Ft, outt = project(fb, "trans", tg, rg)
    Fp, outp = project(fb, "pwall", tg, rg)
    np.savez_compressed(out, t=tg, r=rg, trans=np.where(outt, 1.0, Ft), pwall=np.where(outp, 0.0, Fp))
    return {"run": canon(run), "out": str(out), "digest": eval_digest(run), "npz_sha256": sha(out)}


def gate(ev: dict, parent_mass_kg: float) -> dict:
    if not (math.isfinite(parent_mass_kg) and parent_mass_kg > 0):
        raise ValueError("parent vapour mass must be finite and positive")
    g = {"pwall_rel_l2<0.10": ev["pwall_rel_l2"] < 0.10,
         "rms_trans<0.05": ev["rms_trans_defect"] < 0.05,
         "|energy|<5%": abs(ev["abs_diff_pct_same_run"]) < 5.0,
         "|mass change|<10%": abs(ev["vapour_mass_kg"] - parent_mass_kg) < 0.10 * parent_mass_kg,
         "ledger": bool(ev["ledger"]["pass"])}
    g["all"] = all(g.values())
    return g


def decide(chain: dict) -> dict:
    """chain = {"seed": score-record (identity.seed), "rounds": [{"base": run, "trials": {"0.5": score | null, ...}}]}
    A key present with null = dispatched but not complete. Rules (PREREG P2-SR, A1–A7; records checksum-verified):
      - every completed evaluation is distinct (no run appears twice) and counts towards the cap of 12; an over-cap chain
        is rejected and no further work is authorised at the cap;
      - a trial's dispatch identity (parent, alpha) must equal its round base and slot;
      - every completed sibling's ledger is inspected (any ledger failure stops the chain);
      - the accepted trial is the first alpha in ALPHAS order passing Phi <= (1 - 0.1 a) Phi_base, and only if every
        larger alpha is complete and rejected; a larger alpha pending blocks; 1/16 only after 1/2, 1/4, 1/8 all rejected;
      - converged after two consecutive accepted evaluations with gate['all'] (mass vs the accepted parent)."""
    seed = chain["seed"]
    verify_record(seed, "seed")
    if seed.get("identity") != {"seed": True} or "invalid" in seed:
        raise ValueError("seed record lacks the seed identity")
    if canon(seed["run"]) != canon(SEED_RUN) or seed["digest"] != SEED_DIGEST:
        raise ValueError("seed record is not the declared reference evaluation (T078 r3 it15, A7 digest)")
    inv = chain.get("inventory")
    if not isinstance(inv, list):
        raise ValueError("chain lacks the dispatch inventory (list of every chain dispatch manifest)")
    for m in inv:
        if m.get("binding") != binding(m) or m.get("diagnostic"):
            raise ValueError(f"inventory manifest {m.get('run')} is unbound or diagnostic")
    inv_runs = [canon(m["run"]) for m in inv]
    if len(set(inv_runs)) != len(inv_runs):
        raise ValueError("inventory lists a run twice")
    listed = set()
    for k, rnd in enumerate(chain.get("rounds", [])):
        for a_s, v in rnd.get("trials", {}).items():
            if v is not None:
                verify_record(v, f"round {k} alpha {a_s}")
                if v.get("identity", {}).get("diagnostic"):
                    raise ValueError(f"round {k} alpha {a_s}: a diagnostic evaluation cannot enter the chain")
    seen = {seed["run"]}
    n_eval = 1
    for rnd in chain.get("rounds", []):
        for v in rnd.get("trials", {}).values():
            if v is not None:
                n_eval += 1
                if v["run"] in seen:
                    raise ValueError(f"evaluation {v['run']} appears more than once")
                seen.add(v["run"])
    n_eval = max(n_eval, 1 + len(inv))   # every inventory dispatch counts (off-path and pending ones reserve capacity)
    if n_eval > EVAL_CAP:
        raise ValueError(f"chain has {n_eval} completed evaluations, above the cap {EVAL_CAP}")
    if not seed["ledger"]["pass"]:
        return {"status": "stop: seed ledger failure", "evaluations": n_eval}
    base, consecutive, path, status = seed, 0, [seed["run"]], "seed only"
    rounds = chain.get("rounds", [])
    for k, rnd in enumerate(rounds):
        if canon(rnd["base"]) != canon(base["run"]):
            raise ValueError(f"round {k}: base is not the previously accepted run")
        trials = rnd.get("trials", {})
        if set(trials) - {str(a) for a in ALPHAS}:
            raise ValueError(f"round {k}: undeclared alpha")
        # every inventory dispatch from this base state must occupy its slot (completed or pending), and every completed
        # record must come from an inventory manifest with the same inputs
        for m in inv:
            if canon(m["seed"]) == canon(base["run"]) and m["parent_digest"] == base.get("digest"):
                slot = str(m["alpha"])
                ev = trials.get(slot, "absent")
                if ev == "absent":
                    raise ValueError(f"round {k}: dispatched trial {m['run']} (alpha {slot}) is missing from the chain")
                if ev is not None and (canon(ev["run"]) != canon(m["run"])
                                       or ev["identity"].get("input_hashes") != m["hashes"]):
                    raise ValueError(f"round {k}: slot {slot} record does not match its dispatch manifest")
        for a_s, ev in trials.items():
            if ev is not None and canon(ev["run"]) not in inv_runs:
                raise ValueError(f"round {k}: completed trial {ev['run']} has no dispatch manifest in the inventory")
        if "0.0625" in trials and not all(trials.get(str(a)) is not None for a in ALPHAS[:3]):
            raise ValueError(f"round {k}: alpha 1/16 dispatched before 1/2, 1/4, 1/8 were all complete")

        def passes(a, ev):
            return "invalid" not in ev and ev["Phi"] <= (1.0 - 0.1 * a) * base["Phi"]
        if "0.0625" in trials and any(passes(a, trials[str(a)]) for a in ALPHAS[:3]):
            raise ValueError(f"round {k}: alpha 1/16 dispatched although a larger alpha passed sufficient decrease")
        for a_s, ev in trials.items():
            if ev is None:
                continue
            idn = ev.get("identity", {})
            if idn.get("parent_digest") != base.get("digest"):
                raise ValueError(f"round {k}: trial {ev['run']} was dispatched from a different state of its parent")
            if canon(idn.get("parent", "/")) != canon(base["run"]) or idn.get("alpha") != float(a_s):
                raise ValueError(f"round {k}: trial {ev['run']} was dispatched from {idn.get('parent')} at "
                                 f"{idn.get('alpha')}, not from the base at {a_s}")
            if "invalid" in ev:
                continue
            if not ev["ledger"]["pass"]:
                return {"status": "stop: ledger failure", "round": k, "alpha": float(a_s), "evaluations": n_eval, "path": path}
            if not (math.isfinite(ev["Phi"]) and math.isfinite(base["Phi"])):
                raise ValueError("non-finite merit")
        chosen = None
        for a in ALPHAS:
            ev = trials.get(str(a), "absent")
            if ev == "absent":
                if n_eval >= EVAL_CAP:
                    return {"status": "stop: evaluation cap", "round": k, "evaluations": n_eval, "path": path}
                return {"status": "dispatch alpha", "alpha": a, "round": k, "evaluations": n_eval, "path": path,
                        "base_digest": base["digest"], "authorised": True}
            if ev is None:
                return {"status": "pending", "round": k, "waiting_for_alpha": a, "evaluations": n_eval, "path": path}
            if passes(a, ev):
                chosen = (a, ev)
                break
        if chosen is None:
            return {"status": "stop: all step lengths failed", "round": k, "evaluations": n_eval, "path": path}
        a, ev = chosen
        g = gate(ev, base["vapour_mass_kg"])
        consecutive = consecutive + 1 if g["all"] else 0
        path.append(ev["run"])
        base = ev
        status = f"accepted alpha={a} in round {k}; consecutive gate passes {consecutive}"
        if consecutive >= 2:
            return {"status": "converged", "round": k, "evaluations": n_eval, "path": path, "last_gate": g}
        if k < len(rounds) - 1:
            continue
        if n_eval >= EVAL_CAP:
            return {"status": "stop: evaluation cap", "round": k, "evaluations": n_eval, "path": path, "last_gate": g}
        return {"status": status, "evaluations": n_eval, "path": path, "base": base["run"], "last_gate": g,
                "base_digest": base["digest"], "next": "dispatch round from accepted base", "authorised": True}
    return {"status": status, "evaluations": n_eval, "path": path, "base": base["run"], "authorised": n_eval < EVAL_CAP}


def main(argv=None):
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("dispatch")
    d.add_argument("run", type=Path)
    d.add_argument("seed", type=Path)
    d.add_argument("alpha", type=float)
    d.add_argument("--chain", type=Path)
    d.add_argument("--diagnostic", action="store_true", help="any 0 < alpha <= 1; manifest marked, never chain-eligible")
    s = sp.add_parser("score")
    s.add_argument("run", type=Path)
    s.add_argument("--manifest", type=Path)
    pj = sp.add_parser("project")
    pj.add_argument("run", type=Path)
    pj.add_argument("--out", type=Path, required=True)
    v = sp.add_parser("invalid")
    v.add_argument("run", type=Path)
    v.add_argument("--manifest", type=Path, required=True)
    v.add_argument("--reason", required=True)
    v.add_argument("--evidence", type=Path, required=True)
    c = sp.add_parser("decide")
    c.add_argument("chain", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "dispatch":
        out = dispatch(run_path(a.run), run_path(a.seed), a.alpha, json.loads(a.chain.read_text()) if a.chain else None,
                       a.diagnostic)
    elif a.cmd == "score":
        out = score(run_path(a.run), json.loads(a.manifest.read_text()) if a.manifest else None)
    elif a.cmd == "project":
        out = project_out(run_path(a.run), a.out)
    elif a.cmd == "invalid":
        out = invalid(run_path(a.run), json.loads(a.manifest.read_text()), a.reason, a.evidence)
    else:
        out = decide(json.loads(a.chain.read_text()))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
