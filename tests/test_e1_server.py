"""E1 target server against a scripted client. The gas is one closed cell per ring with a leak: no plume physics, but every amount
it books is an exchange that happened, so the global balance of the specification must close."""
import hashlib
import json
import math
import os
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pytest
from numba import njit

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
import e1_retained  # noqa: E402
from lipsim.target import e1_eos as ee  # noqa: E402
from lipsim.target import e1_server as es  # noqa: E402
from lipsim.target import e1_target as et  # noqa: E402

CASE = ROOT / "configs/cases/v1rsxgpe2_pr_high.yaml"
Q = {k: i for i, k in enumerate(et.RECEIPT)}
DT, NR, NQ = 0.05 * 1e-9, 24, len(et.RECEIPT)
P0 = 101325.0


@njit
def cell_step(tab, sat, M, U, A, pk, dt, ns, rec, out, V, leak, heat, kap, P, X):
    """ns substeps of all cells (M kg/m2, U J/m2, height V). heat: laser absorbed, W/m2. out: leaked kg, J; absorbed J.
    P, X: pressures and wall heat, condensate (kg, J, kinetic) of every substep."""
    h = dt / ns
    for i in range(len(M)):
        Ts, rv, b, JP = pk[0, i], pk[3, i], pk[4, i], pk[6, i]
        for m in range(ns):
            rho, lo, hi = M[i] / V, 1050.0, 19800.0
            for _ in range(45):
                T = 0.5 * (lo + hi)
                if ee.eos_e(tab, rho, T, 1.0) < U[i] / M[i]:
                    lo = T
                else:
                    hi = T
            p = ee.eos_p(tab, rho, T, 1.0)
            rec[12, i] += p / ns
            P[m, i] = p
            if JP > 0:
                u = JP / rv
                for q, x in ((3, JP), (4, JP * (b + 0.5 * u * u)), (5, JP * 0.5 * u * u)):
                    rec[q, i] += x * h * A[i]
                M[i] += JP * h
                U[i] += JP * h * (b + 0.5 * u * u)
            k = ee.knight_state(tab, sat, Ts, p)
            if k[4] > 0:
                for q, x in ((0, k[4]), (1, k[4] * k[5]), (2, k[4] * 0.5 * k[3] ** 2)):
                    rec[q, i] += x * h * A[i]
                M[i] += k[4] * h
                U[i] += k[4] * h * k[5]
            elif JP == 0 and p > P0 and T > 2500:
                j = rho * math.sqrt(sat.R * T / (2 * math.pi)) - ee.psat(sat, Ts) / math.sqrt(2 * math.pi * sat.R * Ts)
                if j > 0:
                    dm, bc = min(j * h, 0.1 * M[i]), ee.eos_e(tab, rho, T, 1.0) + 0.5 * p / rho
                    M[i] -= dm
                    U[i] -= dm * bc
                    rec[6, i] += dm * A[i]
                    rec[7, i] += dm * bc * A[i]
                    X[1, m, i], X[2, m, i] = dm * A[i], dm * bc * A[i]
            if T > 2500:
                q = min(kap * (T - Ts) / (0.5 * V) * h, 0.05 * U[i])
                U[i] -= q
                rec[9, i] += q * A[i]
                X[0, m, i] = q * A[i]
            if p > P0:
                f = min(leak * math.sqrt(p / rho) * (1 - P0 / p) * h / V, 0.2)
                out[0] += f * M[i] * A[i]
                out[1] += f * (U[i] + p * V) * A[i]
                M[i] *= 1 - f
                U[i] -= f * (U[i] + p * V)
            if T < 12000:
                U[i] += heat[m, i] * h
                out[2] += heat[m, i] * h * A[i]


def light(t, x):
    """Incident intensity at the column centres."""
    sg, w = t.laser.fwhm / (2 * math.sqrt(2 * math.log(2))), t.laser.w
    return t.laser.E / (sg * math.sqrt(2 * math.pi)) * math.exp(-0.5 * ((x - t.laser.t_peak) / sg) ** 2) * 2 / (math.pi * w * w) * np.exp(-2 * centres(t.r) ** 2 / (w * w))


def centres(r):
    return np.concatenate([[0.25 * r[1]], r[1:]])     # inside the first column


def records(dur, p, tau, X, on=1):
    """Segment records of the message, one column per ring."""
    b = b""
    for m in range(len(dur)):
        b += struct.pack("<d", dur[m]) + p[m].astype("<f8").tobytes() + np.full(NR, tau, "<f8").tobytes() + np.full(NR, on, "u1").tobytes() + X[:, m].astype("<f8").tobytes()
    return b


def halves(rec):
    """Two equal segments of a receipt."""
    X = np.stack([rec[Q[k]] for k in ("W_J", "C_kg", "C_J", "C_kin_J")])[:, None].repeat(2, 1) / 2
    return records([DT / 2] * 2, rec[[Q["p_mean"]] * 2], rec[Q["trans_mean"], 0], X)


class OneCell:
    seg = None

    def __init__(self, tgt, tau=0.8, V=2e-5):
        self.t, self.tau, self.V, e = tgt, tau, V, tgt.eos
        rho = e.root(3000.0, P0)
        self.M, self.out = np.full(NR, rho * V), np.zeros(3)
        self.U = self.M * e.e(rho, 3000.0)
        self.start = [float((x * tgt.A).sum()) for x in (self.U, self.M)]
        self.sums, self.L_inc = np.zeros(NQ), 0.0

    def receipt(self, n, pk):
        rec, t, ns = np.zeros((NQ, NR)), self.t, 5
        top = np.array([light(t, (n + m / ns) * DT) for m in range(ns)])     # at the segment starts, column centres
        P, X = np.zeros((ns, NR)), np.zeros((4, ns, NR))
        cell_step(t.eos.tab, t.eos.sat, self.M, self.U, t.A, pk, DT, ns, rec, self.out, self.V, 1.0, 0.5 * (1 - self.tau) * top, 1.0, P, X)
        self.seg = records(np.full(ns, DT / ns), P, self.tau, X)
        top = top.mean(0)
        rec[Q["L_J"]] = pk[1] * self.tau * top * t.A * DT
        rec[Q["open_m2s"]], rec[Q["trans_mean"]] = t.A * DT, self.tau
        self.L_inc += float((top * t.A).sum() * DT)
        self.sums += rec.sum(1)
        return rec

    def totals(self, N, wrong=None):
        g = dict.fromkeys(es.TOTALS, 0.0)
        E, M = (float((x * self.t.A).sum()) for x in (self.U, self.M))
        g.update(t_ns=N * DT * 1e9, E_g_J=E, M_Cu_kg=M, M_g_kg=M, E_g0_J=self.start[0], M_Cu0_kg=self.start[1], M_g0_kg=self.start[1], s_J_kg=self.t.eos.s,
                 O_kg=self.out[0], O_Cu=self.out[0], O_J=self.out[1], L_g_J=self.out[2], L_inc_J=self.L_inc,
                 **{("L_t_J" if k == "L_J" else k): self.sums[Q[k]] for k in et.RECEIPT[:11]})
        g["L_esc_J"] = g["L_inc_J"] - g["L_g_J"] - g["L_t_J"]
        g.update(wrong or {})
        return np.array([g[k] for k in es.TOTALS])


class Quiet:
    """No exchange but the given one: change(n, rec, pk). The gas inventory pays for it."""
    seg = None

    def __init__(self, tgt, change=lambda n, rec, pk: None):
        self.t, self.change, self.sums = tgt, change, np.zeros(NQ)

    def receipt(self, n, pk):
        rec = np.zeros((NQ, NR))
        rec[Q["open_m2s"]], rec[Q["p_mean"]], rec[Q["trans_mean"]] = self.t.A * DT, P0, 1.0
        self.change(n, rec, pk)
        self.sums += rec.sum(1)
        return rec

    def totals(self, N):
        q = dict(zip(et.RECEIPT, self.sums))
        g = dict.fromkeys(es.TOTALS, 0.0)
        g.update({("L_t_J" if k == "L_J" else k): q[k] for k in et.RECEIPT[:11]})
        dM = q["K_kg"] + q["P_kg"] - q["C_kg"]
        g.update(t_ns=N * DT * 1e9, s_J_kg=self.t.eos.s, L_inc_J=q["L_J"], M_Cu_kg=dM, M_g_kg=dM,   # inventories relative to the start
                 E_g_J=q["K_J"] + q["P_J"] - q["C_J"] - q["W_J"])
        return np.array([g[k] for k in es.TOTALS])


def head(kind, n, count, magic=b"LIPSYNE1", version=2):
    return struct.pack("<8s4i", magic, kind, n, count, version)


class Client:
    """Bytes as in docs/E1_WIRE.md, written without the server's codec."""
    def __init__(self, port):
        self.c, self.got = socket.create_connection(("127.0.0.1", port), timeout=60), b""
        self.said = b""

    def get(self, n):
        b = b""
        while len(b) < n:
            k = self.c.recv(n - len(b))
            if not k:
                raise ConnectionError("server closed")
            b += k
        self.got += b
        return b

    def push(self, b):
        self.c.sendall(b)
        self.said += b

    def ask(self, b):
        self.push(b)
        magic, *h = struct.unpack("<8s4i", self.get(24))
        assert magic == b"LIPSYNE1"
        return h

    def floats(self, n):
        return np.frombuffer(self.get(8 * n), "<f8")


def hello(srv, N, dt=DT, eos=None, opt=None, **sat):
    s, e = {**srv.sat, **sat}, np.concatenate([[0.0], 0.5 * (srv.r[1:] + srv.r[:-1]), [1.5 * srv.r[-1] - 0.5 * srv.r[-2]]])
    return head(0, N, NR) + struct.pack("<5d", dt, s["p0"], s["Lv"], s["Tb"], s["R"]) + (eos or srv.sha["eos.bin"]) + (opt or srv.sha["opt.bin"]) + centres(srv.r).astype("<f8").tobytes() + e.astype("<f8").tobytes()


def settle(n, rec, A, first=None, segments=2, steps=2, t=None, covered=DT, count=NR, seg=None):
    if n < 0:
        ids, clock = (0, 0, 0), (0.0, 0.0, 0.0)
    else:
        ids, clock = (segments * n if first is None else first, segments, steps), (*(t or (n * DT, (n + 1) * DT)), covered)
    return head(1, n, count) + struct.pack("<3q3d", *ids, *clock) + rec.astype("<f8").tobytes() + A.astype("<f8").tobytes() + bytes([1]) * NR \
        + (b"" if n < 0 else seg or halves(rec))


class Server(threading.Thread):
    """main() of the server in this process (the kernels are compiled once)."""
    def __init__(self, d, tables, tgt, N):
        super().__init__(daemon=True)
        self.d, self.N, self.rc = d, N, None
        self.sat, self.r = tgt.eos.sat._asdict(), tgt.r
        self.sha = {k: bytes.fromhex(es.sha((tables / k).read_bytes())) for k in es.PINNED}
        self.args = ["--case", CASE, "--tables", tables, "--unregistered-tables", "--out", d / "out", "--t-end-ns", N * 0.05, "--port-file", d / "port.json"]
        self.start()
        t0 = time.time()
        while not (d / "port.json").exists():
            assert self.is_alive() and time.time() - t0 < 60
            time.sleep(0.01)
        self.port = json.loads((d / "port.json").read_text())
        assert self.port["intervals"] == N and self.port["dt_s"] == DT

    def run(self):
        self.rc = es.main(list(map(str, self.args)))

    def end(self):
        self.join(30)
        assert not self.is_alive()
        (self.d / "run").mkdir()
        (self.d / "run/e1_receipts.bin").write_bytes(self.client.said)
        return self.rc, json.loads((self.d / "out/e1_summary.json").read_text())


@pytest.fixture(scope="module")
def tables(tmp_path_factory):
    d = tmp_path_factory.mktemp("tables")
    shutil.copy(ROOT / "tests/data/e1_eos_Y1.bin", d / "eos.bin")
    (d / "opt.bin").write_bytes(b"not read by the target, only its hash counts")
    return d


@pytest.fixture(scope="module")
def tgt(tables):
    return es.target(es.P.resolve(es.yaml.safe_load(CASE.read_text())), tables / "eos.bin")


def play(srv, gas, tamper=lambda n, b: b, stop=None):
    """The gas side of a run: tamper(n, message) may change what is sent (n = N: terminal). Returns client and last status."""
    c, N, A = Client(srv.port["port"]), srv.N, gas.t.A
    srv.client = c
    c.hello = c.ask(tamper("hello", hello(srv, N)))
    if c.hello[0]:
        return c, c.hello
    c.floats(2 + NR)
    assert c.get(32) == srv.sha["eos.bin"]
    assert struct.unpack("<q", c.get(8)) == (NR,)
    assert np.array_equal(np.frombuffer(c.get(8 * NR), "<i4"), np.tile(np.arange(NR), 2)) and np.allclose(c.floats(NR), gas.t.A, rtol=1e-12, atol=0)
    pk, c.geo = None, []
    for n in range(-1, N):
        rec = np.zeros((NQ, NR)) if n < 0 else gas.receipt(n, pk)
        h = c.ask(tamper(n, settle(n, rec, A, seg=gas.seg, segments=5 if gas.seg else 2)))
        if h[0]:
            return c, h
        assert h == [0, n + 1, NR, 7 if n < N - 1 else 0]
        c.geo.append(c.floats(2))
        if n < N - 1:
            pk = c.floats(7 * NR).reshape(7, NR)
        if n == stop:
            return c, h
    return c, c.ask(tamper(N, head(2, N, len(es.TOTALS)) + struct.pack("<d", N * DT) + gas.totals(N).astype("<f8").tobytes()
                          + hashlib.sha256(c.said).digest() + hashlib.sha256(c.got).digest()))


def test_full_run(tables, tgt, tmp_path):
    """75 ns with phase explosion: every ledger closes, the journal alone repeats the target, and a wrong ledger is found."""
    N = 1500
    srv, gas = Server(tmp_path, tables, tgt, N), OneCell(tgt)
    t0 = time.time()
    c, h = play(srv, gas)
    assert h == [0, N, 0, 0]
    c.c.close()
    rc, s = srv.end()
    print("\n  s per interval", (time.time() - t0) / N, {k: "%.3g / %g" % tuple(v) for k, v in s["checks"].items()}, s["balance"])
    assert rc == 0 and s["member_checks_passed"] and s["complete"] and s["open_gates"] == es.OPEN_GATES and s["ended"] == "complete" and s["intervals"] == N and s["segments"] == 5 * N, s["failed"]
    T, out = s["totals"], tmp_path / "out"
    assert min(T[k] for k in ("K_kg", "P_kg", "C_kg", "L_J")) > 0 and T["P_J"] > 0.05 * T["L_J"]
    rows = es.read_rows(out)
    assert len(rows) == N and (np.diff(rows["n"]) == 1).all() and rows["t"][-1] == N * DT
    for k in ("K_kg", "P_J", "W_J"):
        np.testing.assert_allclose(rows[k].sum(), gas.sums[Q[k]], rtol=1e-12)
    np.testing.assert_allclose(c.geo[1:], np.c_[rows["D"], rows["R"]], rtol=0)
    H = np.fromfile(out / "e1_states.bin").reshape(-1, 2 + NR * len(tgt.dz))
    last = H[(H[:, 0] == N) & (H[:, 1] == 0)][0, 2:]
    assert es.sha(last.tobytes()) == bytes(rows["H_sha"][-1]).hex() and set(H[:, 1]) == {0, 1}
    np.testing.assert_allclose(rows["store_J"][-1], tgt.mat.rho * (last.reshape(NR, -1) * tgt.dz).sum(1) * tgt.A, rtol=1e-12)
    # surface searches: one bracketed rising root per ring and interval in the rows, the whole search where there were several
    B = {k: rows["root"][:, i] for i, k in enumerate(et.ROOT)}
    assert (B["direction"] == 1).all() and (B["r_lo"] <= 0).all() and (B["r_hi"] >= 0).all() and (B["Hf_saved"][0] == 0).all() and rows["solutions"].min() == 1
    seen = [json.loads(x) for x in (out / "e1_roots.jsonl").read_text().splitlines()]
    assert {(d["n"], d["ring"]) for d in seen if d["stage"] == "packet"} == {(int(n), int(i)) for n, i in zip(*np.nonzero(rows["solutions"] > 1))}
    assert all(d["failure"] is None and d["Hf_saved"] == B["Hf_saved"][d["n"], d["ring"]] and d["x"] == B["x"][d["n"], d["ring"]] for d in seen)
    print(f"\n  several roots: {len(seen)}", end="")
    # retained energy from the same records
    d, hist = e1_retained.member(out, tmp_path / "run")
    assert d["X_end_J"] == pytest.approx(s["excess_end_J"], rel=1e-12) and d["rings"]["T1_K"] == s["peak"]["T_cell"] and d["rings"]["X_peak_J_m2"] == s["peak"]["excess_J_m2"]
    assert d["balance_defect"] < 1e-12 and 0 < d["veto_P_kg"] < T["P_kg"] and d["area_time_m2s"]["blocked"] == pytest.approx(T["blocked_m2s"], rel=1e-12)
    F0 = T["L_J"] + T["W_J"] - T["K_J"] - T["P_J"] + T["C_J"] + tgt.eos.s * (T["K_kg"] + T["P_kg"] - T["C_kg"])
    assert (hist["F0"].sum(0) * e1_retained.BIN_NS * 1e-9 * tgt.A).sum() == pytest.approx(F0, rel=1e-9)
    # replay from the journal; the recorded answers are what the client received
    d = es.replay(out, tables)
    assert d["passed"] and d["replies_identical"] and d["cells_differing"] == 0 and d["store_J"] == d["totals"] == 0
    rec = es.Recorded(out / "e1_journal.bin", tmp_path / "run/e1_receipts.bin")
    assert rec.s == c.got and bytes(rec.c) == c.said and (out / "e1_journal.bin").stat().st_size < 0.2 * len(c.said)
    bad = bytearray(c.said)
    bad[len(bad) // 2] ^= 1
    (tmp_path / "bad.bin").write_bytes(bad)
    for f in ("bad.bin", "short.bin"):
        (tmp_path / "short.bin").write_bytes(c.said[:-1])
        with pytest.raises(es.Refused, match="requests differ"):
            es.replay(out, tables, tmp_path / f)
    assert es.main(["--replay", str(out), "--tables", str(tables)]) == 0
    # sensitivity of the balance: 2% of the absorbed energy, one lost packet, wrong mass, a repaired cell
    ses = es.Session(tgt, N, DT, *srv.sha.values())
    assert ses.serve(rec) == "complete"
    L = T["L_J"]
    for wrong, name in (({"O_J": gas.out[1] + 0.02 * (L + gas.out[2])}, "R_E_over_L"), ({"P_kg": T["P_kg"] * (1 + 1e-8)}, "packet_totals"),
                        ({"O_Cu": gas.out[0] + 0.02 * (T["K_kg"] + T["P_kg"] + T["C_kg"])}, "Cu_mass"), ({"L_esc_J": 0.0}, "laser_split"),
                        ({"rejected_P_kg": 1e-6 * T["P_kg"]}, "unexplained_offer"), ({"tally_defect": -1.0}, "gas_tally")):
        x, lim = es.balance(tgt, ses.st, gas.totals(N, wrong))[0][name]
        assert x > lim, name
    assert es.balance(tgt, ses.st, gas.totals(N, {"repair_n": 1.0}))[1]["repair_n"] == 1


def swap(b, at, fmt, x):
    b = bytearray(b)
    struct.pack_into(fmt, b, at, x)
    return bytes(b)


RECEIPTS = 24 + 48                                # header, ids and clock
SEG = RECEIPTS + 8 * 15 * NR + NR                 # first segment record
field = lambda k, ring=0: RECEIPTS + 8 * (Q[k] * NR + ring)   # noqa: E731
BAD = {
    "R1 client": ("hello", lambda b: b"LIPSYNC1" + struct.pack("<3id", 0, 5, 0, DT), "not an E1"),
    "other version": ("hello", lambda b: swap(b, 20, "<i", 1), "not an E1"),
    "no hello": ("hello", lambda b: head(2, 4, 0) + bytes(72), "same record"),
    "intervals": ("hello", lambda b: swap(b, 12, "<i", 5), "clock differs"),
    "interval length": ("hello", lambda b: swap(b, 24, "<d", DT * (1 + 1e-9)), "clock differs"),
    "latent heat": ("hello", lambda b: swap(b, 40, "<d", 4.8e6), "Lv differs"),
    "eos table": ("hello", lambda b: swap(b, 70, "<B", b[70] ^ 1), "eos.bin differs"),
    "opt table": ("hello", lambda b: swap(b, 100, "<B", b[100] ^ 1), "opt.bin differs"),
    "exchange before the start": (-1, lambda b: swap(b, field("W_J"), "<d", 1e-9), "before the first interval"),
    "repeated interval": (2, lambda b: swap(b, 12, "<i", 1), "receipt 2 expected"),
    "skipped interval": (2, lambda b: swap(b, 12, "<i", 3), "receipt 2 expected"),
    "early terminal": (2, lambda b: head(2, 4, 0) + bytes(72), "same record"),
    "second hello": (2, lambda b: head(0, 4, 2) + bytes(104) + struct.pack("<5d", 1, 2, 0, 1.5, 3), "receipt 2 expected"),
    "unknown type": (2, lambda b: swap(b, 8, "<i", 9), "unknown message type"),
    "damaged header": (2, lambda b: b"X" + b[1:], "not an E1"),
    "fewer rings": (2, lambda b: swap(b, 16, "<i", 23)[:RECEIPTS + 8 * 15 * 23], "23 rings"),
    "absurd size": (2, lambda b: swap(b, 16, "<i", 2 ** 30), "rings"),
    "negative size": (2, lambda b: swap(b, 16, "<i", -1)[:RECEIPTS], "rings"),
    "missing segment": (2, lambda b: swap(b, 24, "<q", 5), "segments 5"),
    "clock gap": (2, lambda b: swap(b, 48, "<d", 2.1 * DT), "clock"),
    "uncovered time": (2, lambda b: swap(b, 64, "<d", DT * (1 - 1e-6)), "covered"),
    "not finite": (2, lambda b: swap(b, field("K_J"), "<d", math.nan), "non-finite"),
    "exposed area": (2, lambda b: swap(b, field("open_m2s", 15), "<d", 1.0), "open_m2s"),
    "energy without mass": (2, lambda b: swap(b, field("P_J"), "<d", 1e-9), "energy without mass"),
    "failed interval": (2, lambda b: swap(swap(b, field("K_kg"), "<d", 1e-12), field("K_J"), "<d", 1e-6), "recession"),
    "exposed areas": (2, lambda b: swap(b, SEG - NR - 8, "<d", 1.0), "A_open"),
    "mask": (2, lambda b: swap(b, SEG - NR, "<B", 0), "A_open"),
    "wall heat of a segment": (2, lambda b: swap(b, SEG + 8 + 17 * NR, "<d", 1e-9), "W_J differs"),
    "lost segment": (2, lambda b: swap(b, 32, "<q", 1)[:SEG + 8 + 49 * NR], "durations"),
    "columns too narrow": ("hello", lambda b: b[:-8 * (2 * NR + 1)] + (np.arange(NR) * 1e-7 + 5e-8).tobytes() + (np.arange(NR + 1) * 1e-7).tobytes(), "do not cover"),
    "terminal clock": (4, lambda b: swap(b, 24, "<d", 3 * DT), "terminal state at"),
    "terminal columns": (4, lambda b: swap(b, 16, "<i", 83)[:-72] + b[-64:], "83 totals"),
    "hello instead of terminal": (4, lambda b: head(0, 4, 2) + bytes(104) + struct.pack("<5d", 1, 2, 0, 1.5, 3), "terminal state expected"),
}


@pytest.mark.parametrize("name", BAD)
def test_refusals(name, tables, tgt, tmp_path):
    """Every damaged, repeated or misplaced message stops both sides: status 1 to the gas, exit code 1, the record is kept."""
    where, change, text = BAD[name]
    srv = Server(tmp_path, tables, tgt, 4)
    c, h = play(srv, Quiet(tgt), lambda n, b: change(b) if n == where else b)
    assert h[0] == 1
    with pytest.raises(ConnectionError):
        c.get(1)
    rc, s = srv.end()
    done = {"hello": 0, -1: 0, 2: 2, 4: 4}[where]
    assert rc == 1 and not s["complete"] and not s["member_checks_passed"] and text in s["ended"] and s["intervals"] == done, s["ended"]
    assert len(es.read_rows(tmp_path / "out")) == done and es.Recorded(tmp_path / "out/e1_journal.bin").s == c.got
    H = np.fromfile(tmp_path / "out/e1_states.bin").reshape(-1, 2 + NR * len(tgt.dz))
    F = es.Recorded(tmp_path / "out/e1_journal.bin").failure_record
    assert len(F) == 1 and F[0]["ended"] == s["ended"] and F[0]["settled"] == done
    assert (H[-2:, 0].max() if len(H) > 1 else H[-1, 0]) >= done


@pytest.mark.parametrize("how", ["between messages", "inside a message", "failure message", "before the terminal state", "message after the end"])
def test_lost_gas(how, tables, tgt, tmp_path):
    srv = Server(tmp_path, tables, tgt, 4)
    if how == "message after the end":
        c, h = play(srv, Quiet(tgt))
        assert h == [0, 4, 0, 0]
        c.push(head(3, 0, 0))
    else:
        c, h = play(srv, Quiet(tgt), stop=3 if "terminal" in how else 1)
        if how == "inside a message":
            c.push(settle(2, np.zeros((NQ, NR)), tgt.A)[:500])
        if how == "failure message":
            c.push(head(3, 0, 0))
    c.c.close()
    rc, s = srv.end()
    assert rc == 1 and not s["complete"] and s["intervals"] == (4 if "terminal" in how or "end" in how else 2)
    assert {"failure message": "reported a failure", "message after the end": "after the terminal"}.get(how, "closed the connection") in s["ended"]
    if how != "message after the end":
        assert es.replay(tmp_path / "out", tables)["passed"]      # an incomplete record can be repeated as well


@pytest.mark.parametrize("N", [1, 6])
def test_exchange_in_the_final_interval_only(N, tables, tgt, tmp_path):
    """Heat, deposit and evaporation in the last interval alone are settled like any others; nothing is left over."""
    def last(n, rec, pk):
        if n == N - 1:
            rec[Q["W_J"]] = 50.0 * tgt.A
            rec[Q["C_kg"]], rec[Q["C_J"]] = 1e-6 * tgt.A, 1e-6 * tgt.A * 1.5e6
            rec[Q["K_kg"]], rec[Q["K_J"]], rec[Q["K_kin_J"]] = 4e-6 * tgt.A, 4e-6 * tgt.A * 1.6e6, 4e-6 * tgt.A * 1e5
            rec[Q["L_J"]] = 2.0 * tgt.A
    srv, gas = Server(tmp_path, tables, tgt, N), Quiet(tgt, last)
    c, h = play(srv, gas)
    assert h == [0, N, 0, 0]
    c.c.close()
    rc, s = srv.end()
    rows, T = es.read_rows(tmp_path / "out"), s["totals"]
    assert s["complete"] and len(rows) == N and (rows["d"][:-1] == 0).all() and (rows["store_J"][:-1] == 0).all()
    np.testing.assert_allclose(rows["d"][-1], 3e-6 / tgt.mat.rho, rtol=1e-12)
    np.testing.assert_allclose(rows["store_J"][-1].sum(), T["W_J"] + T["L_J"] + T["C_J"] - T["K_J"] + tgt.eos.s * (T["K_kg"] - T["C_kg"]), rtol=1e-9)
    assert set(s["failed"]) == {"K_miss_kg", "K_miss_J", "L_miss_J"} and s["checks"]["settlement_tail"][0] < 1e-9 and max(s["checks"][k][0] for k in ("R_E_over_L", "Cu_mass", "packet_totals")) < 1e-6, s["failed"]


def test_unsolvable_interval_keeps_its_state(tables, tgt, tmp_path):
    """No surface temperature because the predicted condensate and evaporation exclude each other (R4): the member fails and the
    record holds what the ring was solving."""
    def heat(n, rec, pk):   # hot deposit, and a pressure at which evaporation starts at the temperature just reached
        rec[Q["C_kg"]], rec[Q["C_J"]] = 8e-5 * tgt.A, 8e-5 * 9e6 * tgt.A
        tgt.columns(tgt.r, es.e1_wire.ring_edges(tgt.r))
        st = tgt.initial()
        rec[Q["p_mean"]] = tgt.eos.psat(tgt.settle(st, rec, tgt.predict(st, et.Feedback(tgt.A), 0.0, DT))[1]["T_top"][0])
    srv = Server(tmp_path, tables, tgt, 4)
    c, h = play(srv, Quiet(tgt, heat))
    rc, s = srv.end()
    F = es.Recorded(tmp_path / "out/e1_journal.bin").failure_record[0]
    assert h[0] == 1 and rc == 1 and "exclude each other" in s["ended"] and F["ring"] == 0 and F["settled"] == s["intervals"] == 1
    d = json.loads((tmp_path / "out/e1_roots.jsonl").read_text().splitlines()[-1])
    assert d == F["pieces"] and d["roots"] == 0 and d["n"] == 1 and "exclude each other" in d["failure"] and any(a < 0 < b for a, b in zip(d["r_hi"], d["r_lo"][1:]))
    assert len(F["H_saved"]) == len(F["H_trial"]) == len(tgt.dz) and F["inputs"]["S"][0][2] > 0 and F["inputs"]["p"] > 0


def test_failed_check_is_not_a_pass(tables, tgt, tmp_path):
    """A complete run without any exchange: every transfer and state exactly zero, but undefined denominators cannot pass."""
    srv = Server(tmp_path, tables, tgt, 2)
    c, h = play(srv, Quiet(tgt))
    c.c.close()
    rc, s = srv.end()
    rows = es.read_rows(tmp_path / "out")
    assert all((rows[k] == 0).all() for k in (*et.RECEIPT[:11], "d", "store_J", "excess_J_m2", "residual_J", "lag_J", "D")) and (rows["T_top"] == tgt.eos.T0).all()
    assert h[0] == 0 and rc == 2 and s["complete"] and not s["member_checks_passed"] and "lag_defect" in s["failed"] and "R_E_over_L" in s["failed"]


def test_command_line(tables, tgt, tmp_path):
    """Exit codes of the process: refused tables, no gas, a second use of the output directory."""
    base = [sys.executable, "-m", "lipsim.target.e1_server", "--case", CASE, "--tables", tables, "--out", tmp_path / "out", "--port-file", tmp_path / "p.json"]
    run = lambda *a: subprocess.run([*map(str, base), *map(str, a)], env={**os.environ, "PYTHONPATH": str(ROOT / "src")}, capture_output=True, text=True)  # noqa: E731
    p = run("--t-end-ns", 1)
    assert p.returncode == 1 and "registered" in p.stderr and not (tmp_path / "out").exists()
    p = run("--t-end-ns", 1.01, "--unregistered-tables")
    assert p.returncode == 1 and "whole number" in p.stderr
    p = run("--t-end-ns", 1, "--unregistered-tables", "--accept-timeout", 0.2)
    assert p.returncode == 1 and "no gas solver" in p.stdout and (tmp_path / "p.json").exists()
    assert not json.loads((tmp_path / "out/e1_summary.json").read_text())["complete"]
    with pytest.raises(FileExistsError):
        es.main([*map(str, base[3:]), "--t-end-ns", "1", "--unregistered-tables"])
