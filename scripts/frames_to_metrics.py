"""metrics_b_sa_high.csv from frames_b_sa.npz: defocus blur, one gain per run (L at 300 ns equals the experiment), 8 bit, metrics.

    python scripts/frames_to_metrics.py results/SYNC_1223/S4r [...] [--check]     --check: compare with an existing csv, write nothing"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim import params as P  # noqa: E402
from lipsim.image import camera, run  # noqa: E402

sc = P.resolve(yaml.safe_load((ROOT / "configs/imaging/v3_kz_C0.yaml").read_text()))
ex = pd.read_csv(ROOT / "data/exp/metrics_high.csv").groupby("t_ns", as_index=False).mean(numeric_only=True)
t_ref = float(sc["t_ref"] * 1e9)
check = "--check" in sys.argv
for d in map(Path, [a for a in sys.argv[1:] if a != "--check"]):
    z = np.load(d / "frames_b_sa.npz")
    um, t = float(z["um_per_px"]), z["t_ns"]
    bl = [camera.blur(x, um, sc["defocus_um"]["high"]) for x in z["radiance"]]
    gain = camera.gain_for_reference(bl[int(np.argmin(np.abs(t - t_ref)))], float(np.interp(t_ref, ex.t_ns, ex.L)))
    m = pd.DataFrame([run.frame_metrics(camera.to_8bit(b, gain), float(x), um) for b, x in zip(bl, t)])
    if "t_ns" not in m:
        m.insert(0, "t_ns", t)
    f = d / "metrics_b_sa_high.csv"
    if check:
        o = pd.read_csv(f)
        k = [c for c in ("n_sat", "L", "sigma_x2_um2", "sigma_z2_um2") if c in m and c in o]
        print(d.name, "gain", gain, {c: float(np.nanmax(np.abs(m[c] - o[c]) / np.maximum(np.abs(o[c]), 1))) for c in k})
    else:
        m.to_csv(f, index=False)
        print("wrote", f, "gain", gain)
