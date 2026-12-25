"""SI ledger tables of the runs with gas conduction, from results/SYNC_1223/<run>/budget.csv (last row, 800 ns solver time).

Gas energy:  gain of internal and kinetic energy = laser absorbed in gas + energy with the source - radiation - heat to the wall.
Laser:       incident = absorbed in gas + absorbed in target + not absorbed.
Copper:      in the gas = phase explosion + evaporation - recondensation; evaporation is the source total minus the other two terms,
             so the closure of copper is tested by gas copper against the source total.
Usage: python scripts/paper_si_tables.py [--out docs/SI_LEDGER.md]
"""
import argparse
from pathlib import Path
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
RUNS = [("C1", "prescribed", "-"), ("C1W_lo", "prescribed", "low"), ("C1W_hi", "prescribed", "high"), ("S1", "0.05 ns", "-"),
        ("S2", "0.025 ns", "-"), ("S3r", "0.0125 ns", "-"), ("S3W_lo", "0.0125 ns", "low"), ("S3W_hi", "0.0125 ns", "high"),
        ("S4r", "0.00625 ns", "-"), ("S4W_lo", "0.00625 ns", "low"), ("S4W_hi", "0.00625 ns", "high"),
        ("S5r", "0.003125 ns", "-"), ("S5W_lo", "0.003125 ns", "low"), ("S5W_hi", "0.003125 ns", "high")]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", type=Path, default=REPO / "docs/SI_LEDGER.md"); a = ap.parse_args()
    E, M = [], []
    for run, step, jump in RUNS:
        b = pd.read_csv(REPO / f"results/SYNC_1223/{run}/budget.csv"); r, z = b.iloc[-1], b.iloc[0]
        assert abs(r.t_ns - 800) < 0.01, (run, r.t_ns)
        gain_i, gain_k = r.E_internal - z.E_internal, r.E_kinetic - z.E_kinetic
        res_g = gain_i + gain_k - (r.E_gas_abs + r.E_src - r.E_rad - r.E_wall)
        res_l = r.E_inc - r.E_gas_abs - r.E_targ_abs - r.E_esc
        E.append([run, step, jump] + [f"{v * 1e6:.1f}" for v in (r.E_gas_abs, r.E_targ_abs, r.E_esc, r.E_src, r.E_rad, r.E_wall, gain_i, gain_k)]
                 + [f"{100 * res_l / r.E_inc:.4f}", f"{100 * res_g / r.E_gas_abs:.4f}"])
        ev = r.M_src - r.M_pe + r.M_recondensed
        M.append([run, step, jump] + [f"{v * 1e12:.3f}" for v in (r.M_pe, ev, r.M_recondensed, r.M_Cu)] + [f"{100 * (r.M_Cu - r.M_src) / r.M_src:.4f}"])
    tab = lambda h, R: "\n".join(["| " + " | ".join(h) + " |", "|" + "---|" * len(h)] + ["| " + " | ".join(x) + " |" for x in R])
    k = ["Run", "Coupling interval", "Wall jump"]
    a.out.write_text("# SI tables: energy and copper ledgers at 800 ns solver time\n\nWritten by `scripts/paper_si_tables.py`; do not edit by hand. "
        "All runs include heat conduction in the gas. Run names are internal.\n\n**Table S-energy (µJ).** Incident laser energy 393.6 µJ in every run.\n\n"
        + tab(k + ["Absorbed in gas", "Absorbed in target", "Not absorbed", "With copper source", "Radiated", "Heat to wall", "Internal gain", "Kinetic gain", "Laser balance error (% of incident)", "Gas balance error (% of absorbed)"], E)
        + "\n\n**Table S-copper (ng).** Evaporation is gross.\n\n" + tab(k + ["Phase explosion", "Evaporation", "Recondensed", "Copper in gas", "Gas copper minus source (%)"], M) + "\n", encoding="utf-8")
    print(a.out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
