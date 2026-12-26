"""Paper Fig. 1: schematic of the problem, the computational chain and the coupling channels (vector drawing only,
not to scale, no data). Usage: python scripts/paper_fig1.py [--out results/PAPER_1228/fig1_framework.pdf]
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, FancyBboxPatch, FancyArrowPatch, Polygon, Wedge, Rectangle, Ellipse

import paperstyle as ps

PUMP = "#8c1c5a"      # 1064 nm pump; not green, which stands for the 515 nm probe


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
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "results/PAPER_1228/fig1_framework.pdf")); a = ap.parse_args(argv)
    ps.apply()
    fig = plt.figure(figsize=(ps.DOUBLE, 88 * ps.MM))

    # (a) geometry sketch (r-z section mirrored), not to scale
    ax = fig.add_axes([0.01, 0.03, 0.36, 0.93]); ax.set_xlim(-1.1, 1.1); ax.set_ylim(-0.55, 1.5); ax.axis("off")
    liq = "#8a4a10"
    ax.add_patch(Ellipse((0, 0.0), 1.5, 2.2, fc="#f6a04b", ec="none", alpha=0.18, zorder=1))    # plume halo
    ax.add_patch(Ellipse((0, 0.05), 1.05, 1.5, fc="#f6c14b", ec="none", alpha=0.55, zorder=1))  # plume core
    ax.add_patch(Arc((0, 0), 2.1, 2.4, theta1=0, theta2=180, ec=ps.COL["shock"], lw=1.2, ls="--", zorder=2))
    ax.add_patch(Rectangle((-1.1, -0.55), 2.2, 0.55, fc="#c58a5a", ec="none", zorder=3))       # Cu target
    ax.add_patch(Wedge((0, 0), 0.2, 180, 360, fc="#f2b36b", ec="none", zorder=4))              # melt pool
    ax.add_patch(Wedge((0, 0), 0.12, 180, 360, fc="#fde7c8", ec="none", zorder=5))             # crater (gas)
    for sgn in (1, -1):                                                                        # crown sheet + ring sections
        ax.plot([sgn * 0.12, sgn * 0.2, sgn * 0.28], [0.0, 0.08, 0.2], color=liq, lw=1.6, solid_capstyle="round", zorder=6)
        for (rr, zz, s_) in ((0.34, 0.28, 9), (0.41, 0.36, 6), (0.49, 0.42, 4)):
            d = 0.026 * s_ ** 0.5
            ax.add_patch(Ellipse((sgn * rr, zz), d, 0.72 * d, fc=liq, ec="none", zorder=6))   # round on the page
    ax.add_patch(Polygon([[-0.05, 1.5], [0.05, 1.5], [0.012, 0.0], [-0.012, 0.0]], fc=PUMP, ec="none", alpha=0.6, zorder=7))
    ax.text(0.09, 1.49, "Laser pulse\n1064 nm, 60 ns", fontsize=6.5, va="top", color=PUMP)
    ax.text(-1.05, -0.12, "Copper target", fontsize=6.5, color="w", va="center", zorder=8)
    ax.text(0.24, -0.12, "Melt pool", fontsize=6.5, va="center", zorder=8, color="w")
    ax.text(-0.98, 1.1, "Shock\nwave", fontsize=6.5, color="#0c7f6d")
    ax.text(-0.27, 0.55, "Plasma\nplume", fontsize=6.5, ha="center", zorder=8)
    ax.text(0.55, 0.42, "Copper\nspatter", fontsize=6.5, color=liq, va="center", zorder=8)
    ax.text(-1.05, -0.38, "Side view: plume emission (10 ns gate)\nand 515 nm pump–probe shadowgraphy", fontsize=6, va="center", color="w", zorder=8)
    ps.panel_label(ax, "a", x=0.0, y=0.98)

    # (b) computational chain
    bx = fig.add_axes([0.385, 0.03, 0.335, 0.93]); bx.set_xlim(0, 1); bx.set_ylim(0, 1); bx.axis("off")
    box(bx, 0.03, 0.80, 0.80, 0.15, "Target model\nabsorption, conduction, melting,\nevaporation, phase explosion", "#f3e3d3", fs=6.2)
    box(bx, 0.03, 0.53, 0.80, 0.15, "Plume model\nradiation hydrodynamics\nof the copper–air plasma\nInput: prescribed droplets", "#fde7c8", fs=6.2)
    box(bx, 0.015, 0.265, 0.38, 0.15, "Simulated camera\nplume emission", "#e3eefa", fs=6.2)
    box(bx, 0.51, 0.265, 0.37, 0.15, "Liquid model\nmelt pool and\nspatter", "#fbe0dc", fs=6.2)
    box(bx, 0.03, 0.03, 0.80, 0.12, "Comparison with experiment\nimages, shock radius, spatter height", "#e8f2e4", fs=6.2)
    arrow(bx, (0.30, 0.795), (0.30, 0.69)); arrow(bx, (0.56, 0.69), (0.56, 0.795))
    bx.text(0.27, 0.742, "copper vapour,\nvapour energy", fontsize=6, ha="right", va="center", color="0.3")
    bx.text(0.59, 0.742, "pressure, laser light\nreaching the target", fontsize=6, ha="left", va="center", color="0.3")
    bx.text(0.43, 0.742, "on\nrequest", fontsize=6, ha="center", va="center", color="0.3", style="italic")
    arrow(bx, (0.24, 0.52), (0.21, 0.425)); arrow(bx, (0.62, 0.52), (0.66, 0.425))
    arrow(bx, (0.435, 0.52), (0.435, 0.16))
    bx.text(0.45, 0.34, "shock radius", fontsize=6, rotation=90, va="center", color="0.3")
    bx.text(0.68, 0.474, "pressure", fontsize=6, ha="left", va="center", color="0.3")
    arrow(bx, (0.21, 0.255), (0.27, 0.16)); arrow(bx, (0.67, 0.255), (0.61, 0.16))
    bx.plot([0.845, 0.98, 0.98], [0.875, 0.875, 0.34], color="0.25", lw=1.0, solid_joinstyle="round")
    arrow(bx, (0.982, 0.34), (0.885, 0.34))
    bx.text(1.0, 0.61, "melt history", fontsize=6, ha="left", va="center", color="0.3", rotation=90)
    ps.panel_label(bx, "b", x=0.0, y=0.98)

    # (c) exchange between plume and resolved liquid
    cx = fig.add_axes([0.775, 0.03, 0.22, 0.93]); cx.set_xlim(0, 1); cx.set_ylim(0, 1); cx.axis("off")
    box(cx, 0.08, 0.83, 0.84, 0.11, "Plasma plume", "#fde7c8", bold=True, fs=6.8)
    box(cx, 0.08, 0.36, 0.84, 0.11, "Liquid copper", "#f8d6b8", bold=True, fs=6.8)
    rows = [("Pressure", "-", 1), ("Heat", (0, (4, 2)), 1), ("Evaporated copper", (0, (4, 2)), -1), ("Moving surface", (0, (1, 1.6)), -1)]
    for i, (txt, ls, d) in enumerate(rows):
        x = 0.17 + 0.22 * i; p = (x, 0.815), (x, 0.485)
        arrow(cx, *(p if d > 0 else p[::-1]), color="k" if i == 0 else "0.3", ls=ls, lw=1.5 if i == 0 else 1.0)
        cx.text(x + 0.035, 0.65, txt, rotation=90, fontsize=6.2, ha="left", va="center")
    for i, (ls, txt) in enumerate((("-", "Applied"), ((0, (4, 2)), "Evaluated, not applied"), ((0, (1, 1.6)), "Not included"))):
        y = 0.24 - 0.06 * i
        cx.plot([0.1, 0.26], [y, y], color="k" if i == 0 else "0.3", lw=1.5 if i == 0 else 1.0, ls=ls)
        cx.text(0.31, y, txt, fontsize=6.2, va="center")
    ps.panel_label(cx, "c", x=0.0, y=0.98)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out); fig.savefig(Path(a.out).with_suffix(".png"), dpi=300)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
