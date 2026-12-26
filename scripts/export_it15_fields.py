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
from scipy.interpolate import RegularGridInterpolator

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lipsim.io import pluto  # noqa: E402
from lipsim.tables.build import read_bin  # noqa: E402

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
    eos_axes, eos_fields = read_bin(run_dir / "lip_tables" / "eos.bin")
    ne_axes = (eos_axes["log10_rho"], eos_axes["log10_T"], eos_axes["Y_cu"])
    ne_interp = RegularGridInterpolator(
        ne_axes,
        np.log10(np.maximum(eos_fields["ne"], 1e-300)),
        bounds_error=False,
        fill_value=None,
    )

    def electron_density(rho, temperature, y_cu):
        points = np.stack(
            [
                np.log10(np.maximum(rho, 1e-30)),
                np.log10(np.maximum(temperature, 1.0)),
                np.clip(y_cu, 0.0, 1.0),
            ],
            axis=-1,
        )
        for axis, index in zip(ne_axes, range(3)):
            points[..., index] = np.clip(points[..., index], axis[0], axis[-1])
        return 10.0 ** ne_interp(points)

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
    pressure_values = []
    wall_values = []
    window_times = []
    unreadable = []

    for nfile, t, _, variables in index:
        try:
            snapshot = pluto.read_snapshot(run_dir, nfile, grid)
            values = snapshot.vars
            pressure_values.append((values["prs"][np.ix_(z_window, r_window)] * 1.0e6).astype(np.float32))
            # PLUTO stores tr2 as the fixed crater wall; it is not the dynamic
            # spatter wall requested by T100. The latter needs separate VOF data.
            wall_values.append(np.zeros((z_window.size, r_window.size), dtype=np.uint8))
            window_times.append(t)

            if nfile in requested:
                arrays = {name: value for name, value in values.items()}
                arrays["ne"] = electron_density(values["rho"], values["T"], values["tr1"])
                # No time-dependent VOF wall geometry is present in this PLUTO run.
                # Keep an explicit placeholder, never claim it as a physical mask.
                arrays["wall"] = np.zeros(values["rho"].shape, dtype=np.uint8)
                arrays["r_um"] = r
                arrays["z_um"] = z
                arrays["t_ns"] = np.asarray(t)
                arrays["nfile"] = np.asarray(nfile, dtype=np.int32)
                np.savez_compressed(output_dir / f"it15_snap_{requested[nfile]}.npz", **arrays)
        except (OSError, ValueError, KeyError) as error:
            unreadable.append((nfile, t, str(error)))

    if unreadable:
        print("Unreadable dbl entries:")
        for nfile, t, error in unreadable:
            print(f"{nfile} {t:.9g} ns: {error}")
    if not pressure_values:
        raise ValueError("no pressure frames could be read")
    np.savez_compressed(
        output_dir / "it15_p_window.npz",
        t=np.asarray(window_times),
        r=r[r_window],
        z=z[z_window],
        p=np.stack(pressure_values),
        wall=np.stack(wall_values),
    )


if __name__ == "__main__":
    main()
