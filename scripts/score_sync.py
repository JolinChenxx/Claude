"""Ledgers of step-synchronous runs and the registered comparison of two of them (PREREG_v0 SYNC-1, revision R1 items 2 and 3).

    python scripts/score_sync.py RUN [REF] [--out score.json]      RUN, REF: output directories of scripts/win/run_sync.py

One directory: its ledgers. Two: also RUN against the reference REF (S1 against S2, or a replay against S1) on the common gas bins.
Exit code 0 only if every gate that applies passes. A quantity that cannot be formed raises; it is never passed over.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from lipsim.target.model import ring_area  # noqa: E402
from lipsim.target.sync_server import to_rings  # noqa: E402

LIMITS = {"pwall_rel_l2": 0.10, "trans_rms": 0.05, "ring_impulse": 0.10, "vapour_mass": 0.10, "gas_absorbed": 0.05}  # reg: PREREG_v0 SYNC-1
LEDGER_LIMITS = {"mass_interface": 0.01, "mass_cu_gas": 0.01, "energy_target": 0.01, "energy_gas": 0.01, "laser_split": 0.01,
                 "pe_mass_unplaced": 0.01, "pe_ekin_unplaced": 0.01, "target_absorption": 0.05, "drop_m": 0.05, "drop_a0": 0.05}  # reg: PREREG_v0 SYNC-1
MARGIN = 1.5            # reg: PREREG_v0 SYNC-1 (a pass this close to its limit asks for the third member)
T_SPLIT_NS = 30.0       # num (early/late, as scripts/p2sr_stage0.py)
R_MIN_PA = 1.0          # num (floor of the pressure norm, R1 item 2)


def ratio(a, b):
    """|a| / b; a zero, negative or non-finite denominator is a failure to score."""
    if not (math.isfinite(a) and math.isfinite(b) and b > 0):
        raise ValueError(f"cannot score {a!r} / {b!r}")
    return abs(a) / b


def table(f):
    return np.atleast_1d(np.genfromtxt(f, delimiter=",", names=True))


def read_bins(f):
    """gasbins.bin -> rc [m], t0, t1 [ns], trans, p [Pa] (bin, column); the bins must cover the run without a gap."""
    b = np.fromfile(f)
    nc, width = int(b[0]), b[1]
    v = b[2 + nc:].reshape(-1, 5 + 2 * nc)
    n = len(v)
    ok = np.isfinite(v).all() and np.array_equal(v[:, 0], np.arange(n)) and np.allclose(v[:, 1], np.arange(n) * width) \
        and np.array_equal(v[1:, 1], v[:-1, 2]) and np.allclose(v[:, 3], v[:, 2] - v[:, 1], rtol=0, atol=1e-6 * width) and np.all(v[:, 4] > 0)  # num
    if not ok:
        raise ValueError(f"{f}: bins are not contiguous and fully covered")
    return b[2:2 + nc], v[:, 1], v[:, 2], v[:, 5:5 + nc], v[:, 5 + nc:]


def gas_vapour(run):
    """Gross vapour given to the gas, kg: Knight plus phase explosion, without droplet vapour or recondensation."""
    b = table(run / "budget.csv")[-1]
    drops = float(table(run / "droplets.csv")["M_evaporated"][-1]) if (run / "droplets.csv").exists() else 0.0
    return float(b["M_src"] + b["M_recondensed"]) - drops


def ledgers(out):
    """Closed-endpoint ledgers of a live run."""
    run, src = out / "run", out / "source"
    meta = json.loads((src / "source_meta.json").read_text())
    ini = (run / "pluto.ini").read_text()
    par = lambda k: float(re.search(rf"(?m)^{k}\s+(\S+)", ini)[1])  # noqa: E731
    y, E = meta["sync"], meta["budget_J"]
    T, bud = y["totals"], table(run / "budget.csv")
    a, b = bud[0], bud[-1]
    led = table(src / "sync_ledger.csv")
    tstop = par("tstop")
    structure = {"complete": bool(y["complete"] and y["final"]), "advances": int(y["rows"]),
                 "advances_expected": round(tstop / y["dt_ns"]), "requests": len(led), "steps": int(led["steps"].sum()),
                 "held": int(led["held"].sum()), "t_end_ns": float(b["t_ns"])}
    structure["pass"] = bool(structure["complete"] and structure["advances"] == structure["advances_expected"] == len(led) - 1
                             and abs(b["t_ns"] / tstop - 1) < 1e-6 and a["t_ns"] == 0)  # num
    capped = float(b["M_pe_capped"] + b["M_pe_unplaced"])
    dE = float(b["E_internal"] + b["E_kinetic"] - a["E_internal"] - a["E_kinetic"])
    given = float(b["E_gas_abs"] + b["E_src"] - b["E_rad"] - b["E_wall"] - b["E_bd_transfer"] + b["E_wall_refill"] - b["E_wall_unplaced"])
    kept = E["abs"] + E.get("gas_heat", 0.0) - E["vap_latent"] - E["pe_latent"] - E["overcap"]
    v = {"mass_interface": ratio(T["gas_knight_kg"] + T["gas_pe_kg"] + capped - E["mass"], E["mass"]),
         "mass_cu_gas": ratio(b["M_Cu"] + b["M_Cu_wall_unplaced"] - b["M_src"], float(b["M_src"])),
         "energy_target": ratio(E["stored"] - kept, E["abs"]),
         "energy_gas": ratio(dE - given, float(b["E_gas_abs"] + abs(b["E_src"]))),
         "laser_split": ratio(float(b["E_inc"] - b["E_gas_abs"] - b["E_targ_abs"] - b["E_esc"]), float(b["E_inc"])),
         "target_absorption": ratio(E["abs"] - float(b["E_targ_abs"]), float(b["E_targ_abs"]))}
    for k, top in (("pe_mass_unplaced", "M_pe"), ("pe_ekin_unplaced", "Ekin_pe")):
        x = float(b["M_pe_unplaced" if top == "M_pe" else "Ekin_pe_unplaced"])
        v[k] = 0.0 if x == 0 else ratio(x, float(b[top]))
    drop = {}
    if par("DROP_M") > 0:   # criterion 4: the droplet inputs rebuilt from this run's own target
        import yaml
        from lipsim import batch, params
        cfg = params.resolve(yaml.safe_load(Path(json.loads((out / "run_manifest.json").read_text())["case"]).read_text(encoding="utf-8")))
        drop = {"DROP_M": (par("DROP_M"), dict(batch.droplet_params(cfg, E["mass"]))["DROP_M"]),
                "DROP_A0": (par("DROP_A0"), batch.droplet_radius(cfg, meta["melt_depth_mean_m"]))}
        v["drop_m"] = ratio(drop["DROP_M"][1] - drop["DROP_M"][0], drop["DROP_M"][0])
        if drop["DROP_A0"][0] > 0:
            v["drop_a0"] = ratio(drop["DROP_A0"][1] - drop["DROP_A0"][0], drop["DROP_A0"][0])
    gates = {k: {"value": x, "limit": LEDGER_LIMITS[k], "pass": bool(x < LEDGER_LIMITS[k])} for k, x in v.items()}
    with np.load(src / "sync_rings.npz") as z:
        r, ring_out = z["r"], z["outstanding_kg"]
        report = target_report(z, src, float(b["Ekin_pe"]))
    report |= {"mass_interface_signed_kg": T["gas_knight_kg"] + T["gas_pe_kg"] + capped - E["mass"], "pe_capped_unplaced_kg": capped,
               "knight_beyond_last_ring_kg": T["knight_beyond_kg"], "knight_outstanding_kg": y["knight_outstanding_kg"],
               "knight_outstanding_abs_kg": y["knight_outstanding_abs_kg"], "knight_outstanding_ring_kg": dict(zip(map(repr, map(float, r)), map(float, ring_out))),
               "settled_kg": T["settled_kg"], "reference_J": y["reference_J"], "wall_heat_J": T["gas_to_wall_J"], "wall_heat_returned": y["wall_heat"],
               "cond_heat_J": T["cond_heat_J"], "gas_knight_J": T["gas_knight_J"], "gas_pe_J": T["gas_pe_J"], "target_latent_J": T["target_latent_J"],
               "target_pe_J": T["target_pe_J"], "drop_used_rebuilt": drop}
    return {"structure": structure, "ledgers": gates, "report": report, "pass": structure["pass"] and all(g["pass"] for g in gates.values())}


def target_report(z, src, ekin):
    """R1 item 3, from the target's own decisions: reported, not gated."""
    t, r, over, veto = z["t"] * 1e9, z["r"], z["over"] > 0, z["veto"] > 0  # math (s -> ns)
    A, dt = ring_area(r), np.diff(t)
    with np.load(src / "target_source.npz") as s:
        pe = s["mdot_pe"] > 0
        Mpe = float((s["mdot_pe"][1:] * A * dt[:, None]).sum() * 1e-9)  # math (ns -> s)
    ret = (z["retained_J_m2"] * A).sum(axis=1)
    rings = []
    for i in range(len(r)):
        flip = np.nonzero(np.diff(pe[:, i].astype(int)))[0] + 1
        avail = float((over[1:, i] * dt).sum())
        rings.append({"r_m": float(r[i]), "pe_switches": len(flip), "pe_switch_times_ns": [float(x) for x in t[flip - 1]], "over_cap_ns": avail,
                      "veto_ns": float((veto[1:, i] * dt).sum()), "veto_duty": float((veto[1:, i] * dt).sum()) / avail if avail > 0 else None})
    return {"pe_switches": sum(x["pe_switches"] for x in rings), "pe_mass_kg": Mpe, "pe_kinetic_J": ekin,
            "retained_end_J": float(ret[-1]), "retained_peak_J": float(ret.max()), "rings": rings}


def lagged(src, edges):
    """The feedback the target used, as bin means: row n acts over (t[n-1], t[n]]."""
    with np.load(src / "target_source.npz") as z:
        t, out = z["t"] * 1e9, []  # math (s -> ns)
        for k in ("trans_used", "pwall_used"):
            c = np.vstack([np.zeros(z[k].shape[1]), np.cumsum(z[k][1:] * np.diff(t)[:, None], axis=0)])
            out.append(np.diff([np.interp(edges, t, c[:, i]) for i in range(c.shape[1])], axis=1).T / np.diff(edges)[:, None])
    return out


def norms(t0, t1, r, y1, p1, y2, p2):
    A, w = ring_area(r), t1 - t0
    W = A * w[:, None]
    J1, J2 = (p1 * w[:, None] * 1e-9).sum(axis=0), (p2 * w[:, None] * 1e-9).sum(axis=0)  # math (ns -> s)
    early = t0 < T_SPLIT_NS
    imp = lambda p, m: float((A * (p * w[:, None] * 1e-9)[m].sum(axis=0)).sum())  # noqa: E731  # math (ns -> s)
    return {"pwall_rel_l2": float(np.linalg.norm(p1 - p2)) / max(float(np.linalg.norm(p2)), R_MIN_PA),
            "trans_rms": math.sqrt(float((W * (y1 - y2) ** 2).sum() / W.sum())),
            "ring_impulse": ratio(float((A * np.abs(J1 - J2)).sum()), float((A * np.abs(J2)).sum()))}, \
        {"rings": [{"r_m": float(a), "J_Pa_s": float(b), "J_ref_Pa_s": float(c)} for a, b, c in zip(r, J1, J2)],
         "impulse_early_N_s": [imp(p1, early), imp(p2, early)], "impulse_late_N_s": [imp(p1, ~early), imp(p2, ~early)]}


def compare(a, b):
    """Run a against the reference b on the bins and rings of R1."""
    A, B = read_bins(a / "run/gasbins.bin"), read_bins(b / "run/gasbins.bin")
    if not all(x.shape == y.shape for x, y in zip(A, B)) or not np.allclose(A[0], B[0], rtol=1e-12) or not np.allclose(A[2], B[2], rtol=1e-9):  # num
        raise ValueError("the two runs have different columns or bins")
    src = next((d / "source" for d in (b, a) if (d / "source/target_source.npz").exists()), None)
    if src is None:
        raise ValueError("no target source: ring radii unknown")
    with np.load(src / "target_source.npz") as z:
        r = z["r"]
    on = [[np.stack([to_rings(r, X[0], row, fill) for row in X[k]]) for k, fill in ((3, 1.0), (4, 0.0))] for X in (A, B)]
    v, rep = norms(A[1], A[2], r, *on[0], *on[1])
    ga, gb = (table(d / "run/budget.csv")[-1] for d in (a, b))
    mass = [gas_vapour(d / "run") for d in (a, b)]
    v["vapour_mass"] = ratio(mass[0] - mass[1], mass[1])
    v["gas_absorbed"] = ratio(float(ga["E_gas_abs"] - gb["E_gas_abs"]), float(gb["E_gas_abs"]))
    rep["gas_vapour_kg"] = mass
    metas = [d / "source/source_meta.json" for d in (a, b)]
    if all(m.exists() for m in metas):   # both coupled: the target's own mass too, the larger difference counts
        tm = [json.loads(m.read_text())["budget_J"]["mass"] for m in metas]
        rep["target_vapour_kg"] = tm
        v["vapour_mass"] = max(v["vapour_mass"], ratio(tm[0] - tm[1], tm[1]))
        edges = np.append(A[1], A[2][-1])
        rep["fields_used_by_target"] = norms(A[1], A[2], r, *lagged(a / "source", edges), *lagged(b / "source", edges))[0]
    gates = {k: {"value": x, "limit": LIMITS[k], "pass": bool(x < LIMITS[k])} for k, x in v.items()}
    return {"gates": gates, "report": rep, "pass": all(g["pass"] for g in gates.values()),
            "third_member": [k for k, g in gates.items() if g["pass"] and g["value"] * MARGIN > g["limit"]]}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("ref", type=Path, nargs="?")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    res = {str(d): ledgers(d) for d in (a.run, a.ref) if d and (d / "source/sync_ledger.csv").exists()}
    if a.ref:
        res["comparison"] = compare(a.run, a.ref)
    if not res:
        raise SystemExit("nothing to score: no coupled run and no reference")
    res["pass"] = all(x["pass"] for x in res.values())
    text = json.dumps(res, indent=1)
    if a.out:
        a.out.write_text(text)
    for name, x in res.items():
        if name != "pass":
            for k, g in (x.get("gates") or x.get("ledgers")).items():
                print(f"{Path(name).name:12s} {k:20s} {g['value']:.3e}  limit {g['limit']:g}  {'pass' if g['pass'] else 'FAIL'}")
    print("pass" if res["pass"] else "FAIL")
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
