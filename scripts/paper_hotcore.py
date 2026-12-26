"""Why the plume darkens: temperature maps, hot volumes and camera signal of runs without and with heat conduction in the gas.

    python scripts/paper_hotcore.py [--out results/PAPER_1228/fig_hotcore.pdf]

Post-processing of exported fields only. Also writes <out>_volumes.csv with the plotted volumes.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import Normalize

import paper_runs as pr
import paperstyle as ps

RUNS = {"it15": ("No gas conduction", "results/T100", "#d9822b", "o"),
        "C1": ("With gas conduction", "results/SYNC_1223/C1", "#8a4fa3", "s"),
        "S4r": ("With gas conduction, stepwise coupling", "results/SYNC_1223/S4r", "#14b39a", "^")}
MAPS = [178, 278, 328, 528]                   # solver time, exported snapshots
HOT, WARM = 8000.0, 5000.0                    # K


def files(folder):
    return {int(f.stem.split("_")[-1]): f for f in (pr.REPO / folder).rglob("*_snap_*.npz")}


def volumes(z):
    r = z["r_um"]; V = np.gradient(z["z_um"])[:, None] * (2 * np.pi * r * np.gradient(r))[None, :] / 1e6
    return float(V[z["T"] > WARM].sum()), float(V[z["T"] > HOT].sum())


def main():
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("--out", type=Path, default=pr.REPO / "results/PAPER_1228/fig_hotcore.pdf"); a = ap.parse_args()
    ps.apply(); W, H = 175.0, 128.0; fig = plt.figure(figsize=(W * ps.MM, H * ps.MM)); mm = lambda x, y, w, h: fig.add_axes([x / W, y / H, w / W, h / H])
    pw, ph, x0 = 33.0, 27.0, 23.0
    for j, k in enumerate(("it15", "C1")):
        fs = files(RUNS[k][1])
        for i, t in enumerate(MAPS):
            z = np.load(fs[t]); ax = mm(x0 + i * (pw + 1), H - 7 - (j + 1) * ph - j * 1.2, pw, ph)
            T = z["T"]; r = z["r_um"]; T = np.hstack([T[:, ::-1], T]); x = np.r_[-r[::-1], r]
            im = ax.pcolormesh(x, z["z_um"], T / 1e3, cmap="inferno", norm=Normalize(0, 16), shading="nearest", rasterized=True)
            if T.max() > HOT:
                ax.contour(x, z["z_um"], T, [HOT], colors="#3fe0c5", linewidths=0.9)
            ax.set(xlim=(-330, 330), ylim=(0, 540), xticks=[-200, 0, 200], yticks=[0, 200, 400])
            if j == 0:
                ax.set_title(f"{float(z['t_ns']) - ps.OFF:.1f} ns", pad=2); ax.set_xticklabels([])
            else:
                ax.set_xlabel("x (µm)", labelpad=1)
            if i:
                ax.set_yticklabels([])
            else:
                ax.set_ylabel(RUNS[k][0] + "\nz (µm)")
                if j == 0:
                    ps.panel_label(ax, "a", x=-19 / pw, y=1.0)
    cb = fig.colorbar(im, cax=mm(x0 + 4 * (pw + 1) + 0.5, H - 7 - 2 * ph - 1.2, 1.8, 2 * ph + 1.2), extend="max"); cb.set_label("Temperature (10$^3$ K)", labelpad=2)

    rows = []
    for k, (_, folder, _, _) in RUNS.items():
        for _, path in sorted(files(folder).items()):
            with np.load(path) as snapshot:
                warm, hot = volumes(snapshot)
                rows.append(dict(run=k, t_ns=float(snapshot["t_ns"]) - ps.OFF,
                                 V_above_5000K_1e6um3=warm, V_above_8000K_1e6um3=hot))
    d = pd.DataFrame(rows); d.to_csv(a.out.with_name(a.out.stem + "_volumes.csv"), index=False)
    wl, hl, yl = 28.0, 36.0, 9.0
    axs = [mm(14 + i * (wl + 15.6), yl, wl, hl) for i in range(4)]
    for ax, c, lab in ((axs[0], "V_above_5000K_1e6um3", "Volume above 5000 K\n(10$^6$ µm$^3$)"), (axs[1], "V_above_8000K_1e6um3", "Volume above 8000 K\n(10$^6$ µm$^3$)")):
        for k, (name, _, col, mk) in RUNS.items():
            q = d[d.run == k]; ax.plot(q.t_ns, q[c], color=col, marker=mk, ms=3, mec="w", mew=0.4, label=name)
        ax.set(xlim=(60, 790), ylim=(0, 55), xlabel="Time (ns)", ylabel=lab)
    fig.legend(*axs[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(12 / W, (yl + hl + 9) / H), ncol=3, handlelength=1.6)
    ax = axs[2]; em = pd.read_csv(pr.REPO / "results/PAPER_1228/emission_by_temperature.csv")   # scripts/emission_by_temperature.py
    # Two linear scales keep both the weaker component and true zeros visible.
    x = ax.get_position().x0
    ax.set_position([x, (yl + 19.5) / H, wl / W, 16.5 / H])
    lower = mm(x * W, yl, wl, 16.5)
    for panel, hot, ymax, label in ((ax, True, 36, "≥8000 K"), (lower, False, 4.5, "<8000 K")):
        cols = [c for c in em if c.startswith("T ") and (float(c.split()[1].split("-")[0]) >= HOT) == hot]
        for k, (_, _, col, mk) in RUNS.items():
            q = em[em.run == k]
            power = 1e3 * q.P_total_W_sr * q[cols].sum(axis=1)
            panel.plot(q.t_ns, power, color=col, marker=mk, ms=3, mec="w", mew=0.4)
        panel.set(xlim=(60, 790), ylim=(0, ymax))
        panel.text(0.97, 0.92, label, ha="right", va="top", transform=panel.transAxes, fontsize=6)
    ax.set_yticks([0, 10, 20, 30])
    ax.tick_params(labelbottom=False)
    lower.set_xlabel("Time (ns)")
    ax.set_ylabel("Band power (mW sr$^{-1}$)")
    ax.yaxis.set_label_coords(-0.25, -0.09)
    ax = axs[3]
    for k, (name, _, col, _) in RUNS.items():
        m = pr.table(pr.resolve(k)["metrics"]); ax.semilogy(m.t_ns, m.L / m.L[m.t_ns == 300].iloc[0], color=col)
    e = pr.exp_metrics(); ax.semilogy(e.index, e.L / e.L[300], label="Experiment", **ps.exp_marker())
    ax.set(xlim=(60, 790), ylim=(3e-3, 4), xlabel="Time (ns)", ylabel="Camera signal\nrelative to 300 ns"); ax.legend(loc="lower left")
    for ax, s in zip(axs, "bcde"):
        ps.panel_label(ax, s, x=-12 / wl, y=1.0)
    fig.savefig(a.out); fig.savefig(a.out.with_suffix(".png"), dpi=300); print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
