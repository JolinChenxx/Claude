"""P2-SR: verify that a dispatched trial's saved input equals the declared blend x + alpha (F(x) - x) of the seed
(astra 1211-L). Read-only.

Usage: python scripts/p2sr_blend_check.py SEED_RUN_DIR TRIAL_SOURCE_NPZ ALPHA [--archive NPZ]
  SEED_RUN_DIR      the seed hydro run (its source/target_source.npz is x; its feedback gives F(x))
  TRIAL_SOURCE_NPZ  target_source.npz of the trial (trans_used, pwall_used)
  --archive         use this surface_transmission.npz for F instead of re-merging the raw rank files
Per node: trans |err| <= 1e-12; pwall |err| <= 1e-3 Pa + 1e-9 |expected| (exact axes required); exit 1 otherwise.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from p2sr_merit import project  # noqa: E402
from lipsim.batch import read_surftrans  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("seed", type=Path)
    ap.add_argument("trial_source", type=Path)
    ap.add_argument("alpha", type=float)
    ap.add_argument("--archive", type=Path, default=None)
    a = ap.parse_args(argv)
    x = np.load(a.seed / "source" / "target_source.npz")
    tg, rg = x["t"], x["r"]
    fb = dict(np.load(a.archive)) if a.archive else read_surftrans(a.seed)
    Ft = np.nan_to_num(project(fb, "trans", tg, rg), nan=1.0)
    Fp = np.nan_to_num(project(fb, "pwall", tg, rg), nan=0.0)
    y = np.load(a.trial_source)
    if not (np.array_equal(y["t"], tg) and np.array_equal(y["r"], rg)):
        print("FAIL: trial target axes are not identical to the seed axes"); sys.exit(1)
    if y["trans_used"].shape != x["trans_used"].shape or y["pwall_used"].shape != x["pwall_used"].shape:
        print("FAIL: field shapes differ"); sys.exit(1)
    et = np.abs(y["trans_used"] - (x["trans_used"] + a.alpha * (Ft - x["trans_used"])))
    ep = np.abs(y["pwall_used"] - (x["pwall_used"] + a.alpha * (Fp - x["pwall_used"])))
    # per-node tolerance (astra 1211-L r2): trans |err| <= 1e-12; pwall |err| <= 1e-3 Pa + 1e-9 |expected|
    exp_p = x["pwall_used"] + a.alpha * (Fp - x["pwall_used"])
    bad_p = ep > 1e-3 + 1e-9 * np.abs(exp_p)
    print(f"alpha={a.alpha}: max|d trans|={et.max():.3e}  max|d pwall|={ep.max():.3e} Pa  nodes out of tol: "
          f"trans {(et > 1e-12).sum()}, pwall {bad_p.sum()}")
    ok = et.max() <= 1e-12 and not bad_p.any()
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
