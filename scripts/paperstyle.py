"""Shared figure style for the paper (docs/PAPER_FIGURE_PLAN.md §0). Rendering only; no physics.

Usage: from paperstyle import apply, COL, MM, panel_label, exp_marker
"""
import matplotlib
import matplotlib.pyplot as plt

MM = 1 / 25.4               # inch per mm
SINGLE = 85 * MM            # single column width (inch)
DOUBLE = 175 * MM           # double column width (inch)
OFF = 28.0                  # experiment clock = solver - 28 ns

# fixed colours: scenario hue, grid level by line style (L11 dotted, L12 dashed, L13 solid)
COL = {"X": "#1f6fb4", "F": "#c4342d", "exp": "k", "shock": "#14b39a", "liquid": "#d9822b"}
# energy and copper paths (attribution figure); X/F blue and red stay reserved for the two spatter drives
COMP = {"target": COL["liquid"], "gas": "#8a4fa3", "lost": "#c9c9c9", "rad": "#e0a100", "wall": "#5a6b1f",
        "kinetic": "#c58bd6", "internal": "#8a4fa3", "unbooked": "#f0f0f0", "pe": COL["liquid"], "evap": "#3f8fd0",
        "recond": COL["shock"]}
LS = {"L11": ":", "L12": "--", "L13": "-"}
CMAP = {"T": "inferno", "schlieren": "Greys_r", "liquid_u": "YlOrRd", "gas_p": "Blues"}


def apply():
    matplotlib.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 7, "axes.labelsize": 7, "axes.titlesize": 7.5,
        "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 6.2, "legend.frameon": False,
        "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.direction": "in", "ytick.direction": "in",
        "lines.linewidth": 1.1, "savefig.dpi": 600, "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def panel_label(ax, s, x=-0.16, y=1.04):
    ax.text(x, y, s, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom", ha="left")


def exp_marker():
    return dict(marker="s", ms=3.2, mfc="k", mec="k", ls="none", zorder=5)


def run_style(label):
    """'X_L13_mC' -> colour/linestyle by scenario and grid level."""
    sc = label.split("_")[0]
    lv = next((p for p in label.split("_") if p in LS), "L13")
    return dict(color=COL.get(sc, "0.3"), ls=LS[lv])
