"""Frame-by-frame Fig. S4 comparison for the T065 pre-ionisation bracket against T060 and the experiment.
    python scripts/plot_frames_t065.py [--members name=path ...]  ->  results/figures/frames_T065_{early,late}.png
Production forward model exactly as lipsim.image.run: image_v2r_t28 radiance stacks (band b, self-absorbed),
uniform defocus disk 'high' (500 um, R = 218 um), one 8-bit gain per series fixed at t_ref = 300 ns against the
experimental L(300). sigma_z / sigma_x printed in each panel are read from the archived metrics_b_sa_high.csv."""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from matplotlib import font_manager
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim.image import camera  # noqa: E402

for f in ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", "C:/Windows/Fonts/msyh.ttc"):
    try:
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
        break
    except Exception:
        pass
plt.rcParams["axes.unicode_minus"] = False

T_REF = 300.0  # num (ns, registry t_ref_norm)
DEFOCUS_UM = 500.0  # reg:defocus_um_scenarios.high (production; disk R = 0.436 * 500 = 218 um)
DEFAULT = {
    "T060 生长坑（现采纳）": "results/T060/high_xg4_G0wr/it2/image_v2r_t28",
    "T065 K=3": "results/T065/high_xgp3_G0wr/it2/image_v2r_t28",
    "T065 K=10": "results/T065/high_xgp10_G0wr/it2/image_v2r_t28",
}
EXCLUDED = {"T065 K=10": {610, 630, 730, 740}}  # boundary-affected frames at +28 ns (DECISIONS 2026-12-04 18:05)


def sig(df, t):
    r = df[df.t_ns.round() == t]
    if r.empty:
        return None
    r = r.iloc[0]
    return np.sqrt(r.sigma_z2_um2), np.sqrt(r.sigma_x2_um2)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--members", nargs="*", help="name=path pairs; default T060, K=3, K=10 (those present)")
    ap.add_argument("--out", default="results/figures")
    ap.add_argument("--tag", default="T065", help="output name frames_<tag>_{early,late}.png")
    a = ap.parse_args(argv)
    members = dict(m.split("=", 1) for m in a.members) if a.members else DEFAULT
    members = {k: ROOT / v for k, v in members.items() if (ROOT / v / "frames_b_sa.npz").exists()}

    exp = pd.read_csv(ROOT / "data/exp/metrics_high.csv").groupby("t_ns", as_index=False).mean(numeric_only=True)
    L_ref = float(np.interp(T_REF, exp.t_ns, exp.L))
    meta = yaml.safe_load(open(ROOT / "data/exp/meta.yaml"))["sets"]["high"]["frames"]
    files = {int(fr["t_ns"]): fr["file"] for fr in meta}
    exp_raw = pd.read_csv(ROOT / "data/exp/metrics_high.csv")

    model = {}
    for name, p in members.items():
        d = np.load(p / "frames_b_sa.npz")
        um = float(d["um_per_px"])
        fr = {int(round(t)): camera.blur(x, um, DEFOCUS_UM) for t, x in zip(d["t_ns"], d["radiance"]) if np.isfinite(x).all()}
        g = camera.gain_for_reference(fr[min(fr, key=lambda t: abs(t - T_REF))], L_ref)
        model[name] = ({t: camera.to_8bit(x, g) for t, x in fr.items()}, pd.read_csv(p / "metrics_b_sa_high.csv"))

    times = sorted(files)
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    for part, ts in (("early", [t for t in times if t <= 300]), ("late", [t for t in times if t > 300])):
        nrow = 1 + len(model)
        fig, ax = plt.subplots(nrow, len(ts), figsize=(1.3 * len(ts), 1.55 * nrow + 0.6), squeeze=False)
        for c, t in enumerate(ts):
            a0 = ax[0, c]
            a0.imshow(np.array(Image.open(ROOT / f"data/exp/frames/high/{files[t]}").convert("L")), cmap="inferno", vmin=0, vmax=255)
            a0.set_title(f"{t} ns", fontsize=8)
            e = exp_raw[exp_raw.t_ns == t]
            if not e.empty:
                a0.text(0.03, 0.04, f"σz {np.sqrt(e.sigma_z2_um2.mean()):.0f}", color="w", fontsize=6.5, transform=a0.transAxes)
            for r, (name, (frames, met)) in enumerate(model.items(), start=1):
                ar = ax[r, c]
                if t in frames:
                    ar.imshow(frames[t], cmap="inferno", vmin=0, vmax=255)
                    s = sig(met, t)
                    if s:
                        ar.text(0.03, 0.04, f"σz {s[0]:.0f}", color="w", fontsize=6.5, transform=ar.transAxes)
                    if t in EXCLUDED.get(name, ()):
                        ar.text(0.5, 0.85, "边界影响", color="#7fd4ff", fontsize=6.5, ha="center", transform=ar.transAxes)
                else:
                    ar.set_facecolor("#333")
            for r in range(nrow):
                ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
        ax[0, 0].set_ylabel("实验", fontsize=9)
        for r, name in enumerate(model, start=1):
            ax[r, 0].set_ylabel(name, fontsize=8)
        span = "0–300 ns" if part == "early" else "310–740 ns"
        fig.suptitle(f"图 S4 逐帧对照，{span}（波段 b，自吸收，散焦盘 R = 218 µm，+28 ns，增益在 300 ns 对齐；左下角为 σz/µm）", fontsize=10)
        fig.tight_layout()
        fig.savefig(out / f"frames_{a.tag}_{part}.png", dpi=170)
        plt.close(fig)
        print(out / f"frames_{a.tag}_{part}.png")


if __name__ == "__main__":
    main()
