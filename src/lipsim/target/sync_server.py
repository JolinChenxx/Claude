"""Step-synchronous target model for PLUTO (docs/SYNC_COUPLING.md).

    python -m lipsim.target.sync_server --case <case.yaml> --out <dir> --t-end-ns 800 --port-file <file> [--dt-ns 0.025]

Serves one PLUTO run on 127.0.0.1. PLUTO rank 0 asks for row n of the source table with the transmission and wall pressure
averaged since its previous request; the unchanged target model advances one step with them. Messages are little endian:
  hello    "LIPSYNC1" i4 type=0, i4 rows, i4 flags (1 wall_heat, 2 knight_settle) | f8 dt [s]
  reply    "LIPSYNC1" i4 status, i4 rows, i4 nr, i4 nf | f8 p_block | f8 t[rows], r[nr] | char16 name[nf] | row
  request  "LIPSYNC1" i4 type=1, i4 n, i4 nc, i4 steps, i4 held | f8 t[n], t_from, t_to | f8 rc[nc] | f8 v[NV][nc]
  reply    "LIPSYNC1" i4 status, i4 n, i4 nr, i4 nf | row
  final    as a request with type=2 after the last step: closes the ledgers; the reply has no row
  row      f8 D, R [m] | f8 field[nf][nr]
v = COLS below (lip_sync_io.h). A nonzero status ends the session. When the connection closes, the outputs of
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
        self.wall_heat = self.knight_settle = self.final = False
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
        got = target_k = target_pe = latent = pe_J = 0.0
        settle = np.zeros(len(self.r))
        if kind == 2:
            self.final = True
        else:
            if self.replay is not None:
                self.trans[n], self.pwall[n] = self.replay["trans_used"][n], self.replay["pwall_used"][n]
            elif steps or held:   # neither only before PLUTO's first step: keep trans 1, pwall 0 (build.py before its first sample)
                self.trans[n], self.pwall[n] = to_rings(self.r, rc, f["trans"], 1.0), to_rings(self.r, rc, f["pwall"], 0.0)
            q = ring_sums(self.r, rc, f["area"], heat) / (A * s.dt) if self.wall_heat else None
            if self.knight_settle:
                settle = self.outstanding
                self.settled = self.settled + settle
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
        top = float((f["I_top"] * f["area"]).sum())
        self.ledger.append((n, *(x * 1e9 for x in t), steps, held,  # math (s -> ns)
                            float((f["I_surf"] * f["area"]).sum()) / top if top > 0 else 1.0, float(f["blocked"].max()),
                            float(f["knight_kg"].sum()), target_k, float(settle.sum()), float(f["pe_kg"].sum()), target_pe,
                            float(f["knight_kg"].sum() - gas.sum()) if tiled else 0.0,
                            float(f["knight_J"].sum()), float(f["pe_J"].sum()), latent, pe_J, float(f["wall_J"].sum()),
                            float(f["cond_kg"].sum()), float(f["cond_J"].sum()), float((heat - f["wall_J"]).sum()), got))

    def row(self):
        v = np.stack([self.s.out[k][self.s.n] for k in self.keys])
        if not np.isfinite(v).all():
            raise ValueError(f"row {self.s.n}: non-finite target state")
        return struct.pack("<2d", *self.geo[self.s.n]) + v.astype("<f8").tobytes()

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


def serve(ses: Session, c: socket.socket, journal, ledger):
    """Returns the reason the session ended."""
    s, nr, nf = ses.s, len(ses.r), len(ses.keys)

    def log(kind, b):   # journal record: kind (1 byte), length (u4), message
        journal.write(kind + struct.pack("<I", len(b)) + b)
        journal.flush()

    def reply(b):
        log(b"S", b)
        c.sendall(b)

    try:
        while True:
            head = _recv(c, 12)  # num
            kind = struct.unpack("<i", head[8:])[0]  # num
            if head[:8] != MAGIC or kind not in (0, 1, 2):  # num
                raise ValueError("bad message header")
            if kind == 0:
                b = _recv(c, 16)  # num
                log(b"C", head + b)
                rows, flags, dt = struct.unpack("<2id", b)
                if rows != s.nt + 1 or abs(dt / s.dt - 1) > 1e-12 or s.n != 0:  # num (text round trip)
                    raise ValueError(f"hello mismatch: client rows {rows} dt {dt}, server rows {s.nt + 1} dt {s.dt} at row {s.n}")
                if flags and ses.replay is not None or flags & ~3:  # num (known flags)
                    raise ValueError(f"flags {flags} not allowed here")
                ses.wall_heat, ses.knight_settle = bool(flags & 1), bool(flags & 2)
                names = b"".join(k.encode().ljust(16, b"\0") for k in ses.keys)  # num
                reply(MAGIC + struct.pack("<4id", 0, rows, nr, nf, ses.p_block) + s.times.astype("<f8").tobytes()
                      + ses.r.astype("<f8").tobytes() + names + ses.row())
                continue
            b = _recv(c, 40)  # num
            n, nc, steps, held, *t = struct.unpack("<4i3d", b)
            if not 2 <= nc <= 100000:  # num
                raise ValueError(f"bad radial size {nc}")
            data = _recv(c, 8 * (1 + len(COLS)) * nc)  # num
            log(b"C", head + b + data)
            v = np.frombuffer(data, "<f8").reshape(1 + len(COLS), nc).astype(float)
            ses.message(kind, n, steps, held, t, v[0], v[1:])
            ledger.write(",".join(f"{x:.10g}" for x in ses.ledger[-1]) + "\n")
            reply(MAGIC + struct.pack("<4i", 0, n, nr, nf) + (ses.row() if kind == 1 else b""))
    except (ConnectionError, TimeoutError) as e:
        return str(e)
    except Exception as e:  # noqa: BLE001  (any model or protocol error must stop PLUTO)
        try:
            reply(MAGIC + struct.pack("<4i", 1, s.n, nr, nf))
        except OSError:
            pass
        return f"ERROR {type(e).__name__}: {e}"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--t-end-ns", type=float, required=True, help="PLUTO tstop")
    ap.add_argument("--dt-ns", type=float, default=None, help="coupling interval (lag study); default: the case's dt_ns")
    ap.add_argument("--port", type=int, default=0)
    ap.add_argument("--port-file", type=Path, required=True, help="JSON {port, rows, dt_s}, written once listening")
    ap.add_argument("--replay", type=Path, default=None, help="archived target_source.npz: use its trans_used/pwall_used (gate G1)")
    ap.add_argument("--accept-timeout", type=float, default=600.0)  # num
    a = ap.parse_args(argv)
    cfg = P.resolve(yaml.safe_load(a.case.read_text(encoding="utf-8")))
    if cfg["target"].get("crater_collimation") != "growing":
        raise SystemExit("sync coupling supports crater_collimation: growing only")
    dt_ns = cfg["numerics"]["dt_ns"] if a.dt_ns is None else a.dt_ns
    ses = Session(cfg, dt_ns * 1e-9, a.t_end_ns * 1e-9, a.replay)  # math (ns -> s)
    a.out.mkdir(parents=True, exist_ok=True)
    with socket.socket() as srv, open(a.out / "sync_journal.bin", "xb") as journal, \
            open(a.out / "sync_ledger.csv", "x", buffering=1) as ledger:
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
            why = serve(ses, c, journal, ledger)
    n, done = ses.s.n, ses.final and not why.startswith("ERROR")
    if n:
        tb.write_outputs(a.out, cfg, ses.r, ses.s.result(), ses.trans[:n + 1], ses.pwall[:n + 1], ses.pe, ses.bp, 0, None,
                         {"wall_pressure_from_previous_run": False,
                          "sync": {"complete": done, "final": ses.final, "rows": n, "rows_total": ses.s.nt, "dt_ns": dt_ns, "ended": why,
                                   "wall_heat": ses.wall_heat, "knight_settle": ses.knight_settle,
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
