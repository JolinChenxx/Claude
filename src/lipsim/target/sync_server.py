"""Step-synchronous target model for PLUTO (docs/SYNC_COUPLING.md).

    python -m lipsim.target.sync_server --case <case.yaml> --out <dir> --t-end-ns 800 --port-file <file> [--dt-ns 0.025]

Serves one PLUTO run on 127.0.0.1. PLUTO rank 0 asks for row n of the source table with the transmission and wall pressure
averaged since its previous request; the unchanged target model advances one step with them. Messages are little endian:
  hello    "LIPSYNC1" i4 type=0, i4 rows, i4 wall_heat | f8 dt [s]
  reply    "LIPSYNC1" i4 status, i4 rows, i4 nr, i4 nf | f8 p_block | f8 t[rows], r[nr] | char16 name[nf] | row
  request  "LIPSYNC1" i4 type=1, i4 n, i4 nc, i4 samples | f8 t[n], t_from, t_to | f8 rc[nc] | f8 v[NV][nc]
  reply    "LIPSYNC1" i4 status, i4 n, i4 nr, i4 nf | row
  final    as a request with type=2 after the last step: closes the ledgers; the reply has no row
  row      f8 D, R [m] | f8 field[nf][nr]
v = COLS below (lip_sync_io.h). A nonzero status ends the session. When the connection closes, the outputs of
lipsim.target.build are written with the rows actually used (source_meta.json: sync.complete), next to
sync_journal.bin (records: b"C" client or b"S" server, u4 length, message) and sync_ledger.csv (one line per request).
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
COLS = ("trans", "pwall", "blocked", "I_surf", "I_top", "knight_kg", "pe_kg", "wall_J", "cond_kg", "cond_J", "area")
LEDGER = ("row", "t_row_ns", "t_from_ns", "t_to_ns", "samples", "trans_fluence_mean", "blocked_max",
          "gas_knight_kg", "target_knight_kg", "gas_pe_kg", "target_pe_kg", "gas_to_wall_J", "cond_kg", "cond_heat_J", "returned_J")


class Session:
    def __init__(self, cfg, dt, t_end, replay=None):
        """replay: target_source.npz whose recorded feedback drives the target instead of the received one (gate G1)."""
        las, self.r, mat, self.pe, self.bp = tb.setup(cfg)
        self.s = tm.Stepper(las, mat, self.r, t_end=t_end, dt=dt, phase_explosion=self.pe)
        self.A = tm.ring_area(self.r)
        self.keys = tb.bin_fields(self.pe, self.s.out)
        n = self.s.nt + 1
        self.trans, self.pwall = np.ones((n, len(self.r))), np.zeros((n, len(self.r)))  # build.py fill values
        self.D = self.R = 0.0
        self.wall_heat, self.final, self.ledger = False, False, []
        m = self.s.mat
        self.p_block = float(m.psat(m.T_lim_max if self.pe == "near_critical_v2" else m.T_cap))
        self.h_cond = 2.5 * tm.K_B * m.Tb / m.m_atom - m.Lv  # math (condensed Cu at T_boil, zero: atomic Cu gas at rest)
        self.replay = None if replay is None else np.load(replay)
        self.replay_diff = 0.0
        if replay is not None and not np.array_equal(self.replay["t"], self.s.times):
            raise SystemExit("replay: time axis differs from the requested one")

    def to_rings(self, rc, v, fill):
        """Same map as build.py in r: linear, even continuation at r = 0, fill value outside the feedback support."""
        p = np.maximum(self.r, rc[0])[:, None]
        return RegularGridInterpolator((rc,), v, bounds_error=False, fill_value=fill)(p)

    def to_ring_heat(self, rc, area, J):
        """Conservative column -> ring map of an energy per column [J]: W/m^2 over one target step."""
        half = area / (4 * np.pi * rc)  # math (half column width)
        e = np.concatenate([rc - half, [rc[-1] + half[-1]]])
        ring = np.concatenate([[0.0], 0.5 * (self.r[1:] + self.r[:-1]), [1.5 * self.r[-1] - 0.5 * self.r[-2]]])  # math (ring_area)
        return np.diff(np.interp(ring ** 2, e ** 2, np.concatenate([[0.0], np.cumsum(J)]))) / (self.A * self.s.dt)

    def message(self, kind, n, samples, t, rc, v):
        """One request (kind 1: advance to row n) or the final ledger (kind 2)."""
        if n != self.s.n + (kind == 1) or (kind == 2 and n != self.s.nt) or self.final:
            raise ValueError(f"message {kind} for row {n} while the target is at row {self.s.n}")
        if not (np.isfinite(rc).all() and np.all(np.diff(rc) > 0) and np.isfinite(v).all()):
            raise ValueError(f"row {n}: non-finite feedback or radii not increasing")
        if rc[0] < 0 or rc[-1] > 0.01:  # num (unit guard, m)
            raise ValueError(f"row {n}: column radii {rc[0]:g}..{rc[-1]:g} are not in metres")
        f = dict(zip(COLS, v))
        if np.any(f["trans"] < 0) or np.any(f["pwall"] < 0):
            raise ValueError(f"row {n}: negative feedback")
        heat = f["wall_J"] + f["cond_J"] - f["cond_kg"] * self.h_cond
        got = target_k = target_pe = 0.0
        if kind == 2:
            self.final = True
        else:
            if self.replay is not None:
                self.trans[n], self.pwall[n] = self.replay["trans_used"][n], self.replay["pwall_used"][n]
            elif samples:   # samples = 0 only before PLUTO's first step: keep trans 1, pwall 0 (build.py before its first sample)
                self.trans[n], self.pwall[n] = self.to_rings(rc, f["trans"], 1.0), self.to_rings(rc, f["pwall"], 0.0)
            q = self.to_ring_heat(rc, f["area"], heat) if self.wall_heat else None
            o = self.s.out
            self.s.step(self.trans[n], self.pwall[n] if self.bp else None, q)
            D, R = tb.crater_row(self.s.melt_hist[n], self.r, self.A)
            self.D, self.R = max(self.D, D), max(self.R, R)
            got = 0.0 if q is None else float((q * self.A).sum() * self.s.dt)
            target_k = float((o["mdot_bp"][n] * self.A).sum() * self.s.dt)
            target_pe = float((o["mdot_pe"][n] * self.A).sum() * self.s.dt)
            if self.replay is not None:
                for k in self.keys:
                    self.replay_diff = max(self.replay_diff, float(np.max(np.abs(o[k][n] - self.replay[k][n]))))
        top = float((f["I_top"] * f["area"]).sum())
        self.ledger.append((n, *(x * 1e9 for x in t), samples, float((f["I_surf"] * f["area"]).sum()) / top if top > 0 else 1.0,  # math (ns)
                            float(f["blocked"].max()), float(f["knight_kg"].sum()), target_k, float(f["pe_kg"].sum()), target_pe,
                            float(f["wall_J"].sum()), float(f["cond_kg"].sum()), float((heat - f["wall_J"]).sum()), got))

    def row(self):
        v = np.stack([self.s.out[k][self.s.n] for k in self.keys])
        if not np.isfinite(v).all():
            raise ValueError(f"row {self.s.n}: non-finite target state")
        return struct.pack("<2d", self.D, self.R) + v.astype("<f8").tobytes()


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
                rows, wall_heat, dt = struct.unpack("<2id", b)
                if rows != s.nt + 1 or abs(dt / s.dt - 1) > 1e-12 or s.n != 0:  # num (text round trip)
                    raise ValueError(f"hello mismatch: client rows {rows} dt {dt}, server rows {s.nt + 1} dt {s.dt} at row {s.n}")
                if wall_heat and ses.replay is not None:
                    raise ValueError("wall_heat and replay exclude each other")
                ses.wall_heat = bool(wall_heat)
                names = b"".join(k.encode().ljust(16, b"\0") for k in ses.keys)  # num
                reply(MAGIC + struct.pack("<4id", 0, rows, nr, nf, ses.p_block) + s.times.astype("<f8").tobytes()
                      + ses.r.astype("<f8").tobytes() + names + ses.row())
                continue
            b = _recv(c, 36)  # num
            n, nc, samples, *t = struct.unpack("<3i3d", b)
            if not 2 <= nc <= 100000:  # num
                raise ValueError(f"bad radial size {nc}")
            data = _recv(c, 8 * (1 + len(COLS)) * nc)  # num
            log(b"C", head + b + data)
            v = np.frombuffer(data, "<f8").reshape(1 + len(COLS), nc).astype(float)
            ses.message(kind, n, samples, t, v[0], v[1:])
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
            c.settimeout(None)
            c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            why = serve(ses, c, journal, ledger)
    n, done = ses.s.n, ses.final and not why.startswith("ERROR")
    if n:
        tb.write_outputs(a.out, cfg, ses.r, ses.s.result(), ses.trans[:n + 1], ses.pwall[:n + 1], ses.pe, ses.bp, 0, None,
                         {"wall_pressure_from_previous_run": False,
                          "sync": {"complete": done, "rows": n, "rows_total": ses.s.nt, "dt_ns": dt_ns, "ended": why,
                                   "wall_heat": ses.wall_heat, "replay": str(a.replay) if a.replay else None,
                                   "replay_max_abs_diff": ses.replay_diff if a.replay else None,
                                   "totals": dict(zip(LEDGER[7:], map(float, np.sum([x[7:] for x in ses.ledger], axis=0))))}})  # num
    print(json.dumps({"complete": done, "rows": n, "rows_total": ses.s.nt, "ended": why}))
    return 0 if done else 1


if __name__ == "__main__":
    raise SystemExit(main())
