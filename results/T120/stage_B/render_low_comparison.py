"""T120 low S3 comparison in the two-row C0 frame layout."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
import yaml

ROOT = Path(__file__).resolve().parents[3]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plume", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    summary = json.loads((args.plume / "plume_summary.json").read_text())
    if (not summary["calibrated"] or summary["model_reference_exp_ns"] != 280
            or summary["last_solver_ns"] < 318 or not summary["gain"] > 0):
        raise ValueError("the calibrated 280 ns exposure must cover solver 308–318 ns")

    meta = yaml.safe_load((ROOT / "data/exp/meta.yaml").read_text())["sets"]["low"]
    files = {entry["t_ns"]: entry["file"] for entry in meta["frames"]}
    times = sorted(t for t in files if t + 38 <= 800)
    experimental = pd.read_csv(ROOT / "data/exp/metrics_low.csv").groupby("t_ns").mean(numeric_only=True)
    model = pd.read_csv(args.plume / "comparison.csv").set_index("t_ns")
    complete = set(summary["complete_gates"])
    ncols = (len(times) + 1) // 2
    fig, axes = plt.subplots(4, ncols, figsize=(1.43 * ncols, 5.7), squeeze=False)
    fig.suptitle(
        f"T120 diagnostic it0 | Low S3 experiment and C0 model | Band b, self-absorbed, 0 µm defocus\n"
        f"Single gain {summary['gain']:.4g} from model 280 ns / experimental L interpolated at 300 ns "
        f"| Solver time = experiment time + 28 ns", fontsize=11)
    for block in range(2):
        for col, top in enumerate(axes[2*block]):
            bottom = axes[2*block+1, col]
            for panel in (top, bottom):
                panel.set(xticks=[], yticks=[])
            index = block*ncols+col
            if index >= len(times):
                top.set_visible(False)
                bottom.set_visible(False)
                continue
            time = times[index]
            top.set_title(f"{time} ns", fontsize=9)
            experimental_frame = ROOT / "data/exp/frames/low" / files[time]
            if not experimental_frame.is_file():
                experimental_frame = ROOT / "data/exp/frames/low" / Path(files[time]).name
            for label, panel, path, metric in (
                ("Experiment", top, experimental_frame, experimental),
                ("it0 C0", bottom, args.plume / f"t{time:04d}ns.png" if time in complete else None, model),
            ):
                if col == 0:
                    panel.set_ylabel(label, fontsize=9)
                if path is None or not path.is_file():
                    if label == "it0 C0" and time in complete:
                        raise FileNotFoundError(path)
                    panel.set_facecolor("#151515")
                    panel.text(.5, .5, "Missing frame", transform=panel.transAxes,
                               ha="center", va="center", color="white", fontsize=8)
                    continue
                with Image.open(path) as source:
                    panel.imshow(source.convert("L"), cmap="inferno", vmin=0, vmax=255)
                if time in metric.index and "sigma_z2_um2" in metric:
                    variance = metric.loc[time, "sigma_z2_um2"]
                    if np.isfinite(variance) and variance >= 0:
                        panel.text(.03, .04, f"σz {np.sqrt(variance):.0f} µm", transform=panel.transAxes,
                                   va="bottom", color="white", fontsize=7)
    fig.subplots_adjust(left=.045, right=.99, top=.84, bottom=.045, wspace=.13, hspace=.52)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
