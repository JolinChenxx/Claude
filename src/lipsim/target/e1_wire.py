"""Wire format of the E1 exchange (docs/E1_WIRE.md), server side. Field meaning: docs/E1_INTERFACE.md. No physics here.
Counterpart: pluto/lip/lip_sync_io.c (lip_e1_*)."""
import hashlib
import struct
from dataclasses import dataclass
from pathlib import Path

import numpy as np

MAGIC, VERSION = b"LIPSYNE1", 1
HELLO, SETTLE, TERMINAL, FAILURE = 0, 1, 2, 3
PACKET = ("Ts", "A", "Tlim", "rho_v", "h", "a", "J_P")
RECEIPT = ("K_kg", "K_J", "K_kin_J", "P_kg", "P_J", "P_kin_J", "C_kg", "C_J", "C_kin_J", "W_J", "L_J", "open_m2s", "p_mean", "trans_mean")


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


@dataclass
class Terminal:
    n: int
    t: float
    totals: np.ndarray    # columns of e1_ledger.csv


def sha256(path) -> bytes:
    return hashlib.sha256(Path(path).read_bytes()).digest()


class Link:
    """conn: a connected socket. next() returns the next request; every reply must follow its request."""
    def __init__(self, conn):
        self.c, self.n = conn, None

    def _get(self, n):
        b = bytearray()
        while len(b) < n:
            k = self.c.recv(n - len(b))
            if not k:
                raise ConnectionError("the gas solver closed the connection")
            b += k
        return bytes(b)

    def next(self):
        magic, kind, n, count, version = struct.unpack("<8s4i", self._get(24))  # num (bytes)
        if magic != MAGIC or version != VERSION:
            raise ValueError(f"not an E1 version {VERSION} client: {magic!r} {version}")
        self.n = n
        if kind == HELLO:
            return Hello(n, *struct.unpack("<5d", self._get(40)), self._get(32), self._get(32))  # num (bytes)
        if kind == SETTLE:
            ids, t = struct.unpack("<3q", self._get(24)), struct.unpack("<3d", self._get(24))  # num (bytes)
            v = np.frombuffer(self._get(8 * (len(RECEIPT) + 1) * count), "<f8").reshape(-1, count)  # num (bytes)
            return Settle(n, *ids, *t, v[:-1], v[-1])
        if kind == TERMINAL:
            return Terminal(n, struct.unpack("<d", self._get(8))[0], np.frombuffer(self._get(8 * count), "<f8"))  # num (bytes)
        if kind == FAILURE:
            raise ConnectionError("the gas solver reported a failure")
        raise ValueError(f"unknown message type {kind}")

    def _reply(self, status, n, nr, nf, *arrays):
        self.c.sendall(struct.pack("<8s4i", MAGIC, status, n, nr, nf) + b"".join(np.asarray(a, "<f8").tobytes() for a in arrays))

    def welcome(self, s, p_b, r, eos_sha):
        self._reply(0, self.n, len(r), len(PACKET), [s, p_b], r)
        self.c.sendall(eos_sha)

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
