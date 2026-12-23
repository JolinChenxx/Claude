"""Comparison points of the E1 vapour side for the C kernels (docs/E1_INTERFACE.md, section 4), and the check of a table
against the numbers printed in the E1 specification.

    python scripts/e1_points.py --eos <eos.bin> --out tests/data/e1_points.json     inputs and expected values
    python scripts/e1_points.py --eos <eos.bin> --check                             specification table and SHA256
    python scripts/e1_points.py --eos <eos.bin> --excerpt tests/data/e1_eos_Y1.bin  pure-Cu part, 1e3-2e4 K, same nodes
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lipsim import params as P  # noqa: E402
from lipsim.tables.build import read_bin, write_bin  # noqa: E402
from lipsim.target import e1_eos as ee  # noqa: E402
from lipsim.target import model as tm  # noqa: E402

ARCHIVED = "8d3ad1d053f9078c8df34979c2d7f1dbe2478016b941526e510bcab52aba39cb"
SPEC = ((7020.0, 202.846, 3.45868, 220.305, 4.79242), (7500.0, 282.034, None, 286.184, 4.84105), (7792.2, 337.908, None, 329.332, 4.88160))


def limit_temperatures(E):
    """Cap end points, every temperature knot between them, the temperatures where the root crosses a density knot, midpoints."""
    lo, hi = E.mat.T_cap, E.mat.T_lim_max
    knots = [t for t in 10.0 ** E.tab.lt if lo < t < hi]
    for lr in E.tab.lr:
        f = [np.log10(E.root(t)) - lr for t in (lo, hi)]
        if f[0] < 0 < f[1]:
            a, b = lo, hi
            for _ in range(60):  # num
                c = 0.5 * (a + b)
                a, b = (c, b) if np.log10(E.root(c)) < lr else (a, c)
            knots.append(0.5 * (a + b))
    T = sorted([lo, hi, *knots])
    return sorted(T + [0.5 * (a + b) for a, b in zip(T, T[1:])])


def points(E):
    lookup = [(rho, T, Y) for rho in (3e-3, 0.7, 41.0, 251.0) for T in (1500.0, 2835.0, 7020.0, 15000.0) for Y in (1.0,)]
    out = {"table_sha256": E.sha256, "units": "SI, native gas energies", "s": E.s, "p_b": E.p_b,
           "constants": {"R": E.sat.R, "p0": E.sat.p0, "Tb": E.sat.Tb, "Lv": E.sat.Lv},
           "lookup": [dict(rho=r, T=T, Y=Y, e=E.e(r, T, Y), p=E.p(r, T, Y), cs2=E.cs2(r, T, Y)) for r, T, Y in lookup],
           "phase_explosion": [], "knight": [], "condensate": []}
    for T in limit_temperatures(E):
        rho, h, a = E.pe_state(T)
        out["phase_explosion"].append(dict(Tlim=T, p_star=E.psat(T), rho_v=rho, h=h, a=a, cs2=E.cs2(rho, T), J_max=rho * a))
    for Ts in (2900.0, 4000.0, 5500.0, 7020.0, 7792.2):
        for x in (0.01, 0.2, 0.21, 0.35, 0.6, 0.9, 0.99, 1.0, 1.5):
            p = x * E.psat(Ts)
            out["knight"].append(dict(Ts=Ts, p=p, **E.knight(Ts, p)))
    for rho, T, Y, v2 in ((1.0, 5000.0, 1.0, 0.0), (30.0, 9000.0, 0.4, 250.0 ** 2), (2.0, 4000.0, 1e-6, 0.0), (1.0, 12000.0, 2e-6, 1e6)):
        b, reg = E.condensate(rho, T, Y, v2)
        out["condensate"].append(dict(rho=rho, T=T, Y=Y, v2=v2, b_C=b, trace_density=bool(reg)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--eos", type=Path, required=True)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--excerpt", type=Path)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    E = ee.E1Eos(a.eos, tm.Material(), P.get("T_ambient"))
    if a.excerpt:
        ax, f = read_bin(a.eos)
        k = (ax["log10_T"] >= 3.0) & (ax["log10_T"] <= 4.31)  # num
        one = [v[:, k][:, :, [-1, -1]] for v in (f["e"], f["p"])]
        write_bin(a.excerpt, {"log10_rho": ax["log10_rho"], "log10_T": ax["log10_T"][k], "Y_cu": np.array([0.0, 1.0])}, dict(e=one[0], p=one[1]))
    if a.out:
        a.out.write_text(json.dumps(points(E), indent=1) + "\n")
    if a.check:
        ok = abs(E.s / 1e6 + 5.18976052) < 1e-8
        print(f"sha256 {E.sha256} archived: {E.sha256 == ARCHIVED}\ns = {E.s:.2f} J/kg")
        for T, p, Hl, rho, cost in SPEC:
            r, h, _ = E.pe_state(T)
            c = (h - E.s - float(E.H_l(T))) / 1e6
            good = abs(E.psat(T) / 1e6 - p) < 6e-4 and abs(r - rho) < 6e-4 and abs(c - cost) < 6e-6  # num (printed digits)
            ok &= good
            print(f"T {T}: p* {E.psat(T) / 1e6:.3f} MPa, rho {r:.3f}, h {h / 1e6:.5f}, h-s-H_l {c:.5f} MJ/kg, as printed: {good}")
        print("specification numbers reproduced:", ok)
        return 0 if ok and E.sha256 == ARCHIVED else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
