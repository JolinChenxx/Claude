"""Which emitters make the band-b light, and where? Thin (no transfer) band-b power split by species/stage and continuum,
per height layer (diagnostic; PREREG 2026-11-29 'T050').

    python scripts/emission_species.py <run_dir> --tables <dir> --out <csv> [--tmax 150] [--filter b]

Per snapshot: thin band-b power [W/sr] from z < 10 um, 10-50 um, > 50 um for the line groups Cu I, Cu II, N I, N II, O I,
O II, Ar (all), and the continuum (Kramers ff+fb over all ion charges, as forward.band_image). Thin emission only: it shows
the source budget, not the self-absorbed image. Diagnostic only; nothing here enters a run.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from lipsim import params as P
from lipsim.image import forward as F
from lipsim.image.run import snapshot_fields
from lipsim.io import pluto

LAYERS = ((0.0, 10.0), (10.0, 50.0), (50.0, 1e9))  # um, diagnostic layers


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--tables", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--tmax", type=float, default=150.0)  # ns
    ap.add_argument("--filter", default="b")
    ap.add_argument("--scenarios", type=Path, default=Path("configs/imaging/v2.yaml"))
    ap.add_argument("--rmax-um", type=float, default=600.0)
    ap.add_argument("--cap-tables", type=Path, default=None, help="v2n ionization-lag bracket: charge-capped tables (PREREG 2026-11-29)")
    ap.add_argument("--t-dyn-ns", type=float, default=30.0)
    a = ap.parse_args(argv)
    sc = P.resolve(yaml.safe_load(a.scenarios.read_text()))
    c, hw = sc["filters"][a.filter]
    tab = F.Tables(str(a.tables))
    if a.cap_tables is not None:
        tab.with_cap(str(a.cap_tables), a.t_dyn_ns * 1e-9)  # math
    bl = F.band_lines(float(c - hw), float(c + hw))
    g = pluto.read_grid(a.run_dir / "grid.out")
    re = g.x1_edges * 1e-6  # math
    nr = max(int(np.searchsorted(re, a.rmax_um * 1e-6, "right")) - 1, 1)  # math/num
    vol = np.pi * np.diff(re[:nr + 1] ** 2)[None, :] * np.diff(g.x2_edges * 1e-6)[:, None]  # math (m^3)
    zc = 0.5 * (g.x2_edges[1:] + g.x2_edges[:-1])
    zs = tab.ion_charges()
    groups = sorted({(e, int(z)) for e, z in zip(bl.el, bl.z)})
    rows = []
    for n, t, _, _ in pluto.read_index(a.run_dir / "dbl.out"):
        if t > a.tmax:
            break
        _, rho, T, Y = snapshot_fields(a.run_dir, n, g)
        rho, T, Y = rho[:, :nr], np.maximum(T[:, :nr], 1.0), np.clip(Y[:, :nr], 0.0, 1.0)
        kT = F.K_B * T
        ne = tab("ne", rho, T, Y)
        nu = F.C / (c * 1e-9)  # math
        kc = sum(F._K(nu, T, k) * ne * tab(f"nion_z{k}", rho, T, Y) for k in zs) * np.expm1(F.H * nu / kT)
        jc = kc * F.planck_lambda(c * 1e-9, T) * 2 * hw * 1e-9  # math (W/m^3/sr over the band)
        j = {"cont": jc}
        nq = {gz: tab(f"nQ_{gz[0]}{gz[1]}", rho, T, Y) for gz in groups}
        for i in range(len(bl.wl)):
            key = f"{bl.el[i]}{'I' * (int(bl.z[i]) + 1)}"
            ji = F.H * F.C / bl.wl[i] * bl.A[i] * nq[(bl.el[i], int(bl.z[i]))] * bl.gu[i] * np.exp(-bl.Eu[i] * P.get("e") / kT) / (4 * np.pi)  # math
            j[key] = j.get(key, 0.0) + ji
        row = {"t_ns": t}
        for k, v in j.items():
            pw = v * vol
            for lo, hi in LAYERS:
                sel = (zc >= lo) & (zc < hi)
                row[f"{k}_{int(lo)}"] = float(pw[sel].sum())
        rows.append(row)
    d = pd.DataFrame(rows).fillna(0.0)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(a.out, index=False, float_format="%.4g")
    with pd.option_context("display.width", 250):
        print(d.iloc[::max(1, len(d) // 12)].to_string(index=False, float_format=lambda x: "%.2e" % x))


if __name__ == "__main__":
    main()
