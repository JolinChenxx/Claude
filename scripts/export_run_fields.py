"""Export T100-format native PLUTO field snapshots from a completed run.

Usage: python scripts/export_run_fields.py RUN_DIR --label S4 --out results/SYNC_1223/S4

The run directory is read only. The selected files are the native outputs
nearest the T100 it15 requests at 108, 178, 188, 208, 228, 238, 278, 328,
358, 528, and 788 ns. Snapshot arrays retain the T100 keys and units.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.interpolate import RegularGridInterpolator

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lipsim.io import pluto  # noqa: E402
from lipsim.tables.build import read_bin  # noqa: E402

SNAPSHOT_TIMES = (108, 178, 188, 208, 228, 238, 278, 328, 358, 528, 788)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path, help="directory containing dbl.out, grid.out, and lip_tables/eos.bin")
    parser.add_argument("--label", required=True, help="filename prefix, for example S4 or S4W_lo")
    parser.add_argument("--out", type=Path, required=True, help="destination directory")
    args = parser.parse_args()

    run_dir = args.run_dir
    output_dir = args.out
    grid = pluto.read_grid(run_dir / "grid.out")
    eos_axes, eos_fields = read_bin(run_dir / "lip_tables" / "eos.bin")
    ne_axes = (eos_axes["log10_rho"], eos_axes["log10_T"], eos_axes["Y_cu"])
    ne_interp = RegularGridInterpolator(
        ne_axes,
        np.log10(np.maximum(eos_fields["ne"], 1e-300)),
        bounds_error=False,
        fill_value=None,
    )

    index = pluto.read_index(run_dir / "dbl.out")
    times = np.asarray([entry[1] for entry in index], dtype=np.float64)
    numbers = np.asarray([entry[0] for entry in index], dtype=np.int32)
    variables = index[0][3]
    required = {"rho", "vx1", "vx2", "vx3", "prs", "tr1", "tr2", "T"}
    if not required.issubset(variables):
        raise ValueError(f"primitive fields missing from dbl index: {variables}")

    nearest = {}
    for requested_time in SNAPSHOT_TIMES:
        frame = int(np.argmin(np.abs(times - requested_time)))
        actual_time = float(times[frame])
        if abs(actual_time - requested_time) > 1.251:
            raise ValueError(
                f"requested {requested_time} ns, nearest available output is {actual_time:.9g} ns; "
                "the run may not have reached the requested time"
            )
        nearest[requested_time] = frame

    def electron_density(rho: np.ndarray, temperature: np.ndarray, y_cu: np.ndarray) -> np.ndarray:
        points = np.stack(
            [
                np.log10(np.maximum(rho, 1e-30)),
                np.log10(np.maximum(temperature, 1.0)),
                np.clip(y_cu, 0.0, 1.0),
            ],
            axis=-1,
        )
        for axis, column in zip(ne_axes, range(3)):
            points[..., column] = np.clip(points[..., column], axis[0], axis[-1])
        return 10.0 ** ne_interp(points)

    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for requested_time, frame in nearest.items():
        number = int(numbers[frame])
        actual_time = float(times[frame])
        snapshot = pluto.read_snapshot(run_dir, number, grid)
        arrays = {name: value for name, value in snapshot.vars.items()}
        arrays["ne"] = electron_density(arrays["rho"], arrays["T"], arrays["tr1"])
        # The PLUTO archive has no dynamic VOF mask. Match T100's explicit placeholder.
        arrays["wall"] = np.zeros(arrays["rho"].shape, dtype=np.uint8)
        arrays["r_um"] = grid.x1
        arrays["z_um"] = grid.x2
        arrays["t_ns"] = np.asarray(actual_time)
        arrays["nfile"] = np.asarray(number, dtype=np.int32)
        destination = output_dir / f"{args.label}_snap_{requested_time}.npz"
        np.savez_compressed(destination, **arrays)
        written.append((requested_time, actual_time, number, destination.stat().st_size))

    for requested_time, actual_time, number, size in written:
        print(f"{args.label}_snap_{requested_time}.npz requested={requested_time} ns actual={actual_time:.9g} ns nfile={number} bytes={size}")


if __name__ == "__main__":
    main()
