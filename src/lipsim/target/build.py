"""Target/evaporation source tables for PLUTO (W4).

    python -m lipsim.target.build --case configs/cases/<case>.yaml --out <dir> [--shielding <run_dir>]

Without --shielding: Picard iteration 0 (unshielded intensity; vapour-mass upper bound).
With --shielding <run_dir>: reads <run_dir>/surface_transmission.npz (r [m], t [s], trans[t, r]) produced by
the PLUTO post-processing, relaxes it with the transmission used by that run (<run_dir>/source/source_meta.json
→ previous target_source.npz), and recomputes. Outputs <out>/target_source.bin (LIPTAB01, axes t, r),
<out>/target_source.npz, <out>/source_meta.json (budget, iteration index, hashes).
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import yaml
from scipy.interpolate import RegularGridInterpolator

from lipsim import params as P
from lipsim.tables.build import write_bin
from lipsim.target import model as tm


def _even_r(f, tg, rg):
    """P1 polish (PREREG 2026-12-06, review_1206): PLUTO's feedback starts at the first cell centre (r > 0), so target
    rings at smaller r fell outside the interpolator and received the fill value (transmission 1, wall pressure 0).
    Axisymmetry requires an even continuation (d/dr = 0 at r = 0): clamp r to the first feedback point."""
    def g(pts):
        p = np.array(pts, float, copy=True)
        p[..., 1] = np.maximum(p[..., 1], rg[0])
        return f(p)
    return g


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--shielding", type=Path, default=None)
    ap.add_argument("--t-end-ns", type=float, default=None,
                    help="P1 polish: run the target at least to this time (the solver's tstop); the source table must "
                         "cover the whole hydro run, otherwise PLUTO holds the last row (T_s frozen) to the end")
    ap.add_argument("--relax-pwall", action="store_true",
                    help="relax wall_pressure with picard_relax on the target (t, r) grid (overrides numerics.pwall_relax)")
    a = ap.parse_args(argv)
    cfg = P.resolve(yaml.safe_load(a.case.read_text(encoding="utf-8")))
    num = cfg["numerics"]
    if a.t_end_ns is not None:
        num["t_end_ns"] = max(float(num["t_end_ns"]), float(a.t_end_ns))
    las = tm.Laser(cfg["laser"]["energy"], cfg["laser"]["diameter_1e2"], cfg["laser"]["fwhm"], cfg["laser"].get("waveform"))
    r = np.linspace(0.0, num["r_max_over_w"] * las.w, num["rings"])
    it, shield, tau_grid = 0, None, None
    if a.shielding is not None:
        # astra 1211-J: a continuation must not consume an archive that sits beside a segmented/rollback history
        if any(a.shielding.glob("surftrans_seg*.txt")):
            raise RuntimeError(f"{a.shielding}: segmented surftrans history present; continuation needs a fresh archive")
        d = np.load(a.shielding / "surface_transmission.npz")
        prev_meta = json.loads((a.shielding / "source" / "source_meta.json").read_text())
        it = prev_meta["picard_iteration"] + 1
        new = _even_r(RegularGridInterpolator((d["t"], d["r"]), d["trans"], bounds_error=False, fill_value=1.0), d["t"], d["r"])
        prev = np.load(a.shielding / "source" / "target_source.npz")
        tg, rg = prev["t"], prev["r"]
        T_, R_ = np.meshgrid(tg, rg, indexing="ij")
        tau_new = new(np.stack([T_, R_], -1))
        tau_grid = num["picard_relax"] * tau_new + (1 - num["picard_relax"]) * prev["trans_used"]
        interp = RegularGridInterpolator((tg, rg), tau_grid, bounds_error=False, fill_value=1.0)
        shield = lambda rr, tt: interp(np.stack([np.full_like(rr, tt), rr], -1))  # noqa: E731
    mat = tm.Material()
    pe_cfg = cfg.get("target", {}).get("phase_explosion", False)
    if isinstance(pe_cfg, str) and pe_cfg not in ("near_critical", "near_critical_v2"):
        # astra 1211-J: an unknown string (e.g. a typo) used to select the withdrawn Boolean PE model silently
        raise ValueError(f"target.phase_explosion: unsupported value {pe_cfg!r}")
    pe = pe_cfg if pe_cfg in ("near_critical", "near_critical_v2") else bool(pe_cfg)   # P2-PE / P2-PE v2 (string)
    bp = bool(cfg.get("target", {}).get("back_pressure", False))
    relax_pwall = bool(a.relax_pwall or num.get("pwall_relax", False))
    pwall = None
    pwall_prev_source = None
    pwall_rel_l2 = None
    pwall_max_diff_Pa = None
    if bp and a.shielding is not None and "pwall" not in d.files:
        # astra 1209-C: a back-pressure continuation without pwall would silently fall back to the unshielded cap
        raise ValueError(f"back_pressure continuation: {a.shielding}/surface_transmission.npz has no 'pwall'")
    if bp and a.shielding is not None and "pwall" in d.files:
        pint_new = _even_r(RegularGridInterpolator((d["t"], d["r"]), d["pwall"], bounds_error=False, fill_value=0.0), d["t"], d["r"])
        if relax_pwall:
            # T075: relax wall pressure with the same picard_relax weight used for transmission on (tg, rg)
            p_new = pint_new(np.stack([T_, R_], -1))
            if "pwall_used" in prev.files:
                p_prev = np.asarray(prev["pwall_used"], float)
                pwall_prev_source = "prev_npz:pwall_used"
            elif prev_meta.get("shielding_from") and (Path(prev_meta["shielding_from"]) / "surface_transmission.npz").exists():
                d_old = np.load(Path(prev_meta["shielding_from"]) / "surface_transmission.npz")
                if "pwall" in d_old.files:
                    pint_old = _even_r(RegularGridInterpolator((d_old["t"], d_old["r"]), d_old["pwall"], bounds_error=False, fill_value=0.0), d_old["t"], d_old["r"])
                    p_prev = pint_old(np.stack([T_, R_], -1))
                    pwall_prev_source = "legacy_shielding_from"
                else:
                    # astra 1211-J: a relaxed continuation without recoverable pressure history would apply relax*p_new
                    raise ValueError(f"{prev_meta['shielding_from']}: parent feedback has no 'pwall'; pressure history unrecoverable")
            elif prev_meta.get("shielding_from"):
                raise ValueError(f"{prev_meta['shielding_from']}/surface_transmission.npz missing; pressure history unrecoverable")
            elif "shielding_from" in prev_meta and prev_meta["shielding_from"] is None and prev_meta.get("picard_iteration") == 0:
                p_prev = np.zeros_like(p_new)   # positive seed provenance: iteration 0, explicitly no parent feedback
                pwall_prev_source = "zeros_seed"
            else:
                # astra 1211-K: a missing/falsey parent key is not proof of a feedback-free seed
                raise ValueError(f"{a.shielding}: parent pressure history unrecoverable and parent is not a declared seed")
            diff = p_new - p_prev
            pwall_rel_l2 = float(np.linalg.norm(diff) / max(np.linalg.norm(p_new), 1.0))  # num (denominator guard)
            pwall_max_diff_Pa = float(np.max(np.abs(diff)))
            p_grid = num["picard_relax"] * p_new + (1.0 - num["picard_relax"]) * p_prev
            pint = RegularGridInterpolator((tg, rg), p_grid, bounds_error=False, fill_value=0.0)
            pwall = lambda rr, tt: pint(np.stack([np.full_like(rr, tt), rr], -1))  # noqa: E731
        else:
            # v1k: wall-cell gas pressure of the previous run (unrelaxed; the solver applies the current pressure itself)
            pwall_prev_source = "unrelaxed"
            pwall = lambda rr, tt: pint_new(np.stack([np.full_like(rr, tt), rr], -1))  # noqa: E731
    o = tm.run(las, mat, r, t_end=num["t_end_ns"] * 1e-9, dt=num["dt_ns"] * 1e-9, shielding=shield, phase_explosion=pe,  # math (ns -> s)
               wall_pressure=pwall)
    trans_used = np.ones_like(o["mdot"]) if shield is None else np.array([shield(r, t) for t in o["t"]])
    pwall_used = np.zeros_like(o["mdot"]) if pwall is None else np.array([pwall(r, t) for t in o["t"]])
    A = tm.ring_area(r)
    E = {k: float((v * A).sum()) for k, v in o["E_area"].items()}
    E["stored"] = float((o["stored_area"] * A).sum())
    a.out.mkdir(parents=True, exist_ok=True)
    hm = o["melt_depth_max"]
    molten = hm > 0
    melt = {"melt_depth_axis_m": float(hm[0]),
            "melt_depth_mean_m": float((hm * A)[molten].sum() / A[molten].sum()) if molten.any() else 0.0,  # area mean over molten rings
            "melt_radius_m": float(r[molten].max()) if molten.any() else 0.0}
    # v1x3 (review_1202 N2): melt history -> crater depth D(t) = area mean over the rings molten by t of their running
    # deepest liquid layer, kept non-decreasing (a crater does not refill); crater radius R(t) = outermost molten ring by t
    mh = o["melt_depth_hist"]
    Dt, Rt = np.zeros(len(o["t"])), np.zeros(len(o["t"]))
    for n in range(len(o["t"])):
        mo = mh[n] > 0
        if mo.any():
            Dt[n] = (mh[n] * A)[mo].sum() / A[mo].sum()
            Rt[n] = r[mo].max()
    Dt, Rt = np.maximum.accumulate(Dt), np.maximum.accumulate(Rt)
    keep = np.unique(np.linspace(0, len(o["t"]) - 1, min(len(o["t"]), 2001)).astype(int))  # num (table resolution)
    (a.out / "melt_history.csv").write_text("t_ns,D_m,R_m\n" + "".join(f"{o['t'][k] * 1e9:.4f},{Dt[k]:.6e},{Rt[k]:.6e}\n" for k in keep))  # math (s -> ns)
    fields = {k: o[k] for k in ("mdot", "Tv", "rhov", "uv", "Ts", "A", "I_inc", "q_abs", "q_overcap", "mdot_bp", "mdot_pe", "T_pe")}
    np.savez_compressed(a.out / "target_source.npz", t=o["t"], r=r, trans_used=trans_used, pwall_used=pwall_used, **fields)
    bin_keys = ("mdot", "Tv", "rhov", "uv", "Ts", "A") + (("mdot_pe",) if pe == "near_critical" else ()) \
        + (("mdot_pe", "T_pe") if pe == "near_critical_v2" else ())   # legacy tables unchanged
    write_bin(a.out / "target_source.bin", {"t": o["t"], "r": r}, {k: fields[k] for k in bin_keys})
    meta = {"case": cfg["name"], "picard_iteration": it, "shielding_from": str(a.shielding) if a.shielding else None,
            "budget_J": E, "absorbed_fraction": E["abs"] / E["inc"], "overcap_fraction_of_absorbed": E["overcap"] / E["abs"],
            "U4_triggered": E["overcap"] / E["abs"] > 0.2,  # num: PLAN v3 §3.6 threshold
            "vaporised_mass_kg": E["mass"], "phase_explosion": pe, "back_pressure": bp,
            "wall_pressure_from_previous_run": pwall is not None, "wall_pressure_relaxed": bool(relax_pwall and pwall is not None),
            "pwall_prev_source": pwall_prev_source, "pwall_rel_l2": pwall_rel_l2, "pwall_max_diff_Pa": pwall_max_diff_Pa,
            "pe_mass_kg": E.get("pe_mass", 0.0), "pe_latent_J": E.get("pe_latent", 0.0), **melt, "registry_sha256": P.registry_hash(),
            "bin_sha256": hashlib.sha256((a.out / "target_source.bin").read_bytes()).hexdigest()}
    (a.out / "source_meta.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps({k: meta[k] for k in ("case", "picard_iteration", "absorbed_fraction", "vaporised_mass_kg", "U4_triggered")}))


if __name__ == "__main__":
    main()
