"""Step-synchronous target model for PLUTO (docs/SYNC_COUPLING.md).

    python -m lipsim.target.sync_server --case <case.yaml> --out <dir> --t-end-ns 800 --port-file <file> [--dt-ns 0.025]

Serves one PLUTO run on 127.0.0.1. PLUTO rank 0 asks for row n of the source table with the transmission and wall pressure
averaged since its previous request; the unchanged target model advances one step with them. Messages are little endian:
  hello    "LIPSYNC1" i4 type=0, i4 rows, i4 flags (1 wall_heat, 2 knight_settle, 4 rollback) | f8 dt [s]
  reply    "LIPSYNC1" i4 status, i4 rows, i4 nr, i4 nf | f8 p_block | f8 t[rows], r[nr] | char16 name[nf] | row
  request  "LIPSYNC1" i4 type=1, i4 n, i4 nc, i4 steps, i4 held | f8 t[n], t_from, t_to | f8 rc[nc] | f8 v[NV][nc]
  reply    "LIPSYNC1" i4 status, i4 n, i4 nr, i4 nf | row
  trial    as a request with type=3, n = last row of the interval | i4 first row, i4 trial | u8 wall signature
  reply    "LIPSYNC1" i4 status, i4 n, i4 nr, i4 nf | i4 again | rows first..n if again = 1   (docs/SYNC_ROLLBACK.md)
  final    as a request with type=2 after the last step: closes the ledgers; the reply has no row
  row      f8 D, R [m] | f8 field[nf][nr]
v = COLS below (lip_sync_io.h). A nonzero status ends the session (1 error, 2 two-cycle, 3 trial limit). When the connection closes, the outputs of
lipsim.target.build are written with the rows actually used (source_meta.json: sync.complete), next to
sync_journal.bin (records: b"C" client or b"S" server, u4 length, message), sync_ledger.csv (one line per request),
sync_rings.npz (RINGS per row, D, R) and crater_knots.bin (f8: rows, t, D, R; for a table run of the recorded source).
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import struct
from pathlib import Path

import numpy as np
import yaml
from scipy.interpolate import RegularGridInterpolator

from lipsim import params as P
from lipsim.target import build as tb
from lipsim.target import model as tm

MAGIC = b"LIPSYNC1"
# interval means of the first three, sums over the interval of the others (J/m^2, kg, J), column area (m^2)
COLS = ("trans", "pwall", "blocked", "I_surf", "I_top", "knight_kg", "pe_kg", "knight_J", "pe_J", "wall_J",
        "cond_kg", "cond_J", "area")
LEDGER = ("row", "t_row_ns", "t_from_ns", "t_to_ns", "steps", "held", "trans_fluence_mean", "blocked_max",
          "gas_knight_kg", "target_knight_kg", "settled_kg", "gas_pe_kg", "target_pe_kg", "knight_beyond_kg",
          "gas_knight_J", "gas_pe_J", "target_latent_J", "target_pe_J",
          "gas_to_wall_J", "cond_kg", "cond_J", "cond_heat_J", "returned_J")
MEASURES = ("pwall", "trans", "I_surf", "knight_kg", "knight_J", "pe_kg", "pe_J", "cond_kg", "cond_J", "wall_J")   # compared between trials
TRIAL_TOL, TRIAL_MAX = 1e-8, 32  # reg: astra 1223-G section 3 item 7
TRIALS = ("first", "row", "trial", "t_from_ns", "t_to_ns", "steps", *(f"d_{k}" for k in MEASURES), "flips", "result")
RINGS = ("gas_knight_kg", "settled_kg", "over", "veto", "retained_J_m2")   # per row and ring, in sync_rings.npz


def to_rings(r, rc, v, fill):
    """Same map as build.py in r: linear, even continuation at r = 0, fill value outside the feedback support."""
    return RegularGridInterpolator((rc,), v, bounds_error=False, fill_value=fill)(np.maximum(r, rc[0])[:, None])


def ring_sums(r, rc, area, J):
    """Conservative column -> ring map of an extensive quantity per column; what lies beyond the last ring is left out."""
    half = area / (4 * np.pi * rc)  # math (half column width)
    e = np.concatenate([rc - half, [rc[-1] + half[-1]]])
    ring = np.concatenate([[0.0], 0.5 * (r[1:] + r[:-1]), [1.5 * r[-1] - 0.5 * r[-2]]])  # math (edges of ring_area)
    return np.diff(np.interp(ring ** 2, e ** 2, np.concatenate([[0.0], np.cumsum(J)])))


def difference(a, b):
    """Relative L1 difference per field of trial a against trial b, and the decisions that differ."""
    d = {}
    for k in MEASURES:
        num, den = float(np.abs(a["m"][k] - b["m"][k]).sum()), float(np.abs(b["m"][k]).sum())
        d[k] = 0.0 if num == 0 else num / den if den > 0 else np.inf
    flips = [f"{k}:{'/'.join(map(str, i))}" for k in a["on"] for i in np.argwhere(a["on"][k] != b["on"][k])]
    return d, flips


def agree(a, b):
    d, flips = difference(a, b)
    return max(d.values()) <= TRIAL_TOL and not flips


class Unconverged(Exception):
    """The iteration inside an interval ended without an accepted trial."""

    def __init__(self, status, why):
        super().__init__(why)
        self.status = status


class Session:
    def __init__(self, cfg, dt, t_end, replay=None):
        """replay: target_source.npz whose recorded feedback drives the target instead of the received one (gate G1)."""
        las, self.r, mat, self.pe, self.bp = tb.setup(cfg)
        self.s = tm.Stepper(las, mat, self.r, t_end=t_end, dt=dt, phase_explosion=self.pe)
        self.A = tm.ring_area(self.r)
        self.keys = tb.bin_fields(self.pe, self.s.out)
        n, nr = self.s.nt + 1, len(self.r)
        self.trans, self.pwall = np.ones((n, nr)), np.zeros((n, nr))  # build.py fill values
        self.geo = np.zeros((n, 2))   # D, R (m)
        self.wall_heat = self.knight_settle = self.final = self.rollback = False
        self.group, self.base, self.trials, self.accepted, self.trial_log, self.stopped = [], None, [], None, [], None   # rollback
        self.survey, self.surveyed = False, []   # diagnostic: count the intervals without an accepted trial instead of stopping there
        self.ledger, self.rings = [], {k: np.zeros((n, nr)) for k in RINGS}
        self.t_to, self.area = 0.0, None
        self.debit = np.zeros((n, nr))                       # predicted cumulative Knight debit per ring, kg
        self.gas_mass, self.settled = np.zeros(nr), np.zeros(nr)   # cumulative gas transfer and corrections booked, kg
        self.p_block = float(mat.psat(mat.T_lim_max if self.pe == "near_critical_v2" else mat.T_cap))
        self.h_cond = 2.5 * tm.K_B * mat.Tb / mat.m_atom - mat.Lv  # math (liquid Cu at T_boil, zero: atomic Cu gas at rest)
        # solid Cu at T0 on the gas scale: the shift between the two energy zeros (docs/SYNC_COUPLING.md)
        self.h_shift = self.h_cond - float(np.interp(mat.Tb, self.s.Tg, self.s.hg))
        self.replay, self.replay_diff, self.replay_bad = None, 0.0, 0
        if replay is not None:
            with np.load(replay) as z:   # each array is read once
                self.replay = {k: z[k] for k in ("t", "r", "trans_used", "pwall_used", *self.keys)}
            if not (np.array_equal(self.replay["t"], self.s.times) and np.array_equal(self.replay["r"], self.r)):
                raise SystemExit("replay: axes differ from the requested ones")
            self.compare(0)

    def compare(self, n):
        for k in self.keys:
            a, b = self.s.out[k][n], self.replay[k][n]
            self.replay_bad += not np.array_equal(a, b)
            self.replay_diff = max(self.replay_diff, float(np.nan_to_num(np.abs(a - b), nan=np.inf).max()))

    def check(self, kind, n, steps, held, t, rc, v):
        s = self.s
        if n != s.n + (kind == 1) or (kind == 2 and n != s.nt) or self.final:
            raise ValueError(f"message {kind} for row {n} while the target is at row {s.n}")
        if not (np.isfinite(rc).all() and np.all(np.diff(rc) > 0) and np.isfinite(v).all() and np.isfinite(t).all()):
            raise ValueError(f"row {n}: non-finite feedback or radii not increasing")
        if rc[0] < 0 or rc[-1] > 0.01:  # num (unit guard, m)
            raise ValueError(f"row {n}: column radii {rc[0]:g}..{rc[-1]:g} are not in metres")
        f = dict(zip(COLS, v))
        if np.any(f["trans"] < 0) or np.any(f["trans"] > 1 + 1e-9) or np.any(f["pwall"] < 0):  # num
            raise ValueError(f"row {n}: transmission or pressure out of range")
        t_row, t_from, t_to = t
        first = self.t_to == 0.0 and steps == 0 and not held
        eps = 1e-9 * s.dt  # num
        if t_row != s.times[n] or (t_to if held else t_from) != self.t_to:
            raise ValueError(f"row {n}: interval [{t_from!r}, {t_to!r}] does not follow {self.t_to!r}")
        if (steps > 0) != (t_to > t_from) or held not in (0, 1) or (steps == 0) != (first or held == 1) or (held and self.t_to == 0.0):
            raise ValueError(f"row {n}: {steps} steps in [{t_from:g}, {t_to:g}], held {held}")
        if (kind == 1 and t_to > s.times[n - 1] + eps) or (kind == 2 and abs(t_to - s.times[-1]) > 1e-9 * s.times[-1]):  # num
            raise ValueError(f"row {n}: feedback up to {t_to:g} s")
        if np.any(f["area"] != 0) or self.wall_heat or self.knight_settle:   # all zero: rings sent as columns (tests)
            half = f["area"] / (4 * np.pi * np.where(rc > 0, rc, np.inf))  # math
            if np.any(f["area"] <= 0) or np.any(np.abs(rc[:-1] + half[:-1] - rc[1:] + half[1:]) > 1e-9 * rc[-1]):  # num
                raise ValueError(f"row {n}: the columns do not tile the radius")
            if self.area is not None and not np.array_equal(self.area, f["area"]):
                raise ValueError(f"row {n}: the column areas changed")
            self.area = f["area"]
        return f

    def save(self):
        """The target at the start of an interval. step() replaces T, H and melt_max and adds to the books in place."""
        s = self.s
        return dict(T=s.T, H=s.H, melt_max=s.melt_max, n=s.n, E={k: v.copy() for k, v in s.E.items()})

    def restore(self, b):
        for k in ("T", "H", "melt_max", "n"):
            setattr(self.s, k, b[k])
        self.s.E = {k: v.copy() for k, v in b["E"].items()}

    def drop(self):
        """Forget an interval that was not accepted."""
        if self.group and not self.accepted:
            self.restore(self.base)
            del self.ledger[-len(self.group):]
            self.group = []

    def trial(self, n, steps, t, rc, v, first, k, moves):
        """Close trial k of the rows first..n: True if it is accepted; otherwise these rows are computed again with its means."""
        s = self.s
        if not self.rollback or not self.group or [first, n] != [self.group[0]["n"], s.n] or k != len(self.trials) + 1 or self.accepted:
            raise ValueError(f"trial {k} of rows {first}..{n} while the target is at row {s.n}")
        last = n == s.nt
        f = self.check(2 if last else 1, n if last else n + 1, steps, 0, (s.times[n if last else n + 1], *t[1:]), rc, v)
        rows = range(first, n + 1)
        m = {"pwall": to_rings(self.r, rc, f["pwall"], 0.0), "trans": to_rings(self.r, rc, f["trans"], 1.0)}
        for q in MEASURES[2:]:
            x = f[q] * f["area"] if q == "I_surf" else f[q]
            ring = ring_sums(self.r, rc, f["area"], x)
            m[q] = np.append(ring, x.sum() - ring.sum())   # the last entry: beyond the last ring
        pe, Tl = s.out["mdot_pe"][first:n + 1], s.out["T_pe"][first:n + 1]
        on = {"over": np.array([self.rings["over"][i] > 0 for i in rows]), "veto": np.array([self.rings["veto"][i] > 0 for i in rows]),
              "cap": (pe > 0) & (pe >= s.mat.pe_capacity_at(Tl)), **{f"col_{q}": f[q] > 0 for q in ("knight_kg", "pe_kg", "cond_kg")},
              "wall": np.array([moves], np.uint64)}
        now = dict(m=m, on=on, steps=steps, t_to=t[2], f={q: f[q] for q in ("trans", "pwall")}, raw=(steps, t[1], t[2], v.tobytes()))
        self.trials.append(now)
        T = self.trials
        if self.surveyed and self.surveyed[-1]["rows"] == [first, n]:   # trial 1 once more
            if now["raw"] != T[0]["raw"]:
                raise ValueError(f"rows {first}..{n}: the repeated first trial differs")
            self.accepted = now["raw"]
            self.trial_log.append((first, n, k, t[1] * 1e9, t[2] * 1e9, steps, *[np.nan] * len(MEASURES), "", "survey: trial 1 kept"))  # math (s -> ns)
            return True
        d, flips = difference(now, T[-2]) if k > 1 else ({q: np.nan for q in MEASURES}, [])
        ok = k > 1 and agree(now, T[-2])
        cycle = not ok and k > 3 and agree(now, T[-3]) and agree(T[-2], T[-4])
        out = "accepted" if ok else "two-cycle" if cycle else "trial limit" if k >= TRIAL_MAX else "again"
        self.trial_log.append((first, n, k, t[1] * 1e9, t[2] * 1e9, steps, *d.values(), " ".join(flips), out))  # math (s -> ns)
        if ok:
            self.accepted = now["raw"]
            return True
        if out != "again":
            repeat = [j + 1 for j, x in enumerate(T[:-1]) if agree(now, x)]
            self.stopped = dict(result=out, rows=[first, n], t_ns=[t[1] * 1e9, t[2] * 1e9], trials=k, differences=d, flips=flips,  # math
                                repeats_trials=repeat, p_block_Pa=self.p_block, steps=[x["steps"] for x in T[-2:]],
                                pwall_Pa=[x["m"]["pwall"].tolist() for x in T[-2:]], r_um=(self.r * 1e6).tolist(), history=T)  # math (m -> um)
            if self.survey:
                self.surveyed.append({q: x for q, x in self.stopped.items() if q != "history"})
                self.stopped = None
                self.recompute(lambda g: (g["tau"], g["pw"]))
                return False
            raise Unconverged(2 if cycle else 3, f"{out} in rows {first}..{n}, {t[1] * 1e9:.4f} to {t[2] * 1e9:.4f} ns, trial {k}, flips {flips[:8]}")
        self.recompute(lambda g: (m["trans"], m["pwall"]))
        return False

    def recompute(self, feedback):
        """The rows of the open interval again from its start."""
        self.restore(self.base)
        for i, g in enumerate(self.group):
            books = self.advance(g["n"], *feedback(g), None, g["settle"], g["gas"])
            self.ledger[i - len(self.group)] = self.line(g["head"], books)

    def debit_at(self, t):
        """Predicted cumulative Knight debit at time t (constant rate within a target step)."""
        k = min(int(np.searchsorted(self.s.times, t, side="right")) - 1, self.s.n)
        if k >= self.s.n:
            return self.debit[self.s.n]
        w = (t - self.s.times[k]) / (self.s.times[k + 1] - self.s.times[k])
        return self.debit[k] + w * (self.debit[k + 1] - self.debit[k])

    def message(self, kind, n, steps, held, t, rc, v):
        """One request (kind 1: advance to row n) or the final ledger (kind 2)."""
        f = self.check(kind, n, steps, held, t, rc, v)
        s, A, o = self.s, self.A, self.s.out
        self.t_to = t[2]
        heat = f["wall_J"] + f["cond_J"] - f["cond_kg"] * self.h_cond
        tiled = self.area is not None
        gas = ring_sums(self.r, rc, f["area"], f["knight_kg"]) if tiled else np.zeros(len(self.r))
        self.gas_mass += gas
        self.outstanding = self.gas_mass - self.debit_at(t[2]) - self.settled   # kg per ring, at the common time t_to
        books = (0.0,) * 6
        settle = np.zeros(len(self.r))
        head = dict(n=n, t=t, steps=steps, held=held, f=f, heat=heat, beyond=float(f["knight_kg"].sum() - gas.sum()) if tiled else 0.0)
        if self.rollback and not held:
            if self.group and self.accepted != (steps, t[1], t[2], v.tobytes()):
                raise ValueError(f"row {n}: the request does not carry the accepted trial")
            self.group, self.trials, self.accepted = [], [], None
        if kind == 2:
            self.final = True
        else:
            if self.replay is not None:
                tau, pw = self.replay["trans_used"][n], self.replay["pwall_used"][n]
            elif steps or held:
                tau, pw = to_rings(self.r, rc, f["trans"], 1.0), to_rings(self.r, rc, f["pwall"], 0.0)
            else:   # only before PLUTO's first step: keep trans 1, pwall 0 (build.py before its first sample)
                tau, pw = self.trans[n], self.pwall[n]
            q = ring_sums(self.r, rc, f["area"], heat) / (A * s.dt) if self.wall_heat else None
            if self.knight_settle:
                settle = self.outstanding
                self.settled = self.settled + settle
            if self.rollback:
                if not self.group:
                    self.base = self.save()
                self.group.append(dict(n=n, settle=settle, gas=gas, head=head, tau=tau.copy(), pw=pw.copy()))
            books = self.advance(n, tau, pw, q, settle, gas)
        self.ledger.append(self.line(head, books))

    def advance(self, n, tau, pw, q, settle, gas):
        """The target step to row n and what it books."""
        s, A, o = self.s, self.A, self.s.out
        self.trans[n], self.pwall[n] = tau, pw
        pe0 = s.E["pe_latent"].copy()
        s.step(self.trans[n], self.pwall[n] if self.bp else None, q, settle / A if self.knight_settle else None)
        self.geo[n] = np.maximum(self.geo[n - 1], tb.crater_row(s.melt_hist[n], self.r, A))
        self.debit[n] = self.debit[n - 1] + o["mdot_bp"][n] * A * s.dt
        for k, x in zip(RINGS, (gas, settle, s.over, s.veto, s.retained)):
            self.rings[k][n] = x
        got = 0.0 if q is None else float((q * A).sum() * s.dt)
        target_k = float((o["mdot_bp"][n] * A).sum() * s.dt)
        target_pe = float((o["mdot_pe"][n] * A).sum() * s.dt)
        latent = (target_k + float(settle.sum())) * s.mat.Lv
        pe_J = float(((s.E["pe_latent"] - pe0) * A).sum())
        if self.replay is not None:
            self.compare(n)
        return got, target_k, float(settle.sum()), target_pe, latent, pe_J

    @staticmethod
    def line(h, books):
        """Ledger line: the gas over the interval before the request (h), the target step it led to (books)."""
        f, (got, target_k, settled, target_pe, latent, pe_J) = h["f"], books
        top = float((f["I_top"] * f["area"]).sum())
        return (h["n"], *(x * 1e9 for x in h["t"]), h["steps"], h["held"],  # math (s -> ns)
                float((f["I_surf"] * f["area"]).sum()) / top if top > 0 else 1.0, float(f["blocked"].max()),
                float(f["knight_kg"].sum()), target_k, settled, float(f["pe_kg"].sum()), target_pe, h["beyond"],
                float(f["knight_J"].sum()), float(f["pe_J"].sum()), latent, pe_J, float(f["wall_J"].sum()),
                float(f["cond_kg"].sum()), float(f["cond_J"].sum()), float((h["heat"] - f["wall_J"]).sum()), got)

    def row(self, n=None):
        n = self.s.n if n is None else n
        v = np.stack([self.s.out[k][n] for k in self.keys])
        if not np.isfinite(v).all():
            raise ValueError(f"row {n}: non-finite target state")
        return struct.pack("<2d", *self.geo[n]) + v.astype("<f8").tobytes()

    def summary(self):
        """Totals of the ledger, the outstanding amounts and the reference-energy terms (docs/SYNC_COUPLING.md)."""
        i = LEDGER.index("gas_knight_kg")
        T = dict(zip(LEDGER[i:], map(float, np.sum([x[i:] for x in self.ledger], axis=0))))
        Lv, shift = self.s.mat.Lv, self.h_shift
        return {"totals": T, "knight_outstanding_kg": float(self.outstanding.sum()),
                "knight_outstanding_abs_kg": float(np.abs(self.outstanding).sum()),
                "h_shift_J_per_kg": shift,
                "reference_J": {"knight": T["gas_knight_J"] - T["gas_knight_kg"] * (Lv + shift),
                                "pe": T["gas_pe_J"] - T["target_pe_J"] - T["gas_pe_kg"] * shift,
                                "condensation": T["cond_J"] - T["cond_kg"] * shift}}


def _recv(c, n):
    b = bytearray()
    while len(b) < n:
        k = c.recv(n - len(b))
        if not k:
            raise ConnectionError("client closed" if not b else "truncated message")
        b += k
    return bytes(b)


def serve(ses: Session, c: socket.socket, journal, ledger, trials=None):
    """Returns the reason the session ended. With rollback, journal and ledger get the rows of an interval once it is accepted."""
    s, nr, nf = ses.s, len(ses.r), len(ses.keys)
    pending = []   # rollback: [kind, message] records of the open interval

    def write(records):   # journal record: kind (1 byte), length (u4), message
        for kind, b in records:
            journal.write(kind + struct.pack("<I", len(b)) + b)
        journal.flush()

    def write_lines(f, lines):
        for x in lines:
            f.write(",".join(y if isinstance(y, str) else f"{y:.10g}" for y in x) + "\n")

    def log(kind, b):
        if ses.rollback:
            pending.append([kind, b])
        else:
            write([(kind, b)])

    def reply(b):
        log(b"S", b)
        c.sendall(b)

    def answer(n, kind):
        return MAGIC + struct.pack("<4i", 0, n, nr, nf) + (ses.row(n) if kind == 1 else b"")

    try:
        while True:
            head = _recv(c, 12)  # num
            kind = struct.unpack("<i", head[8:])[0]  # num
            if head[:8] != MAGIC or kind not in (0, 1, 2, 3):  # num
                raise ValueError("bad message header")
            if kind == 0:
                b = _recv(c, 16)  # num
                log(b"C", head + b)
                rows, flags, dt = struct.unpack("<2id", b)
                if rows != s.nt + 1 or abs(dt / s.dt - 1) > 1e-12 or s.n != 0:  # num (text round trip)
                    raise ValueError(f"hello mismatch: client rows {rows} dt {dt}, server rows {s.nt + 1} dt {s.dt} at row {s.n}")
                if flags and ses.replay is not None or flags not in (0, 1, 2, 3, 4, 6) or (flags & 4 and ses.pe != "near_critical_v2"):  # num (flags)
                    raise ValueError(f"flags {flags} not allowed here")
                ses.wall_heat, ses.knight_settle = bool(flags & 1), bool(flags & 2)
                names = b"".join(k.encode().ljust(16, b"\0") for k in ses.keys)  # num
                reply(MAGIC + struct.pack("<4id", 0, rows, nr, nf, ses.p_block) + s.times.astype("<f8").tobytes()
                      + ses.r.astype("<f8").tobytes() + names + ses.row())
                ses.rollback = bool(flags & 4)   # num (flag); set after the greeting, which belongs to no interval
                continue
            b = _recv(c, 40)  # num
            n, nc, steps, hold, *t = struct.unpack("<4i3d", b)
            if not 2 <= nc <= 100000:  # num
                raise ValueError(f"bad radial size {nc}")
            data = _recv(c, 8 * (1 + len(COLS)) * nc)  # num
            v = np.frombuffer(data, "<f8").reshape(1 + len(COLS), nc).astype(float)
            if kind == 3:  # num
                first, k, moves = struct.unpack("<2iQ", _recv(c, 16))  # num
                done = ses.trial(n, steps, t, v[0], v[1:], first, k, moves)
                write_lines(trials, ses.trial_log[-1:])
                if done:
                    write(pending)
                    pending.clear()
                    write_lines(ledger, ses.ledger[-len(ses.group):])
                else:   # the journal keeps the rows served last
                    for j in range(first, n + 1):
                        pending[2 * (j - first) + 1][1] = answer(j, 1)
                c.sendall(MAGIC + struct.pack("<5i", 0, n, nr, nf, not done) + b"".join([] if done else [ses.row(j) for j in range(first, n + 1)]))
                continue
            log(b"C", head + b + data)
            ses.message(kind, n, steps, hold, t, v[0], v[1:])
            if not ses.rollback or kind == 2:  # num
                write_lines(ledger, ses.ledger[-1:])
            reply(answer(n, kind))
            if ses.rollback and kind == 2:  # num
                write(pending)
                pending.clear()
    except (ConnectionError, TimeoutError) as e:
        return str(e)
    except Unconverged as e:
        write_lines(trials, ses.trial_log[-1:])
        try:
            c.sendall(MAGIC + struct.pack("<5i", e.status, s.n, nr, nf, 0))
        except OSError:
            pass
        return f"STOPPED {e}"
    except Exception as e:  # noqa: BLE001  (any model or protocol error must stop PLUTO)
        try:
            reply(MAGIC + struct.pack("<4i", 1, s.n, nr, nf))
        except OSError:
            pass
        return f"ERROR {type(e).__name__}: {e}"


class Trials:
    """sync_trials.csv, one line per trial; the file appears with the first one."""

    def __init__(self, path):
        self.path, self.f = path, None

    def __enter__(self):
        return self

    def write(self, x):
        if self.f is None:
            self.f = open(self.path, "x", buffering=1)
            self.f.write(",".join(TRIALS) + "\n")
        self.f.write(x)

    def __exit__(self, *_):
        if self.f:
            self.f.close()


def trial_summary(ses):
    k = [x[2] for x in ses.trial_log if x[-1] == "accepted"]
    return {"intervals_accepted": len(k), "trials_max": max(k, default=0), "trials_mean": float(np.mean(k)) if k else 0.0,
            **({"survey_not_a_member": True, "surveyed": len(ses.surveyed)} if ses.survey else {}),
            "stopped": {a: b for a, b in ses.stopped.items() if a != "history"} if ses.stopped else None}


def write_stopped(out, ses):
    """The interval that ended the iteration: the last two trials and the flips (json), every trial (npz)."""
    x = ses.stopped
    if x is None:
        return
    name = "sync_twocycle" if x["result"] == "two-cycle" else "sync_triallimit"
    rec = {k: v for k, v in x.items() if k != "history"}
    rec["members"] = [{"trial": x["trials"] - 1 + i, "steps": y["steps"], "t_to_ns": y["t_to"] * 1e9,  # math (s -> ns)
                       **{k: v.tolist() for k, v in y["m"].items()}, **{k: v.tolist() for k, v in y["on"].items()}} for i, y in enumerate(x["history"][-2:])]
    (out / f"{name}.json").write_text(json.dumps(rec, indent=1))
    np.savez_compressed(out / f"{name}.npz", r=ses.r, **{f"{g}_{k}": np.stack([y[g][k] for y in x["history"]])
                                                         for g in ("m", "on", "f") for k in x["history"][0][g]})


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--t-end-ns", type=float, required=True, help="PLUTO tstop")
    ap.add_argument("--dt-ns", type=float, default=None, help="coupling interval (lag study); default: the case's dt_ns")
    ap.add_argument("--port", type=int, default=0)
    ap.add_argument("--port-file", type=Path, required=True, help="JSON {port, rows, dt_s}, written once listening")
    ap.add_argument("--replay", type=Path, default=None, help="archived target_source.npz: use its trans_used/pwall_used (gate G1)")
    ap.add_argument("--survey", action="store_true", help="rollback diagnostic, never a member: record an interval without an accepted trial, "
                    "keep its first (explicit) trial and go on; the run counts as incomplete")
    ap.add_argument("--accept-timeout", type=float, default=600.0)  # num
    a = ap.parse_args(argv)
    cfg = P.resolve(yaml.safe_load(a.case.read_text(encoding="utf-8")))
    if cfg["target"].get("crater_collimation") != "growing":
        raise SystemExit("sync coupling supports crater_collimation: growing only")
    dt_ns = cfg["numerics"]["dt_ns"] if a.dt_ns is None else a.dt_ns
    ses = Session(cfg, dt_ns * 1e-9, a.t_end_ns * 1e-9, a.replay)  # math (ns -> s)
    ses.survey = a.survey
    a.out.mkdir(parents=True, exist_ok=True)
    with socket.socket() as srv, open(a.out / "sync_journal.bin", "xb") as journal, \
            open(a.out / "sync_ledger.csv", "x", buffering=1) as ledger, Trials(a.out / "sync_trials.csv") as trials:
        ledger.write(",".join(LEDGER) + "\n")
        srv.bind(("127.0.0.1", a.port))
        srv.listen(1)
        srv.settimeout(a.accept_timeout)
        tmp = a.port_file.with_suffix(".tmp")
        tmp.write_text(json.dumps({"port": srv.getsockname()[1], "rows": ses.s.nt + 1, "dt_s": ses.s.dt}))
        os.replace(tmp, a.port_file)
        c, _ = srv.accept()
        with c:
            c.settimeout(3600.0)  # num (s; a stalled client ends the session)
            c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            why = serve(ses, c, journal, ledger, trials)
    write_stopped(a.out, ses)
    if a.survey:
        (a.out / "sync_survey.json").write_text(json.dumps(ses.surveyed, indent=1))
    ses.drop()   # the outputs end at the last accepted interval
    n, done = ses.s.n, ses.final and not a.survey and not why.startswith(("ERROR", "STOPPED"))
    if n:
        tb.write_outputs(a.out, cfg, ses.r, ses.s.result(), ses.trans[:n + 1], ses.pwall[:n + 1], ses.pe, ses.bp, 0, None,
                         {"wall_pressure_from_previous_run": False,
                          "sync": {"complete": done, "final": ses.final, "rows": n, "rows_total": ses.s.nt, "dt_ns": dt_ns, "ended": why,
                                   "wall_heat": ses.wall_heat, "knight_settle": ses.knight_settle,
                                   **({"rollback": trial_summary(ses)} if ses.rollback else {}),
                                   "replay": str(a.replay) if a.replay else None,
                                   "replay_max_abs_diff": ses.replay_diff if a.replay else None,
                                   "replay_fields_differing": ses.replay_bad if a.replay else None, **ses.summary()}})
        t, D, R = ses.s.times[:n + 1], *ses.geo[:n + 1].T
        np.savez_compressed(a.out / "sync_rings.npz", t=t, r=ses.r, D=D, R=R, outstanding_kg=ses.outstanding,
                            **{k: x[:n + 1] for k, x in ses.rings.items()})
        np.concatenate([[n + 1], t, D, R]).astype("<f8").tofile(a.out / "crater_knots.bin")
    print(json.dumps({"complete": done, "rows": n, "rows_total": ses.s.nt, "ended": why}))
    return 0 if done else 1


if __name__ == "__main__":
    raise SystemExit(main())
