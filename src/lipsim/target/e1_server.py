"""E1 target server (docs/E1_INTERFACE.md; wire format docs/E1_WIRE.md of the gas side, codec e1_wire.py).

    python -m lipsim.target.e1_server --case <case.yaml> --tables <dir with eos.bin, opt.bin> --out <dir> --t-end-ns 800
                                      --port-file <file> [--dt-ns 0.025]
    python -m lipsim.target.e1_server --replay <out dir> --tables <dir>      measured receipts through the isolated target

One PLUTO run on 127.0.0.1. Each receipt settles its interval, the ledgers are checked, then the next packet is predicted and
served; the last interval is settled in the same way and has no successor. The terminal message, sent by the gas after its last
hydro and RKL update, closes the global balance (section 4 of the E1 specification). Any failed interval is answered with a
nonzero status, which stops all ranks. Exit code: 0 member checks passed (gates
outside one run: open_gates in the summary), 1 session failed, 2 complete but a registered check failed.
The gas exit code is not on the wire: the launcher must confirm it.

Output (--out):
  e1_meta.json      case, hashes, versions, grid, layout of e1_rows.bin; written before PLUTO is accepted
  e1_journal.bin    records kind, u4 length, body. b"H": length (u8) and SHA-256 of a request, whose bytes are in e1_receipts.bin of the
                    gas; b"S": a reply, as on the wire (together e1_served.bin); after a failure b"C": the last request in full, and b"F"
                    (JSON): reason, ring, its inputs, saved and trial enthalpy
  e1_rows.bin       per settled interval: receipt, packet, provisional and settled amounts, surface state, lag, hashes of both H
  e1_states.bin     f8 [n, 0 committed at t_n | 1 predicted for t_n, H(ring, cell)] every STATE_NS and at the end; the states between
                    follow from the journal (--replay) and are pinned by the hashes in e1_rows.bin
  e1_roots.jsonl    one line for every surface search that found several roots or failed (1224-A, section 3): all pieces of the path with their
                    ends, residuals and directions, the piece taken, the reason of a failure. e1_rows.bin has the count of roots (solutions)
                    and the root taken with its bracket (root) for every ring and interval
  e1_target.csv     totals per interval, for monitoring
  e1_summary.json   totals, checks with limits, global balance, reason of the end
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import socket
import struct
from pathlib import Path

import numba
import numpy as np
import scipy
import yaml

from lipsim import params as P
from lipsim.target import build as tb
from lipsim.target import e1_eos, e1_target, e1_wire
from lipsim.target import model as tm

# registered gates outside a single run that are open: no run may be released while one stands, whatever its own checks say
OPEN_GATES = {}
PINNED = {"eos.bin": "8d3ad1d053f9078c8df34979c2d7f1dbe2478016b941526e510bcab52aba39cb",   # specification, section 6
          "opt.bin": "b132526adad5cbe9b716cd1f3b9b549a39944f3c4629de31d13193faa1808a53"}
STATE_NS = 1.0   # num (interval of full states)
KNOT = 2e-9      # num (a knot counts as reached within 1e-9 dt at either end, docs/E1_WIRE.md)
SAME = 1e-12     # num (text and unit round trips)
RUNNING = ("target_residual_over_throughput", "mass_identity", "settlement_tail", "courant", "fv_residual", "face_residual", "face_resolved")   # must hold after every interval
CSV = ("n", "t_ns", "D_um", "R_um", "T_top_max_K", *e1_target.RECEIPT[:11], "offered_kg", "lag_defect", "residual_over_L", "courant")  # num (index)
# e1_ledger.csv of protocol version 2 = body of the terminal message, which carries no names (pluto/lip/lip_e1.c)
TOTALS = tuple("""t_ns E_g_J M_Cu_kg M_g_kg E_g0_J M_Cu0_kg M_g0_kg s_J_kg L_inc_J L_g_J L_esc_J R_g_J R_withheld_J D_kg D_J U_kg U_Cu U_J F_kg F_J
    pushed_kg pushed_Cu pushed_J covered_n uncovered_n K_kg K_J K_kin_J P_kg P_J P_kin_J C_kg C_J C_kin_J W_J L_t_J X_W_J X_C_kg X_C_J X_C_kin_J
    rejected_P_kg rejected_P_J veto_P_kg K_impulse P_impulse over_capacity_kg W_limited_J W_limited_n C_limited_kg C_limited_n C_trace_n
    clamp_n clamp_J repair_n rho_outside_n Oh_r_kg Oh_r_Cu Oh_r_J Oh_z_kg Oh_z_Cu Oh_z_J Op_r_Cu Op_r_J Op_r_dh Op_z_Cu Op_z_J Op_z_dh
    leak_kg leak_Cu leak_J leak_abs_kg leak_abs_Cu leak_abs_J O_kg O_Cu O_J load_max pvte_max pvte_min
    res_E_native_J res_E_shifted_J res_Cu_kg res_M_kg tally_defect""".split())


def sha(b) -> str:
    return hashlib.sha256(b).hexdigest()


def near(a, b):
    return abs(a - b) <= SAME * abs(b)


class Refused(ValueError):
    pass


def require(ok, what):
    if not ok:
        raise Refused(what)


class Tape:
    """The connection as e1_wire.Link sees it: hashes of what was received and all that is sent go to the journal before the reply leaves."""
    def __init__(self, conn, journal, largest):
        self.c, self.j, self.max, self.buf = conn, journal, largest, bytearray()

    def recv(self, n):
        require(n <= self.max, "message larger than any legal one")
        b = self.c.recv(n)
        self.buf += b
        return b

    def record(self, kind, b):
        if b:
            self.j.write(kind + struct.pack("<I", len(b)) + b)
            self.j.flush()

    def failure(self, d):
        self.flush(True)
        self.record(b"F", json.dumps(d, default=lambda x: np.asarray(x).tolist()).encode())

    def flush(self, full=False):
        if self.buf:
            self.record(*((b"C", self.buf) if full else (b"H", struct.pack("<Q", len(self.buf)) + hashlib.sha256(self.buf).digest())))
        self.buf = bytearray()

    def sendall(self, b):
        self.flush()
        self.record(b"S", b)
        self.c.sendall(b)


class Recorded:
    """A journal in place of the connection: gives the recorded requests, compares the replies. receipts: the gas's file of all requests."""
    def __init__(self, path, receipts=None):
        self.s, self.sent, self.failure_record, self.k = bytearray(), bytearray(), [], 0
        raw, k, n = Path(path).read_bytes(), 0, 0
        self.c = memoryview(np.memmap(receipts, "u1", "r")) if receipts else None
        while k < len(raw):
            require(k + 5 <= len(raw) and raw[k:k + 1] in (b"H", b"C", b"S", b"F"), "damaged journal")  # num (record header)
            kind, size = raw[k:k + 1], struct.unpack_from("<I", raw, k + 1)[0]
            b = raw[k + 5:k + 5 + size]  # num
            require(len(b) == size, "truncated journal")
            k += 5 + size  # num
            if kind == b"S":
                self.s += b
            elif kind == b"F":
                self.failure_record.append(json.loads(b))
            else:
                m = struct.unpack_from("<Q", b)[0] if kind == b"H" else size
                if receipts:
                    x = self.c[n:n + m]
                    require(len(x) == m and (hashlib.sha256(x).digest() == b[8:] if kind == b"H" else x == b), "the requests differ from the journal")  # num (bytes)
                n += m
        if receipts:
            self.c = self.c[:n]

    def recv(self, n):
        b = bytes(self.c[self.k:self.k + n])
        self.k += len(b)
        return b

    def sendall(self, b):
        self.sent += b

    def link(self):
        """The hashes of the terminal message cover the recorded replies; whether the new ones are the same is reported, not required."""
        k = e1_wire.Link(self)

        def put(b):
            k.sent.update(self.s[len(self.sent):len(self.sent) + len(b)])
            self.sendall(b)
        k._put = put
        return k


def balance(tgt, st, G):
    """Section 4 of the specification from the final target state and the named totals of the gas; {name: (value, limit)}.
    Reading: the net source energy in the gas denominators is |K + P - C + D| in the convention of the residual."""
    T = {k: float(v.sum()) for k, v in st.cum.items()}
    A, s, g = tgt.A, tgt.eos.s, dict(zip(TOTALS, map(float, G)))
    dEt = float(tgt.mat.rho * ((st.H * tgt.dz).sum(1) * A).sum())        # the start is solid at T0: zero
    dMt = -float(tgt.mat.rho * (st.d * A).sum())
    dCu, dM, dE = g["M_Cu_kg"] - g["M_Cu0_kg"], g["M_g_kg"] - g["M_g0_kg"], g["E_g_J"] - g["E_g0_J"]
    X_J, src_J = g["X_W_J"] + g["X_C_J"], g["K_J"] + g["P_J"] - g["C_J"] + g["D_J"]
    src_kg = g["K_kg"] + g["P_kg"] - g["C_kg"] + g["D_kg"]
    out_J, out_Cu = g["U_J"] + g["O_J"] + X_J - g["F_J"], g["U_Cu"] + g["O_Cu"] + g["X_C_kg"]
    L, Lt = g["L_g_J"] + g["L_t_J"], g["L_t_J"]
    native = dE + out_J + g["R_g_J"] + g["W_J"] - src_J - g["L_g_J"]
    shifted = native - s * (dCu + out_Cu - src_kg)
    R_E = dEt + T["Q_bot_J"] + (dE - s * dCu) + (out_J - s * out_Cu) + g["R_g_J"] - (g["D_J"] - s * g["D_kg"]) - L
    R_Cu = dMt + dCu + out_Cu - g["D_kg"]
    R_M = dMt + dM + g["U_kg"] + g["O_kg"] + g["X_C_kg"] - g["F_kg"] - g["D_kg"]
    moved = g["K_kg"] + g["P_kg"] + g["C_kg"] + g["D_kg"]
    size = {k: float(np.abs(v).sum()) for k, v in st.cum.items()}
    names = [(k, k) for k in e1_target.RECEIPT[:10]] + [("L_J", "L_t_J")]  # num (index)

    def part(x, y):
        return abs(x) / y if y > 0 else float("inf")
    checks = {"R_E_over_L": (part(R_E, L), 0.01), "R_E_over_L_t": (part(R_E, Lt), 0.01),   # num (registered)
              "gas_native": (part(native, g["L_g_J"] + abs(src_J)), 0.01), "gas_shifted": (part(shifted, g["L_g_J"] + abs(src_J - s * src_kg)), 0.01),  # num (registered)
              "Cu_mass": (part(R_Cu, moved), 0.01), "total_mass": (part(R_M, moved), 0.01),  # num (registered)
              "laser_split": (part(g["L_inc_J"] - L - g["L_esc_J"], g["L_inc_J"]), 0.01),  # num (registered)
              "packet_totals": (max(abs(g[b] - T[a]) / size[a] if size[a] > 0 else float("inf") if g[b] else 0.0 for a, b in names), e1_target.LIMIT),
              "unexplained_offer": (abs(T["offered_kg"] - g["P_kg"] - g["rejected_P_kg"]) / T["offered_kg"] if T["offered_kg"] > 0 else 0.0, e1_target.LIMIT),
              "gas_tally": (g["tally_defect"] if g["tally_defect"] >= 0 else float("inf"), e1_target.LIMIT)}
    # admissibility: exactly zero
    zero = {k: g[k] for k in ("clamp_n", "repair_n", "rho_outside_n", "U_kg", "U_Cu")}
    zero["U_J"] = g["U_J"] if abs(g["U_J"]) > 64 * e1_target.EPS * abs(g["E_g_J"]) else 0.0  # num (registered roundoff; the term itself is in R_E)
    terms = {"dE_t": dEt, "dE_g_shifted": dE - s * dCu, "Q_bot": T["Q_bot_J"], "R_E": R_E, "R_Cu_kg": R_Cu, "R_M_kg": R_M,
             "gas_native_J": native, "gas_shifted_J": shifted}
    return checks, zero, terms, g


class Session:
    """One member. out: directory for rows and states (None: nothing is written)."""
    def __init__(self, tgt, intervals, dt, eos_sha: bytes, opt_sha: bytes, out=None):
        self.t, self.N, self.dt, self.eos_sha, self.opt_sha, self.out = tgt, intervals, dt, eos_sha, opt_sha, out
        self.st, self.pk, self.last, self.row = tgt.initial(), None, None, None
        self.t_to = self.next_segment = 0
        self.verdict = None
        self.confirmed = False
        self.every = max(round(STATE_NS * 1e-9 / dt), 1)  # math (ns -> s)
        self.files = {k: open(out / k, "xb") for k in ("e1_rows.bin", "e1_states.bin")} if out else {}
        self.csv = open(out / "e1_target.csv", "x", buffering=1) if out else None
        self.roots = open(out / "e1_roots.jsonl", "x", buffering=1) if out else None
        if out:
            self.csv.write(",".join(CSV) + "\n")

    def warm_up(self):
        """Compiles the kernels: one interval, discarded."""
        pk = self.t.predict(self.st, e1_target.Feedback(self.t.A), 0.0, self.dt)
        self.t.finish(self.t.settle(self.st, pk.prov, pk)[0])

    def note(self, records):
        if self.roots:
            self.roots.writelines(json.dumps(x) + "\n" for x in records)

    # ---- messages
    def greet(self, m, link):
        require(isinstance(m, e1_wire.Hello), "the first message is not a hello")
        sat = self.t.eos.sat
        require(m.intervals == self.N and near(m.dt, self.dt), f"clock differs: gas {m.intervals} x {m.dt!r} s, target {self.N} x {self.dt!r} s")
        for k, a, b in (("p0", m.p0, sat.p0), ("Lv", m.Lv, sat.Lv), ("Tb", m.Tb, sat.Tb), ("R", m.R, sat.R)):
            require(near(a, b), f"{k} differs: gas {a!r}, target {b!r}")
        for k, a, b in (("eos.bin", m.eos_sha, self.eos_sha), ("opt.bin", m.opt_sha, self.opt_sha)):
            require(a == b, f"{k} differs: gas {a.hex()}, target {b.hex()}")
        self.t.columns(m.centres, m.edges)
        link.welcome(self.t.eos.s, self.t.eos.p_b, self.t.r, self.eos_sha)

    def check(self, m, n):
        """Order, clock and segment coverage of the receipt of interval n (-1: only the exposed areas). Link has checked the segment records.."""
        require(isinstance(m, e1_wire.Settle) and m.n == n, f"receipt {n} expected, got {type(m).__name__} {getattr(m, 'n', '')}")
        require(m.receipt.shape[1] == len(self.t.r), f"interval {n}: {m.receipt.shape[1]} rings")
        if n < 0:
            require(not m.receipt.any() and m.first == m.segments == m.steps == 0 and m.t_from == m.t_to == m.covered == 0, "receipt before the first interval")
            return
        require(m.first == self.next_segment and m.segments >= max(m.steps, 1) and m.steps >= 1, f"interval {n}: segments {m.first}+{m.segments}, steps {m.steps}")
        require(m.t_from == self.t_to and near(m.t_to, (n + 1) * self.dt), f"interval {n}: clock [{m.t_from!r}, {m.t_to!r}] after {self.t_to!r}")
        require(abs(m.covered / self.dt - 1) <= KNOT, f"interval {n}: {m.covered!r} s covered")
        self.next_segment, self.t_to = m.first + m.segments, m.t_to

    def settle(self, m):
        st, row = self.t.settle(self.st, m.receipt, self.pk, m.seg)
        self.note(row.pop("pieces"))
        self.st = st
        require(st.n == m.n + 1 and st.t == st.n * self.dt, f"interval {m.n}: target clock {st.t!r} s at {st.n}")
        self.last = m.receipt
        self.verdict = v = self.t.finish(self.st)
        row = self.row = {**row, "t": self.st.t, "segments": m.segments, "steps": m.steps, "covered": m.covered, "A_open_next": m.A_open,
                          "H_sha": np.frombuffer(hashlib.sha256(st.H.tobytes()).digest(), "u1"),
                          "H_pred_sha": np.frombuffer(hashlib.sha256(self.pk.H.tobytes()).digest(), "u1")}
        if self.out:
            rec = np.zeros((), dtype(row))
            for k, x in row.items():
                rec[k] = x
            self.files["e1_rows.bin"].write(rec.tobytes())
            if self.st.n % self.every == 0 or self.st.n == self.N:
                self.keep()
            T, c = v["totals"], v["checks"]
            x = (self.st.n, self.st.t * 1e9, self.st.D * 1e6, self.st.R * 1e6, row["T_top"].max(), *(T[k] for k in e1_target.RECEIPT[:11]),  # math
                 T["offered_kg"], c["lag_defect"][0], c["target_residual_over_L"][0], c["courant"][0])
            self.csv.write(",".join(f"{y:.10g}" for y in x) + "\n")
            self.files["e1_rows.bin"].flush()
        bad = [f"{k} {c:g} (limit {lim:g})" for k in RUNNING for c, lim in [v["checks"][k]] if np.isfinite(c) and not c < lim]
        require(not bad, f"interval {self.pk.n}: ledger not closed: " + ", ".join(bad))

    def keep(self):
        for which, H in ((0, self.st.H), (1, self.pk.H if self.pk else None)):
            if H is not None:
                self.files["e1_states.bin"].write(np.concatenate([[self.st.n if which == 0 else self.pk.n + 1, which], H.ravel()]).astype("<f8").tobytes())
        self.files["e1_states.bin"].flush()

    def close_run(self, m):
        require(isinstance(m, e1_wire.Terminal) and m.n == self.N, f"terminal state expected, got {type(m).__name__} {getattr(m, 'n', '')}")
        require(len(m.totals) == len(TOTALS) and np.isfinite(m.totals).all(), f"terminal state: {len(m.totals)} totals")
        g = dict(zip(TOTALS, m.totals))
        require(abs(m.t - self.N * self.dt) <= KNOT * self.dt and near(g["t_ns"] * 1e-9, m.t) and near(g["s_J_kg"], self.t.eos.s),  # math
                f"terminal state at {m.t!r} s, shift {g['s_J_kg']!r}")
        checks, zero, terms, g = balance(self.t, self.st, m.totals)
        v = self.verdict
        v["checks"].update(checks)
        v["failed"] += [k for k, (x, lim) in checks.items() if not x < lim] + [k for k, x in zero.items() if x != 0]
        v.update(balance=terms, gas_totals=g)

    def serve(self, conn):
        """The whole protocol; returns the reason of the end, "complete" if the terminal state was confirmed."""
        link = conn.link() if hasattr(conn, "link") else e1_wire.Link(conn)
        try:
            self.greet(link.next(), link)
            for n in range(-1, self.N):
                m = link.next()
                self.check(m, n)
                if n >= 0:
                    self.settle(m)
                self.pk = None if n + 1 == self.N else self.t.predict(self.st, e1_target.Feedback(m.A_open, self.last, m.open_now, m.seg if n >= 0 else None), self.st.t, self.dt)
                self.note(self.pk.pieces if self.pk else [])
                link.packet(self.st.D, self.st.R, None if self.pk is None else self.pk.v)
            self.close_run(link.next())
            link.confirm()
            self.confirmed = True
            return "complete"
        except (OSError, Refused, ValueError, e1_target.E1Error, ArithmeticError) as e:
            why = f"{type(e).__name__}: {e}"
            if getattr(e, "state", None):
                self.note([e.state["pieces"]])
            if hasattr(conn, "failure") and not isinstance(e, OSError):
                conn.failure({"ended": why, "settled": self.st.n, "t_s": self.st.t, **getattr(e, "state", {})})
        except Exception as e:  # noqa: BLE001 (whatever happened, the gas must stop)
            why = f"unexpected {type(e).__name__}: {e}"
        try:
            link.fail()
        except OSError:
            pass
        return why

    def finish(self, why):
        """Last states and the summary; the exit code."""
        self.confirmed &= why == "complete"
        v = self.verdict or {}
        rc = 1 if not self.confirmed else 2 if v["failed"] else 0  # num (exit codes)
        if self.out:
            if not self.confirmed:
                self.keep()
            for f in (*self.files.values(), self.csv, self.roots):
                f.close()
            write_json(self.out / "e1_summary.json", {"complete": self.confirmed, "member_checks_passed": rc == 0, 
                       "open_gates": OPEN_GATES, "ended": why, "exit_code": rc,
                       "intervals": self.st.n, "intervals_total": self.N, "segments": self.next_segment,
                       "gas_exit_code": "not known here; the launcher must confirm it", **v})
        return rc


def dtype(row):
    return np.dtype([(k, "<i8" if np.asarray(x).dtype.kind in "iub" and k[-3:] != "sha" else "u1" if k[-3:] == "sha" else "<f8", np.shape(x))
                     for k, x in row.items()])


def read_rows(out):
    d = json.loads((Path(out) / "e1_meta.json").read_text())["rows_dtype"]
    return np.fromfile(Path(out) / "e1_rows.bin", np.dtype([(k, t, tuple(s)) for k, t, s in d]))


def write_json(path, d):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=1, default=float))
    os.replace(tmp, path)


def target(cfg, eos_path):
    las, r, mat, pe, bp = tb.setup(cfg)
    require(pe == "near_critical_v2" and bp and cfg["target"].get("crater_collimation") == "growing",
            "E1 replaces near_critical_v2 with back pressure and the growing crater; the case asks for something else")
    return e1_target.E1Target(mat, las, r, e1_eos.E1Eos(eos_path, mat, P.get("T_ambient")))


def table_hashes(tables, pinned):
    h = {k: sha((tables / k).read_bytes()) for k in PINNED}
    if pinned:
        for k, x in h.items():
            require(x == PINNED[k], f"{k} is {x}, registered {PINNED[k]}")
    return h


def describe(ses, cfg, hashes, pinned):
    """Everything needed to repeat the run. The layout of the rows is taken from a discarded interval."""
    root = Path(P.__file__).resolve().parents[2]  # num (index)
    src = {f.name: sha(f.read_bytes()) for f in map(Path, (__file__, e1_target.__file__, e1_eos.__file__, e1_wire.__file__, tm.__file__, tb.__file__))}
    probe = Session(ses.t, 1, ses.dt, b"", b"")
    probe.pk = pk = ses.t.predict(probe.st, e1_target.Feedback(ses.t.A), 0.0, ses.dt)
    probe.settle(e1_wire.Settle(0, 0, 1, 1, 0.0, ses.dt, ses.dt, pk.prov, ses.t.A, None, None))
    d = dtype(probe.row)
    return {"protocol": [e1_wire.MAGIC.decode(), e1_wire.VERSION], "intervals": ses.N, "dt_s": ses.dt, "case": cfg, "tables_sha256": hashes,
            "tables_registered": pinned, "source_sha256": src, "registry_sha256": sha((root / "data/params/registry.yaml").read_bytes()),
            "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "numba": numba.__version__},
            "s_J_kg": ses.t.eos.s, "p_b_Pa": ses.t.eos.p_b, "r_m": ses.t.r.tolist(), "A_m2": ses.t.A.tolist(), "dz_m": ses.t.dz.tolist(),
            "rows_dtype": [(k, d[k].base.str, list(d[k].shape)) for k in d.names]}


def replay(out, tables, receipts=None):
    """Measured receipts of a run through a fresh target. receipts: default as the launcher places it, ../run/e1_receipts.bin. Largest relative differences against the record (limit 1e-9)."""
    meta, old = json.loads((out / "e1_meta.json").read_text()), json.loads((out / "e1_summary.json").read_text())
    require(meta["protocol"] == [e1_wire.MAGIC.decode(), e1_wire.VERSION], f"protocol {meta['protocol']}")
    h = table_hashes(tables, False)
    require(h == meta["tables_sha256"], "tables differ from the recorded ones")
    tgt, rec, rows = target(meta["case"], tables / "eos.bin"), Recorded(out / "e1_journal.bin", receipts or out.parent / "run/e1_receipts.bin"), read_rows(out)
    ses = Session(tgt, meta["intervals"], meta["dt_s"], *(bytes.fromhex(h[k]) for k in PINNED))
    diff = {"store_J": 0.0, "cells_differing": 0}

    settle = ses.settle

    def compare(m):
        settle(m)
        a, b = ses.row["store_J"], rows["store_J"][ses.st.n - 1]
        diff["store_J"] = max(diff["store_J"], float(np.abs(a - b).sum() / max(np.abs(b).sum(), 1e-300)))  # num (guard)
        diff["cells_differing"] += not np.array_equal(ses.row["H_sha"], rows["H_sha"][ses.st.n - 1])
    ses.settle = compare
    why = ses.serve(rec)
    require(why == old["ended"] and ses.st.n == old["intervals"] == len(rows), f"replay ended with {why!r} after {ses.st.n}, record {old['ended']!r} after {old['intervals']}")
    a, b = ses.verdict["totals"], old["totals"]
    diff["totals"] = max(abs(a[k] - b[k]) / max(old["abs_totals"][k + "_abs"], 1e-300) for k in (*e1_target.RECEIPT[:12], "Q_bot_J"))  # num (guard, index)
    diff["replies_identical"] = rec.sent == rec.s
    diff["passed"] = max(diff["store_J"], diff["totals"]) < e1_target.LIMIT
    return diff


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", type=Path)
    ap.add_argument("--tables", type=Path, required=True, help="directory of the eos.bin and opt.bin given to PLUTO")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--t-end-ns", type=float, help="PLUTO tstop")
    ap.add_argument("--dt-ns", type=float, default=None, help="exchange interval; default: the case's dt_ns")
    ap.add_argument("--port", type=int, default=0)
    ap.add_argument("--port-file", type=Path, help="JSON {port, intervals, dt_s} for lip_tables/e1.txt, written once the target is ready")
    ap.add_argument("--unregistered-tables", action="store_true", help="tests: accept tables other than the archived ones")
    ap.add_argument("--accept-timeout", type=float, default=600.0)  # num
    ap.add_argument("--replay", type=Path, help="output directory of an earlier run")
    ap.add_argument("--receipts", type=Path, help="replay: e1_receipts.bin of the gas; default ../run/e1_receipts.bin beside the output directory")
    a = ap.parse_args(argv)
    if a.replay:
        d = replay(a.replay, a.tables, a.receipts)
        print(json.dumps(d))
        return 0 if d["passed"] else 1
    if None in (a.case, a.out, a.t_end_ns, a.port_file):
        ap.error("--case, --out, --t-end-ns and --port-file are required")
    cfg = P.resolve(yaml.safe_load(a.case.read_text(encoding="utf-8")))
    dt_ns = cfg["numerics"]["dt_ns"] if a.dt_ns is None else a.dt_ns
    N = round(a.t_end_ns / dt_ns)
    require(N >= 1 and near(N * dt_ns, a.t_end_ns), f"{a.t_end_ns} ns is not a whole number of intervals of {dt_ns} ns")
    pinned = not a.unregistered_tables
    hashes = table_hashes(a.tables, pinned)
    a.out.mkdir(parents=True, exist_ok=True)
    ses = Session(target(cfg, a.tables / "eos.bin"), N, dt_ns * 1e-9, *(bytes.fromhex(hashes[k]) for k in PINNED), out=a.out)  # math (ns -> s)
    ses.warm_up()
    write_json(a.out / "e1_meta.json", describe(ses, cfg, hashes, pinned))
    why = "no gas solver connected"
    with socket.socket() as srv, open(a.out / "e1_journal.bin", "xb") as journal:
        srv.bind(("127.0.0.1", a.port))
        srv.listen(1)
        srv.settimeout(a.accept_timeout)
        write_json(a.port_file, {"port": srv.getsockname()[1], "intervals": N, "dt_s": ses.dt})
        try:
            c, _ = srv.accept()
        except TimeoutError:
            c = None
        if c:
            with c:
                c.settimeout(3600.0)  # num (s; a stalled client ends the session)
                c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                tape = Tape(c, journal, 1 << 28)  # num (bytes)
                why = ses.serve(tape)
                if why == "complete":
                    why = after(c)
                tape.flush(True)
    rc = ses.finish(why)
    print(json.dumps({"complete": ses.confirmed, "intervals": ses.st.n, "intervals_total": N, "ended": why,
                      "failed": (ses.verdict or {}).get("failed"), "exit_code": rc}))
    return rc


def after(c):
    """The gas may still fail after the confirmation, while it closes its files: wait until it is gone. A reset is how some
    systems end a process that never closes its socket; a crash looks the same, hence the exit code in the launcher."""
    try:
        return "complete" if not c.recv(1) else "the gas solver sent a message after the terminal state"
    except ConnectionResetError:
        return "complete"
    except OSError as e:
        return f"{type(e).__name__} after the terminal state: {e}"


if __name__ == "__main__":
    try:
        code = main()
    except Refused as e:
        raise SystemExit(f"refused: {e}") from None
    raise SystemExit(code)
