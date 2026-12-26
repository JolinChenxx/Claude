"""Offline property sensitivity only. Run with python no_transport.py --workers 3.

The optional archive is the optical table whose digest is recorded in the
main run manifest. The CSV contains raw values in SI units and signed percent
changes relative to the archived treatment. No transport table is written.
"""
import argparse
import csv
import hashlib
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "src"))
from lipsim import params
from lipsim.eos.mixture import equilibrium
from lipsim.tables.build import read_bin
from lipsim.transport.diffusion import D_binary_v2
from lipsim.transport.kappa import kappa

OPT_SHA = "b132526adad5cbe9b716cd1f3b9b549a39944f3c4629de31d13193faa1808a53"
Y_VALUES = (0., 1e-6, .1, .5, .9)
TEMPS = sorted(set(range(300, 12001, 100)) | set(range(1500, 5001, 25)))
FIELDS = ("heavy_W_mK", "total_W_mK", "D_m2_s")


def remapped():
    overrides = {}
    for key in ("hs_diameter", "polarizability"):
        original = params.get(key)
        if False not in original or "NO" in original:
            raise ValueError("Expected the original unquoted NO entries")
        values = original.copy()
        values["NO"] = values.pop(False)
        overrides[key] = values
    return overrides


def sample(rt):
    rho, temp, fractions = rt
    if params.overrides():
        raise ValueError("Use the default registry with no environmental overrides")
    fixed = remapped()
    states = {y: equilibrium(rho, temp, y) for y in set(fractions) | {1e-6}}
    rows = []
    for y in fractions:
        state = states[y]
        # Match the table builder: conductivity at Y=0, diffusion at trace Y.
        trace = states[y if y else 1e-6]
        before = kappa(state)
        d0 = D_binary_v2(trace)
        try:
            params.set_thread_overrides(fixed)
            after = kappa(state)
            d1 = D_binary_v2(trace)
        finally:
            params.set_thread_overrides(None)
        assert before["e"] == after["e"]
        row = dict(rho_kg_m3=rho, T_K=temp, Y_Cu=y)
        for key, a, b in zip(FIELDS, (before["h"], before["total"], d0),
                             (after["h"], after["total"], d1), strict=True):
            if not (np.isfinite(a + b) and min(a, b) > 0):
                raise ValueError((rt, y, a, b))
            row[key + "_omitted"] = a
            row[key + "_included"] = b
            row[key + "_pct"] = 100 * (b - a) / a
        rows.append(row)
    return rows


def write(name, rows):
    with (HERE / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def check_archive(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != OPT_SHA:
        raise ValueError("Optical table differs from the main run manifest")
    axes, fields = read_bin(path)
    rows = []
    for rho, t in ((.01, 2500), (1., 3300), (100., 4500)):
        i = np.argmin(abs(axes["log10_rho"] - np.log10(rho)))
        j = np.argmin(abs(axes["log10_T"] - np.log10(t)))
        for row in sample((10.**axes["log10_rho"][i], 10.**axes["log10_T"][j],
                           (0., .1, .5, .9))):
            k = np.flatnonzero(axes["Y_cu"] == row["Y_Cu"]).item()
            for quantity, field in zip(FIELDS[1:], ("kappa", "D_cuair"), strict=True):
                actual = fields[field][i, j, k]
                row[quantity + "_archive"] = actual
                assert np.isclose(row[quantity + "_omitted"], actual, rtol=1e-10, atol=0)
                assert not np.isclose(row[quantity + "_included"], actual, rtol=1e-7, atol=0)
            rows.append(row)
    write("archive_nodes.csv", rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Main-case opt.bin for nodal checks")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.archive:
        check_archive(args.archive)
    grid = [(r, t, Y_VALUES) for r in np.logspace(-3, 2, 21) for t in TEMPS]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = [row for group in pool.map(sample, grid, chunksize=8) for row in group]
    write("properties.csv", rows)
    for key in FIELDS:
        peak = max(rows, key=lambda row: abs(row[key + "_pct"]))
        print(key, peak)


if __name__ == "__main__":
    main()
