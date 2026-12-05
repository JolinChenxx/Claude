"""报告 1130 图。只读 results/T045、T048 与 data/exp；不改动 results/figures。"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import plot_full_comparison as M
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
from matplotlib.patches import Polygon, Rectangle
plt.rcParams["font.sans-serif"] = ["WenQuanYi Zen Hei"]; plt.rcParams["axes.unicode_minus"] = False
OUT = Path(__file__).parent / "figs"
M.OCCLUDE = True; M.GAIN_MODE = "peak150"; M.DEFOCUS["high"] = "high"
M.img_of = lambda p: M.IMG          # 显式指定成像子目录，不做 T045 改名
srow = M.surface_rows()["high"]
ex, um = M.exp_frames("high")
e = pd.read_csv(ROOT / "data/exp/metrics_high.csv").groupby("t_ns", as_index=False).mean(numeric_only=True)
L_ref = float(np.interp(M.T_REF, e.t_ns, e.L))
SETS = [("此前模型\n(T045,无遮挡盾)", "results/T045/high_v1rs_u/it2", "image_v2u_t28", "#7a7a7a"),
        ("现模型·窄遮挡\n(G0w)", "results/T048/high_u_G0w/it2", "image_v2r_t28", "#d95f02"),
        ("现模型·宽遮挡\n(G0w)", "results/T048/high_u_G0w/it2", "image_v2rw_t28", "#1b9e77")]
rows = [("实验", ex)]
for name, p, img, _ in SETS:
    M.IMG = img; fr, _ = M.model_frames(ROOT / p, "sa", srow, L_ref); rows.append((name, fr))
times = M.FRAME_T["high"]

def grid(rows, times, fname, title):
    fig, ax = plt.subplots(len(rows), len(times), figsize=(1.3 * len(times), 1.6 * len(rows)))
    for r, (lab, fr) in enumerate(rows):
        for c, t in enumerate(times):
            a = ax[r, c]; a.set_xticks([]); a.set_yticks([]); a.grid(False)
            for s in a.spines.values(): s.set_visible(False)
            if t in fr: a.imshow(fr[t], cmap="inferno", vmin=0, vmax=255, interpolation="nearest")
            a.axhline(srow, color="#7fd3ff", lw=0.7, ls="--")
            if r == 0: a.set_title(f"{t} ns", fontsize=8)
            if c == 0: a.set_ylabel(lab, fontsize=8, rotation=0, ha="right", va="center")
    fig.suptitle(title, fontsize=9)
    fig.tight_layout(rect=(0.06, 0, 1, 0.94), h_pad=0.3, w_pad=0.2)
    fig.savefig(OUT / fname, dpi=170); plt.close(fig)

grid(rows, times, "frames_all.png", "高通量 0.4 mJ：实验与模型逐帧对比（Δ=28 ns，散焦 500 µm，靶面遮挡；模型各行按其 150 ns 帧定增益；蓝虚线为靶面）")

# 早期帧：每行按 0-150 ns 自身最大值定显示增益
early = [0, 20, 30, 50, 60, 70, 80, 150]
def own_gain(fr):
    ts = [t for t in fr if t <= 150]
    m = max(float(np.max(fr[t])) for t in ts)
    return {t: np.clip(np.asarray(fr[t], float) * 255.0 / max(m, 1e-9), 0, 255) for t in fr}
rows2 = [(l, own_gain({t: f[t] for t in early if t in f})) for l, f in rows]
grid(rows2, early, "frames_early_owngain.png", "早期帧（0-150 ns）：每行各自按 0-150 ns 内最大值定显示增益（仅为显示，不代表绝对亮度可比）")

# 曲线
def mset(p, img):
    d = pd.read_csv(ROOT / p / img / "metrics_b_sa_high.csv"); return d
fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
ge = e.copy()
curves = [("实验", ge.t_ns, ge.L / np.interp(300, ge.t_ns, ge.L), np.sqrt(ge.sigma_x2_um2), np.sqrt(ge.sigma_z2_um2), "k", "o")]
for name, p, img, col in SETS:
    d = mset(p, img); L = d.L_radiance
    curves.append((name.replace("\n", " "), d.t_ns, L / np.interp(300, d.t_ns, L), np.sqrt(d.sigma_x2_um2), np.sqrt(d.sigma_z2_um2), col, "-"))
for lab, t, L, sx, sz, col, mk in curves:
    kw = dict(color=col, lw=1.6, marker="o" if mk == "o" else None, ms=3, ls="-" if mk != "o" else "--")
    ax[0].plot(t, L, label=lab, **kw); ax[1].plot(t, sx, **kw); ax[2].plot(t, sz, **kw)
ax[0].set_yscale("log"); ax[0].set_ylabel("L(t)/L(300 ns)"); ax[1].set_ylabel("σx (µm)"); ax[2].set_ylabel("σz (µm)")
import matplotlib.ticker as _tk; ax[0].yaxis.set_major_formatter(_tk.FuncFormatter(lambda v, _: "%g" % v)); ax[0].yaxis.set_minor_formatter(_tk.NullFormatter())
for a, ti in zip(ax, ["总亮度（相对 300 ns）", "水平宽度 σx", "竖直宽度 σz"]):
    a.axvspan(0, 150, color="#ffe9b0", alpha=.5, lw=0); a.set_xlabel("时间 (ns)"); a.set_title(ti); a.set_xlim(0, 800)
ax[0].legend(fontsize=7.5)
fig.tight_layout(); fig.savefig(OUT / "curves.png", dpi=160); plt.close(fig)

# 条形图 30 ns
def L30(p, img):
    d = mset(p, img); L = d.L_radiance
    return float(np.interp(30, d.t_ns, L) / np.interp(300, d.t_ns, L))
eL = float(np.interp(30, ge.t_ns, ge.L) / np.interp(300, ge.t_ns, ge.L))
bars = [("实验", eL, "k"), ("此前模型\nT045", L30("results/T045/high_v1rs_u/it2", "image_v2u_t28"), "#7a7a7a"),
        ("G0w\n无遮挡盾", L30("results/T048/high_u_G0w/it2", "image_v2u_t28"), "#a6761d"),
        ("G0w\n窄遮挡", L30("results/T048/high_u_G0w/it2", "image_v2r_t28"), "#d95f02"),
        ("G0w\n宽遮挡", L30("results/T048/high_u_G0w/it2", "image_v2rw_t28"), "#1b9e77"),
        ("电离滞后\n(T045,窄遮挡)", L30("results/T045/high_v1rs_u/it2", "image_v2nr30_t28"), "#7570b3")]
fig, a = plt.subplots(figsize=(7.5, 4))
a.bar(range(len(bars)), [b[1] for b in bars], color=[b[2] for b in bars])
for i, b in enumerate(bars): a.text(i, b[1] + .05, f"{b[1]:.2f}", ha="center", fontsize=9)
a.set_xticks(range(len(bars))); a.set_xticklabels([b[0] for b in bars], fontsize=8)
a.set_ylabel("30 ns 的 L/L(300 ns)"); a.set_title("早期亮度相对晚期的比值（越接近实验越好）")
fig.tight_layout(); fig.savefig(OUT / "bar30.png", dpi=160); plt.close(fig)
print([(b[0].replace("\n", " "), round(b[1], 2)) for b in bars])

# 示意图
fig, a = plt.subplots(figsize=(7, 3.6)); a.set_aspect("equal"); a.axis("off")
a.add_patch(Rectangle((-60, -40), 120, 40, color="#b87333", alpha=.6))
a.add_patch(Polygon([[-20, 0], [20, 0], [14, -6], [-14, -6]], color="white", ec="#b87333"))
for sx in (-1, 1): a.add_patch(Polygon([[sx*20, 0], [sx*28, 0], [sx*24, 6]], color="#8c4a14"))
a.add_patch(Polygon([[-14, -5], [14, -5], [26, 60], [-26, 60]], color="#ff9a3c", alpha=.45))
a.annotate("近壁致密热蒸气层\n（约 10 µm 内，最亮）", xy=(-3, 8), xytext=(-62, 42), fontsize=8, arrowprops=dict(arrowstyle="->"))
a.annotate("熔体液冠", xy=(-24, 3), xytext=(-58, 14), fontsize=8, arrowprops=dict(arrowstyle="->"))
a.annotate("凹坑", xy=(0, -4), xytext=(-8, -24), fontsize=8, arrowprops=dict(arrowstyle="->"))
a.annotate("侧向视线（成像方向）", xy=(30, 3), xytext=(62, 3), fontsize=8, arrowprops=dict(arrowstyle="<-", color="#1f77b4"))
a.set_xlim(-65, 85); a.set_ylim(-42, 62); a.set_title("凹坑＋液冠遮挡示意：侧向视线被坑沿和液冠挡住靶面附近的亮层", fontsize=9)
fig.tight_layout(); fig.savefig(OUT / "shield_schematic.png", dpi=160); plt.close(fig)
