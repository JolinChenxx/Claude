"""Spatter-top height H(t) of several VOF runs against Fig. 4e1 (experiment clock = solver - 28 ns).
Usage: python scripts/height_compare.py --out fig.png "label=path/crown.log[:style]" ...
H_any (column H_um) is plotted solid and H_conn dashed. The experiment is data/exp/paper/spatter_top_fig4e1.csv."""
import argparse, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
OFF = 28.0
def load(p):
    d = np.genfromtxt(p, names=True)
    return d["t_ns"] - OFF, d["H_um"], d["H_conn_um"]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--title", default="")
    ap.add_argument("runs", nargs="+"); a = ap.parse_args()
    rows = [l for l in open("data/exp/paper/spatter_top_fig4e1.csv") if l.strip() and not l.startswith("#")][1:]
    e = np.array([[float(x) for x in l.split(",")[:2]] for l in rows])
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(e[:, 0], e[:, 1], "ks", ms=6, label="experiment, Fig. 4e1")
    for i, r in enumerate(a.runs):
        lab, p = r.split("=", 1); c = f"C{i}"
        t, h, hc = load(p); ax.plot(t, h, "-", color=c, lw=1.8, label=f"{lab}: H_any"); ax.plot(t, hc, "--", color=c, lw=1, alpha=0.7)
    for s in (150, 210, 330): ax.axvline(s, color="0.8", lw=0.8, zorder=0)
    ax.set_xlim(0, 800); ax.set_ylim(0, 200); ax.set_xlabel("experiment time (ns)"); ax.set_ylabel("spatter top above face (um)")
    ax.set_title(a.title or "Spatter top vs Fig. 4e1 (dashed: H_conn, pool-connected)"); ax.legend(fontsize=8, loc="upper left"); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(a.out, dpi=150); print("wrote", a.out)
if __name__ == "__main__": main()
