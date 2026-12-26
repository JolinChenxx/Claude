"""Paper Fig. 2: plume and shock fields of one run, and the comparison with the high-fluence experiment (rendering only).

    python scripts/paper_fig2.py [--run it15 | --run S1=folder] [--snaps DIR] [--out results/PAPER_1228/fig2_plume.pdf]

(a) mirrored fields from exported snapshots (left log T + Cu contours, right schlieren; dashed: shock proxy);
(b) published frames above the simulated camera frames (same chain as paper_plume_sheet.py);
(c) shock radius on the axis; (d) image-moment widths; (e) summed camera signal normalised at 300 ns.
Field exports exist for it15 only (results/T100); another run needs --snaps with files of the same format, otherwise
row a is left out.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

import hero_figure as H
import paper_plume_sheet as S
import paper_runs as pr
from paper_si_tables import RUNS
import paperstyle as ps

FIELD_T = [79.5, 149.5, 299.5, 499.5, 759.5]   # ns, exported snapshot times on the experiment clock
FRAME_T = [20, 80, 150, 200, 250, 300, 500, 730]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", default="it15"); ap.add_argument("--snaps", type=Path)
    ap.add_argument("--out", type=Path, default=pr.REPO / "results/PAPER_1228/fig2_plume.pdf")
    a = ap.parse_args(argv)
    run = pr.resolve(a.run)
    if miss := [k for k in ("metrics", "shock", "frames") if k not in run]:
        raise SystemExit(f"{run['key']}: missing {[pr.FILES[k] for k in miss]}")
    snaps = a.snaps or (pr.REPO / "results/T100" if run["key"] == "it15" else None)
    if snaps is None:
        print(f"{run['key']}: no field exports, row a left out")
    else:
        files = sorted(snaps.glob("*_snap_*.npz"))
        H.snap = lambda t: np.load(min(files, key=lambda f: abs(int(f.stem.split("_")[-1]) - t)))
    ps.apply()
    W = 175.0; pw = 29.2; ph = pw * 700 / 920; x0 = 13.0
    top = ph + 13 if snaps else 0.0
    fw = 18.0; fh = fw * 81 / 84; g = 0.8; Hh = top + 2 * fh + g + 6 + 58
    fig = plt.figure(figsize=(W * ps.MM, Hh * ps.MM))
    mm = lambda x, y, w, h: fig.add_axes([x / W, y / Hh, w / W, h / Hh])

    letters = iter("abcde")
    if snaps:
        la = next(letters)
        for i, t in enumerate(FIELD_T):
            ax = mm(x0 + i * (pw + 0.8), Hh - 5 - ph, pw, ph)
            d, im = H.field_panel(ax, t, 460, 700, 4.0, None, None, stream=False)
            ax.set_title(f"{float(d['t_ns']) - ps.OFF:.1f} ns", fontsize=6.5, pad=2)
            ax.set_xticks([-300, 0, 300]); ax.set_xlabel("x (µm)", labelpad=1)
            if i:
                ax.set_yticklabels([])
            else:
                ax.set_ylabel("z (µm)"); ps.panel_label(ax, la, x=-11.5 / pw, y=1.0)
        cb = fig.colorbar(im, cax=mm(x0 + 5 * (pw + 0.8) + 0.4, Hh - 5 - ph, 1.8, ph), extend="both")
        cb.set_label("log$_{10}$ T (K)", fontsize=6, labelpad=1); cb.ax.tick_params(labelsize=6); cb.set_ticks([2.5, 3, 3.5, 4, 4.5])

    img, gain, um = S.camera_series(run)
    y0 = Hh - top - 5.0; lb = next(letters)
    for i, t in enumerate(FRAME_T):
        for j, im8 in enumerate((S.exp_frame(t), img[t])):
            ax = mm(x0 + i * (fw + g), y0 - (j + 1) * fh - j * g, fw, fh)
            im = S.show(ax, im8)
            if j == 0:
                ax.set_title(f"{t} ns", fontsize=6.5, pad=2)
            if i == 0:
                ax.set_ylabel(("Experiment", "Model")[j], fontsize=6.5)
                if j == 0:
                    ps.panel_label(ax, lb, x=-11.5 / fw, y=1.0)
            if j == 0 and i == len(FRAME_T) - 1:
                S.scalebar(ax, im8.shape, um)
    cb = fig.colorbar(im, cax=mm(x0 + 8 * (fw + g) + 0.6, y0 - 2 * fh - g, 1.8, 2 * fh + g))
    cb.set_ticks([0, 100, 200, 255]); cb.ax.tick_params(labelsize=6); cb.set_label("Camera level (8 bit)", fontsize=6, labelpad=3)

    m = pr.table(run["metrics"]); e = pr.exp_metrics(); te, re_ = pr.exp_shock(); st = pr.table(run["shock"])
    wl, yl, hl = 43.0, 10.0, 38.0; xs = [x0, x0 + wl + 14, x0 + 2 * (wl + 14)]
    ax = mm(xs[0], yl, wl, hl)
    if run["key"] == "S4r":
        tracks = [pr.table(pr.resolve(key)["shock"]) for key, _, _ in RUNS]
        times = st.t_ns[st.t_ns >= ps.OFF].to_numpy()
        radii = np.array([np.interp(times, s.t_ns, s.R_axis_um, left=np.nan, right=np.nan) for s in tracks])
        ax.fill_between(times - ps.OFF, radii.min(axis=0), radii.max(axis=0), color=ps.COL["shock"],
                        alpha=0.55, lw=0, label="14 conducting cases")
    ax.plot(st.t_ns - ps.OFF, st.R_axis_um, color=ps.COL["shock"], lw=0.8 if run["key"] == "S4r" else 1.1, label="Model")
    covered = te + ps.OFF <= st.t_ns.max()
    ax.plot(te[covered], re_[covered], label="Experiment", **ps.exp_marker())
    ax.plot(te[~covered], re_[~covered], label="Not compared", marker="s", mfc="w", mec="k", ms=3.6, ls="none")
    ax.set(xlim=(0, 960), ylim=(0, 900), xlabel="Time (ns)", ylabel="Shock radius on axis (µm)"); ax.legend(loc="lower right")
    ps.panel_label(ax, next(letters), x=-11.5 / wl, y=1.0)
    ax = mm(xs[1], yl, wl, hl)
    for c, col, mfc in (("sigma_x2_um2", "#8a4fa3", "k"), ("sigma_z2_um2", ps.COL["liquid"], "w")):
        ax.plot(m.t_ns, np.sqrt(m[c]), color=col)
        ax.plot(e.index, np.sqrt(e[c]), ls="none", marker="s", ms=2.8, mfc=mfc, mec="k", mew=0.7)
    ax.set(xlim=(0, 760), ylim=(40, 290), xlabel="Time (ns)", ylabel="Image width σ (µm)")
    ax.legend(handles=[Line2D([], [], color="#8a4fa3", label="σ$_x$ model"), Line2D([], [], color=ps.COL["liquid"], label="σ$_z$ model"),
                       Line2D([], [], color="k", marker="s", ms=2.8, ls="none", label="σ$_x$ experiment"),
                       Line2D([], [], color="k", marker="s", ms=2.8, mfc="w", ls="none", label="σ$_z$ experiment")],
              loc="upper left", ncol=2, columnspacing=1.0, handlelength=1.5)
    ps.panel_label(ax, next(letters), x=-10.5 / wl, y=1.0)
    ax = mm(xs[2], yl, wl, hl)
    ax.semilogy(m.t_ns, m.L / m.L[m.t_ns == 300].iloc[0], color=ps.COMP["rad"], label="Model")
    ax.semilogy(e.index, e.L / e.L[300], label="Experiment", **ps.exp_marker())
    ax.set(xlim=(0, 760), ylim=(0.05 if m.L.iloc[-1] / m.L[m.t_ns == 300].iloc[0] > 0.05 else 1e-3, 4), xlabel="Time (ns)", ylabel="Brightness relative to 300 ns")
    if run["key"] == "S4r":
        # Short ticks mark the exact selection times without covering the curves.
        for delay in (0, 20, 30, 300):
            ax.plot([delay, delay], [1.01, 1.065], transform=ax.get_xaxis_transform(),
                    color="0.25", lw=0.65, clip_on=False)
        ax.text(-0.055, 1.085, "Defocus 0, 20, 30 ns", transform=ax.transAxes, fontsize=6)
        ax.text(0.45, 1.02, "Gain 300 ns", transform=ax.transAxes, fontsize=6)
    ax.legend(loc="lower left"); ps.panel_label(ax, next(letters), x=-11.5 / wl, y=1.0)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=400); fig.savefig(a.out.with_suffix(".png"), dpi=300); print("wrote", a.out)


if __name__ == "__main__":
    main()
