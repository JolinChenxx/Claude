"""报告 1201 图。只读 results/T0xx 与 data/exp；成像指标统一用声明的 S4 散焦标定（metrics_b_sa_high）。"""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "src"))
import plot_full_comparison as M
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
plt.rcParams["font.sans-serif"] = ["WenQuanYi Zen Hei"]; plt.rcParams["axes.unicode_minus"] = False
OUT = Path(os.environ.get("FIG_OUT", str(Path(__file__).parent / "figs")))
OUT.mkdir(parents=True, exist_ok=True)
M.OCCLUDE = True; M.GAIN_MODE = "peak150"; M.DEFOCUS["high"] = "high"
M.img_of = lambda p: M.IMG
srow = M.surface_rows()["high"]
ex, um = M.exp_frames("high")
e = pd.read_csv(ROOT / "data/exp/metrics_high.csv").groupby("t_ns", as_index=False).mean(numeric_only=True)
L_ref = float(np.interp(M.T_REF, e.t_ns, e.L))
SETS = [("原最佳模型\nT048 (G0w)", "results/T048/high_u_G0w/it2", "#2a6fdb", "-"),
        ("原模型·加密网格\nT055 (G0wr)", "results/T055/high_u_G0wr/it2", "#2a6fdb", ":"),
        ("窄液冠\nT052 (G0w)", "results/T052/high_x_G0w/it2", "#d9480f", "-"),
        ("窄液冠·加密网格\nT053 (G0wr)", "results/T053/high_xr_G0wr/it2", "#d9480f", "--"),
        ("宽液冠 60 µm\nT053 (G0w)", "results/T053/high_xw_G0w/it2", "#7b3fbf", "-")]
import os
ONLY = os.environ.get("FIG_SETS")  # optional comma list of labels to restrict rows (e.g. "T055,T056b,T058a")
for lab, p, c, ls in [("液冠破裂\nT056 (G0wr)", "results/T056/high_xb_G0wr/it2", "#2b8a3e", "-"), ("只有凹坑\nT056 (G0wr)", "results/T056/high_xc_G0wr/it2", "#e8a400", "-"),
                      ("长大凹坑\nT058a (G0wr)", "results/T058/high_xg_G0wr/it2", "#c2255c", "-"), ("长大凹坑+液冠\nT058b (G0wr)", "results/T058/high_xgb_G0wr/it2", "#c2255c", "--"),
                      ("长大凹坑·细网格\nT058c (G0wrr)", "results/T058/high_xg_G0wrr/it2", "#c2255c", ":"), ("长大凹坑·实测波形\nT058d (G0wr)", "results/T058/high_wfxg_G0wr/it2", "#862e9c", "-"),
                      ("辐射上限 UB-a\nT059 (G0wr)", "results/T059/high_uba_G0wr/it2", "#0b7285", "-"), ("辐射上限 UB-b\nT059 (G0wr)", "results/T059/high_ubb_G0wr/it2", "#0b7285", "--"),
                      ("守恒墙·长大凹坑\nT060 xg4 (G0wr)", "results/T060/high_xg4_G0wr/it2", "#e03131", "-"), ("守恒墙·静态凹坑\nT060 xc4 (G0wr)", "results/T060/high_xc4_G0wr/it2", "#f08c00", "-"),
                      ("守恒墙·静态液冠\nT060 x4 (G0wr)", "results/T060/high_x4_G0wr/it2", "#9c36b5", "-"), ("守恒墙·长大凹坑·细网格\nT061 (G0wrr)", "results/T061/high_xg4_G0wrr/it2", "#e03131", ":"),
                      ("守恒墙·长大凹坑+液冠\nT061 (G0wr)", "results/T061/high_xgb4_G0wr/it2", "#e03131", "--"), ("守恒墙·长大凹坑·实测波形\nT061 (G0wr)", "results/T061/high_wfxg4_G0wr/it2", "#862e9c", "--")]:
    if (ROOT / p / "image_v2r_t28" / "metrics_b_sa_high.csv").exists():
        SETS.append((lab, p, c, ls))
if ONLY:
    keep = [k.strip() for k in ONLY.split(",")]
    SETS = [x for x in SETS if any(k in x[0] for k in keep)]
IMG = "image_v2r_t28"
M.IMG = IMG
rows = [("实验", ex)] + [(n, M.model_frames(ROOT / p, "sa", srow, L_ref)[0]) for n, p, _, _ in SETS]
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
    fig.tight_layout(rect=(0.07, 0, 1, 0.95), h_pad=0.3, w_pad=0.2)
    fig.savefig(OUT / fname, dpi=160); plt.close(fig)

grid(rows, times, "frames_all.png", "高通量 0.4 mJ：实验与各工况逐帧对比（Δ=28 ns，S4 散焦标定，窄遮挡；模型各行按其 150 ns 帧定增益；蓝虚线为靶面）")
early = [80, 110, 150, 200, 250, 300]
early = [t for t in early if t in ex] or [80, 150, 200, 250, 300]
grid(rows, [t for t in times if 80 <= t <= 300], "frames_window.png", "判定窗口 80–300 ns 逐帧放大")

# 形貌曲线
def mset(p): return pd.read_csv(ROOT / p / IMG / "metrics_b_sa_high.csv")
fig, ax = plt.subplots(1, 4, figsize=(19, 4.4))
esx, esz = np.sqrt(e.sigma_x2_um2), np.sqrt(e.sigma_z2_um2)
kwe = dict(color="k", lw=0, marker="o", ms=3.5, mfc="none")
ax[0].plot(e.t_ns, e.L / np.interp(300, e.t_ns, e.L), label="实验 S4", **kwe); ax[1].plot(e.t_ns, esz, **kwe); ax[2].plot(e.t_ns, esx, **kwe); ax[3].plot(e.t_ns, esz / esx, **kwe)
for n, p, c, ls in SETS:
    d = mset(p); d = d[d.t_ns <= 760]; L = d.L_radiance; sx, sz = np.sqrt(d.sigma_x2_um2), np.sqrt(d.sigma_z2_um2)
    kw = dict(color=c, ls=ls, lw=1.8)
    ax[0].plot(d.t_ns, L / np.interp(300, d.t_ns, L), label=n.replace("\n", " "), **kw); ax[1].plot(d.t_ns, sz, **kw); ax[2].plot(d.t_ns, sx, **kw); ax[3].plot(d.t_ns, sz / sx, **kw)
ax[0].set_yscale("log")
import matplotlib.ticker as tk; ax[0].yaxis.set_major_formatter(tk.FuncFormatter(lambda v, _: "%g" % v)); ax[0].yaxis.set_minor_formatter(tk.NullFormatter())
for a, ti, yl in zip(ax, ["总亮度（相对 300 ns）", "羽流高度 σz", "羽流宽度 σx", "高宽比 σz/σx（越小越贴壁）"], ["L/L(300 ns)", "µm", "µm", "-"]):
    a.axvspan(80, 300, color="#eef1f4", lw=0, zorder=0); a.set_xlabel("时间 (ns，实验时钟)"); a.set_title(ti); a.set_ylabel(yl); a.set_xlim(0, 760); a.grid(color="#e8e8e8", lw=0.6)
ax[0].legend(fontsize=7.5, frameon=False)
fig.tight_layout(); fig.savefig(OUT / "curves.png", dpi=150); plt.close(fig)

# 判定窗口偏差柱状图
ts = [t for t in e.t_ns if 80 <= t <= 300]
ei = e.set_index("t_ns")
bars = []
for n, p, c, ls in SETS:
    d = mset(p).set_index("t_ns"); tt = [t for t in ts if t in d.index]
    dz = np.mean([abs(np.sqrt(d.sigma_z2_um2[t]) - np.sqrt(ei.sigma_z2_um2[t])) for t in tt])
    da = np.mean([abs(np.sqrt(d.sigma_z2_um2[t] / d.sigma_x2_um2[t]) - np.sqrt(ei.sigma_z2_um2[t] / ei.sigma_x2_um2[t])) for t in tt])
    bars.append((n, dz, da, c))
fig, ax = plt.subplots(1, 2, figsize=(13, 4))
for k, (a, ti) in enumerate(zip(ax, ["80–300 ns 平均 |σz - 实验| (µm)", "80–300 ns 平均 |σz/σx - 实验|"])):
    v = [b[1 + k] for b in bars]
    a.bar(range(len(bars)), v, color=[b[3] for b in bars])
    for i, x in enumerate(v): a.text(i, x * 1.02, f"{x:.2f}" if k else f"{x:.0f}", ha="center", fontsize=9)
    a.set_xticks(range(len(bars))); a.set_xticklabels([b[0] for b in bars], fontsize=8); a.set_title(ti + "（越小越好）")
fig.tight_layout(); fig.savefig(OUT / "window_bars.png", dpi=150); plt.close(fig)
print([(b[0].replace("\n", " "), round(b[1], 1), round(b[2], 3)) for b in bars])

# 冲击波
ex3 = pd.read_csv(ROOT / "data/exp/curves/fig3d_shock.csv", comment="#"); ex3 = ex3[ex3.fluence == "high"]
fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
ax[0].plot(ex3.t_ns, ex3.R_um, "o", ms=4, mfc="none", color="k", label="实验 Fig. 3d")
rm = []
for n, p, c, ls in SETS:
    if not (ROOT / p / "diagnostics/shock_track.csv").exists():
        continue  # shock diagnostics not archived yet
    s = pd.read_csv(ROOT / p / "diagnostics/shock_track.csv").dropna()
    ax[0].plot(s.t_ns - 28, s.R_axis_um, ls, color=c, lw=1.6, label=n.replace("\n", " "))
    m = (ex3.t_ns + 28 <= s.t_ns.max()); r = np.interp(ex3.t_ns[m] + 28, s.t_ns, s.R_axis_um)
    rm.append((n, float(np.sqrt(np.mean(np.log(r / ex3.R_um[m]) ** 2))), c))
ax[0].set_xlabel("时间 (ns，实验时钟)"); ax[0].set_ylabel("轴向冲击波前沿 R (µm)"); ax[0].set_xlim(0, 800); ax[0].legend(fontsize=7.5, frameon=False); ax[0].grid(color="#e8e8e8", lw=0.6); ax[0].set_title("冲击波前沿位置")
ax[1].bar(range(len(rm)), [x[1] for x in rm], color=[x[2] for x in rm]); ax[1].axhline(0.10, color="#c00", ls="--", lw=1); ax[1].text(len(rm) - 0.5, 0.103, "合格上限 0.10", color="#c00", ha="right", fontsize=8)
for i, x in enumerate(rm): ax[1].text(i, x[1] + 0.004, f"{x[1]:.3f}", ha="center", fontsize=9)
ax[1].set_xticks(range(len(rm))); ax[1].set_xticklabels([x[0] for x in rm], fontsize=8); ax[1].set_title("冲击波与实验的对数均方根误差（Δ=28 ns）")
fig.tight_layout(); fig.savefig(OUT / "shock.png", dpi=150); plt.close(fig)
print([(x[0].replace("\n", " "), round(x[1], 3)) for x in rm])

# 液冠液膜：厚度与毛细破裂时间
from lipsim import params as P
sp = pd.read_csv(ROOT / "data/exp/paper/spatter_top_fig4e1.csv", comment="#")
R, D = 9.565217391e-6, 4.789533757e-6; V = np.pi * R ** 2 * D; rho, sig = P.get("cu_rho_liquid"), P.get("cu_surface_tension_liquid")
tt = np.linspace(0, 640, 2000); hh = np.interp(tt, sp.t_ns, sp.h_um) * 1e-6
ok = hh > 0; t0 = float(sp.t_ns[sp.h_um > 0].iloc[0])
dl = np.where(ok, V / (2 * np.pi * R * np.maximum(hh, 1e-12)), np.nan); tc = np.sqrt(rho * dl ** 3 / sig) * 1e9
fig, ax = plt.subplots(1, 2, figsize=(13, 4.2))
ax[0].plot(sp.t_ns, sp.h_um, "s", color="k", ms=4, label="实测飞溅顶高度（Fig. 4e1）"); ax[0].set_ylabel("高度 (µm)"); ax[0].set_xlabel("时间 (ns，实验时钟)")
a2 = ax[0].twinx(); a2.plot(tt, dl * 1e6, color="#d9480f", lw=1.8, label="液膜厚度（熔池体积守恒）"); a2.set_ylabel("液膜厚度 (µm)", color="#d9480f"); a2.set_ylim(0, 5); ax[0].set_xlim(0, 650); ax[0].set_ylim(0, 170)
ax[0].set_title("液冠高度与液膜厚度"); ax[0].legend(loc="upper left", fontsize=8, frameon=False); a2.legend(loc="center right", fontsize=8, frameon=False)
ax[1].plot(tt, tc, color="#d9480f", lw=1.8, label="毛细破裂时间 √(ρδ³/σ)"); ax[1].plot(tt, tt - t0, color="#2a6fdb", lw=1.8, label="液膜已存在时间 t - t0")
tb = 150.49 - 28; ax[1].axvline(tb, color="#2b8a3e", ls="--"); ax[1].text(tb + 8, 600, f"判定破裂约 {tb:.0f} ns", color="#2b8a3e")
ax[1].set_yscale("log"); ax[1].set_ylim(1, 2000); ax[1].set_xlabel("时间 (ns，实验时钟)"); ax[1].set_ylabel("ns"); ax[1].legend(fontsize=8, frameon=False); ax[1].set_title("液膜何时破裂：两条曲线相交处")
for a in ax: a.grid(color="#e8e8e8", lw=0.6)
fig.tight_layout(); fig.savefig(OUT / "crown_breakup.png", dpi=150); plt.close(fig)
