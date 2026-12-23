"""Energy kept in the first target cell above H_l(Tlim), and what limits the emission there (review 1224-A, section 1). Reads the records only.

    python scripts/e1_retained.py <server output dir> [<another member> ...] [--gas run] [--out DIR]

Prints one table per member and the comparison of all; --out: <member>_retained.json, and <member>_flux.csv with the signed flux through the surface (F0) and
between the first two cells (F1), means over 0.5 ns, W/m2, positive into the target. The full histories per interval are F0_J_m2 and F32_J_m2 of e1_rows.bin.
--gas: folder beside the server's with e1_receipts.bin and e1_ledger.csv; without it the veto is not formed.

Temperatures above Tc are the enthalpy of the cell read on the extrapolated liquid line, not temperatures of a liquid. Areas are whole rings; exposed time is
used for the duties: `cap` J_P at the sonic limit, `blocked` p >= p_b, `veto` phase explosion offered at p >= p*(Tlim) of the column (recorded, not applied).
Balance of the retained energy X: end = stored - given back + threshold. The first two are changes of the cell above the new threshold, the last is the change of X
by the threshold alone. `released` and `threshold after` count from the largest X of a ring on.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim.target import e1_eos  # noqa: E402
from lipsim.target import e1_server as es  # noqa: E402
from lipsim.target import e1_target as et  # noqa: E402
from lipsim.target import model as tm  # noqa: E402

BIN_NS = 0.5   # num (as in the scorer)


def veto(out, gas, z, psat):
    """Phase explosion against p >= p*(Tlim) from the segment records: exposed area-time and mass, [interval, ring]."""
    link, m2s, kg = es.Recorded(out / "e1_journal.bin", gas / "e1_receipts.bin").link(), np.zeros(z["Ts"].shape), np.zeros(z["Ts"].shape)
    meta = json.loads((out / "e1_meta.json").read_text())
    link.next()
    link.welcome(meta["s_J_kg"], meta["p_b_Pa"], meta["r_m"], bytes.fromhex(meta["tables_sha256"]["eos.bin"]))
    i, k, A = link.overlaps
    for n in range(-1, len(z)):
        m = link.next()
        if n >= 0:
            g = m.seg
            x = (g["duration"][:, None] * A * (g["open"][:, i] != 0) * (g["p"][:, i] >= psat(z["Tlim"][n])[k])).sum(0)
            m2s[n] = np.bincount(k, x, len(meta["r_m"])) * (z["J_P"][n] > 0)
            kg[n] = m2s[n] * z["J_P"][n]
        link.packet(0.0, 0.0, None if n + 1 == len(z) else z["Ts"][:1])
    return m2s, kg


def member(out, gas):
    z, meta = es.read_rows(out), json.loads((out / "e1_meta.json").read_text())
    A, dt, t = np.array(meta["A_m2"]), meta["dt_s"], z["t"] * 1e9      # math (s -> ns)
    mat = tm.Material()
    Tc, sat = mat.Tc, e1_eos.Sat(tm.K_B / mat.m_atom, mat.p0, mat.Tb, mat.Lv)
    psat = np.vectorize(lambda T: e1_eos.psat(sat, T))
    X, moved, thr = z["excess_J_m2"], z["excess_change_J_m2"], z["excess_reclass_J_m2"]
    top = X.argmax(0)
    after = np.arange(len(z))[:, None] > top
    on, hot = z["open_m2s"], {k: z[k] > Tc for k in ("T_cell", "T_top")}
    total = (X * A).sum(1)
    peak = {f"{n}_{u}": v for n, k in (("T1", "T_cell"), ("Tf", "T_top"), ("Ts", "Ts")) for u, v in (("K", z[k].max(0)), ("at_ns", t[z[k].argmax(0)]))}
    F = {n: z[k] / dt for n, k in (("F0", "F0_J_m2"), ("F1", "F32_J_m2"))}
    ring = {"r_um": np.array(meta["r_m"]) * 1e6, **peak, "above_Tc_T1_ns": hot["T_cell"].sum(0) * dt * 1e9, "above_Tc_Tf_ns": hot["T_top"].sum(0) * dt * 1e9,  # math
            "X_peak_J_m2": X.max(0), "X_peak_at_ns": t[top], "X_end_J_m2": X[-1], "X_stored_J_m2": np.maximum(moved, 0).sum(0), "X_given_back_J_m2": np.maximum(-moved, 0).sum(0),
            "X_threshold_J_m2": thr.sum(0), "X_released_after_peak_J_m2": (np.maximum(-moved, 0) * after).sum(0), "X_threshold_after_peak_J_m2": (thr * after).sum(0),
            **{f"{n}_{s}_J_m2": (np.maximum(q * v, 0) * dt).sum(0) for n, v in F.items() for s, q in (("in", 1), ("out", -1))}}
    use = {"cap": on * (z["branch"] == et.BRANCH.index("capacity")), "blocked": on * (z["blocked"] != 0), "emitting": on * (z["J_P"] > 0)}
    d = {"member": out.parent.name, "dt_ns": dt * 1e9, "end_ns": float(t[-1]), "Tc_K": Tc, "L_t_J": float(z["L_J"].sum()),
         "area_time_above_Tc_m2s": {k: float((v * A).sum() * dt) for k, v in hot.items()}, "above_Tc_from_ns": float(t[hot["T_cell"].any(1).argmax()]) if hot["T_cell"].any() else None,
         "X_peak_J": float(total.max()), "X_peak_at_ns": float(t[total.argmax()]), "X_end_J": float(total[-1]),
         "X_stored_J": float((np.maximum(moved, 0) * A).sum()), "X_given_back_J": float((np.maximum(-moved, 0) * A).sum()), "X_threshold_J": float((thr * A).sum()),
         "X_released_after_peak_J": float((ring["X_released_after_peak_J_m2"] * A).sum()), "X_threshold_after_peak_J": float((ring["X_threshold_after_peak_J_m2"] * A).sum())}
    if (gas / "e1_receipts.bin").exists():
        use["veto"], kg = veto(out, gas, z, psat)
        led = np.genfromtxt(gas / "e1_ledger.csv", delimiter=",", names=True)["veto_P_kg"][-1] if (gas / "e1_ledger.csv").exists() else np.nan
        d.update(veto_P_kg=float(kg.sum()), veto_P_kg_gas=float(led), veto_share_of_P=float(kg.sum() / z["P_kg"].sum()) if z["P_kg"].any() else 0.0)
    ring.update({f"duty_{k}": v.sum(0) / np.where(on.sum(0) > 0, on.sum(0), 1) for k, v in use.items()}, **{f"{k}_ns": v.sum(0) / A * 1e9 for k, v in use.items()})  # math (s -> ns)
    d["area_time_m2s"] = {"exposed": float(on.sum()), **{k: float(v.sum()) for k, v in use.items()}}
    d["balance_defect"] = float(abs(d["X_stored_J"] - d["X_given_back_J"] + d["X_threshold_J"] - d["X_end_J"]) / max(d["X_stored_J"], 1e-300))   # num (guard)
    d["rings"] = {k: np.asarray(v, float).tolist() for k, v in ring.items()}
    # signed histories in bins
    b = np.minimum(((np.arange(len(z)) + 0.5) * dt * 1e9 / BIN_NS).astype(int), int(np.ceil(t[-1] / BIN_NS - 1e-9)) - 1)  # math, num (roundoff)
    n = np.bincount(b)
    hist = {k: np.stack([np.bincount(b, x) / n for x in v.T], 1) for k, v in F.items()}
    return d, hist


def table(d):
    r = d["rings"]
    print(f"\n{d['member']}: {d['dt_ns']:g} ns to {d['end_ns']:g} ns; Tc {d['Tc_K']:g} K, first cell above it from {d['above_Tc_from_ns'] or np.nan:.6g} ns")
    print("ring  r um |  T1 K  at ns |  Tf K |  Ts K | ns > Tc T1, Tf | X J/m2 peak  at ns   end  released | cap  blocked  veto")
    for i in range(len(r["r_um"])):
        if r["above_Tc_T1_ns"][i] or r["X_peak_J_m2"][i]:
            v = r.get("duty_veto")
            print(f"{i:4d} {r['r_um'][i]:6.2f} | {r['T1_K'][i]:6.0f} {r['T1_at_ns'][i]:5.1f} | {r['Tf_K'][i]:6.0f}|{r['Ts_K'][i]:6.0f} | {r['above_Tc_T1_ns'][i]:6.2f} {r['above_Tc_Tf_ns'][i]:6.2f}  | {r['X_peak_J_m2'][i]:9.3g} "
                  f"{r['X_peak_at_ns'][i]:6.1f} {r['X_end_J_m2'][i]:7.3g} {r['X_released_after_peak_J_m2'][i]:7.3g}  | {r['duty_cap'][i]:.3f} {r['duty_blocked'][i]:.3f} " + (f"{v[i]:.3f}" if v else "-"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("members", type=Path, nargs="+")
    ap.add_argument("--gas", default="run")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    D = []
    for m in a.members:
        d, hist = member(m, m.parent / a.gas)
        D.append(d)
        table(d)
        if a.out:
            a.out.mkdir(parents=True, exist_ok=True)
            es.write_json(a.out / f"{d['member']}_retained.json", d)
            nr = len(d["rings"]["r_um"])
            np.savetxt(a.out / f"{d['member']}_flux.csv", np.c_[(np.arange(len(hist["F0"])) + 0.5) * BIN_NS, hist["F0"], hist["F1"]], fmt="%.10g", delimiter=",", comments="",
                       header=",".join(["t_ns", *(f"{k}_{i}" for k in hist for i in range(nr))]))
    print("\n" + "".join(f"{d['member']:>12s}" for d in [{"member": ""}, *D]))
    for name, f in (("max T1, K", lambda d: max(d["rings"]["T1_K"])), ("max Tf, K", lambda d: max(d["rings"]["Tf_K"])), ("max Ts, K", lambda d: max(d["rings"]["Ts_K"])),
                    ("T1>Tc, m2 s", lambda d: d["area_time_above_Tc_m2s"]["T_cell"]), ("peak X, J", lambda d: d["X_peak_J"]), ("  at ns", lambda d: d["X_peak_at_ns"]), ("end X, J", lambda d: d["X_end_J"]),
                    ("stored, J", lambda d: d["X_stored_J"]), ("given back", lambda d: d["X_given_back_J"]), ("threshold", lambda d: d["X_threshold_J"]), ("rel. later", lambda d: d["X_released_after_peak_J"]),
                    ("L_t, J", lambda d: d["L_t_J"]), ("veto kg", lambda d: d.get("veto_P_kg", np.nan)), ("  gas, kg", lambda d: d.get("veto_P_kg_gas", np.nan)), ("  of PE", lambda d: d.get("veto_share_of_P", np.nan)),
                    *((f"{k}, m2 s", lambda d, k=k: d["area_time_m2s"].get(k, np.nan)) for k in ("exposed", "emitting", "cap", "blocked", "veto")), ("balance", lambda d: d["balance_defect"])):
        print(f"{name:12s}" + "".join(f"{f(d):12.4g}" for d in D))


if __name__ == "__main__":
    main()
