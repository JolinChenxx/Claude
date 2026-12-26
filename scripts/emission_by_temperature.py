"""Which gas temperature does the band-b light come from? Exported field snapshots, camera line and continuum model.

    python scripts/emission_by_temperature.py --tables <C0 imaging tables> --out results/PAPER_1228/emission_by_temperature.csv \
        [--runs it15=results/T100 C1=results/SYNC_1223/C1 S4r=results/SYNC_1223/S4r ...]

Optically thin power in the camera band (W/sr, full volume), split by the temperature of the emitting cell. T is inverted from the saved
(rho, p, Y) as in the camera pipeline. No self-absorption, no gate, no defocus: compare the totals with the camera signal before use.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "src"), str(REPO / "scripts")]
import diag_emission as D  # noqa: E402
from lipsim import params as P  # noqa: E402
from lipsim.image import forward as F  # noqa: E402
from lipsim.image.run import T_from_p  # noqa: E402

D.T_BINS = [0, 5e3, 6e3, 7e3, 8e3, 1e4, 1.2e4, 1.5e4, 1e9]    # K; 8000 K is the contour of the mechanism figure


def edges(c):
    e = np.zeros(len(c) + 1)
    for i, x in enumerate(c):
        e[i + 1] = 2 * x - e[i]
    if not (np.diff(e) > 0).all():
        raise ValueError("cell centres do not give increasing edges")
    return e * 1e-6


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tables", type=Path, required=True); ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--runs", nargs="+", default=["it15=results/T100", "C1=results/SYNC_1223/C1", "S3r=results/SYNC_1223/S3r",
                                                  "S4r=results/SYNC_1223/S4r", "S4W_lo=results/SYNC_1223/S4W_lo", "S4W_hi=results/SYNC_1223/S4W_hi"])
    a = ap.parse_args()
    band = P.resolve({"f": "@filter_scenarios_nm"})["f"]["b"]
    tab = F.Tables(a.tables, trace_linear=True)
    rows = []
    for spec in a.runs:
        k, d = spec.split("=")
        for f in sorted((REPO / d).rglob(f"{k}_snap_*.npz"), key=lambda f: int(f.stem.split("_")[-1])):
            z = np.load(f); Y = np.clip(z["tr1"], 0, 1)
            T = np.maximum(T_from_p(a.tables, z["rho"], z["prs"] * 1e6, Y), 1.0)
            r = D.decompose(z["rho"], T, Y, edges(z["r_um"]), edges(z["z_um"]), tab, band)
            rows.append({"run": k, "t_ns": float(z["t_ns"]) - 28.0, **r}); print(k, f.stem, f"{r['P_total_W_sr']:.4g}", flush=True)
    pd.DataFrame(rows).to_csv(a.out, index=False); print("band", band, "wrote", a.out)


if __name__ == "__main__":
    main()
