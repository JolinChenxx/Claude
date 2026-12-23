"""E1 items of the scorer (specification astra 1223-G sections 4 and 5, PREREG E1). Called through scripts/score_sync.py:

    python scripts/score_sync.py e1        RUN                 one E1 member on its own, 60 or 800 ns
    python scripts/score_sync.py e1-pair   E1a E1b [--finer E1c]
    python scripts/score_sync.py e1-replay REPLAY RUN          gas replay from the served packets, receipts through the isolated target

Everything is formed again from the raw records of both sides: run/e1_receipts.bin and e1_served.bin (gas), source/e1_journal.bin (hashes of the requests, replies),
e1_rows.bin and e1_states.bin (target), run/e1_ledger.csv and budget.csv. The verdict of the server is one item among them.

Readings of the specification used here:
- net source energy in the gas denominators: |K + P - C + parcels|, in the convention of the residual;
- "unplaced gas" must be zero as mass (U_kg, U_Cu). U_J also holds the roundoff of the temperature inversion when a cell is pushed out by
  the wall, so it is reported and stays in the balance, but is not required to be exactly zero;
- leakage through solid faces is roundoff of the mirrored states: required below 1e-9 of the gas inventory.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import struct
from pathlib import Path

import numpy as np

import e1_channels
import score_sync as sc
from lipsim import batch
from lipsim.target.model import Laser, Material, ring_area

DT = {"E1a": 0.05, "E1b": 0.025, "E1c": 0.0125}   # reg: PREREG E1, ns
HORIZONS = (60.0, 800.0)                          # reg: PREREG E1, ns
PINNED = {"eos.bin": "8d3ad1d053f9078c8df34979c2d7f1dbe2478016b941526e510bcab52aba39cb",   # reg: specification section 6
          "opt.bin": "b132526adad5cbe9b716cd1f3b9b549a39944f3c4629de31d13193faa1808a53"}
LIMITS = {**sc.LIMITS, "target_absorption": 0.05, "target_energy_end": 0.05, "wall_heat_abs": 0.05, "recession_depth": 0.10}  # reg: section 5, item 4
LAG = 0.01               # reg: section 3.7
Y_TOL = 1e-12            # num (roundoff of the tracer)
TOL = 1e-12              # num (docs/E1_WIRE.md, checks of a settle message)
MAGIC, VERSION = b"LIPSYNE1", 2
INELIGIBLE = "ineligible - inherited PE profile FAIL"   # PREREG E1-r2, disposition of members whose target scheme failed its own gate
RECEIPT = ("K_kg", "K_J", "K_kin_J", "P_kg", "P_J", "P_kin_J", "C_kg", "C_J", "C_kin_J", "W_J", "L_J", "open_m2s", "p_mean", "trans_mean")
PACKET = ("Ts", "A", "Tlim", "rho_v", "h", "a", "J_P")
SEGMENT = ("W_J", "C_kg", "C_J", "C_kin_J")   # per overlap
SETTLE = [("magic", "S8"), ("type", "<i4"), ("n", "<i4"), ("count", "<i4"), ("version", "<i4"), ("first", "<i8"), ("segments", "<i8"), ("steps", "<i8"),
          ("t_from", "<f8"), ("t_to", "<f8"), ("covered", "<f8")]
REPLY = [("magic", "S8"), ("status", "<i4"), ("n", "<i4"), ("nr", "<i4"), ("nf", "<i4"), ("D", "<f8"), ("R", "<f8")]
TABLES = {"eos.bin", "opt.bin", "crown.txt", "gasbins.txt", "e1.txt"}
ZERO = ("clamp_n", "repair_n", "rho_outside_n", "U_kg", "U_Cu")
LIMITERS = ("R_withheld_J", "W_limited_n", "W_limited_J", "C_limited_n", "C_limited_kg", "C_trace_n", "rejected_P_kg", "veto_P_kg", "over_capacity_kg",
            "load_max", "pvte_min", "pvte_max", "covered_n", "uncovered_n", "X_W_J", "X_C_kg", "U_J")


# ---------------------------------------------------------------- raw records
def overlaps(r, x):
    """Column, ring and area of every overlap, as docs/E1_WIRE.md defines them."""
    e = np.concatenate([[0], (r[:-1] + r[1:]) / 2, [r[-1] + (r[-1] - r[-2]) / 2]])
    out = [(i, k, math.pi * (hi - lo) * (hi + lo)) for i in range(len(x) - 1) for k in range(len(r)) for lo, hi in [(max(x[i], e[k]), min(x[i + 1], e[k + 1]))] if hi > lo]
    return tuple(np.array(v) for v in zip(*out))


def raw(f):
    return np.memmap(f, "u1", "r")


def wire(req, rep):
    """Both byte streams of one complete run (docs/E1_WIRE.md, version 2). Any other length, order, header, overlap list or hash is an error.
    The segment records stay in the file: w["seg"](n) gives those of interval n."""
    at = lambda b, fmt, k: struct.unpack(fmt, b[k:k + struct.calcsize(fmt)].tobytes())  # noqa: E731
    f8 = lambda b, n, k: np.frombuffer(b[k:k + 8 * n].tobytes(), "<f8")  # noqa: E731  # num (bytes)
    hello = at(req, "<8s4i5d32s32s", 0)
    k = struct.calcsize("<8s4i5d32s32s")
    N, nc = hello[2:4]  # num (index)
    head = at(rep, "<8s4i2d", 0)
    nr = head[3]
    if hello[:2] + (hello[4],) != (MAGIC, 0, VERSION) or head[:3] != (MAGIC, 0, N) or head[4] != len(PACKET) or not 0 < nr < 10000 or N < 1 or nc < 2:  # num (sanity)
        raise ValueError("not an E1 version 2 record")
    centres, edges = f8(req, nc, k), f8(req, nc + 1, k + 8 * nc)  # num (bytes)
    k += 8 * (2 * nc + 1)  # num (bytes)
    j = struct.calcsize("<8s4i2d")
    r = f8(rep, nr, j)
    j += 8 * nr  # num (bytes)
    sha = rep[j:j + 32].tobytes()  # num (bytes)
    ov = overlaps(r, edges)
    no, = at(rep, "<q", j + 32)  # num (bytes)
    j += 40  # num (bytes)
    theirs = [np.frombuffer(rep[j:j + 4 * no].tobytes(), "<i4"), np.frombuffer(rep[j + 4 * no:j + 8 * no].tobytes(), "<i4"), f8(rep, no, j + 8 * no)]  # num (bytes)
    if no != len(ov[0]) or any(np.any(a != b) for a, b in zip(ov[:2], theirs)) or not np.allclose(ov[2], theirs[2], rtol=0, atol=1e-12 * ov[2].max()):  # num
        raise ValueError("the overlaps of columns and rings differ")
    j += 16 * no  # num (bytes)
    settle = np.dtype(SETTLE + [("receipt", "<f8", (len(RECEIPT), nr)), ("A_open", "<f8", (nr,)), ("now", "u1", (nc,))])
    record = np.dtype([("duration", "<f8"), ("p", "<f8", (nc,)), ("trans", "<f8", (nc,)), ("open", "u1", (nc,)), *((q, "<f8", (no,)) for q in SEGMENT)])
    m, where = np.zeros(N + 1, settle), []
    for n in range(N + 1):
        if k + settle.itemsize > len(req):
            raise ValueError(f"the request record ends before interval {n - 1}")
        m[n] = np.frombuffer(req[k:k + settle.itemsize].tobytes(), settle)[0]
        k += settle.itemsize
        if m["magic"][n] != MAGIC or not 0 <= m["segments"][n] <= (len(req) - k) // record.itemsize:
            raise ValueError(f"no complete settle message for interval {n - 1}")
        where.append(k)
        k += int(m["segments"][n]) * record.itemsize
    end, hashes = at(req, "<8s4id", k), (hashlib.sha256(req[:k]).digest(),)
    totals = f8(req, end[3], k + struct.calcsize("<8s4id"))  # num (index)
    if end[:3] != (MAGIC, 2, N) or end[4] != VERSION or len(req) != k + struct.calcsize("<8s4id") + 8 * end[3] + 64:  # num (index, bytes)
        raise ValueError("no terminal message after the last interval")
    if not (np.all(m["type"] == 1) and np.all(m["count"] == nr) and np.all(m["version"] == VERSION) and np.array_equal(m["n"], np.arange(-1, N))):
        raise ValueError("requests out of order")
    reply = np.dtype(REPLY + [("v", "<f8", (len(PACKET), nr))])
    p = np.frombuffer(rep[j:j + N * reply.itemsize].tobytes(), reply, N)
    j += p.nbytes
    last = np.frombuffer(rep[j:].tobytes(), REPLY, 1)[0]
    j += last.nbytes
    if len(rep) != j + 24 or at(rep, "<8s4i", j) != (MAGIC, 0, N, 0, 0):  # num (bytes)
        raise ValueError("the served record does not end with the confirmation")
    if not (np.all(p["magic"] == MAGIC) and np.all(p["status"] == 0) and np.all(p["nr"] == nr) and np.all(p["nf"] == len(PACKET)) and np.array_equal(p["n"], np.arange(N))
            and tuple(last)[:5] == (MAGIC, 0, N, nr, 0)):  # num (index)
        raise ValueError("replies out of order")
    if req[-64:].tobytes() != hashes[0] + hashlib.sha256(rep[:j]).digest():  # num (bytes)
        raise ValueError("the hashes of the terminal message are not those of the two records")
    return {"N": N, "nr": nr, "dt": hello[5], "sat": hello[6:10], "eos": hello[10].hex(), "opt": hello[11].hex(), "s": head[5], "p_b": head[6], "r": r, "eos_served": sha.hex(),  # num (index)
            "x": centres, "edges": edges, "ov": ov, "now": m["now"], "seg": lambda n: np.frombuffer(req[where[n + 1]:where[n + 1] + int(m["segments"][n + 1]) * record.itemsize].tobytes(), record),
            "m0": m[0], "m": m[1:], "q": dict(zip(RECEIPT, m["receipt"][1:].transpose(1, 0, 2))), "pk": dict(zip(PACKET, p["v"].transpose(1, 0, 2))),
            "D": np.append(p["D"], last["D"]), "R": np.append(p["R"], last["R"]), "t_end": end[5], "totals": totals}  # num (index)


def laser(cfg):
    """The laser parameters of pluto.ini in full precision, from the resolved case as the target server forms them."""
    x = cfg["laser"]
    las = Laser(x["energy"], x["diameter_1e2"], x["fwhm"], x.get("waveform"))
    return {"E_PULSE": float(las.E), "D_BEAM": float(las.D), "FWHM": float(las.fwhm), "T_PEAK": float(las.t_peak)}


def same_journal(f, req, rep):
    """The server's journal against the two gas files: H = length and SHA-256 of each request, S = each reply in full, nothing else."""
    b, k, at = raw(f), 0, {b"H": 0, b"S": 0}
    while k < len(b):
        kind, n = b[k:k + 1].tobytes(), struct.unpack("<I", b[k + 1:k + 5].tobytes())[0]  # num (record header)
        body = b[k + 5:k + 5 + n].tobytes()  # num (record header)
        if len(body) != n:
            raise ValueError("truncated target journal")
        k += 5 + n  # num (record header)
        if kind == b"H" and n == 40:  # num (u8, SHA-256)
            m = struct.unpack("<Q", body[:8])[0]
            same = len(req) - at[kind] >= m and hashlib.sha256(req[at[kind]:at[kind] + m]).digest() == body[8:]
        elif kind == b"S":
            m, same = n, rep[at[kind]:at[kind] + n].tobytes() == body
        else:   # C and F are written by a session that failed
            return False
        if not same:
            return False
        at[kind] += m
    return at == {b"H": len(req), b"S": len(rep)}


def target_rows(src, meta):
    return np.fromfile(src / "e1_rows.bin", np.dtype([(k, t, tuple(s)) for k, t, s in meta["rows_dtype"]]))


def last_state(src, meta):
    """The committed enthalpy field of the last knot and its number."""
    nr, nz = len(meta["r_m"]), len(meta["dz_m"])
    x = np.fromfile(src / "e1_states.bin").reshape(-1, 2 + nr * nz)
    x = x[x[:, 1] == 0][-1]
    return int(x[0]), x[2:].reshape(nr, nz)


# ---------------------------------------------------------------- one run
def endings(it, out, man, live):
    """How the solver ended: every rank after its last output, and the connection closed by both sides with the byte counts of the two files.
    mpiexec returns one code for all ranks, hence the rank logs."""
    logs = [out / f"run/pluto.{k}.log" for k in range(man["procs"])] if "-n" in man["pluto_command"] else [out / "pluto.log"]
    text = [f.read_text(errors="replace") for f in logs]
    bad = [k for k, x in enumerate(text) if "> lip_e1: terminal state confirmed" not in x or x.rstrip().splitlines()[-1] != "> Done"]
    it.add("every rank finished", not bad, len(text), note=f"not: {bad}" if bad else "")
    if live:
        size = [str((out / "run" / f).stat().st_size) for f in ("e1_receipts.bin", "e1_served.bin")]
        got = re.findall(r"(?m)^> lip_e1: connection closed (.+), (\d+) bytes sent, (\d+) received", text[0])
        it.add("connection closed by both sides", got == [("by both sides", *size)], note=" ".join(map(str, got)) or "no such line")


def solver_side(it, out, tstop, ncol, tables):
    """What the gas side must show in a live run and in a replay."""
    c = sc.gas_guard(it, out, tstop, ncol, tables)
    man, run = c["man"], out / "run"
    it.add("build with conduction fix", man["conduction_fix"] is True, man["conduction_fix"])
    it.add("production build", man.get("test_hooks") is False, man.get("test_hooks"), note="radiation switch refused")
    it.add("executable hash recorded", len(man["exe_sha256"]) == 64 and man["exe_sha256"] in man["sha256"].values(), man["exe_sha256"][:12])  # num (hex digits)
    it.add("registered tables", all(man["inputs"].get(k) == h for k, h in PINNED.items()) and man.get("tables_registered") is True)
    it.add("commit recorded", len(man.get("commit", "")) == 40, man.get("commit", "")[:8], note=f"{len(man['changed_files'])} changed files")  # num (hex digits)
    it.form("ending", endings, it, out, man, "e1_served.bin" not in tables)
    served = "lip_tables/e1_served.bin" if "e1_served.bin" in tables else "e1_served.bin"   # a replay reads the record and writes none
    w = c["w"] = wire(raw(run / "e1_receipts.bin"), raw(run / served))
    L = c["led"] = sc.table(run / "e1_ledger.csv")
    it.add("terminal state = last ledger row", np.array_equal(np.array([L[k][-1] for k in L.dtype.names]), w["totals"]), len(w["totals"]))
    receipts_ok(it, c)
    segments_ok(it, w)
    it.form("channels", channels, it, c, run)
    gas_ledger(it, c)
    it.form("wall applied", walls, it, run, w)
    it.form("field files", fields, it, run)
    return c


def receipts_ok(it, c):
    """Journal completeness, clock, and what no receipt or packet may contain."""
    w, dt_ns = c["w"], c["man"]["dt_ns"]
    m, q, pk, N, dt, A, tol = w["m"], w["q"], w["pk"], w["N"], w["dt"], ring_area(w["r"]), sc.EXACT
    it.add("every interval exchanged", N == round(c["tstop"] / dt_ns) and sc.close(dt, dt_ns * 1e-9, 1e-12) and sc.close(w["t_end"], c["tstop"] * 1e-9, tol), N,  # math (ns -> s)  # num
           note=f"{c['tstop'] / dt_ns:g} expected")
    it.add("tables of both sides", w["eos"] == w["eos_served"] == c["man"]["inputs"]["eos.bin"] and w["opt"] == c["man"]["inputs"]["opt.bin"])
    m0 = w["m0"]
    it.add("first request empty", not m0["receipt"].any() and m0["segments"] == 0 and w["D"][0] == w["R"][0] == 0)
    knots = np.arange(N + 1) * dt
    it.add("clock without gaps", bool(m["t_from"][0] == 0 and np.array_equal(m["t_from"][1:], m["t_to"][:-1]) and np.allclose(m["t_to"], knots[1:], rtol=tol, atol=0)
                                      and np.allclose(m["covered"], dt, rtol=2 * tol, atol=0)))
    it.add("segments without gaps", bool(np.array_equal(m["first"], np.cumsum(m["segments"]) - m["segments"]) and np.all(m["steps"] >= 1) and np.all(m["segments"] >= m["steps"])),
           int(m["segments"].sum()))
    finite = all(np.isfinite(x).all() for x in (*q.values(), *pk.values(), w["D"], w["R"], m["A_open"]))
    it.add("exchange finite", finite)
    it.add("melt front never retreats", bool(np.all(np.diff(w["D"]) >= 0) and np.all(np.diff(w["R"]) >= 0)))
    neg = [k for k in RECEIPT if k != "W_J" and (q[k] < 0).any()]
    it.add("receipt signs", not neg and bool((q["p_mean"] > 0).all() and (q["trans_mean"] <= 1 + tol).all()), note=" ".join(neg))
    op = q["open_m2s"]
    it.add("exposure within the ring", bool(np.all(op <= A * dt * (1 + tol)) and np.all(m["A_open"] <= A * (1 + tol)) and np.all(w["m0"]["A_open"] <= A * (1 + tol))))
    shut = op == 0
    it.add("sealed rings exchange nothing", all(not q[k][shut].any() for k in RECEIPT[:10]), int(shut.sum()), note="ring intervals")  # num (all but laser and means)
    flow = (pk["J_P"] >= 0) & (pk["J_P"] <= pk["rho_v"] * pk["a"] * (1 + tol)) & (pk["Ts"] > 0) & (pk["A"] >= 0) & (pk["A"] <= 1)
    it.add("packets physical", bool(flow.all() and (pk["rho_v"] > 0).all()))
    offer = pk["J_P"] * op
    b = pk["h"] + 0.5 * (pk["J_P"] / pk["rho_v"]) ** 2
    total = float(q["P_kg"].sum())
    it.below("phase explosion = offer x exposure", 0.0 if not offer.any() and not total else sc.ratio(np.abs(q["P_kg"] - offer).sum(), total), tol)
    it.below("phase explosion energy", 0.0 if not total else sc.ratio(np.abs(q["P_J"] - q["P_kg"] * b).sum(), float(q["P_J"].sum())), tol, "enthalpy and u^2/2 of the packet")
    c["offered"] = float((pk["J_P"] * A * dt).sum())


def segments_ok(it, w):
    """The segment records against the receipts: durations, masks, sums and means."""
    (col, ring, A), m, q, N, nr, nc, dt = w["ov"], w["m"], w["q"], w["N"], w["nr"], len(w["x"]), w["dt"]
    area = ring_area(w["r"])
    add = lambda v: np.bincount(ring, v, nr)  # noqa: E731
    bad = dict.fromkeys(("durations", "flags", "values", "covered", "sums", "exposure", "p_mean", "trans_mean", "next mask"), 0.0)

    def worst(k, x):
        bad[k] = max(bad[k], float(np.max(x))) if np.all(np.isfinite(x)) else math.inf
    worst("next mask", abs(add(A * w["now"][0][col]) - w["m0"]["A_open"]) / area)
    for n in range(N):
        g = w["seg"](n)
        t, on = g["duration"], g["open"][:, col] != 0
        worst("flags", max(g["open"].max(), w["now"][n + 1].max()) > 1)
        worst("values", not (all(np.isfinite(g[k]).all() for k in ("duration", "p", "trans", *SEGMENT)) and (t > 0).all() and (g["p"] > 0).all() and (g["trans"] >= 0).all()
                             and (g["trans"] <= 1 + 1e-12).all() and (g["C_kg"] >= 0).all() and (g["C_kin_J"] >= 0).all() and (g["C_kin_J"] <= g["C_J"]).all()  # num
                             and not g["C_J"][g["C_kg"] == 0].any()))
        worst("durations", abs(t.sum() - m["covered"][n]) / dt)
        worst("covered", any(g[k][~on].any() for k in SEGMENT))
        for k in SEGMENT:
            x, mag = add(g[k].sum(0)) - q[k][n], add(np.abs(g[k]).sum(0))
            worst("sums", np.where(mag > 0, abs(x) / np.where(mag > 0, mag, 1), np.where(x != 0, math.inf, 0.0)))
        worst("exposure", abs(add(A * (t @ on)) - q["open_m2s"][n]) / (area * dt))
        worst("next mask", abs(add(A * w["now"][n + 1][col]) - m["A_open"][n]) / area)
        for k, name in (("p", "p_mean"), ("trans", "trans_mean")):
            mean = t @ g[k] / m["covered"][n]
            worst(name, abs(e1_channels.at_rings(w["r"], w["x"], mean) - q[name][n]) / max(mean.max(), 1e-300))  # num (guard)
    size = f"{nc} columns, {len(A)} overlaps"
    it.add("segment records: flags and values", bad["flags"] == bad["values"] == 0, note=size)
    it.add("segment records: nothing under the rim", bad["covered"] == 0)
    for k, text in (("durations", "add up to the interval"), ("sums", "= receipts of W and C"), ("exposure", "= exposure"), ("p_mean", "= mean pressure"),
                    ("trans_mean", "= mean transmission"), ("next mask", "= announced area")):
        it.below("segment records " + text, bad[k], TOL)


def channels(it, c, run):
    """Knight evaporation and absorbed light once more, from the served packets and the records alone (PREREG E1-r2, check 1)."""
    w = c["w"]
    vap = c["vap"] = e1_channels.Vapour(run / "lip_tables/eos.bin", w["s"], w["sat"])
    x = e1_channels.rebuild(w, vap, e1_channels.pulse(c["ini"]))
    for k, name in (("K_kg", "Knight mass"), ("K_J", "Knight energy"), ("K_kin_J", "Knight kinetic energy"), ("L_J", "absorbed light")):
        d, mag = float(np.abs(x[k] - w["q"][k]).sum()), float(np.abs(w["q"][k]).sum())
        it.below(name + " rebuilt overlap by overlap", 0.0 if d == mag == 0 else sc.ratio(d, mag), sc.EXACT)


def lag_report(c):
    """Gas half of check 2: Knight by ring at the served Ts, per reading, on emitting and on all rings. Not gated."""
    w, L = c["w"], c["G"]["L_t_J"]
    x, on = e1_channels.lag_split(w, c["vap"]), w["pk"]["J_P"] > 0
    tot = lambda a, b, where: float(((x[a] - (x[b] if b else 0)) * where).sum())  # noqa: E731
    out = {name: {"space_J": tot("same_J", "centre_J", where), "delay_J": tot("old_J", "same_J", where), "mask_J": tot("mask_J", None, where),
                  "abs_space_over_L_t": float(np.abs((x["same_J"] - x["centre_J"]) * where).sum()) / L, "abs_delay_over_L_t": float(np.abs((x["old_J"] - x["same_J"]) * where).sum()) / L}
           for name, where in (("emitting", on), ("all", np.ones_like(on)))}
    return out | {"by_ring_emitting_J": {k: (x[k] * on).sum(0).tolist() for k in ("centre_J", "same_J", "old_J", "mask_J")}}


def gas_ledger(it, c):
    """Independent sums of the gas against the receipts and against budget.csv; exact zeros; leakage."""
    L, b, q = c["led"], c["bud"][-1], c["w"]["q"]
    G = c["G"] = {k: float(L[k][-1]) for k in L.dtype.names}
    it.add("ledger from 0 to end time", bool(L["t_ns"][0] == 0 and np.all(np.diff(L["t_ns"]) > 0) and sc.close(G["t_ns"], c["tstop"], sc.EXACT)), len(L))
    it.add("one shift s", G["s_J_kg"] == c["w"]["s"], G["s_J_kg"])
    worst, name = 0.0, "-"
    for k in RECEIPT[:11]:  # num (extensive amounts)
        s, mag = float(q[k].sum()), float(np.abs(q[k]).sum())
        x = abs(G["L_t_J" if k == "L_J" else k] - s)
        x = x / mag if mag > 0 else math.inf if x else 0.0
        if x >= worst:
            worst, name = x, k
    it.below("receipts = gas ledger", worst, sc.EXACT, f"largest: {name}")
    it.below("solver's own tally", G["tally_defect"] if G["tally_defect"] >= 0 else math.inf, sc.EXACT)
    d = c["offered"] - G["P_kg"] - G["rejected_P_kg"]
    it.below("offers admitted or rejected", 0.0 if c["offered"] == d == 0 else sc.ratio(d, c["offered"]), sc.EXACT, f"rejected {G['rejected_P_kg']:.3e} kg")
    same = {"E_inc": G["L_inc_J"], "E_gas_abs": G["L_g_J"], "E_targ_abs": G["L_t_J"], "E_esc": G["L_esc_J"], "E_rad": G["R_g_J"], "M_pe": G["P_kg"], "Ekin_pe": G["P_kin_J"],
            "M_recondensed": G["C_kg"] + G["X_C_kg"], "M_Cu": G["M_Cu_kg"], "M_total": G["M_g_kg"], "M_wall_refill": G["F_kg"], "E_wall_refill": G["F_J"]}
    size = {"M_src": G["K_kg"] + G["P_kg"] + G["C_kg"] + G["D_kg"], "E_src": abs(G["K_J"]) + abs(G["P_J"]) + abs(G["C_J"]) + abs(G["D_J"]), "E_wall": G["L_g_J"] + abs(G["W_J"])}
    net = {"M_src": G["K_kg"] + G["P_kg"] - G["C_kg"] - G["X_C_kg"] + G["D_kg"], "E_src": G["K_J"] + G["P_J"] - G["C_J"] - G["X_C_J"] + G["D_J"], "E_wall": G["W_J"] + G["X_W_J"]}
    off = {k: abs(float(b[k]) - x) / max(abs(x), size.get(k, 0.0), 1e-300) for k, x in (same | net).items()}  # num (guard)
    off["E_internal + E_kinetic"] = sc.ratio(float(b["E_internal"] + b["E_kinetic"]) - G["E_g_J"], G["E_g_J"])
    k = max(off, key=off.get)
    it.below("ledger = budget.csv", off[k], sc.PRINTED, f"largest: {k}")
    if c["parcel_kg"] is not None:
        it.below("parcels = droplets.csv", 0.0 if c["parcel_kg"] == G["D_kg"] == 0 else sc.ratio(G["D_kg"] - c["parcel_kg"], c["parcel_kg"]), sc.PRINTED)
    for k in ZERO:
        it.add(k + " is zero", G[k] == 0 and not L[k].any(), G[k])
    it.below("leakage through solid faces", max(G["leak_abs_kg"] / G["M_g_kg"], G["leak_abs_Cu"] / G["M_g_kg"], G["leak_abs_J"] / G["E_g_J"]), sc.EXACT, "of the gas inventory")
    for k in LIMITERS:
        it.info(k, G[k])


def walls(it, run, w):
    """The mask log carries the served knots, never before their time."""
    x = sc.table(run / "e1_walls.csv")
    k = x["knot"].astype(int)
    it.add("wall follows the served knots", bool(np.all(np.diff(k) > 0) and k.max() <= w["N"] and np.all(x["t_wall_ns"] * 1e-9 >= k * w["dt"] * (1 - 1e-9))  # math (ns -> s)  # num
           and np.allclose(x["D_um"] * 1e-6, w["D"][k], rtol=1e-12, atol=0) and np.allclose(x["R_um"] * 1e-6, w["R"][k], rtol=1e-12, atol=0)), len(k), note="changes of the mask")  # math  # num


def fields(it, run):
    """Finite physical states and 0 <= Y <= 1 in every stored field."""
    lines = [x.split() for x in (run / "dbl.out").read_text().splitlines()]
    lo, hi, ok = math.inf, -math.inf, True
    for x in lines:
        names = x[6:]  # num (columns before the names)
        v = dict(zip(names, np.fromfile(run / f"data.{int(x[0]):04d}.dbl").reshape(len(names), -1)))
        ok = ok and all(np.isfinite(y).all() for y in v.values()) and bool((v["rho"] > 0).all() and (v["prs"] > 0).all() and (v["T"] > 0).all())
        lo, hi = min(lo, float(v["tr1"].min())), max(hi, float(v["tr1"].max()))
    it.add("stored states finite and positive", ok and len(lines) > 1, len(lines), note="files")
    it.add("0 <= Y <= 1", lo >= -Y_TOL and hi <= 1 + Y_TOL, note=f"{lo:.3g} .. {hi:.12g}")


def target_side(it, out, c):
    """The target's own record against the gas journal, and its state rebuilt from the enthalpy field."""
    src, man, w = out / "source", c["man"], c["w"]
    meta, summ = (json.loads((src / f).read_text()) for f in ("e1_meta.json", "e1_summary.json"))
    c["meta"], c["sum"] = meta, summ
    it.add("server exit code 0", man.get("server_rc") == 0, man.get("server_rc"), note=f"{summ['ended']}; failed: {' '.join(summ.get('failed', [])) or 'none'}")
    gates = summ.get("open_gates")
    if gates is None:
        c["ineligible"] = not it.add("target scheme states its own gates", False, note="a scheme from before E1-r1")
    for k, g in (gates or {}).items():
        c["ineligible"] = c.get("ineligible", False) or g.get("verdict") != "PASS"
        it.add("target scheme: " + k, g.get("verdict") == "PASS", g.get("value"), g.get("limit"), f"{g.get('verdict')} in {g.get('test')}")
    it.add("server session complete", summ["complete"] is True and summ["intervals"] == summ["intervals_total"] == w["N"], summ["intervals"])
    it.add("server tables registered", meta["tables_registered"] is True and all(meta["tables_sha256"][k] == man["inputs"][k] for k in PINNED))
    src_ok = {k: man["sha256"].get("src/lipsim/target/" + k) for k in meta["source_sha256"]}
    it.add("server sources = manifest", bool(src_ok) and src_ok == meta["source_sha256"], len(src_ok))
    ini = (out / "run/pluto.ini").read_text()
    off = {k: v for k, v in laser(meta["case"]).items() if sc.par(ini, k) != v}
    it.add("same laser on both sides", not off, note=" ".join(f"{k} {sc.par(ini, k)!r}, target {v!r}" for k, v in off.items()))
    it.add("both journals identical", same_journal(src / "e1_journal.bin", raw(out / "run/e1_receipts.bin"), raw(out / "run/e1_served.bin")))
    z = c["rows"] = target_rows(src, meta)
    N, A = w["N"], c["A"]
    it.add("target row per interval", len(z) == N and np.array_equal(z["n"], np.arange(1, N + 1)), len(z))
    it.add("target used the receipts", all(np.array_equal(z[k], w["q"][k]) for k in RECEIPT) and np.array_equal(z["segments"], w["m"]["segments"]))
    it.add("target served its packets", all(np.array_equal(z[k], w["pk"][k]) for k in PACKET) and np.array_equal(z["D"], w["D"][1:]) and np.array_equal(z["R"], w["R"][1:]))
    n, H = last_state(src, meta)
    rho = c["rho"] = Material().rho
    store = rho * (H * np.array(meta["dz_m"])).sum(axis=1) * A
    it.add("final enthalpy field", n == N and hashlib.sha256(H.astype("<f8").tobytes()).digest() == z["H_sha"][-1].tobytes() and np.allclose(store, z["store_J"][-1], rtol=1e-12, atol=0), n)  # num
    it.below("finite-volume residual", float(z["fv"].max()), sc.EXACT)
    it.below("recession per interval / cell", float(z["courant"].max()), 1.0)
    c["E_t"] = float(store.sum())
    it.below("lag defect", sc.ratio(float(z["lag_J"].sum()), c["G"]["L_t_J"]), LAG, "of the absorbed energy")


def balances(it, c):
    """Section 4. s converts the native gas scale to solid Cu at T0; every term is the full 2 pi amount."""
    G, z, s, A = c["G"], c["rows"], c["w"]["s"], c["A"]
    Q = {k: G[f"{k}_J"] - s * G[f"{k}_kg"] for k in "KPC"}
    Lg, Lt, W, Qbot = G["L_g_J"], G["L_t_J"], G["W_J"], c["sum"]["totals"]["Q_bot_J"]
    dEt = c["E_t"]                                               # the start is solid at T0: zero
    dMt = -c["rho"] * float((z["d"][-1] * A).sum())
    dE, dCu, dM = G["E_g_J"] - G["E_g0_J"], G["M_Cu_kg"] - G["M_Cu0_kg"], G["M_g_kg"] - G["M_g0_kg"]
    X_J, X_kg = G["X_W_J"] + G["X_C_J"], G["X_C_kg"]
    net_J, net_kg = G["K_J"] + G["P_J"] - G["C_J"] + G["D_J"], G["K_kg"] + G["P_kg"] - G["C_kg"] + G["D_kg"]
    away_J, away_Cu = G["U_J"] + G["O_J"] + X_J - G["F_J"], G["U_Cu"] + G["O_Cu"] + X_kg
    away_M = G["U_kg"] + G["O_kg"] + X_kg - G["F_kg"]
    target = dEt + Qbot - (Lt + W - Q["K"] - Q["P"] + Q["C"])
    native = dE - (Lg - G["R_g_J"] - W + net_J - away_J)
    shifted = native - s * (dCu + away_Cu - net_kg)
    R_E = dEt + (dE - s * dCu) + Qbot + G["R_g_J"] + (away_J - s * away_Cu) - (G["D_J"] - s * G["D_kg"]) - Lg - Lt
    R_Cu, R_M = dMt + dCu + away_Cu - G["D_kg"], dMt + dM + away_M - G["D_kg"]
    moved = G["K_kg"] + G["P_kg"] + G["C_kg"] + G["D_kg"]
    lim = sc.LEDGER
    it.below("first law / all absorbed light", sc.ratio(R_E, Lg + Lt), lim, f"R_E = {R_E:.4e} J")
    it.below("first law / light in the target", sc.ratio(R_E, Lt), lim)
    it.below("target energy", sc.ratio(target, Lt), lim, f"{target:.4e} J")
    it.below("gas energy, native", sc.ratio(native, Lg + abs(net_J)), lim, f"{native:.4e} J")
    it.below("gas energy, shifted", sc.ratio(shifted, Lg + abs(net_J - s * net_kg)), lim, f"{shifted:.4e} J")
    it.below("Cu mass, target + gas", sc.ratio(R_Cu, moved), lim, f"{R_Cu:.4e} kg")
    it.below("total mass, target + gas", sc.ratio(R_M, moved), lim, f"{R_M:.4e} kg")
    it.below("Cu mass, gas side", sc.ratio(dCu + away_Cu - net_kg, moved), lim)
    it.below("total mass, gas side", sc.ratio(dM + away_M - net_kg, moved), lim)
    it.below("Cu mass, target side", sc.ratio(dMt + G["K_kg"] + G["P_kg"] - G["C_kg"], moved), lim)
    it.below("laser split", sc.ratio(G["L_inc_J"] - Lg - Lt - G["L_esc_J"], G["L_inc_J"]), lim)
    it.below("target absorption, both sides", sc.ratio(float(z["L_J"].sum()) - float(c["bud"]["E_targ_abs"][-1]), float(c["bud"]["E_targ_abs"][-1])), sc.ABSORPTION)
    L = c["led"]
    run = {"gas energy residual, J": np.abs(L["res_E_native_J"]).max(), "Cu residual, kg": np.abs(L["res_Cu_kg"]).max(), "gas mass residual, kg": np.abs(L["res_M_kg"]).max(),
           "target residual, J": np.abs(np.cumsum(z["residual_J"].sum(axis=1))).max(), "lag defect, J": z["lag_J"].sum(axis=1).max()}
    for k, x in run.items():
        it.info("running maximum: " + k, float(x))
    c["terms"] = dict(dE_t=dEt, dE_g_shifted=dE - s * dCu, Q_bot=Qbot, R_g=G["R_g_J"], away_shifted=away_J - s * away_Cu, parcels_shifted=G["D_J"] - s * G["D_kg"], L_g=Lg, L_t=Lt,
                      Q_K=Q["K"], Q_P=Q["P"], Q_C=Q["C"], W=W, R_E=R_E, R_Cu_kg=R_Cu, R_M_kg=R_M, target_J=target, gas_native_J=native, gas_shifted_J=shifted,
                      running_maxima={k: float(x) for k, x in run.items()})


def drops(it, c):
    """Parcel inputs rebuilt from this member (section 5, item 5): gated for E1a at 800 ns."""
    if sc.par(c["ini"], "DROP_M") == 0:
        return
    melt, cfg, G = c["rows"]["melt"].max(axis=0), c["meta"]["case"], c["G"]
    on = melt > 0
    depth = float((melt * c["A"])[on].sum() / c["A"][on].sum()) if on.any() else 0.0
    new = {"DROP_M": dict(batch.droplet_params(cfg, G["K_kg"] + G["P_kg"]))["DROP_M"], "DROP_A0": batch.droplet_radius(cfg, depth) if depth > 0 else 0.0}
    for k, x in new.items():
        used = sc.par(c["ini"], k)
        if c["man"]["mode"] == "E1a" and c["tstop"] == HORIZONS[-1]:
            it.below(k + " rebuilt", sc.ratio(x - used, used), sc.ABSORPTION, f"used {used:.6g}, rebuilt {x:.6g}")
        else:
            it.info(k + " rebuilt / used", x / used, "gated for E1a at 800 ns only")


def ring_report(c):
    """Per ring: channels, retained energy, emission and blocked times, pressure impulse before and after 30 ns, wall heat history."""
    w, z, q = c["w"], c["rows"], c["w"]["q"]
    t = np.append(0.0, w["m"]["t_to"]) * 1e9  # math (s -> ns)
    early, dt = t[:-1] < sc.T_SPLIT_NS, w["dt"]
    out = []
    for i, r in enumerate(w["r"]):
        on, blocked = w["pk"]["J_P"][:, i] > 0, z["blocked"][:, i] != 0
        out.append({"r_m": float(r), **{k: float(q[k][:, i].sum()) for k in RECEIPT[:11]}, "recession_m": float(z["d"][-1, i]),  # num (extensive amounts)
                    "retained_max_J_m2": float(z["excess_J_m2"][:, i].max()), "retained_end_J_m2": float(z["excess_J_m2"][-1, i]), "T_max_K": float(z["T_top"][:, i].max()),
                    "emission_switches_ns": sc.switches(on, t[1:]), "blocked_switches_ns": sc.switches(blocked, t[1:]),
                    "impulse_early_Pa_s": float(q["p_mean"][early, i].sum() * dt), "impulse_late_Pa_s": float(q["p_mean"][~early, i].sum() * dt)})
    return {"rings": out, "wall_heat_J_per_bin_and_ring": wall_bins(c).tolist()}


def wall_bins(c):
    """Signed wall heat per ring in the 0.5 ns bins."""
    w = c["w"]
    k = np.floor((np.arange(w["N"]) + 0.5) * w["dt"] * 1e9 / sc.WIDTH).astype(int)  # math (s -> ns)
    x = np.zeros((round(c["tstop"] / sc.WIDTH), w["nr"]))
    np.add.at(x, k, w["q"]["W_J"])
    return x


def member(out, it, shape=sc.SHAPE, horizons=HORIZONS):
    man = json.loads((out / "run_manifest.json").read_text())
    it.add("mode and interval", man["mode"] in DT and man["dt_ns"] == DT[man["mode"]], f"{man['mode']} {man['dt_ns']}")
    c = it.form("solver side", solver_side, it, out, None, shape[0], TABLES)
    if c is None:
        return None
    it.add("registered end time", c["tstop"] in horizons, c["tstop"])
    c["A"] = ring_area(c["w"]["r"])
    if shape[1]:
        it.add("ring count", c["w"]["nr"] == shape[1], c["w"]["nr"], note=f"expected {shape[1]}")
    n = len(it.rows)
    it.form("target record", target_side, it, out, c)
    if all(r["pass"] is not False or r["limit"] is not None or r["item"].startswith(("server", "target scheme")) for r in it.rows[n:]) and "E_t" in c:
        it.form("balances", balances, it, c)
        it.form("parcel inputs", drops, it, c)
        c["report"] = it.form("ring report", ring_report, c)
        c["lag"] = it.form("lag report", lag_report, c)
        c["complete"] = "terms" in c
    return c


def detail(c):
    return {} if c is None else {"complete": c.get("complete", False), "terms": c.get("terms"), "totals": c.get("G"), "report": c.get("report"), "lag": c.get("lag")}


# ---------------------------------------------------------------- comparisons
def verdict(members, status):
    """A member whose target scheme failed its own gate cannot qualify, whatever its items say."""
    return INELIGIBLE if any(c and c.get("ineligible") for c in members) else status


def compare(a, b, dirs, target=True):
    """Run a against the reference b: the R1 metrics, and for two live runs those of section 5, item 4. Returns gates and report."""
    if not (np.array_equal(a["w"]["r"], b["w"]["r"]) and a["tstop"] == b["tstop"] and all(x.shape == y.shape for x, y in zip(a["bins"][1:], b["bins"][1:]))
            and np.allclose(a["bins"][1], b["bins"][1], rtol=1e-12, atol=0)):  # num
        raise ValueError("no common axes")
    r, A = a["w"]["r"], ring_area(a["w"]["r"])
    on = [[np.stack([sc.to_rings(r, X["bins"][1], row, fill) for row in X["bins"][k]]) for k, fill in ((3, 1.0), (4, 0.0))] for X in (a, b)]  # num (index: trans, p)
    v, rep = sc.norms(b["bins"][2][:, 1], b["bins"][2][:, 2], r, *on[0], *on[1])
    rel = lambda x, y: sc.ratio(x - y, abs(y))  # noqa: E731
    v["vapour_mass"] = rel(*(x["G"]["K_kg"] + x["G"]["P_kg"] for x in (a, b)))
    v["gas_absorbed"] = rel(a["G"]["L_g_J"], b["G"]["L_g_J"])
    if target:
        v["target_absorption"] = rel(a["G"]["L_t_J"], b["G"]["L_t_J"])
        v["target_energy_end"] = rel(a["E_t"], b["E_t"])
        v["wall_heat_abs"] = rel(*(float(np.abs(wall_bins(x)).sum()) for x in (a, b)))
        d = [x["rows"]["d"][-1] for x in (a, b)]
        v["recession_depth"] = sc.ratio(float((A * np.abs(d[0] - d[1])).sum()), float((A * np.abs(d[1])).sum()))
    rep["runs"] = [d.name for d in dirs]
    return v, rep


def gate(it, v):
    for k, x in v.items():
        it.below(k, x, LIMITS[k])
    return [k for k, x in v.items() if LIMITS[k] / sc.MARGIN <= x < LIMITS[k]]


def cmd_e1(d, shape=sc.SHAPE, horizons=HORIZONS, **_):
    it = sc.Items(d.name)
    c = it.form("run folder", member, d, it, shape, horizons)
    return it, detail(c), verdict([c], "PASS" if it.passed and c and c.get("complete") else "FAIL")


def cmd_e1_pair(a, b, finer=None, shape=sc.SHAPE, horizons=HORIZONS, **_):
    """E1a against E1b as reference; with --finer also E1b against E1c."""
    it, runs, modes = sc.Items(), [a, b] + ([finer] if finer else []), list(DT)
    cs = []
    for d, mode in zip(runs, modes):
        it.label = d.name
        cs.append(it.form("run folder", member, d, it, shape, horizons))
        it.add("member", cs[-1] is not None and cs[-1]["man"]["mode"] == mode, note=f"expected {mode}")
    res, pending = {d.name: detail(c) for d, c in zip(runs, cs)}, []
    it.label = "pair"
    if all(c and c.get("complete") for c in cs):
        mans = [c["man"] for c in cs]
        it.form("same setup", sc.same_setup, it, mans)
        it.add("same sources", all(m["sha256"] == mans[0]["sha256"] and m["case_sha256"] == mans[0]["case_sha256"] for m in mans))
        for k in range(len(cs) - 1):
            it.label = f"{modes[k]}/{modes[k + 1]}"
            got = it.form("comparison", compare, cs[k], cs[k + 1], runs[k:k + 2])
            if got:
                late = gate(it, got[0])
                pending = late if k == 0 else pending
                res["comparison" if k == 0 else "finer_comparison"] = {"gates": got[0], "report": got[1]}
    else:
        it.add("comparison", False, note="a member is not complete")
    if pending and not finer:
        it.info("refinement pending", " ".join(pending), "at or above limit / 1.5: E1c is required")
    return it, res, verdict(cs, "FAIL" if not it.passed else "REFINEMENT PENDING" if pending and not finer else "PASS")


def cmd_e1_replay(d, run, shape=sc.SHAPE, horizons=HORIZONS, **_):
    """Section 5, item 3: gas transfers recomputed from the served packets, and the measured receipts through the isolated target."""
    it = sc.Items(run.name)
    live = it.form("run folder", member, run, it, shape, horizons)
    it.label = "replay"
    c = it.form("solver side", solver_side, it, d, None, shape[0], TABLES | {"e1_served.bin"})
    res = {run.name: detail(live)}
    if not (c and live and live.get("complete")):
        it.add("comparison", False, note="replay or live run is not complete")
        return it, res, verdict([live], "FAIL")
    man, ref = c["man"], live["man"]
    it.add("replay of this run", man["mode"] == "E1replay" and all(man[k] == ref[k] for k in ("exe_sha256", "commit", "tstop_ns", "dt_ns", "procs", "sha256"))
           and all(man["inputs"][k] == ref["inputs"][k] for k in (*PINNED, "crown.txt", "pluto.ini")))
    served = [sc.sha(f) for f in (run / "run/e1_served.bin", d / "run/lip_tables/e1_served.bin")]
    it.add("served packets are the recorded ones", len(set(served)) == 1 and float(man["inputs"]["e1.txt"].get("replay", 0)) == 1, served[0][:12])
    q, p = c["w"]["q"], live["w"]["q"]
    x = {k: abs(float(q[k].sum() - p[k].sum())) / max(float(np.abs(p[k]).sum()), 1e-300) for k in RECEIPT[:11]}  # num (guard, extensive amounts)
    it.below("integrated packet totals", max(x.values()), sc.EXACT, f"largest: {max(x, key=x.get)}")
    it.info("receipts byte for byte", sc.sha(d / "run/e1_receipts.bin") == sc.sha(run / "run/e1_receipts.bin"))
    t = it.form("target replay", lambda: json.loads((d / "target_replay.json").read_text()))
    if t is not None:
        it.add("target replay exit code 0", man.get("target_replay_rc") == 0 and t.get("passed") is True, man.get("target_replay_rc"), note=str(t.get("error", ""))[-200:])  # num (text)
        for k in ("store_J", "totals"):
            it.below(f"target replay: {k}", float(t.get(k, math.inf)), sc.EXACT)
    got = it.form("comparison", compare, c, live, (d, run), False)
    if got:
        gate(it, got[0])
        res["comparison"] = {"gates": got[0], "report": got[1]}
    res["complete"] = got is not None
    return it, res, verdict([live], "PASS" if it.passed else "FAIL")
