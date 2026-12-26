"""Render additional C0 experiment gates from the native T078 it15 snapshots.

Uses the production image pipeline's snapshot transfer, exact gate integration,
high-defocus blur, and 300 ns reference gain. No solver data is modified.
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim import params as P  # noqa: E402
from lipsim.image import camera, run  # noqa: E402
from lipsim.io import pluto  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--times", type=float, nargs="+", default=[210.0])
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    config_path = ROOT / "configs/imaging/v3_kz_C0.yaml"
    config = yaml.safe_load(config_path.read_text())
    scenario = P.resolve(config)
    numerics = scenario["numerics"]
    series = scenario["series"]["high"]
    metadata = yaml.safe_load((ROOT / series["frames"]).read_text())["sets"]["high"]
    height, width = metadata["frame_px"]
    um_per_px = float(series["um_per_px"])
    filter_b = {"b": scenario["filters"]["b"]}

    experimental = (pd.read_csv(ROOT / "data/exp/metrics_high.csv")
                    .groupby("t_ns", as_index=False).mean(numeric_only=True))
    reference_time = float(scenario["t_ref"] * 1e9)
    experimental_reference = float(np.interp(reference_time, experimental.t_ns, experimental.L))
    archived_frames = np.load(ROOT / "results/T101/C0/frames_b_sa.npz")
    archived_times = archived_frames["t_ns"]
    reference_index = int(np.argmin(np.abs(archived_times - reference_time)))
    reference_radiance = archived_frames["radiance"][reference_index]
    reference_blurred = camera.blur(reference_radiance, um_per_px, scenario["defocus_um"]["high"])
    gain = camera.gain_for_reference(reference_blurred, experimental_reference)

    index = pluto.read_index(args.run_dir / "dbl.out")
    times_ns = np.asarray([entry[1] for entry in index], dtype=float)
    requested_solver_times = [t + 28.0 for t in args.times] + [reference_time + 28.0]
    needed = set()
    gate_width_ns = P.get("gate_width") * 1e9
    for t0 in requested_solver_times:
        lo = np.flatnonzero(times_ns < t0 - 1e-9)
        hi = np.flatnonzero(times_ns > t0 + gate_width_ns + 1e-9)
        inside = np.flatnonzero((times_ns >= t0 - 1e-9) & (times_ns <= t0 + gate_width_ns + 1e-9))
        if not len(lo) or not len(hi) or len(inside) < 2:
            raise ValueError(f"native outputs do not bracket gate [{t0}, {t0 + gate_width_ns}] ns")
        needed.update([int(lo[-1]), *map(int, inside), int(hi[0])])

    filter_spec = filter_b["b"]
    tasks = [(index[k][0], filter_b, (True,), numerics, um_per_px, (height, width))
             for k in sorted(needed)]
    native_images = {}
    with ProcessPoolExecutor(
        max_workers=args.workers,
        mp_context=mp.get_context("spawn"),
        initializer=run._init_worker,
        initargs=(str(Path(r"D:\sim_runs\tables\v1d_kz")), str(args.run_dir)),
    ) as executor:
        futures = [executor.submit(run._snapshot_images, task) for task in tasks]
        for future in as_completed(futures):
            nfile, result = future.result()
            native_images[nfile] = result[("b", True)]

    args.out.mkdir(parents=True, exist_ok=True)
    for experiment_time in args.times:
        solver_start_ns = experiment_time + 28.0
        gate_indices = np.flatnonzero((times_ns >= solver_start_ns - 1e-9)
                                      & (times_ns <= solver_start_ns + gate_width_ns + 1e-9))
        integration_indices = np.r_[gate_indices[0] - 1, gate_indices, gate_indices[-1] + 1].astype(int)
        gate_times = times_ns[integration_indices] * 1e-9
        gate_images = np.stack([native_images[index[k][0]] for k in integration_indices])
        radiance = camera.gate_exact(gate_times, gate_images, solver_start_ns * 1e-9, gate_width_ns * 1e-9)
        out_path = args.out / f"frame_b_sa_{int(experiment_time)}.npz"
        np.savez_compressed(out_path, t_ns=np.asarray([experiment_time]),
                            radiance=radiance[None, ...], um_per_px=np.asarray(um_per_px))
        blurred = camera.blur(radiance, um_per_px, scenario["defocus_um"]["high"])
        camera_frame = camera.to_8bit(blurred, gain)
        metrics = run.frame_metrics(camera_frame, experiment_time, um_per_px)
        print(f"t_exp={experiment_time:g} ns dbl={','.join(str(index[k][0]) for k in gate_indices)} "
              f"native_t={','.join(f'{times_ns[k]:.4f}' for k in gate_indices)} "
              f"radiance_sum={radiance.sum():.9g} camera_sum={camera_frame.sum()} gain={gain:.12g} "
              f"metrics={metrics}")


if __name__ == "__main__":
    main()
