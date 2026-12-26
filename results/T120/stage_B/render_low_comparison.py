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
    parser.add_argument("--iteration", choices=("it0", "it1", "it2"), default="it0")
    parser.add_argument("--it0-plume", type=Path, help="Include it0 between the experiment and it1")
    parser.add_argument("--it1-plume", type=Path, help="Include it1 before it2")
    args = parser.parse_args()
    if (args.it0_plume and args.iteration == "it0") or (args.it1_plume and args.iteration != "it2"):
        parser.error("earlier model rows must precede the selected iteration")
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
    model_rows = [(f"{args.iteration} C0", args.plume, model, complete)]
    gains = f"{args.iteration} gain {summary['gain']:.4g}"
    for iteration, plume in (("it1", args.it1_plume), ("it0", args.it0_plume)):
        if plume is None:
            continue
        earlier = json.loads((plume / "plume_summary.json").read_text())
        if not earlier["calibrated"] or earlier["model_reference_exp_ns"] != 280 or earlier["gain"] <= 0:
            raise ValueError(f"{iteration} comparison requires its calibrated 280 ns reference")
        model_rows.insert(0, (f"{iteration} C0", plume,
                              pd.read_csv(plume / "comparison.csv").set_index("t_ns"),
                              set(earlier["complete_gates"])))
        gains = f"{iteration} gain {earlier['gain']:.4g}, {gains}"
    rows_per_block = 1 + len(model_rows)
    ncols = (len(times) + 1) // 2
    fig, axes = plt.subplots(2 * rows_per_block, ncols, figsize=(1.43 * ncols, 2.85 * rows_per_block), squeeze=False)
    fig.suptitle(
        f"T120 diagnostic {args.iteration} | Low S3 experiment and C0 model | Band b, self-absorbed, 0 µm defocus\n"
        f"{gains} from model 280 ns / experimental L interpolated at 300 ns "
        f"| Solver time = experiment time + 28 ns", fontsize=11)
    for block in range(2):
        block_axes = axes[block * rows_per_block:(block + 1) * rows_per_block]
        for col, top in enumerate(block_axes[0]):
            panels = block_axes[:, col]
            for panel in panels:
                panel.set(xticks=[], yticks=[])
            index = block*ncols+col
            if index >= len(times):
                for panel in panels:
                    panel.set_visible(False)
                continue
            time = times[index]
            top.set_title(f"{time} ns", fontsize=9)
            experimental_frame = ROOT / "data/exp/frames/low" / files[time]
            if not experimental_frame.is_file():
                experimental_frame = ROOT / "data/exp/frames/low" / Path(files[time]).name
            frames_at_time = [("Experiment", experimental_frame, experimental)]
            frames_at_time.extend(
                (label, plume / f"t{time:04d}ns.png" if time in gates else None, metrics)
                for label, plume, metrics, gates in model_rows
            )
            for panel, (label, path, metric) in zip(panels, frames_at_time):
                if col == 0:
                    panel.set_ylabel(label, fontsize=9)
                if path is None or not path.is_file():
                    if label != "Experiment" and path is not None:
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
