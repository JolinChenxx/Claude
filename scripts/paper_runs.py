"""Where the archived outputs of each plume run live, and the wording used for it on a figure (no run codes on figures).

A run is KEY or KEY=PATH[,PATH...]. PATH is a folder (standard file names below) or a CSV/NPZ file, recognised by its
columns. A KEY without PATH is looked up in SOURCES, then in results/SYNC_1223/KEY. A run or file that does not exist is
left out of the figure and listed on the terminal; nothing is substituted.
"""
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
OFF = 28.0                                      # ns, reg:t0_offset_shock
DEFAULT = ["it15", "C1", "C1W-lo", "C1W-hi", "S0", "S1", "S2", "S3", "S4"]   # order of docs/PLAN_1228.md section 2
LABEL = {
    "it15": "Prescribed source,\nbulk conduction off", "C1": "Prescribed source,\nbulk conduction on",
    "C1W-lo": "Prescribed source,\nwall jump, low α", "C1W-hi": "Prescribed source,\nwall jump, high α",
    "S0": "Step coupling,\nbulk conduction off", "S1": "Step coupling,\nbulk conduction on",
    "S2": "Step coupling,\n1/2 interval", "S3": "Step coupling,\n1/4 interval", "S4": "Step coupling,\n1/8 interval",
    "S3r": "1/4 interval,\nmatched droplets", "S4r": "1/8 interval,\nmatched droplets",
    "S5r": "1/16 interval,\nmatched droplets", "S5W-lo": "1/16 interval,\nwall jump, low α", "S5W-hi": "1/16 interval,\nwall jump, high α",
    "S3W-lo": "1/4 interval,\nwall jump, low α", "S3W-hi": "1/4 interval,\nwall jump, high α",
    "S4W-lo": "1/8 interval,\nwall jump, low α", "S4W-hi": "1/8 interval,\nwall jump, high α",
}
SHORT = {"it15": "Prescribed,\nbulk cond. off", "C1": "Prescribed,\nbulk cond. on", "C1W-lo": "Prescribed,\njump, low α", "C1W-hi": "Prescribed,\njump, high α",
         "S0": "Stepwise,\nbulk cond. off", "S1": "Stepwise,\nbulk cond. on", "S2": "Stepwise,\n1/2 interval",
         "S3": "Stepwise,\n1/4 interval", "S4": "Stepwise,\n1/8 interval",
         "S3r": "Stepwise,\n1/4 interval", "S4r": "Stepwise,\n1/8 interval", "S5r": "Stepwise,\n1/16 interval", "S5W-lo": "Stepwise, 1/16\njump, low α", "S5W-hi": "Stepwise, 1/16\njump, high α", "S3W-lo": "Stepwise, 1/4\njump, low α", "S3W-hi": "Stepwise, 1/4\njump, high α", "S4W-lo": "Stepwise, 1/8\njump, low α", "S4W-hi": "Stepwise, 1/8\njump, high α"}   # more than four runs side by side
FILES = {"budget": "budget.csv", "metrics": "metrics_b_sa_high.csv", "shock": "shock_track.csv", "frames": "frames_b_sa.npz"}
SOURCES = {"it15": {                            # archived before the one-folder-per-run layout
    "budget": "results/T078/pe2_thin_G0wr_v1x9_r3/it15/budget.csv",
    "metrics": "results/T101/C0/metrics_b_sa_high.csv",
    "shock": "results/T078/pe2_thin_G0wr_v1x9_r3/it15/shock_track.csv",
    "frames": "results/T101/C0/frames_b_sa.npz",
    "gas_cu": "results/T114/w2/F_L11_mC/w2_budget.json"}}


def _kind(p):
    if p.suffix == ".npz":
        return "frames"
    head = open(p).readline()
    for kind, col in (("energy", "member"), ("budget", "E_inc"), ("metrics", "sigma_x2_um2"), ("shock", "R_axis_um")):
        if col in head.strip().split(","):
            return kind
    raise ValueError(f"{p}: not a budget, energy, metrics or shock file")


def resolve(spec):
    """{'key', 'label', kind: Path...}; empty of files when the run does not exist."""
    key, _, paths = spec.partition("=")
    run = {"key": key, "label": LABEL.get(key, key), "short": SHORT.get(key, key)}
    if paths:
        for p in map(Path, paths.split(",")):
            if p.is_dir():
                run |= {k: p / f for k, f in FILES.items() if (p / f).exists()}
            elif p.exists():
                run[_kind(p)] = p
            else:
                raise FileNotFoundError(p)
    elif key in SOURCES:
        run |= {k: REPO / f for k, f in SOURCES[key].items() if (REPO / f).exists()}
    else:
        d = REPO / "results/SYNC_1223" / key.replace("-", "_")   # C1W-lo is stored as C1W_lo
        run |= {k: d / f for k, f in FILES.items() if (d / f).exists()}
    return run


def existing(specs, kinds):
    """Runs holding at least one of `kinds`; prints what is absent."""
    out = []
    for s in specs:
        r = resolve(s); miss = [FILES.get(k, k) for k in kinds if k not in r]
        if len(miss) == len(kinds):
            print(f"absent: {r['key']} (none of {', '.join(miss)})"); continue
        if miss:
            print(f"missing for {r['key']}: {', '.join(miss)}")
        out.append(r)
    return out


def table(p, key=None):
    """Numeric CSV; rows cut by a crash or an unfinished write become NaN rows and are dropped."""
    d = pd.read_csv(p, comment="#")
    if "member" in d:
        d = d[d.member == key].drop(columns="member")
    return d.apply(pd.to_numeric, errors="coerce").dropna(subset=["t_ns"]).reset_index(drop=True)


def exp_metrics():
    return pd.read_csv(REPO / "data/exp/metrics_high.csv").groupby("t_ns").mean(numeric_only=True)


def exp_shock():
    s = pd.read_csv(REPO / "data/exp/curves/fig3d_shock.csv", comment="#")
    s = s[s.fluence == "high"].sort_values("t_ns")
    return s.t_ns.to_numpy(float), s.R_um.to_numpy(float)
