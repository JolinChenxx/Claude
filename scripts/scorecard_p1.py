"""P1 scorecard: the final-report S4 numbers for any member, so the bug-fixed model is scored exactly as T060 was.

    python scripts/scorecard_p1.py --member NAME=IMAGE_DIR[,SHOCK_CSV] [...] [--out results/P1/scorecard.md]

IMAGE_DIR holds metrics_b_sa_high.csv (production imaging, +28 ns, high defocus). SHOCK_CSV is the shock_track.csv
(solver clock; t_plume = t_solver - 28 ns). Definitions are those of docs/final_report_S4.md / brief_1205 / audit_e1b:
  shock log-RMSE      sqrt(mean(ln(R_model(t+28)/R_exp)^2)) over all digitised Fig. 3d high-fluence points
  sigma_x >= 150 ns   median and range of (model/exp - 1)
  primary window      8 frames 80-300 ns: mean |d sigma_z|, mean |d(sigma_z/sigma_x)|
  L trend             L(t)/L(300) log-RMSE, frames >= 150 ns and all frames
  late                L730/L300; decay time 300-630 ns (camera L, -1/slope of ln L)
No number here is used to choose anything; it is a read-out against the declared metrics.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim.pipeline.metrics import decay_time  # noqa: E402

PRIMARY = [80, 150, 160, 180, 200, 250, 260, 300]
OFFSET_NS = 28.0  # reg:t0_offset_shock (PREREG t0 alignment)
T_REF = 300.0  # num (ns, registry t_ref_norm)


def exp_tables():
    em = pd.read_csv(ROOT / "data/exp/metrics_high.csv").groupby("t_ns").mean(numeric_only=True)
    s = pd.read_csv(ROOT / "data/exp/curves/fig3d_shock.csv", comment="#")
    s = s[s.fluence == "high"].sort_values("t_ns").reset_index(drop=True)  # all digitised points (n = 21 in range)
    return em, s


def score(img_dir: Path, shock_csv: Path | None, em, s) -> dict:
    m = pd.read_csv(img_dir / "metrics_b_sa_high.csv")
    if m.t_ns.duplicated().any():  # astra 1210-H: unique, sorted time axis
        raise ValueError(f"{img_dir}: duplicate t_ns rows")
    m = m.set_index("t_ns").sort_index()
    t = [x for x in m.index if x in em.index and np.isfinite(m.loc[x, "L"])]
    sx_m, sz_m = np.sqrt(m.sigma_x2_um2), np.sqrt(m.sigma_z2_um2)
    sx_e, sz_e = np.sqrt(em.sigma_x2_um2), np.sqrt(em.sigma_z2_um2)
    out = {}
    late = [x for x in t if x >= 150]
    rx = np.array([sx_m[x] / sx_e[x] - 1 for x in late])
    out["sigma_x >=150 ns median / range (%)"] = f"{100 * np.median(rx):+.1f} / {100 * rx.min():+.0f} to {100 * rx.max():+.0f}"
    pw = [x for x in PRIMARY if x in t]
    pflag = "" if len(pw) == len(PRIMARY) else f" INCOMPLETE (missing {[x for x in PRIMARY if x not in pw]})"  # astra 1210-H
    out["primary mean |d sigma_z| (um)"] = f"{np.mean([abs(sz_m[x] - sz_e[x]) for x in pw]):.1f}{pflag}"
    out["primary mean |d(sigma_z/sigma_x)|"] = f"{np.mean([abs(sz_m[x] / sx_m[x] - sz_e[x] / sx_e[x]) for x in pw]):.2f}{pflag}"
    out["sigma_z 80 / 300 / 730 ns (um), exp"] = " / ".join(f"{sz_m.get(x, np.nan):.0f}" for x in (80, 300, 730)) + \
        "  (" + " / ".join(f"{sz_e[x]:.0f}" for x in (80, 300, 730)) + ")"
    # astra 1210-G: a gate verdict needs the actual, positive 300 ns reference and every declared early frame
    if T_REF not in m.index or not (np.isfinite(m.L[T_REF]) and m.L[T_REF] > 0):
        raise ValueError(f"{img_dir}: no positive L at the {T_REF:.0f} ns reference frame")
    if T_REF not in em.index or not (np.isfinite(em.L[T_REF]) and em.L[T_REF] > 0):
        raise ValueError(f"experiment: no positive L at the {T_REF:.0f} ns reference frame")
    Lm = m.L / m.L[T_REF]  # astra 1210-H: direct reference, no interpolation over a possibly unsorted axis
    Le = em.L / em.L[T_REF]
    lr = np.array([np.log(Lm[x] / Le[x]) for x in t if Lm[x] > 0 and Le[x] > 0])
    lr150 = np.array([np.log(Lm[x] / Le[x]) for x in late if Lm[x] > 0 and Le[x] > 0])
    out["L trend log-RMSE >=150 / all"] = f"{np.sqrt(np.mean(lr150 ** 2)):.2f} / {np.sqrt(np.mean(lr ** 2)):.2f}"
    # PREREG 'P2-PE v2' rule (a) (astra 1209-D): early window 80-250 ns and per-frame saturation 150-250 ns
    early = [x for x in t if 80 <= x <= 250]
    lre = np.array([np.log(Lm[x] / Le[x]) for x in early if Lm[x] > 0 and Le[x] > 0])
    n_early = len([x for x in em.index if 80 <= x <= 250])
    flag = "" if lre.size == n_early else f" INCOMPLETE ({lre.size}/{n_early} frames)"
    out["L trend log-RMSE 80-250 ns"] = f"{np.sqrt(np.mean(lre ** 2)):.2f} (n={lre.size}){flag}"
    if "n_sat" in m.columns:
        out["n_sat 150/160/180/200/250 ns"] = " / ".join(f"{int(m.n_sat[x])}" if x in m.index else "-" for x in (150, 160, 180, 200, 250))
    lflag = "" if 730 in m.index else " (no 730 ns frame)"
    out["L730/L300 (exp 0.107)"] = f"{Lm.get(730, np.nan):.3f}{lflag}"
    tau, _ = decay_time(list(m.index), list(m.L))
    tau_e, _ = decay_time(list(em.index), list(em.L))
    out[f"decay time 300-630 ns (exp {tau_e:.0f})"] = f"{tau:.0f}"
    if shock_csv is not None and Path(shock_csv).exists():
        k = pd.read_csv(shock_csv).dropna(subset=["R_axis_um"])
        R = np.interp(s.t_ns + OFFSET_NS, k.t_ns, k.R_axis_um, left=np.nan, right=np.nan)
        ok = np.isfinite(R) & (R > 0)
        out["shock log-RMSE vs Fig. 3d (limit 0.10)"] = f"{np.sqrt(np.mean(np.log(R[ok] / s.R_um[ok]) ** 2)):.3f} (n={ok.sum()})"
    else:
        out["shock log-RMSE vs Fig. 3d (limit 0.10)"] = "n/a"
    # astra 1210-H: imaging settings provenance (mixed Stark/subpix settings must be visible)
    js = img_dir / "image_summary.json"
    st = json.loads(js.read_text()).get("settings", {}) if js.exists() else {}
    out["imaging (stark / subpix / rev)"] = (f"{st.get('stark_match', 'unknown')} / {st.get('subpix', 'unknown')} / "
                                             f"{st.get('code_rev', 'unknown')}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--member", action="append", required=True, help="NAME=IMAGE_DIR[,SHOCK_CSV]")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    em, s = exp_tables()
    cols = {}
    for spec in a.member:
        name, rest = spec.split("=", 1)
        parts = rest.split(",")
        cols[name] = score(ROOT / parts[0], (ROOT / parts[1]) if len(parts) > 1 else None, em, s)
    keys = list(next(iter(cols.values())).keys())
    lines = ["| metric | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    lines += ["| " + k.replace("|", r"\|") + " | " + " | ".join(cols[c][k] for c in cols) + " |" for k in keys]
    txt = "\n".join(lines)
    print(txt)
    if a.out:
        Path(ROOT / a.out).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / a.out).write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
