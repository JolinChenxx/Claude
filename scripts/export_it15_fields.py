"""Export selected native T078 it15 fields and the pressure drive for VOF.

Usage: python scripts/export_it15_fields.py RUN_DIR --grid GRID_OUT --out results/T100

The source run is read only. Snapshot arrays use solver units as stored in PLUTO,
except p is converted from code pressure to Pa in the window archive. Coordinates
are cell centres in micrometres, with z=0 at the original target surface.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lipsim.io import pluto  # noqa: E402

SNAPSHOT_TIMES = (108, 178, 188, 208, 228, 238, 278, 328, 358, 528, 788)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--grid", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    run_dir = args.run_dir
    output_dir = args.out
    output_dir.mkdir(parents=True, exist_ok=True)
    grid = pluto.read_grid(args.grid)
    index = pluto.read_index(run_dir / "dbl.out")
    if len(index) != 321:
        raise ValueError(f"expected 321 dbl entries, found {len(index)}")

    times = np.asarray([entry[1] for entry in index], dtype=np.float64)
    numbers = np.asarray([entry[0] for entry in index], dtype=np.int32)
    names = index[0][3]
    if not {"rho", "vx1", "vx2", "vx3", "prs", "tr1", "tr2", "T"}.issubset(names):
        raise ValueError(f"primitive fields missing from dbl index: {names}")

    requested = {}
    for target in SNAPSHOT_TIMES:
        frame = int(np.argmin(np.abs(times - target)))
        requested[numbers[frame]] = target

    r = grid.x1
    z = grid.x2
    r_window = np.flatnonzero(r <= 200.0)
    z_window = np.flatnonzero(z <= 400.0)
    if r_window.size == 0 or z_window.size == 0:
        raise ValueError("pressure window is empty")
    pressure_frames = [i for i, (_, t, _, _) in enumerate(index) if t <= 200.0 + 1e-6]
    pressure = np.empty((len(pressure_frames), z_window.size, r_window.size), dtype=np.float32)
    wall = np.empty(pressure.shape, dtype=np.uint8)
    window_times = np.empty(len(pressure_frames), dtype=np.float64)
    cursor = 0

    for nfile, t, _, variables in index:
        if t <= 200.0 + 1e-6:
            snapshot = pluto.read_snapshot(run_dir, nfile, grid)
            values = snapshot.vars
            pressure[cursor] = (values["prs"][np.ix_(z_window, r_window)] * 1.0e6).astype(np.float32)
            # PLUTO stores tr2 as the fixed crater wall; it is not the dynamic
            # spatter wall requested by T100. The latter needs separate VOF data.
            wall[cursor].fill(0)
            window_times[cursor] = t
            cursor += 1

            if nfile in requested:
                arrays = {name: value for name, value in values.items()}
                arrays["r_um"] = r
                arrays["z_um"] = z
                arrays["t_ns"] = np.asarray(t)
                arrays["nfile"] = np.asarray(nfile, dtype=np.int32)
                np.savez_compressed(output_dir / f"it15_snap_{requested[nfile]}.npz", **arrays)
        elif nfile in requested:
            values = pluto.read_snapshot(run_dir, nfile, grid).vars
            arrays = {name: value for name, value in values.items()}
            arrays["r_um"] = r
            arrays["z_um"] = z
            arrays["t_ns"] = np.asarray(t)
            arrays["nfile"] = np.asarray(nfile, dtype=np.int32)
            np.savez_compressed(output_dir / f"it15_snap_{requested[nfile]}.npz", **arrays)

    if cursor != len(pressure_frames):
        raise ValueError(f"expected {len(pressure_frames)} pressure frames through 200 ns, found {cursor}")
    np.savez_compressed(
        output_dir / "it15_p_window.npz",
        t=window_times,
        r=r[r_window],
        z=z[z_window],
        p=pressure,
        wall=wall,
    )


if __name__ == "__main__":
    main()
