"""Spatter v0 figures (PREREG S-v0). Run where the data live (workstation, lipsim env with matplotlib).

    python scripts/spatter_render.py --vof D:/sim_runs/T094/X_L11 [--vof2 D:/sim_runs/T094/F_L11] --label "X (it15 input)"
        [--rom results/T091/rom_x.npz] [--fields results/T091/fields_x.npz] [--export D:/sim_runs/T091/export/it15_fields.npz]
        --out results/T094/figs

Clocks: every time in the titles is the **experiment/plume clock** t_exp = t_solver - 28 ns (registry t0_offset_shock); the
VOF, the target replay and PLUTO run on the solver clock. Every figure carries the PREREG label C (conditional on the
it15 forcing; one-way: the plume is not changed by the liquid).

F1  morphology: VOF interface (mirrored r-z sections) at the S4 / Fig. 4e1 times, crater + crown + droplets
F2a melt pool: target-replay temperature T(r, z) and liquid region (T >= T_m) at early times (exact production target)
F2b liquid fields: VOF |u|, pressure and liquid fraction around the crown
F3  spatter top h(t): VOF (any liquid / connected sheet) and ROM against Fig. 4e1 (+-5 um, +-10 ns)
F4  spatter + plasma: it15 gas temperature (left half) and Cu mass fraction (right half) with the VOF interface overlaid
"""
from __future__ import annotations

import argparse
import glob
import os
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402

OFF = 28.0                       # ns, registry t0_offset_shock (solver = exp + 28)
REPO = Path(__file__).resolve().parents[1]
T_EXP = (50, 80, 100, 130, 150, 200, 300, 500, 730)


def facets(path):
    segs = []
    if not os.path.exists(path):
        return segs
    for blk in open(path).read().strip().split("\n\n"):
        pts = np.array([[float(v) for v in ln.split()] for ln in blk.strip().split("\n") if ln.strip()])
        if len(pts) >= 2:
            segs.append(pts)        # columns: x = axial z (um), y = radius r (um)
    return segs


def vof_frame(vof: Path, t_solver_ns):
    """Nearest VOF snapshot (written every 10 ns of solver time)."""
    k = int(round(t_solver_ns / 10.0)) * 10
    fac = vof / f"facets_{k:04d}.dat"
    if not fac.exists():
        raise FileNotFoundError(f"missing VOF snapshot {fac}")
    return k, facets(fac), vof / f"fields_near_{k:04d}.bin"


def read_fields(path):
    raw = np.fromfile(path, dtype=np.uint8)
    hdr = np.frombuffer(raw[:40].tobytes(), "<f8")
    n, x0, y0, h = int(hdr[0]), hdr[2], hdr[3], hdr[4]
    a = np.frombuffer(raw[40:].tobytes(), "<f4").reshape(5, n, n)          # file order [var][j = r][i = z]
    z = x0 + (np.arange(n) + 0.5) * h
    r = y0 + (np.arange(n) + 0.5) * h
    # return [z][r] arrays (rows = z), as pcolormesh(r, z, A) expects (fix: the file is [r][z])
    return z, r, {k: a[q].T for q, k in enumerate(("f", "uz", "ur", "p", "solid"))}


def draw_interface(ax, segs, color="k", lw=0.8, mirror=True):
    for s in segs:
        ax.plot(s[:, 1], s[:, 0], color=color, lw=lw)
        if mirror:
            ax.plot(-s[:, 1], s[:, 0], color=color, lw=lw)


def read_log(vof: Path):
    d = np.genfromtxt(vof / "crown.log", names=True)
    return d


def exp_top():
    import pandas as pd
    d = pd.read_csv(REPO / "data/exp/paper/spatter_top_fig4e1.csv", comment="#")
    d = d[d.t_ns <= 640]                 # PREREG S-v0: the 1500 ns point lies beyond the plotted range
    return d.t_ns.to_numpy(float), d.h_um.to_numpy(float)


def stamp(fig, label):
    fig.text(0.995, 0.005, f"[C] one-way, conditional on it15 forcing {label}; times: experiment clock (solver - 28 ns)",
             ha="right", va="bottom", fontsize=7, color="0.35")


def f1(vof, label, out, zmax=200, rmax=120):
    fig, axs = plt.subplots(1, len(T_EXP), figsize=(2.2 * len(T_EXP), 3.0), sharey=True)
    for ax, te in zip(axs, T_EXP):
        k, segs, _ = vof_frame(vof, te + OFF)
        ax.axhspan(-20, 0, color="0.85", lw=0)
        draw_interface(ax, segs, "C0", 0.7)
        ax.set_xlim(-rmax, rmax); ax.set_ylim(-15, zmax); ax.set_aspect("equal")
        ax.set_title(f"{te} ns", fontsize=9); ax.set_xlabel("r (um)", fontsize=8); ax.tick_params(labelsize=7)
        if abs((k - OFF) - te) > 0.5:
            ax.text(0.02, 0.98, f"VOF {k - OFF:.0f} ns", transform=ax.transAxes, fontsize=6, va="top")
    axs[0].set_ylabel("z above original surface (um)")
    fig.suptitle(f"F1 spatter morphology (VOF liquid interface), {label}", fontsize=10)
    stamp(fig, label); fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    fig.savefig(out / "F1_morphology.png", dpi=160); plt.close(fig)
    # zoom on the pool and crown base
    fig, axs = plt.subplots(1, 5, figsize=(14, 3.6), sharey=True)
    for ax, te in zip(axs, (20, 50, 80, 100, 130)):
        k, segs, _ = vof_frame(vof, te + OFF)
        ax.axhspan(-20, 0, color="0.85", lw=0)
        draw_interface(ax, segs, "C0", 0.9)
        ax.set_xlim(-35, 35); ax.set_ylim(-14, 40); ax.set_aspect("equal"); ax.set_title(f"{te} ns", fontsize=9)
        ax.set_xlabel("r (um)", fontsize=8)
    axs[0].set_ylabel("z (um)")
    fig.suptitle(f"F1b crater and crown base (zoom), {label}", fontsize=10)
    stamp(fig, label); fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    fig.savefig(out / "F1b_crater_zoom.png", dpi=160); plt.close(fig)


def f2a(fields_npz, label, out):
    d = np.load(fields_npz)
    ts, r, zc, T = d["t_snap"] * 1e9, d["r"] * 1e6, d["zc"] * 1e6, d["T"]
    Tm = float(d["Tm"])
    sel = [20, 40, 60, 80, 100, 150]                   # experiment clock
    fig, axs = plt.subplots(1, len(sel), figsize=(3.0 * len(sel), 3.6), sharey=True)
    for ax, te in zip(axs, sel):
        k = int(np.argmin(np.abs(ts - (te + OFF))))
        Tk = T[k]                                        # [nr, nz]
        rr = np.concatenate([-r[::-1], r]); TT = np.concatenate([Tk[::-1], Tk], 0)
        m = zc < 20
        im = ax.pcolormesh(rr, -zc[m], TT[:, m].T, cmap="inferno", vmin=300, vmax=7000, shading="nearest")
        ax.contour(rr, -zc[m], TT[:, m].T, levels=[Tm], colors="c", linewidths=0.8)
        ax.set_xlim(-25, 25); ax.set_ylim(-16, 0.5); ax.set_title(f"{te} ns", fontsize=9); ax.set_xlabel("r (um)", fontsize=8)
    axs[0].set_ylabel("depth (um)")
    fig.colorbar(im, ax=axs, shrink=0.8, label="T (K); cyan: melt front T_m")
    fig.suptitle(f"F2a melt pool from the production target model (exact replay), {label}\n"
                 f"colour capped at 7000 K; the first 10 nm cell reaches {float(T[:, :, 0].max()):.0f} K "
                 "(P2-PE v2 retained enthalpy stored in one cell: numerical, see 1213-A)", fontsize=9, y=1.12)
    stamp(fig, label)
    fig.savefig(out / "F2a_meltpool_T.png", dpi=160, bbox_inches="tight"); plt.close(fig)


def f2b(vof, label, out):
    sel = [80, 130, 200, 300]
    fig, axs = plt.subplots(3, len(sel), figsize=(3.3 * len(sel), 9.6), sharex=True, sharey=True)
    for j, te in enumerate(sel):
        k, segs, fb = vof_frame(vof, te + OFF)
        if not fb.exists():
            raise FileNotFoundError(f"missing near-window field file {fb}")
        z, r, F = read_fields(fb)
        liq = (F["f"] > 0.5) & (F["solid"] < 0.5)
        U = np.hypot(F["uz"], F["ur"]) * 100.0            # m/s (velocity unit 100 m/s)
        P = F["p"] * 80.0                                   # MPa (pressure unit 80 MPa)
        for i, (A, cm, lab, norm) in enumerate(((np.where(liq, U, np.nan), "viridis", "|u| liquid (m/s)", None),
                                                (np.where(liq, P, np.nan), "RdBu_r", "p liquid (MPa)", None),
                                                (F["f"] * (F["solid"] < 0.5), "Blues", "liquid fraction", None))):
            ax = axs[i, j]
            im = ax.pcolormesh(r, z, A, cmap=cm, shading="nearest", norm=norm)
            draw_interface(ax, segs, "k", 0.5, mirror=False)
            ax.set_xlim(0, 60); ax.set_ylim(-14, 100); ax.set_aspect("equal")
            if j == len(sel) - 1:
                fig.colorbar(im, ax=ax, shrink=0.8, label=lab)
            if i == 0:
                ax.set_title(f"{te} ns (VOF {k - OFF:.0f} ns)", fontsize=9)
    for ax in axs[-1]:
        ax.set_xlabel("r (um)")
    for ax in axs[:, 0]:
        ax.set_ylabel("z (um)")
    fig.suptitle(f"F2b liquid fields (VOF), {label}", fontsize=10)
    stamp(fig, label)
    fig.savefig(out / "F2b_liquid_fields.png", dpi=150, bbox_inches="tight"); plt.close(fig)


def f3(vofs, labels, rom, out):
    te, he = exp_top()
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    ax.errorbar(te, he, xerr=10, yerr=5, fmt="ks", ms=4, capsize=2, label="Fig. 4e1 spatter top (exp.)")
    for v, lab, c in zip(vofs, labels, ("C0", "C3")):
        d = read_log(v)
        ax.plot(d["t_ns"] - OFF, d["H_um"], ".", color=c, ms=2.0, label=f"VOF highest liquid (1 ns samples), {lab}")
        if "H_conn_um" in d.dtype.names:
            ax.plot(d["t_ns"] - OFF, d["H_conn_um"], color=c, lw=1.0, ls="--", label=f"VOF connected sheet, {lab}")
    if rom is not None and os.path.exists(rom):
        R = np.load(rom)
        ax.plot(R["t"] * 1e9 - OFF, R["H"] * 1e6, color="C2", lw=1.0, ls=":", label="reduced-order rim")
    tt = np.linspace(90, 640, 10)
    ax.plot(tt, 7 + 0.344 * (tt - 90), color="0.6", lw=0.8, ls="-.", label="344 m/s reference line")
    ax.set_xlabel("t (ns, experiment clock)"); ax.set_ylabel("spatter top above surface (um)")
    ax.set_xlim(0, 740); ax.set_ylim(0, 260); ax.legend(fontsize=7)
    ax.set_title("F3 spatter top: one-way prediction vs Fig. 4e1 (not fitted)", fontsize=10)
    ax.text(0.99, 0.02, "samples at 0 µm: the highest drop is under-resolved (liquid fraction < 0.5) at that instant",
            transform=ax.transAxes, ha="right", fontsize=6, color="0.4")
    stamp(fig, "/".join(labels)); fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out / "F3_spatter_top.png", dpi=170); plt.close(fig)


def f4(vof, export, label, out):
    E = np.load(export)
    tE, rE, zE = E["t_ns"], E["r_um"], E["z_um"]
    sel = [80, 150, 200, 300, 500]
    fig, axs = plt.subplots(1, len(sel), figsize=(3.4 * len(sel), 5.2), sharey=True)
    for ax, te in zip(axs, sel):
        kE = int(np.argmin(np.abs(tE - (te + OFF))))
        T = E["T"][kE]; Y = E["Y_cu"][kE]
        im1 = ax.pcolormesh(-rE, zE, T, cmap="inferno", norm=LogNorm(300, 3e4), shading="nearest")
        im2 = ax.pcolormesh(rE, zE, Y, cmap="viridis", vmin=0, vmax=1, shading="nearest")
        k, segs, _ = vof_frame(vof, te + OFF)
        draw_interface(ax, segs, "w", 1.0)
        ax.axhspan(-20, 0, color="0.5", lw=0)
        ax.set_xlim(-200, 200); ax.set_ylim(-15, 400); ax.set_aspect("equal")
        ax.set_title(f"{te} ns (gas {tE[kE] - OFF:.0f} ns)", fontsize=9); ax.set_xlabel("r (um)", fontsize=8)
    axs[0].set_ylabel("z (um)")
    fig.colorbar(im1, ax=axs, shrink=0.6, location="left", label="gas T (K), left half")
    fig.colorbar(im2, ax=axs, shrink=0.6, label="Cu mass fraction, right half")
    fig.suptitle(f"F4 spatter (white: VOF liquid) on the it15 plasma plume, {label}", fontsize=10)
    stamp(fig, label)
    fig.savefig(out / "F4_spatter_plume.png", dpi=150, bbox_inches="tight"); plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--vof", type=Path, required=True)
    ap.add_argument("--vof2", type=Path, default=None)
    ap.add_argument("--label", default="X")
    ap.add_argument("--label2", default="F")
    ap.add_argument("--rom", default=None)
    ap.add_argument("--fields", default=None)
    ap.add_argument("--export", default=None)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    scen = [(a.vof, a.label, "X")] + ([(a.vof2, a.label2, "F")] if a.vof2 else [])
    for v, lab, tag in scen:                      # astra 1215-A r2 #3: each scenario gets its own figure set
        o = a.out / tag
        o.mkdir(parents=True, exist_ok=True)
        f1(v, lab, o)
        f2b(v, lab, o)
        if a.export:
            f4(v, a.export, lab, o)
    f3([v for v, _, _ in scen], [lab for _, lab, _ in scen], a.rom, a.out)
    if a.fields:
        f2a(a.fields, a.label, a.out)
    print("figures:", sorted(glob.glob(str(a.out / "**" / "*.png"), recursive=True)))


if __name__ == "__main__":
    main()
