"""Wire format 2 of the E1 exchange (docs/E1_WIRE.md), server side. Field meaning: docs/E1_INTERFACE.md. No physics here.
Counterpart: pluto/lip/lip_sync_io.c (lip_e1_*)."""
import hashlib
import struct
from dataclasses import dataclass
from pathlib import Path

import numpy as np

MAGIC, VERSION = b"LIPSYNE1", 2
HELLO, SETTLE, TERMINAL, FAILURE = 0, 1, 2, 3
PACKET = ("Ts", "A", "Tlim", "rho_v", "h", "a", "J_P")
RECEIPT = ("K_kg", "K_J", "K_kin_J", "P_kg", "P_J", "P_kin_J", "C_kg", "C_J", "C_kin_J", "W_J", "L_J", "open_m2s", "p_mean", "trans_mean")
OVERLAP = ("W_J", "C_kg", "C_J", "C_kin_J")   # per overlap of a segment record
TOL = 1e-12                                   # num (docs/E1_WIRE.md, checks of a settle message)


@dataclass
class Hello:
    intervals: int
    dt: float
    p0: float
    Lv: float
    Tb: float
    R: float
    eos_sha: bytes
    opt_sha: bytes
    centres: np.ndarray   # m, all gas columns
    edges: np.ndarray


@dataclass
class Settle:
    """Receipt of interval n (n = -1: nothing yet, only A_open), segments first..first+segments-1, times in s."""
    n: int
    first: int
    segments: int
    steps: int
    t_from: float
    t_to: float
    covered: float
    receipt: np.ndarray   # [len(RECEIPT), nr]
    A_open: np.ndarray
    open_now: np.ndarray  # [nc] bool: the mask that A_open belongs to
    seg: np.ndarray       # [segments], fields of segment_dtype


@dataclass
class Terminal:
    n: int
    t: float
    totals: np.ndarray    # columns of e1_ledger.csv


def sha256(path) -> bytes:
    return hashlib.sha256(Path(path).read_bytes()).digest()


def segment_dtype(nc, no):
    return np.dtype([("duration", "<f8"), ("p", "<f8", (nc,)), ("trans", "<f8", (nc,)), ("open", "u1", (nc,)), *((k, "<f8", (no,)) for k in OVERLAP)])


def ring_edges(r):
    r = np.asarray(r, float)
    return np.concatenate([[0.0], 0.5 * (r[:-1] + r[1:]), [r[-1] + 0.5 * (r[-1] - r[-2])]])


def overlaps(r, edges):
    """Ordered nonzero annular overlaps of the gas columns with the target rings: column[no], ring[no], area[no] in m^2."""
    e = ring_edges(r)
    lo, hi = np.maximum(edges[:-1, None], e[:-1]), np.minimum(edges[1:, None], e[1:])
    i, k = np.nonzero(hi > lo)
    lo, hi = lo[i, k], hi[i, k]
    return i, k, np.pi * (hi - lo) * (hi + lo)


def at_rings(r, centres, v):
    """Column means on the ring centres: linear, constant inside the first column centre, extrapolated beyond the last one."""
    i = np.clip(np.searchsorted(centres, r), 1, len(centres) - 1)
    w = (r - centres[i - 1]) / (centres[i] - centres[i - 1])
    return np.where(r <= centres[0], v[0], (1.0 - w) * v[i - 1] + w * v[i])


def check_settle(m, r, centres, edges, ov):
    """The segment records against each other and against the receipt; ValueError with the first contradiction."""
    col, ring, A = ov
    nr, g, x = len(r), m.seg, dict(zip(RECEIPT, m.receipt))
    area = np.pi * np.diff(ring_edges(r) ** 2)

    def need(ok, what):
        if not np.all(ok):
            raise ValueError(f"interval {m.n}: segment records: {what}")

    def ring_sum(v):
        return np.bincount(ring, v, nr)
    need(m.open_now <= 1, "mask of the next interval")
    need(abs(ring_sum(A * m.open_now[col]) - m.A_open) <= TOL * area, "A_open")
    if m.n < 0:
        need(len(g) == 0, "history before the first interval")
        return
    dt = g["duration"]
    need(len(g) >= 1 and all(np.isfinite(g[k]).all() for k in g.dtype.names if k != "open"), "missing or not finite")
    need(dt > 0, "duration")
    need(abs(dt.sum() - m.covered) <= TOL * m.covered, "durations do not add up to the covered time")
    need(g["open"] <= 1, "mask")
    need(g["p"] > 0, "pressure")
    need((g["trans"] >= 0) & (g["trans"] <= 1 + TOL), "transmission")
    need(g["C_kg"] >= 0, "negative condensate")
    need((g["C_kin_J"] >= 0) & (g["C_kin_J"] <= g["C_J"]) & ((g["C_kg"] > 0) | (g["C_J"] == 0)), "condensate energy")
    on = g["open"][:, col] != 0
    for k in OVERLAP:
        need(on | (g[k] == 0), f"{k} on a covered column")
        need(abs(ring_sum(g[k].sum(0)) - x[k]) <= TOL * ring_sum(abs(g[k]).sum(0)), f"{k} differs from the receipt")
    need(abs(ring_sum(A * (dt @ on)) - x["open_m2s"]) <= TOL * area * m.covered, "open_m2s")
    for k, name in (("p", "p_mean"), ("trans", "trans_mean")):
        mean = dt @ g[k] / m.covered
        need(abs(at_rings(r, centres, mean) - x[name]) <= TOL * mean.max(), name)


class Link:
    """conn: a connected socket. next() returns the next request, checked against docs/E1_WIRE.md; every reply must follow its request."""
    def __init__(self, conn):
        self.c, self.n = conn, None
        self.received, self.sent = hashlib.sha256(), hashlib.sha256()
        self.next_segment = 0

    def _get(self, n):
        b = bytearray()
        while len(b) < n:
            k = self.c.recv(n - len(b))
            if not k:
                raise ConnectionError("the gas solver closed the connection")
            b += k
        self.received.update(b)
        return bytes(b)

    def _f8(self, *shape):
        return np.frombuffer(self._get(8 * int(np.prod(shape))), "<f8").reshape(shape)  # num (bytes)

    def _put(self, b):
        self.sent.update(b)
        self.c.sendall(b)

    def next(self):
        before = self.received.copy()
        magic, kind, n, count, version = struct.unpack("<8s4i", self._get(24))  # num (bytes)
        if magic != MAGIC or version != VERSION:
            raise ValueError(f"not an E1 version {VERSION} client: {magic!r} {version}")
        self.n = n
        if kind == HELLO:
            if not 2 <= count <= 1 << 20:  # num (sanity)
                raise ValueError(f"{count} gas columns")
            self.hello = Hello(n, *struct.unpack("<5d", self._get(40)), self._get(32), self._get(32), self._f8(count), self._f8(count + 1))  # num (bytes)
            x, e = self.hello.centres, self.hello.edges
            if not (np.isfinite(e).all() and e[0] == 0 and np.all((e[:-1] < x) & (x < e[1:]))):
                raise ValueError("gas columns are not ordered from the axis")
            return self.hello
        if kind == SETTLE:
            ids, t = struct.unpack("<3q", self._get(24)), struct.unpack("<3d", self._get(24))  # num (bytes)
            if count != len(self.r) or not 0 <= ids[1] <= 10 ** 7 or ids[0] != self.next_segment:  # num (sanity)
                raise ValueError(f"interval {n}: {count} rings, segments {ids[0]}+{ids[1]} after {self.next_segment}")
            v, now, dt_ = self._f8(len(RECEIPT) + 1, count), np.frombuffer(self._get(len(self.hello.centres)), "u1"), self.segment
            m = Settle(n, *ids, *t, v[:-1], v[-1], now, np.frombuffer(self._get(dt_.itemsize * ids[1]), dt_))
            check_settle(m, self.r, self.hello.centres, self.hello.edges, self.overlaps)
            self.next_segment += ids[1]
            return m
        if kind == TERMINAL:
            m, sent = Terminal(n, struct.unpack("<d", self._get(8))[0], self._f8(count)), self.sent.digest()  # num (bytes)
            if (self._get(32), self._get(32)) != (before.digest(), sent):  # num (bytes)
                raise ValueError("the two sides do not hold the same record of the exchange")
            return m
        if kind == FAILURE:
            raise ConnectionError("the gas solver reported a failure")
        raise ValueError(f"unknown message type {kind}")

    def _reply(self, status, n, nr, nf, *arrays):
        self._put(struct.pack("<8s4i", MAGIC, status, n, nr, nf) + b"".join(np.asarray(a, "<f8").tobytes() for a in arrays))

    def welcome(self, s, p_b, r, eos_sha):
        """Also derives the overlaps (self.overlaps: column, ring, area), which the gas compares with its own."""
        self.r = np.array(r, float)
        self.overlaps = i, k, A = overlaps(self.r, self.hello.edges)
        self.segment = segment_dtype(len(self.hello.centres), len(A))
        self._reply(0, self.n, len(r), len(PACKET), [s, p_b], r)
        self._put(eos_sha + struct.pack("<q", len(A)) + i.astype("<i4").tobytes() + k.astype("<i4").tobytes() + A.astype("<f8").tobytes())

    def packet(self, D, R, fields):
        """fields: [len(PACKET), nr] for the next interval, None after the last one."""
        self._reply(0, self.n + 1, self.nr(fields), 0 if fields is None else len(PACKET), [D, R], [] if fields is None else fields)

    def nr(self, fields):
        self._nr = getattr(self, "_nr", 0) if fields is None else np.shape(fields)[1]
        return self._nr

    def confirm(self):
        self._reply(0, self.n, 0, 0)

    def fail(self):
        self._reply(1, self.n or 0, 0, 0)
