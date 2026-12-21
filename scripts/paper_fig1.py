"""Paper Fig. 1: schematic of the problem, the computational chain and the coupling channels (vector drawing only;
explicitly 'not to scale'; no data). Usage: python scripts/paper_fig1.py --out results/paper/fig1.pdf
"""
import argparse
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon, Wedge, Circle, Rectangle, Ellipse

import paperstyle as ps


def box(ax, x, y, w, h, text, fc, ec="0.3", fs=6.5, ls="-", bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02", fc=fc, ec=ec, lw=0.8, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")


def arrow(ax, p0, p1, color="0.25", ls="-", lw=1.0, rad=0.0, text=None, tpos=0.5, toff=(0, 0), fs=6, tc=None):
    a = FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=8, color=color, lw=lw, ls=ls,
                        connectionstyle=f"arc3,rad={rad}")
    ax.add_patch(a)
    if text:
        x = p0[0] + tpos * (p1[0] - p0[0]) + toff[0]; y = p0[1] + tpos * (p1[1] - p0[1]) + toff[1]
        ax.text(x, y, text, fontsize=fs, ha="center", va="center", color=tc or color)


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(argv)
    ps.apply()
    fig = plt.figure(figsize=(ps.DOUBLE, 95 * ps.MM))

    from matplotlib.patches import Arc
    # (a) geometry sketch (r-z section mirrored), not to scale
    ax = fig.add_axes([0.01, 0.06, 0.36, 0.88]); ax.set_xlim(-1.1, 1.1); ax.set_ylim(-0.55, 1.45); ax.axis("off")
    ax.add_patch(Ellipse((0, 0.0), 1.5, 2.3, fc="#f6a04b", ec="none", alpha=0.18, zorder=1))   # plume halo
    ax.add_patch(Ellipse((0, 0.05), 1.05, 1.6, fc="#f6c14b", ec="none", alpha=0.55, zorder=1))  # plume core
    ax.add_patch(Arc((0, 0), 2.1, 2.5, theta1=0, theta2=180, ec=ps.COL["shock"], lw=1.2, ls="--", zorder=2))
    ax.add_patch(Rectangle((-1.1, -0.55), 2.2, 0.55, fc="#c58a5a", ec="none", zorder=3))       # Cu target
    ax.add_patch(Wedge((0, 0), 0.2, 180, 360, fc="#f2b36b", ec="none", zorder=4))              # melt pool
    ax.add_patch(Wedge((0, 0), 0.12, 180, 360, fc="#fde7c8", ec="none", zorder=5))             # crater (gas)
    for sgn in (1, -1):                                                                        # crown sheet + rings
        ax.plot([sgn * 0.12, sgn * 0.2, sgn * 0.28], [0.0, 0.08, 0.2], color="#8a4a10", lw=1.6, solid_capstyle="round", zorder=6)
        for (rr, zz, s_) in ((0.34, 0.28, 9), (0.41, 0.36, 6), (0.49, 0.42, 4)):
            ax.add_patch(Circle((sgn * rr, zz), 0.012 * s_ ** 0.5, fc="#8a4a10", ec="none", zorder=6))
    ax.add_patch(Polygon([[-0.05, 1.45], [0.05, 1.45], [0.012, 0.0], [-0.012, 0.0]], fc="#5fb336", ec="none", alpha=0.6, zorder=7))
    ax.text(0.09, 1.42, "1064 nm pump,\n60 ns pulse (model:\nGaussian, 60 ns FWHM)", fontsize=6, va="top")
    ax.text(-1.05, -0.17, "Cu target", fontsize=6.5, color="w", zorder=8)
    ax.text(0.24, -0.16, "melt pool", fontsize=6, ha="left", zorder=8, color="w")
    ax.text(-0.98, 1.12, "shock\nwave", fontsize=6, color=ps.COL["shock"])
    ax.text(-0.33, 0.82, "Cu plasma\nplume", fontsize=6.5, ha="center", zorder=8)
    ax.text(0.36, 0.6, "molten Cu\nspatter\n(axisymmetric\nmodel; ring\nsections)", fontsize=6, color="#8a4a10", zorder=8)
    ax.text(-1.05, -0.42, "side-view emission, 10 ns gate;\npump–probe shadowgraphy, 515 nm probe", fontsize=6, va="center", color="w", zorder=8)
    ax.text(1.05, -0.28, "schematic,\nnot to scale", fontsize=6, ha="right", va="center", color="w", style="italic", zorder=8)
    ps.panel_label(ax, "a", x=0.0, y=0.99)

    # (b) computational chain
    bx = fig.add_axes([0.385, 0.06, 0.33, 0.88]); bx.set_xlim(0, 1); bx.set_ylim(0, 1); bx.axis("off")
    box(bx, 0.03, 0.83, 0.94, 0.14, "Target model: absorption A(T), 1D conduction\nper ring, Knight evaporation + phase explosion,\nmelt and crater history", "#f3e3d3", fs=6)
    box(bx, 0.03, 0.62, 0.94, 0.15, "PLUTO radiation hydrodynamics (2D r–z, LTE\nCu–air EOS), Picard iterations → it15: high-fluence\nreference iterate (p, energy convergence unmet)", "#fde7c8", fs=6)
    box(bx, 0.02, 0.36, 0.45, 0.18, "Synthetic imaging:\nband-b emission\n(10 ns gate);\nGladstone–Dale\nshadow proxy", "#e3eefa", fs=6)
    box(bx, 0.53, 0.36, 0.45, 0.18, "Mode C: X/F face drive\n(shared X pool) + shifted,\nmasked above-face gas p\n→ Basilisk VOF spatter\n(L11/L12/L13)", "#fbe0dc", fs=6)
    box(bx, 0.08, 0.1, 0.84, 0.14, "Composite images and metrics vs\nFig. S4, 3d, 4e1, 4e2 (experiment clock\n= solver − 28 ns)", "#e8f2e4", fs=6)
    arrow(bx, (0.5, 0.84), (0.5, 0.77)); arrow(bx, (0.3, 0.63), (0.24, 0.54)); arrow(bx, (0.7, 0.63), (0.76, 0.54))
    arrow(bx, (0.24, 0.36), (0.38, 0.24)); arrow(bx, (0.76, 0.36), (0.62, 0.24))
    arrow(bx, (0.985, 0.72), (0.985, 0.88), rad=-0.5)
    bx.text(1.0, 0.8, "wall pressure,\nlaser trans-\nmission\n(target–gas\niteration)", fontsize=6, ha="left", va="center", color="0.3")
    ps.panel_label(bx, "b", x=0.0, y=0.99)

    # (c) coupling channels
    cx = fig.add_axes([0.77, 0.06, 0.23, 0.88]); cx.set_xlim(0, 1); cx.set_ylim(0, 1); cx.axis("off")
    box(cx, 0.2, 0.72, 0.6, 0.11, "plasma plume\n(it15 gas)", "#fde7c8", bold=True, fs=6.5)
    box(cx, 0.2, 0.28, 0.6, 0.11, "liquid Cu\n(VOF)", "#f8d6b8", bold=True, fs=6.5)
    xs = [0.3, 0.43, 0.57, 0.7]
    arrow(cx, (xs[0], 0.72), (xs[0], 0.39), color="#2b8a3e", lw=1.5)
    arrow(cx, (xs[1], 0.72), (xs[1], 0.39), color="#e8590c", ls=(0, (3, 2)))
    arrow(cx, (xs[2], 0.39), (xs[2], 0.72), color="#1971c2", ls=(0, (3, 2)))
    arrow(cx, (xs[3], 0.39), (xs[3], 0.72), color="#862e9c", ls=(0, (1, 2)))
    labels = [("↓ pressure: the only applied\n   plume→VOF channel (mode C)", "#2b8a3e"), ("↓ heat (W2): diagnostic", "#e8590c"),
              ("↑ Cu evaporation: diagnostic\n   capacity bound", "#1971c2"), ("↑ moving geometry: not in\n   this work (no VOF feedback\n   to it15)", "#862e9c")]
    yy = 0.25
    for txt, c in labels:
        cx.text(0.02, yy, txt, fontsize=6, color=c, ha="left", va="top"); yy -= 0.042 * (txt.count("\n") + 1)
    cx.text(0.5, 0.97, "VOF exchange. solid: applied;\ndashed: diagnostic;\ndotted: not included", fontsize=6, ha="center", va="top", color="0.3")
    ps.panel_label(cx, "c", x=0.0, y=0.99)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out); fig.savefig(Path(a.out).with_suffix(".png"), dpi=300)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
