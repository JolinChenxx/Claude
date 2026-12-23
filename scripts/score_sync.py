"""Independent scoring of the step-synchronous runs (PREREG_v0 SYNC-1, revision R1; review astra 1223-F). Reads run folders, writes nothing
into them, and shares no verdict with the launcher.

    python scripts/score_sync.py gates  G2 G1 --archive IT15     condition 2: both reproduce the archive up to 60 ns
    python scripts/score_sync.py g3     A B                      condition 3: live, 60 ns, 0.05 and 0.025 ns
    python scripts/score_sync.py member RUN                      one live run on its own (S0, S1, S2)
    python scripts/score_sync.py pair   S1 S2 [--finer S3]       refinement at 800 ns; S3 is the 0.0125 ns member
    python scripts/score_sync.py replay REPLAY S1                uncoupled replay against S1 (criterion 2)
    python scripts/score_sync.py energy RUN [RUN ...]            energy gap E_gas,in - s M - Q_target per channel
    python scripts/score_sync.py e1 | e1-pair | e1-replay ...    the energy-consistent members: scripts/score_e1.py
    options: --out score.json; --commit HASH (the commit every manifest must name)

Every item prints PASS or FAIL; "info" lines are not gated. Exit code: 0 pass, 1 fail, 3 refinement pending (no failure, but a metric of the
pair lies at or above its limit / 1.5 and the 0.0125 ns member is missing). An item that cannot be formed is a FAIL.

Conventions added to R1: the interface mass residual is the sum of the absolute Knight and phase-explosion residuals, so that opposite errors
do not cancel, and the outstanding Knight mass stays in it. Gross vapour is compared on the gas and on the target side; the larger difference
is gated. DROP_M and DROP_A0 are gated for S1 at 800 ns only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import struct
import sys
from pathlib import Path

import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from lipsim import batch, params  # noqa: E402
from lipsim.tables.build import read_bin  # noqa: E402
from lipsim.target import build as tb  # noqa: E402
from lipsim.target.model import ring_area  # noqa: E402
from lipsim.target.sync_server import COLS, MAGIC, ring_sums, to_rings  # noqa: E402

LIMITS = {"pwall_rel_l2": 0.10, "trans_rms": 0.05, "ring_impulse": 0.10, "vapour_mass": 0.10, "gas_absorbed": 0.05}  # reg: PREREG_v0 SYNC-1
LEDGER, ABSORPTION = 0.01, 0.05   # reg: PREREG_v0 SYNC-1
MARGIN = 1.5            # reg: PREREG_v0 SYNC-1 (a pass at or above limit / MARGIN asks for the third member)
WIDTH = 0.5             # reg: PREREG_v0 SYNC-1 R1 item 1, ns
SHAPE = (188, 24)       # num (radial columns of G0wr, target rings)
T_FULL, T_GATE = 800.0, 60.0   # reg: PREREG_v0 SYNC-1, ns
DT = {"S1": 0.05, "S0": 0.05, "S2": 0.025}   # reg: PREREG_v0 SYNC-1, ns
DT_FINER = 0.0125       # reg: PREREG_v0 SYNC-1, ns
T_SPLIT_NS = 30.0       # num (early/late, as scripts/p2sr_stage0.py)
R_MIN_PA = 1.0          # num (floor of the pressure norm, R1 item 2)
EXACT = 1e-9            # num (bookkeeping identities in double precision)
PRINTED = 1e-6          # num (the same against values printed with 11 digits)
EXTENSIVE = [k for k in COLS if k.endswith("_kg") or k.endswith("_J")]
CANNOT = (OSError, KeyError, ValueError, IndexError, TypeError, AssertionError, struct.error)


class Items:
    """Itemised verdict: one line per check."""

    def __init__(self, label=""):
        self.label, self.rows = label, []

    def add(self, name, ok, value=None, limit=None, note=""):
        self.rows.append({"run": self.label, "item": name, "value": value, "limit": limit, "pass": None if ok is None else bool(ok), "note": str(note)})
        return bool(ok)

    def info(self, name, value, note=""):
        self.add(name, None, value, None, note)

    def below(self, name, value, limit, note=""):
        return self.add(name, math.isfinite(value) and value < limit, float(value), limit, note)

    def form(self, name, f, *args):
        """f(*args), or a FAIL under this name if it cannot be formed."""
        try:
            return f(*args)
        except CANNOT as e:
            self.add(name, False, note=f"{type(e).__name__}: {e}")
            return None

    @property
    def passed(self):
        gated = [r for r in self.rows if r["pass"] is not None]
        return bool(gated) and all(r["pass"] for r in gated)

    def text(self):
        out = []
        for r in self.rows:
            v = f"{r['value']:.6g}" if isinstance(r["value"], float) else "" if r["value"] is None else str(r["value"])
            out.append(f"{'info' if r['pass'] is None else 'PASS' if r['pass'] else 'FAIL'}  {r['run']:10s} {r['item']:32s} {v:>14s}"
                       f"{'' if r['limit'] is None else '  < ' + format(r['limit'], 'g'):>10s}  {r['note']}".rstrip())
        return "\n".join(out)


def ratio(a, b):
    """|a| / b; a zero, negative or non-finite denominator is a failure to score."""
    if not (math.isfinite(a) and math.isfinite(b) and b > 0):
        raise ValueError(f"cannot score {a!r} / {b!r}")
    return abs(float(a)) / float(b)


def close(a, b, rel):
    return bool(abs(a - b) <= rel * max(abs(a), abs(b)))


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 22):  # num (chunk)
            h.update(b)
    return h.hexdigest()


def table(f):
    """A finite CSV table whose last line is complete."""
    raw = Path(f).read_bytes()
    x = np.atleast_1d(np.genfromtxt(raw.decode().splitlines(), delimiter=",", names=True))
    if not raw.endswith(b"\n") or len(x) != raw.count(b"\n") - 1 or not all(np.isfinite(x[k]).all() for k in x.dtype.names):
        raise ValueError(f"{Path(f).name}: incomplete or non-finite records")
    return x


def par(ini, key):
    m = re.findall(rf"(?m)^{key}\s+(\S+)", ini)
    if len(m) != 1:
        raise ValueError(f"pluto.ini: {len(m)} entries of {key}")
    return float(m[0])


def grid_edges(ini):
    """Radial segments of pluto.ini: types, cumulative cell counts and the edges there, m."""
    p = re.search(r"(?m)^X1-grid\s+(.*)$", ini)[1].split()
    n = np.concatenate([[0], np.cumsum([int(x) for x in p[2::3]])])
    return p[3::3], n, np.array([float(p[1])] + [float(x) for x in p[4::3]]) * 1e-6  # math (um -> m)


def read_bins(f):
    """gasbins.bin -> width, rc [m], header (index, t0, t1, cover [ns], steps), trans, p [Pa] (bin, column)."""
    b = np.fromfile(f)
    nc = int(b[0])
    v = b[2 + nc:].reshape(-1, 5 + 2 * nc)
    return b[1], b[2:2 + nc], v[:, :5], v[:, 5:5 + nc], v[:, 5 + nc:]


def bins_guard(it, run, ini, tstop, ncol):
    """Column axis against pluto.ini, and exact 0.5 ns bins from zero to tstop."""
    B = it.form("bins readable", read_bins, run / "gasbins.bin")
    if B is None:
        return None
    width, rc, h, y, p = B
    kinds, n, seg = grid_edges(ini)
    e = np.zeros(len(rc) + 1)
    for k, c in enumerate(rc):   # each centre is the middle of its cell
        e[k + 1] = 2 * c - e[k]
    ok = len(rc) == n[-1] and bool(np.all(np.diff(e) > 0)) and np.allclose(e[n], seg, rtol=0, atol=1e-6 * np.diff(e).min())  # num (of the finest cell)
    for kind, i, j in zip(kinds, n[:-1], n[1:]) if ok else ():   # u: equal cells, s: constant ratio (a shifted axis makes the widths alternate)
        q = np.diff(e[i:j + 1])
        q = q[1:] / q[:-1]
        ok = ok and kind in "us" and np.allclose(q, 1 if kind == "u" else q.mean(), rtol=1e-6, atol=0)  # num
    it.add("column axis = pluto.ini", ok, len(rc))
    if ncol:
        it.add("column count", len(rc) == ncol, len(rc), note=f"expected {ncol}")
    nb = round(tstop / WIDTH)
    k = np.arange(len(h))
    it.add("bin width 0.5 ns", width == WIDTH, float(width))
    it.add("bin count", len(h) == nb and close(nb * WIDTH, tstop, EXACT), len(h), note=f"expected {nb}")
    it.add("bin edges exact", bool(np.array_equal(h[:, 0], k) and np.array_equal(h[:, 1], k * WIDTH) and np.array_equal(h[:-1, 2], h[1:, 1]) and
                                   len(h) and close(h[-1, 2], tstop, EXACT)))
    it.add("bins fully covered", bool(np.all(np.abs(h[:, 3] - WIDTH) < 1e-8 * WIDTH) and np.all(h[:, 4] >= 1) and np.all(h[:, 4] % 1 == 0)))  # num
    it.add("bin fields physical", bool(np.isfinite(y).all() and np.isfinite(p).all() and np.all(y >= 0) and np.all(y <= 1 + 1e-12) and np.all(p > 0)))  # num
    return B


def gas_guard(it, out, tstop, ncol, tables):
    """What the solver side of any run must show: manifest, inputs, budget, parcels, bins."""
    run = out / "run"
    man = json.loads((out / "run_manifest.json").read_text())
    ini = (run / "pluto.ini").read_text()
    c = {"man": man, "ini": ini, "tstop": par(ini, "tstop")}
    it.add("solver exit code 0", man.get("pluto_rc") == 0, man.get("pluto_rc"))
    it.add("end time", c["tstop"] == man["tstop_ns"] and (tstop is None or c["tstop"] == tstop), c["tstop"], note="" if tstop is None else f"expected {tstop:g}")
    it.add("started from zero", not any("restart" in str(x) for x in man["pluto_command"]))
    have = {f.name for f in (run / "lip_tables").iterdir()}
    it.add("lip_tables complete", have == tables, note=" ".join(sorted(have ^ tables)))
    bad = [k for k, v in man["inputs"].items() if isinstance(v, str) and k not in ("replay_npz",)
           and sha(run / k if k == "pluto.ini" else run / "lip_tables" / k) != v]
    it.add("input hashes = manifest", not bad and {"pluto.ini", "eos.bin", "opt.bin", "crown.txt"} <= set(man["inputs"]), note=" ".join(bad))
    it.add("crown is zero", bool(np.all(np.loadtxt(run / "lip_tables/crown.txt", ndmin=2)[:, 1:] == 0)))
    b = c["bud"] = it.form("budget complete and finite", table, run / "budget.csv")
    if b is not None:
        it.add("budget from 0 to end time", bool(b["t_ns"][0] == 0 and np.all(np.diff(b["t_ns"]) > 0) and close(b["t_ns"][-1], c["tstop"], PRINTED)), float(b["t_ns"][-1]))
        c["parcel_kg"] = it.form("droplets.csv", parcels, it, run, ini, b)
    c["bins"] = it.form("bins", bins_guard, it, run, ini, c["tstop"], ncol)
    return c


def parcels(it, run, ini, bud):
    """Evaporated parcel mass, kg. The file is required whenever parcels are enabled; its absence never means zero."""
    if par(ini, "DROP_A0") == 0:
        if par(ini, "DROP_M") > 0:
            raise ValueError("DROP_M without parcels: droplet vapour is not separable")
        return 0.0
    d = table(run / "droplets.csv")
    it.add("droplets.csv agrees with budget", bool(len(d) == len(bud) and np.array_equal(d["t_ns"], bud["t_ns"]) and
           np.allclose(d["M_launched"] - d["M_evaporated"], bud["M_drop_airborne"], rtol=PRINTED, atol=1e-30) and np.all(np.diff(d["M_evaporated"]) >= 0)), len(d))  # num
    return float(d["M_evaporated"][-1])


def parcel_energy(run, ini):
    """Energy per kg that a parcel's vapour brings into the gas: drop_einj() of lip_glue.c (log-interpolated e at Y = 1, minus L_v)."""
    T, Tb, Lv = (par(ini, k) for k in ("DROP_TCAP", "COND_TB", "DROP_LV"))
    kB, m = 1.380649e-23, 63.546 * 1.66053906660e-27  # reg: k_B, A_Cu, amu (as lip_glue.c)
    rho = par(ini, "P_AMB") * math.exp(m * Lv / kB * (1 / Tb - 1 / T)) * m / (kB * T)
    ax, f = read_bin(run / "lip_tables/eos.bin")
    lr, lT, Y = ax["log10_rho"], ax["log10_T"], ax["Y_cu"]
    if Y[-1] != 1:
        raise ValueError("eos.bin does not reach Y = 1")
    at_T = [np.interp(math.log10(T), lT, x) for x in np.log10(f["e"][:, :, -1])]
    return 10 ** float(np.interp(math.log10(rho), lr, at_T)) - Lv


def journal(f):
    """(side, message) records of sync_journal.bin; a cut record is an error."""
    with open(f, "rb") as fp:
        while head := fp.read(5):  # num (side, length)
            n = struct.unpack("<I", head[1:])[0] if len(head) == 5 else -1  # num
            b = fp.read(max(n, 0))
            if len(b) != n or head[:1] not in b"CS" or b[:8] != MAGIC:  # num
                raise ValueError("journal: damaged or cut record")
            yield head[:1], b[8:]  # num


def served(f, each=None):
    """Server side of a journal, the same in both protocol versions: axes, field names and every served row. each(b): client messages."""
    out, rows, rep = {}, [], 0
    for side, b in journal(f):
        if side == b"C":
            if each:
                each(b)
            continue
        status, n, nr, nf = struct.unpack("<4i", b[:16])  # num
        if status != 0:
            raise ValueError(f"journal: server reported an error at row {n}")
        b, rep = b[16:], rep + 1  # num
        if not out:   # hello: block pressure, times, radii, names, row 0
            v = np.frombuffer(b[8:8 * (1 + n + nr)], "<f8")  # num
            k = 8 * (1 + n + nr)  # num
            out = {"rows": n, "t": v[:n], "r": v[n:], "names": [b[k + 16 * i:k + 16 * (i + 1)].rstrip(b"\0").decode() for i in range(nf)]}  # num
            b, n = b[k + 16 * nf:], 0  # num
        elif not b:
            out["final_reply"] = n
            continue
        if n != len(rows):
            raise ValueError(f"journal: row {n} served after row {len(rows) - 1}")
        v = np.frombuffer(b, "<f8")
        rows.append((v[:2], v[2:].reshape(nf, nr)))
    if not rows:
        raise ValueError("journal: nothing served")
    return {**out, "geo": np.array([x[0] for x in rows]), "fields": np.array([x[1] for x in rows]), "replies": rep}


def exchange(it, out, c, src, rings, led, meta):
    """Rebuild the target's bookkeeping from the raw journal: intervals, ring masses including FINAL, settlement, totals, served rows."""
    y, r, t = meta["sync"], src["r"], src["t"]
    A, nt = ring_area(r), len(t) - 1
    P = np.vstack([np.zeros(len(r)), np.cumsum(src["mdot_bp"][1:] * (A * y_dt(y)), axis=0)])   # predicted cumulative debit, kg
    rc, bins = c["bins"][1], c["bins"]
    G, C, done = np.zeros(len(r)), np.zeros(len(r)), 0.0
    tot, beyond, area, seen, bad = dict.fromkeys(EXTENSIVE, 0.0), 0.0, None, [], {}
    pint, delta_err = np.zeros((2, len(rc))), 0.0

    def flag(what, n):
        bad.setdefault(what, n)

    def client(b):
        nonlocal done, area, beyond, delta_err
        kind = struct.unpack("<i", b[:4])[0]  # num
        if kind == 0:
            rows, flags, dt = struct.unpack("<2id", b[4:20])  # num
            if rows != nt + 1 or not close(dt, y_dt(y), 1e-12) or flags != int(y["wall_heat"]) + 2 * int(y["knight_settle"]):  # num
                flag("hello", 0)
            return
        n, nc, steps, held, *tt = struct.unpack("<4i3d", b[4:44])  # num
        v = np.frombuffer(b[44:], "<f8").reshape(1 + len(COLS), nc)  # num
        f = dict(zip(COLS, v[1:]))
        k = len(seen)
        seen.append((kind, n, steps, held))
        if (kind, n) != ((1, k + 1) if k < nt else (2, nt)) or k > nt:
            flag("request order", n)
        if nc != len(rc) or not np.allclose(v[0], rc, rtol=1e-12, atol=0):  # num
            raise ValueError(f"row {n}: columns differ from the gas bins")
        half = f["area"] / (4 * np.pi * v[0])  # math
        if not np.allclose(v[0][:-1] + half[:-1], v[0][1:] - half[1:], rtol=EXACT, atol=0) or (area is not None and not np.array_equal(area, f["area"])):
            flag("columns owned once", n)
        area = f["area"]
        first = k == 0
        if tt[0] != t[n] or (tt[2] if held else tt[1]) != done or (steps > 0) != (tt[2] > tt[1]) or (steps == 0) != (first or held == 1) \
                or (kind == 1 and tt[2] > t[n - 1] * (1 + EXACT)) or (kind == 2 and not close(tt[2], t[-1], EXACT)):
            flag("intervals contiguous", n)
        if steps == 0 and any(np.any(f[x] != 0) for x in EXTENSIVE):
            flag("empty intervals carry nothing", n)
        if not np.isfinite(v).all() or np.any(f["trans"] < 0) or np.any(f["trans"] > 1 + EXACT) or np.any(f["pwall"] < 0) \
                or any(np.any(f[x] < 0) for x in ("knight_kg", "pe_kg", "cond_kg")):
            flag("messages physical", n)
        done = tt[2]
        if steps:
            pint[:] += v[1:3] * (tt[2] - tt[1]) * 1e9  # math (s -> ns); trans and pwall
        for x in EXTENSIVE:
            tot[x] += float(f[x].sum())
        g = ring_sums(r, v[0], f["area"], f["knight_kg"])
        G[:] += g
        beyond += float(f["knight_kg"].sum() - g.sum())
        if kind == 1:
            if steps or held:
                used = to_rings(r, v[0], f["trans"], 1.0), to_rings(r, v[0], f["pwall"], 0.0)
                if not (np.allclose(used[0], src["trans_used"][n], rtol=1e-12) and np.allclose(used[1], src["pwall_used"][n], rtol=1e-12)):  # num
                    flag("feedback used = feedback sent", n)
            m = min(int(np.searchsorted(t, tt[2], side="right")) - 1, n - 1)
            Pu = P[m] if m == n - 1 else P[m] + (tt[2] - t[m]) / (t[m + 1] - t[m]) * (P[m + 1] - P[m])
            due = G - Pu - C if y["knight_settle"] else np.zeros(len(r))
            delta_err = max(delta_err, float(np.abs(due - rings["settled_kg"][n]).max()))
            C[:] += rings["settled_kg"][n]

    s = served(out / "source/sync_journal.bin", client)
    for what in ("hello", "request order", "columns owned once", "intervals contiguous", "empty intervals carry nothing", "messages physical", "feedback used = feedback sent"):
        it.add(f"journal: {what}", what not in bad, note=f"first at row {bad[what]}" if what in bad else "")
    it.add("journal: advances and one FINAL", len(seen) == nt + 1 and [k for k, *_ in seen].count(2) == 1 and s.get("final_reply") == nt and s["replies"] == nt + 2, len(seen))
    keys = s["names"]
    it.add("journal: served rows = source", bool(s["rows"] == nt + 1 and np.array_equal(s["t"], t) and np.array_equal(s["r"], r) and len(s["fields"]) == nt + 1 and
           all(np.array_equal(s["fields"][:, i], src[k]) for i, k in enumerate(keys)) and
           np.array_equal(s["geo"], np.column_stack([rings["D"], rings["R"]]))))
    x = np.array([(n, a, h) for _, n, a, h in seen])
    it.add("journal: steps = sync_ledger.csv", bool(len(led) == len(x) and np.array_equal(x, np.column_stack([led["row"], led["steps"], led["held"]]))), int(x[:, 1].sum()))
    nb = len(bins[2])
    it.add("journal: steps = gas bins", bool(x[:, 1].sum() <= bins[2][:, 4].sum() <= x[:, 1].sum() + nb), int(bins[2][:, 4].sum()))
    w = (bins[2][:, 2] - bins[2][:, 1])[:, None]
    own = np.stack([(bins[3] * w).sum(axis=0), (bins[4] * w).sum(axis=0)])
    it.below("journal: time integrals = gas bins", float((np.abs(own - pint).max(axis=1) / np.abs(own).max(axis=1)).max()), 1e-8)  # num
    it.add("journal: totals = source_meta.json", all(close(tot[a], y["totals"][b], EXACT) for a, b in TOTALS.items()))
    it.add("journal: totals = sync_ledger.csv", all(close(tot[a], float(led[b].sum()), 1e-8) for a, b in TOTALS.items()))  # num (ten digits)
    # Knight identity per ring, FINAL included; nothing is subtracted from the mass ledger
    size = max(float(G.sum()), 1e-300)  # num
    out_kg = G - P[-1] - C
    it.below("ring identity G = P + C + out", float(np.abs(out_kg - rings["outstanding_kg"]).max()) / size, EXACT, "largest ring, of the gas transfer")
    it.below("settlement = G(u) - P(u) - C", delta_err / size, EXACT, "largest row and ring")
    it.add("beyond the last ring", close(beyond, y["totals"]["knight_beyond_kg"], PRINTED) or abs(beyond) < EXACT * size, beyond)
    it.info("Knight outstanding, signed kg", float(out_kg.sum()))
    it.info("Knight outstanding, absolute kg", float(np.abs(out_kg).sum()))
    per = rings["settled_kg"] / A
    it.info("settlement per area, min/max kg/m2", f"{per.min():.3e}/{per.max():.3e}")
    sg = [q[q != 0] for q in np.sign(per).T]
    it.info("settlement sign changes, worst ring", int(max(np.count_nonzero(np.diff(q)) for q in sg)))
    return {"tot": tot, "beyond": beyond, "P": P[-1], "C": C, "outstanding": out_kg, "G": G}


TOTALS = {"knight_kg": "gas_knight_kg", "pe_kg": "gas_pe_kg", "knight_J": "gas_knight_J", "pe_J": "gas_pe_J", "wall_J": "gas_to_wall_J",
          "cond_kg": "cond_kg", "cond_J": "cond_J"}


def y_dt(y):
    return y["dt_ns"] * 1e-9  # math (ns -> s)


def source_guard(it, out, c, nring):
    """The target side of a live run: record, axes, tables, journal."""
    d, man = out / "source", c["man"]
    meta = json.loads((d / "source_meta.json").read_text())
    y = meta["sync"]
    dt = man["dt_ns"] or DT["S1"]
    nt = round(c["tstop"] / dt)
    keys = dict(x.split() for x in (out / "run/lip_tables/sync.txt").read_text().splitlines())
    it.add("server exit code 0", man.get("server_rc") == 0, man.get("server_rc"))
    it.add("server complete", y["complete"] is True and y["final"] is True and y["ended"] == "client closed" and y["replay"] is None, note=y["ended"])
    it.add("advances", y["rows"] == y["rows_total"] == nt == int(keys["rows"]) - 1, y["rows"], note=f"expected {nt}")
    it.add("interval and options agree", y["dt_ns"] == dt and close(float(keys["dt_s"]), y_dt(y), 1e-12) and all(  # num
        bool(y[k]) == bool(man[k]) == (float(keys.get(k, 0)) != 0) for k in ("wall_heat", "knight_settle")) and float(keys.get("crater_table", 0)) == 0, y["dt_ns"])
    with np.load(d / "target_source.npz") as z:
        src = {k: z[k] for k in z.files}
    with np.load(d / "sync_rings.npz") as z:
        rings = {k: z[k] for k in z.files}
    t, r = src["t"], src["r"]
    name = Path(man["case"].replace("\\", "/"))
    case = name if name.exists() else REPO / "configs/cases" / name.name
    cfg = params.resolve(yaml.safe_load(case.read_text(encoding="utf-8")))
    it.add("case", cfg["name"] == meta["case"], note=meta["case"])
    want = tb.setup(cfg)[1]
    it.add("ring axis = case", r.shape == want.shape and np.allclose(r, want, rtol=1e-12, atol=0), len(r))  # num
    if nring:
        it.add("ring count", len(r) == nring, len(r), note=f"expected {nring}")
    it.add("time axis", len(t) == nt + 1 and np.allclose(t, np.arange(nt + 1) * y_dt(y), rtol=1e-12, atol=0))  # num
    it.add("source fields finite", all(v.shape in ((len(t),), (len(r),), (len(t), len(r))) and np.isfinite(v).all() for v in src.values()))
    it.add("row 0 is zero", all(np.all(v[0] == 0) for k, v in src.items() if k not in ("t", "r", "trans_used")) and np.all(src["trans_used"][0] == 1))
    ax, f = read_bin(d / "target_source.bin")
    it.add("target_source.bin = npz", sha(d / "target_source.bin") == meta["bin_sha256"] and np.array_equal(ax["t"], t) and np.array_equal(ax["r"], r)
           and all(np.array_equal(f[k], src[k]) for k in f))
    kn = np.fromfile(d / "crater_knots.bin")
    it.add("rings and crater knots agree", np.array_equal(rings["t"], t) and np.array_equal(rings["r"], r) and
           np.array_equal(kn, np.concatenate([[len(t)], t, rings["D"], rings["R"]])) and bool(np.all(np.diff(rings["D"]) >= 0)))
    led = table(d / "sync_ledger.csv")
    c.update(meta=meta, src=src, rings=rings, led=led, cfg=cfg)
    c["ex"] = it.form("journal", exchange, it, out, c, src, rings, led, meta)
    return c


def ledger_items(it, out, c):
    """Closed-endpoint ledgers. Residuals are never reduced by the outstanding mass or by the reference-energy terms."""
    b, a, E, x, A = c["bud"][-1], c["bud"][0], c["meta"]["budget_J"], c["ex"], ring_area(c["src"]["r"])
    B = {k: float(b[k]) for k in b.dtype.names}
    T, parcel, ini = x["tot"], c["parcel_kg"], c["ini"]
    gross_gas, gross = T["knight_kg"] + T["pe_kg"], E["mass"]
    # what the coupling booked against PLUTO's own totals
    launched = B["M_drop_airborne"] > 0 or parcel > 0
    lim = LEDGER if launched else PRINTED   # the last bit of a vanishing parcel is booked in the gas but not in droplets.csv
    it.below("gas: phase explosion mass", ratio(T["pe_kg"] - B["M_pe"], gross_gas), PRINTED)
    it.below("gas: condensed mass", ratio(T["cond_kg"] - B["M_recondensed"], gross_gas), PRINTED)
    it.below("gas: Knight + PE mass", ratio(gross_gas - (B["M_src"] + B["M_recondensed"] - parcel), gross_gas), lim, "= M_src + M_recondensed - parcel mass")
    pJ = parcel * parcel_energy(out / "run", ini) if launched else 0.0
    booked = T["knight_J"] + T["pe_J"] - T["cond_J"] + pJ
    it.below("gas: Knight + PE energy", ratio(booked - B["E_src"], abs(T["knight_J"]) + abs(T["pe_J"]) + T["cond_J"] + abs(pJ)), lim, f"= E_src + condensed - parcels ({pJ:.4e} J)")
    it.below("gas: wall heat", ratio(T["wall_J"] - B["E_wall"], B["E_gas_abs"]), PRINTED)
    # interface, by channel
    tpe, tk = float((c["src"]["Mpe_cum"][-1] * A).sum()), float((c["src"]["Kpe_cum"][-1] * A).sum())
    dk = T["knight_kg"] - float((x["P"] + x["C"]).sum())
    dp = B["M_pe"] + B["M_pe_capped"] + B["M_pe_unplaced"] - tpe
    it.below("target: booked mass", ratio(float((x["P"] + x["C"]).sum()) + tpe - gross, gross), EXACT * 10, "P + C + PE = gross debit")  # num
    out_ = {"mass_interface": (ratio(abs(dk) + abs(dp), gross), LEDGER, f"signed: Knight {dk:.3e}, PE {dp:.3e} kg"),
            "mass_cu_gas": (ratio(B["M_Cu"] - float(a["M_Cu"]) + B["M_Cu_wall_unplaced"] - B["M_src"], B["M_src"]), LEDGER, ""),
            "mass_total_gas": (ratio(B["M_total"] - float(a["M_total"]) - (B["M_src"] + B["M_wall_refill"] - B["M_wall_unplaced"]), B["M_src"]), LEDGER, "of the net supplied mass"),
            "energy_target": (ratio(E["stored"] - (E["abs"] + E.get("gas_heat", 0.0) - E["vap_latent"] - E["pe_latent"] - E["overcap"]), E["abs"]), LEDGER, "")}
    dE = B["E_internal"] + B["E_kinetic"] - float(a["E_internal"]) - float(a["E_kinetic"])
    given = B["E_gas_abs"] + B["E_src"] - B["E_rad"] - B["E_wall"] - B["E_bd_transfer"] + B["E_wall_refill"] - B["E_wall_unplaced"]
    out_ |= {"energy_gas": (ratio(dE - given, B["E_gas_abs"] + abs(B["E_src"])), LEDGER, "an outflow would appear here"),
             "laser_split": (ratio(B["E_inc"] - B["E_gas_abs"] - B["E_targ_abs"] - B["E_esc"], B["E_inc"]), LEDGER, ""),
             "pe_mass_unplaced": (0.0 if B["M_pe_unplaced"] == 0 else ratio(B["M_pe_unplaced"], B["M_pe"]), LEDGER, "of the admitted mass"),
             "pe_ekin_unplaced": (0.0 if B["Ekin_pe_unplaced"] == 0 else ratio(B["Ekin_pe_unplaced"], B["Ekin_pe"]), LEDGER, "of the admitted energy"),
             "pe_ekin_interface": (0.0 if tk == 0 else ratio(B["Ekin_pe"] + B["Ekin_pe_capped"] + B["Ekin_pe_unplaced"] - tk, tk), LEDGER, f"admitted + capped + unplaced = sum A Kpe_cum ({tk:.5e} J)"),
             "target_absorption": (ratio(E["abs"] - B["E_targ_abs"], B["E_targ_abs"]), ABSORPTION, "")}
    out_ |= drop_items(it, c, E["mass"], c["meta"]["melt_depth_mean_m"])
    for k, (v, limit, note) in out_.items():
        it.below(k, v, limit, note)
    it.info("wall push without a free cell, J", B["E_wall_unplaced"])
    return {k: {"value": v, "limit": limit, "pass": bool(v < limit)} for k, (v, limit, _) in out_.items()}


def drop_items(it, c, mass, depth):
    """Criterion 4: droplet inputs rebuilt from this run's own target. Gated for S1 at 800 ns only."""
    used = {k: par(c["ini"], k) for k in ("DROP_M", "DROP_A0")}
    if used["DROP_M"] == 0:
        return {}
    new = {"DROP_M": dict(batch.droplet_params(c["cfg"], mass))["DROP_M"], "DROP_A0": batch.droplet_radius(c["cfg"], depth)}
    gate = c["man"]["mode"] == "S1" and c["tstop"] == T_FULL
    res = {}
    for k in used:
        d = ratio(new[k] - used[k], used[k])
        if gate:
            res[k.lower()] = (d, ABSORPTION, f"used {used[k]:.6g}, rebuilt {new[k]:.6g}")
        else:
            it.info(k.lower() + " rebuilt / used", new[k] / used[k], "gated for S1 at 800 ns only")
    return res


def switches(flag, t):
    """Times at which a per-step flag of one ring changes: the start of the first step in the new state."""
    return [float(x) for x in t[np.nonzero(np.diff(flag.astype(int)))[0]]]


def target_report(c):
    """R1 item 3, from the target's own decisions: reported, not gated. Emission and veto are different events."""
    z, src, b = c["rings"], c["src"], c["bud"]
    t, r, over, veto = z["t"] * 1e9, z["r"], z["over"] > 0, z["veto"] > 0  # math (s -> ns)
    A, dt, pe = ring_area(r), np.diff(t), src["mdot_pe"] > 0
    ret = (z["retained_J_m2"] * A).sum(axis=1)
    rings = []
    for i in range(len(r)):
        em, ve = switches(pe[:, i], t), switches(veto[:, i], t)
        avail, blocked = (float((q[1:, i] * dt).sum()) for q in (over, veto))
        rings.append({"r_m": float(r[i]), "emission_switches": len(em), "emission_switch_times_ns": em, "veto_switches": len(ve), "veto_switch_times_ns": ve,
                      "over_cap_ns": avail, "veto_ns": blocked, "veto_duty": blocked / avail if avail > 0 else None})
    hist = {"t_ns": b["t_ns"].tolist()}
    for k, col in (("Mpe_cum", "M_pe"), ("Kpe_cum", "Ekin_pe")):
        hist["target_" + k] = np.interp(b["t_ns"], t, (src[k] * A).sum(axis=1)).tolist()
        hist["gas_" + col] = b[col].tolist()
        hist["gas_" + col + "_capped_unplaced"] = (b[col + "_capped"] + b[col + "_unplaced"]).tolist()
    return {"emission_switches": sum(x["emission_switches"] for x in rings), "veto_switches": sum(x["veto_switches"] for x in rings),
            "retained_end_J": float(ret[-1]), "retained_peak_J": float(ret.max()), "rings": rings, "cumulative_history": hist}


def energy_gap(out):
    """E_gas,in - s M - Q_target for the two channels, on the target's energy scale (docs/SYNC_COUPLING.md)."""
    meta = json.loads((out / "source/source_meta.json").read_text())
    b, y, E = table(out / "run/budget.csv")[-1], meta["sync"], meta["budget_J"]
    T, s = y["totals"], y["h_shift_J_per_kg"]
    Lv = T["target_latent_J"] / (T["target_knight_kg"] + T["settled_kg"])   # what the target paid per kg of Knight mass
    rows = []
    for name, E_in, M, Q, rest in (("Knight", T["gas_knight_J"], T["gas_knight_kg"], T["target_latent_J"], T["gas_knight_kg"] - T["target_knight_kg"] - T["settled_kg"]),
                                   ("phase explosion", T["gas_pe_J"], T["gas_pe_kg"], T["target_pe_J"], -float(b["M_pe_capped"] + b["M_pe_unplaced"]))):
        gap = E_in - s * M - Q
        rows.append({"channel": name, "E_gas_in_J": E_in, "M_kg": M, "minus_s_M_J": -s * M, "Q_target_J": Q, "gap_J": gap, "gap_of_absorbed": ratio(gap, E["abs"]) * (1 if gap >= 0 else -1),
                     "gap_per_kg": gap / M if M else None, "mass_not_paired_kg": rest})
    # the reference term of the run record assumes L_v on the gas mass; with L_v on the unpaired mass it is the gap above
    k = rows[0]
    k["record_agrees"] = close(y["reference_J"]["knight"] + Lv * k["mass_not_paired_kg"], k["gap_J"], 1e-6)  # num
    rows[1]["record_agrees"] = close(y["reference_J"]["pe"], rows[1]["gap_J"], 1e-6)  # num
    return {"t_ns": float(b["t_ns"]), "s_J_per_kg": s, "absorbed_J": E["abs"], "rows": rows}


def energy_text(label, g):
    L = [f"{label}: t = {g['t_ns']:g} ns, s = {g['s_J_per_kg']:.6g} J/kg, target absorbed {g['absorbed_J']:.5e} J",
         f"  {'channel':16s}{'E_gas,in J':>13s}{'M kg':>13s}{'-s M J':>13s}{'Q_target J':>13s}{'gap J':>13s}{'of absorbed':>12s}{'MJ/kg':>8s}  unpaired kg"]
    for x in g["rows"]:
        L.append(f"  {x['channel']:16s}{x['E_gas_in_J']:13.4e}{x['M_kg']:13.4e}{x['minus_s_M_J']:13.4e}{x['Q_target_J']:13.4e}{x['gap_J']:13.4e}"
                 f"{100 * x['gap_of_absorbed']:11.2f}%{(x['gap_per_kg'] or 0) / 1e6:8.3f}  {x['mass_not_paired_kg']:.3e}{'' if x['record_agrees'] else '  (run record differs)'}")  # math (J -> MJ, %)
    L.append(f"  {'sum':16s}{'':52s}{sum(x['gap_J'] for x in g['rows']):13.4e}{100 * sum(x['gap_of_absorbed'] for x in g['rows']):11.2f}%   not gated; never subtracted from a ledger")
    return "\n".join(L)


LIVE_TABLES = {"eos.bin", "opt.bin", "crown.txt", "sync.txt", "gasbins.txt"}


def ledgers(out, tstop=None, shape=(None, None), it=None):
    """One live run on its own: guards, identities, ledgers. Also called by scripts/win/run_sync.py."""
    it = it or Items(out.name)
    c = it.form("run folder", gas_guard, it, out, tstop, shape[0], LIVE_TABLES)
    g, rep = None, {}
    if c and it.form("target record", source_guard, it, out, c, shape[1]) and c["ex"] and c["bud"] is not None and c["parcel_kg"] is not None:
        guards = it.passed
        g = it.form("ledgers", ledger_items, it, out, c)
        rep = it.form("target report", target_report, c) or {}
        rep["energy_gap"] = it.form("energy gap", energy_gap, out)
        rep["outstanding_ring_kg"] = c["ex"]["outstanding"].tolist()
        rep["knight_beyond_last_ring_kg"] = c["ex"]["beyond"]
    else:
        guards = False
    return {"structure": {"pass": guards}, "ledgers": g or {}, "report": rep, "items": it.rows, "pass": it.passed}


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


def gas_vapour(out, c=None):
    """Gross vapour given to the gas, kg: Knight plus admitted phase explosion."""
    it = Items()
    b, ini = table(out / "run/budget.csv"), (out / "run/pluto.ini").read_text()
    return float(b["M_src"][-1] + b["M_recondensed"][-1]) - parcels(it, out / "run", ini, b)


def compare(a, b, shape=(None, None), it=None):
    """Run a against the reference b on the bins and rings of R1. Also called by run_sync.py for a replay against its live run."""
    it = it or Items(f"{a.name}/{b.name}")
    n0 = len(it.rows)
    ini = [(d / "run/pluto.ini").read_text() for d in (a, b)]
    it.add("same end time", par(ini[0], "tstop") == par(ini[1], "tstop"))
    A, B = (bins_guard(it, d / "run", x, par(x, "tstop"), shape[0]) for d, x in zip((a, b), ini))
    if A is None or B is None or not all(x.shape == y.shape for x, y in zip(A[1:], B[1:])):
        raise ValueError("the two runs have no common columns and bins")
    it.add("same columns", bool(np.allclose(A[1], B[1], rtol=1e-12, atol=0)))  # num
    r = [np.load(d / "source/target_source.npz")["r"] for d in (a, b) if (d / "source").exists()]
    if not r or not all(np.array_equal(x, r[-1]) for x in r) or (shape[1] and len(r[-1]) != shape[1]):
        raise ValueError("ring radii missing, different or of the wrong number")
    r = r[-1]
    on = [[np.stack([to_rings(r, X[1], row, fill) for row in X[k]]) for k, fill in ((3, 1.0), (4, 0.0))] for X in (A, B)]
    t0, t1 = B[2][:, 1], B[2][:, 2]
    v, rep = norms(t0, t1, r, *on[0], *on[1])
    end = [table(d / "run/budget.csv")[-1] for d in (a, b)]
    it.add("budgets end together", all(close(float(x["t_ns"]), par(i, "tstop"), PRINTED) for x, i in zip(end, ini)))
    mass = [gas_vapour(d) for d in (a, b)]
    vap = {"gas": ratio(mass[0] - mass[1], mass[1])}
    rep["gas_vapour_kg"] = mass
    if all((d / "source").exists() for d in (a, b)):   # both coupled: the target's own mass too
        tm = [json.loads((d / "source/source_meta.json").read_text())["budget_J"]["mass"] for d in (a, b)]
        rep["target_vapour_kg"], vap["target"] = tm, ratio(tm[0] - tm[1], tm[1])
        edges = np.append(t0, t1[-1])
        rep["fields_used_by_target"] = norms(t0, t1, r, *lagged(a / "source", edges), *lagged(b / "source", edges))[0]
    v["vapour_mass"] = max(vap.values())
    v["gas_absorbed"] = ratio(float(end[0]["E_gas_abs"] - end[1]["E_gas_abs"]), float(end[1]["E_gas_abs"]))
    rep["vapour_mass_by_side"] = vap
    gates = {k: {"value": v[k], "limit": LIMITS[k], "pass": bool(v[k] < LIMITS[k])} for k in LIMITS}
    guards = all(x["pass"] is not False for x in it.rows[n0:])
    return {"gates": gates, "report": rep, "items": it.rows, "pass": guards and all(g["pass"] for g in gates.values()),
            "third_member": [k for k, g in gates.items() if g["pass"] and g["value"] >= g["limit"] / MARGIN]}


def gate_items(it, res, gated=True):
    for k, g in res["gates"].items():
        note = ""
        if k == "vapour_mass":
            note = "larger of " + ", ".join(f"{a} {x:.4g}" for a, x in res["report"]["vapour_mass_by_side"].items())
        if gated:
            it.below(k, g["value"], g["limit"], note)
        else:
            it.info(k, g["value"], note)
    for k, x in res["report"].get("fields_used_by_target", {}).items():
        it.info(k + ", lagged as used", x)
    e, l = res["report"]["impulse_early_N_s"], res["report"]["impulse_late_N_s"]
    it.info("impulse before 30 ns, N s", f"{e[0]:.4e}/{e[1]:.4e}")
    it.info("impulse after 30 ns, N s", f"{l[0]:.4e}/{l[1]:.4e}")


def same_setup(it, mans):
    """Members of one comparison: one executable, one commit, one set of inputs."""
    for k in ("exe_sha256", "commit", "conduction_fix", "wall_heat", "knight_settle", "tstop_ns", "archived_ini_sha256"):
        it.add(f"same {k}", all(k in m and m[k] == mans[0][k] for m in mans) and mans[0][k] not in (None, ""), str(mans[0].get(k))[:14])
    it.add("same tables and pluto.ini", all(m["inputs"].get(k) == mans[0]["inputs"][k] for m in mans for k in ("eos.bin", "opt.bin", "crown.txt", "pluto.ini")))


def identity(it, d, dt=None, modes=None, fixed=True):
    """What the manifest must say about a member."""
    m = json.loads((d / "run_manifest.json").read_text())
    got = m["dt_ns"] or DT["S1"]
    it.add("mode", modes is None or m["mode"] in modes, m["mode"])
    if m["mode"] in DT:
        it.add("registered interval", got == DT[m["mode"]], got)
    if dt:
        it.add("interval", got == dt, got, note=f"expected {dt:g}")
    it.add("build with conduction fix", m["conduction_fix"] is fixed, m["conduction_fix"])
    it.add("knight_settle 1, wall_heat 0", m["knight_settle"] is True and m["wall_heat"] is False)
    return m


def cmd_member(d, shape=SHAPE, tstop=None, **_):
    it = Items(d.name)
    m = it.form("manifest", lambda: json.loads((d / "run_manifest.json").read_text())) or {}
    it.form("manifest entries", identity, it, d, None, None, m.get("mode") != "S0")
    res = ledgers(d, tstop or (T_FULL if m.get("mode") in DT else None), shape, it)
    return it, {"member": res}, "PASS" if it.passed else "FAIL"


def cmd_g3(a, b, shape=SHAPE, tstop=T_GATE, **_):
    """Condition 3: ledger readiness of the live coupling at both intervals; the refinement metrics are shown, not gated."""
    it, mans, res = Items(), [], {}
    for d, dt in ((a, DT["S1"]), (b, DT["S2"])):
        it.label = d.name
        mans.append(it.form("manifest entries", identity, it, d, dt, ("live",)))
        res[d.name] = ledgers(d, tstop, shape, it)
    it.label = "pair"
    if all(mans):
        it.form("same setup", same_setup, it, mans)
    r = it.form("paired diagnostics", compare, a, b, shape)
    if r:
        gate_items(it, r, gated=False)
    return it, res | {"comparison": r}, "PASS" if it.passed else "FAIL"


def cmd_pair(a, b, finer=None, shape=SHAPE, tstop=T_FULL, **_):
    """S1 against S2, each on its own first. A metric at or above limit / 1.5 withholds the pass until S2 has passed against the 0.0125 ns member."""
    it, mans, res = Items(), [], {}
    for d, dt, modes in ((a, DT["S1"], ("S1",)), (b, DT["S2"], ("S2",))) + (((finer, DT_FINER, ("live",)),) if finer else ()):
        it.label = d.name
        mans.append(it.form("manifest entries", identity, it, d, dt, modes))
        res[d.name] = ledgers(d, tstop, shape, it)
    it.label = "pair"
    if all(mans):
        it.form("same setup", same_setup, it, mans)
    r = it.form("comparison", compare, a, b, shape)
    pending = []
    if r:
        it.add("bins and axes agree", all(x["pass"] is not False for x in r["items"]))
        gate_items(it, r)
        pending = r["third_member"]
    if finer:
        it.label = "finer"
        f = res["finer_comparison"] = it.form("comparison", compare, b, finer, shape)
        if f:
            it.add("bins and axes agree", all(x["pass"] is not False for x in f["items"]))
            gate_items(it, f)
    elif pending:
        it.info("refinement pending", " ".join(pending), "at or above limit / 1.5: a 0.0125 ns member is required")
    return it, res | {"comparison": r}, "FAIL" if not it.passed else "REFINEMENT PENDING" if pending and not finer else "PASS"


def cmd_replay(d, s1, shape=SHAPE, tstop=T_FULL, **_):
    """Criterion 2: the recorded source and crater knots of S1 without coupling. No refinement trigger here."""
    it = Items(d.name)
    c = it.form("run folder", gas_guard, it, d, tstop, shape[0], LIVE_TABLES - {"sync.txt"} | {"target_source.bin", "crater_knots.bin"})
    it.label = s1.name
    m = it.form("manifest entries", identity, it, s1, DT["S1"], ("S1",))
    res = ledgers(s1, tstop, shape, it)
    it.label = "replay"
    if c and m:
        it.add("replay of this run", c["man"]["mode"] == "replay" and all(c["man"].get(k) == m[k] for k in ("exe_sha256", "commit", "tstop_ns")))
        it.add("source and knots are the recorded ones", all(sha(d / "run/lip_tables" / k) == sha(s1 / "source" / k) for k in ("target_source.bin", "crater_knots.bin")))
        it.add("same tables and pluto.ini", all(c["man"]["inputs"].get(k) == m["inputs"][k] for k in ("eos.bin", "opt.bin", "crown.txt", "pluto.ini")))
    r = it.form("comparison", compare, d, s1, shape)
    if r:
        it.add("bins and axes agree", all(x["pass"] is not False for x in r["items"]))
        gate_items(it, r)
    return it, {s1.name: res, "comparison": r}, "PASS" if it.passed else "FAIL"


def archive_prefix(it, d, archive, tstop):
    """Header and every archived record before tstop byte for byte, then exactly one complete finite terminal record at tstop."""
    a, b = ((x / "budget.csv").read_bytes().splitlines(True) for x in (d / "run", archive))
    when = lambda x: float(x.split(b",")[0])  # noqa: E731
    need = sum(when(x) < tstop * (1 - EXACT) for x in b[1:])
    same = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y or k > need), min(len(a), len(b)))
    it.add("header and archived records", need > 1 and same >= need + 1, min(same, need + 1) - 1, note=f"{need} required, last at {when(b[need]):g} ns")
    tail = a[need + 1:]
    v = np.array([float(x) for x in tail[0].split(b",")]) if len(tail) == 1 else np.array([np.nan])
    it.add("one terminal record", len(tail) == 1 and tail[0].endswith(b"\n") and len(v) == a[0].count(b",") + 1 and bool(np.isfinite(v).all()) and close(v[0], tstop, PRINTED), len(tail))


def gate_folder(it, d, archive, tstop, g1):
    run, man = d / "run", json.loads((d / "run_manifest.json").read_text())
    it.add("mode", man["mode"] == ("G1" if g1 else "G2"), man["mode"])
    it.add("solver exit code 0", man.get("pluto_rc") == 0, man.get("pluto_rc"))
    it.add("build without conduction fix", man["conduction_fix"] is False, man["conduction_fix"])
    it.info("commit / executable", f"{man.get('commit', '')[:8]}/{man['exe_sha256'][:12]}")
    ini, old = ((x / "pluto.ini").read_text() for x in (run, archive))
    it.add("pluto.ini = archive but tstop", par(ini, "tstop") == tstop and re.sub(r"(?m)^(tstop\s+)\S+", r"\1", ini) == re.sub(r"(?m)^(tstop\s+)\S+", r"\1", old))
    names = {"eos.bin", "opt.bin", "crown.txt", "crater.txt", "sync.txt" if g1 else "target_source.bin"}
    have = {f.name for f in (run / "lip_tables").iterdir()}
    it.add("switches off, tables complete", have == names, note=" ".join(sorted(have ^ names)))
    bad = [k for k in sorted(names - {"sync.txt"}) if sha(run / "lip_tables" / k) != sha(archive / "lip_tables" / k)]
    it.add("tables = archive", not bad, note=" ".join(bad))
    it.form("budget", archive_prefix, it, d, archive, tstop)
    if g1:
        it.form("replay", replay_items, it, d, archive, tstop, man)
    return man


def replay_items(it, d, archive, tstop, man):
    """G1: axes, row zero and every served field against the archive, from the raw journal and from the server's own output."""
    keys = dict(x.split() for x in (d / "run/lip_tables/sync.txt").read_text().splitlines())
    it.add("settlement and heat return off", all(float(keys.get(k, 0)) == 0 for k in ("knight_settle", "wall_heat")) and float(keys["crater_table"]) == 1)
    y = json.loads((d / "source/source_meta.json").read_text())["sync"]
    t_arch = par((archive / "pluto.ini").read_text(), "tstop")
    n, short = round(tstop / y["dt_ns"]), tstop < t_arch
    it.add("advances", y["rows"] in (n, n + 1) if short else y["rows"] == n, y["rows"], note=f"expected {n}" + (" or one more" if short else ""))
    it.add("server ended as expected", y["ended"] == "client closed" and y["complete"] is (not short) and man.get("server_rc") == int(short), man.get("server_rc"), note=y["ended"])
    it.add("server reports no difference", y["replay_max_abs_diff"] == 0 and y.get("replay_fields_differing", 0) == 0, y["replay_max_abs_diff"])
    s = served(d / "source/sync_journal.bin")
    with np.load(archive / "source/target_source.npz") as z, np.load(d / "source/target_source.npz") as o:
        k = len(s["fields"])
        it.add("rows served", k == y["rows"] + 1, k)
        it.add("time and radius axes", np.array_equal(s["t"], z["t"]) and np.array_equal(s["r"], z["r"]) and np.array_equal(o["t"], z["t"][:k]) and np.array_equal(o["r"], z["r"]))
        it.add("row 0", all(np.array_equal(s["fields"][0, i], z[f][0]) for i, f in enumerate(s["names"])))
        diff = [f for i, f in enumerate(s["names"]) if not np.array_equal(s["fields"][:, i], z[f][:k])]
        it.add("every served field", len(s["names"]) > 0 and not diff, len(s["names"]), note=" ".join(diff))
        diff = [f for f in z.files if z[f].ndim == 2 and not np.array_equal(o[f], z[f][:k])]
        it.add("every recorded field", not diff, note=" ".join(diff))


def cmd_gates(g2, g1, archive=None, tstop=T_GATE, **_):
    """Condition 2, independent of the launcher and valid for the runs of either commit."""
    it, mans = Items(), []
    for d, one in ((g2, False), (g1, True)):
        it.label = d.name
        mans.append(it.form("run folder", gate_folder, it, d, archive, tstop, one))
    it.label = "pair"
    if all(mans):
        it.add("same executable and commit", all(mans[0].get(k) == mans[1].get(k) and mans[0].get(k) for k in ("exe_sha256", "commit")))
    return it, {}, "PASS" if it.passed else "FAIL"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["gates", "g3", "member", "pair", "replay", "energy", "e1", "e1-pair", "e1-replay"])
    ap.add_argument("runs", type=Path, nargs="+")
    ap.add_argument("--archive", type=Path)
    ap.add_argument("--finer", type=Path)
    ap.add_argument("--commit", help="commit that every manifest must name (prefix)")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    runs = [d.resolve() for d in a.runs]
    if a.command != "energy" and len(runs) != (1 if a.command in ("member", "e1") else 2) or (a.command == "gates") != (a.archive is not None) or (a.finer and a.command not in ("pair", "e1-pair")):
        ap.error("wrong number of runs or options for this command")
    if a.command == "energy":
        gaps = {str(d): energy_gap(d) for d in runs}
        print("\n".join(energy_text(Path(k).name, g) for k, g in gaps.items()))
        if a.out:
            a.out.write_text(json.dumps(gaps, indent=1))
        return 0
    cmd = globals().get("cmd_" + a.command)
    if cmd is None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import score_e1  # imports this module: not at the top
        cmd = getattr(score_e1, "cmd_" + a.command.replace("-", "_"))
    it, res, status = cmd(*runs, archive=a.archive, finer=a.finer.resolve() if a.finer else None)
    if a.commit:
        for d in runs + ([a.finer.resolve()] if a.finer else []):
            it.label = d.name
            m = it.form("commit", lambda d=d: json.loads((d / "run_manifest.json").read_text())["commit"])
            if m is not None and not it.add("commit", m.startswith(a.commit), m[:8]):
                status = "FAIL"
        status = "FAIL" if not it.passed and not status.startswith("ineligible") else status
    print(it.text())
    if a.command in ("g3", "member", "pair", "replay"):
        for d in runs + ([a.finer.resolve()] if a.finer else []):
            if (d / "source").exists():
                g = it.form("energy gap", energy_gap, d)
                print(energy_text(d.name, g) if g else f"{d.name}: no energy table")
    print(f"{a.command}: {status}")
    if a.out:
        a.out.write_text(json.dumps({"command": a.command, "runs": [str(d) for d in runs], "status": status, "items": it.rows, "detail": res}, indent=1))
    return 1 if status.startswith("ineligible") else {"PASS": 0, "FAIL": 1}.get(status, 3)  # num (exit codes)


if __name__ == "__main__":
    raise SystemExit(main())
