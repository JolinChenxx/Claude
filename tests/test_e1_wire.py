"""The server's codec (src/lipsim/target/e1_wire.py) fed with a complete exchange that was written without it, whole and damaged."""
import socket
import threading

import numpy as np
import pytest

import test_score_e1 as t
from lipsim.target import e1_wire as w
from test_e1_kernels import ideal


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    d = tmp_path_factory.mktemp("wire")
    return t.make(d / "a", ideal(d / "eos.bin"))


def serve(run):
    """What a server gets out of the exchange; it answers with the recorded packets."""
    a, b = socket.socketpair()
    a.settimeout(20)
    data, rep = ((run / f"run/{f}").read_bytes() for f in ("e1_receipts.bin", "e1_served.bin"))
    N, size = 40, w.struct.calcsize("<8s4i2d") + 56 * t.NR
    start = 40 + 8 * t.NR + 40 + 16 * len(t.OV[0])
    got = bytearray()

    def send():
        try:
            b.sendall(data)
        except OSError:
            pass

    def drain():
        try:
            while x := b.recv(1 << 16):
                got.extend(x)
        except OSError:   # the server refused
            pass
    ts = [threading.Thread(target=f, daemon=True) for f in (send, drain)]
    [x.start() for x in ts]
    out, link = [], w.Link(a)
    try:
        hello = link.next()
        link.welcome(t.S_, 3.38e8, t.R, hello.eos_sha)
        assert all(np.array_equal(x, y) for x, y in zip(link.overlaps[:2], t.OV)) and np.allclose(link.overlaps[2], t.OV[2], rtol=1e-12)
        for n in range(N + 1):
            out.append(link.next())
            x = np.frombuffer(rep[start + n * size:start + n * size + (size if n < N else 40)], "<f8", offset=24)
            link.packet(x[0], x[1], x[2:].reshape(7, t.NR) if n < N else None)
        out.append(link.next())
        link.confirm()
    finally:
        a.close()
        [x.join(5) for x in ts]
    return out, bytes(got), rep


def test_whole_exchange(run):
    out, got, rep = serve(run)
    assert got == rep and [m.n for m in out] == [*range(-1, 40), 40]
    assert sum(len(m.seg) for m in out[:-1]) == 80 and out[-2].open_now.sum() < t.NC and isinstance(out[-1], w.Terminal)


def bad(text):
    return pytest.raises(ValueError, match=text)


@pytest.mark.parametrize("change,text", [
    (t.record(8, lambda x: x[:1]), "covered time"),
    (t.record(8, lambda x: x[[0, 0, 1]]), "covered time"),
    (t.record(8, lambda x: x[[0, 0]]), "p_mean"),
    (t.record(8, lambda x: x[:0]), "missing"),
    (t.record(8, t.put("duration", 0, lambda v: -v)), "duration"),
    (t.record(8, t.put("p", (1, 3), lambda v: 1.0001 * v)), "p_mean"),
    (t.record(8, t.put("p", (1, 3), lambda v: 0.0)), "pressure"),
    (t.record(8, t.put("trans", (1, 3), lambda v: 1.1)), "transmission"),
    (t.record(8, t.put("trans", (1, 3), lambda v: 0.99 * v)), "trans_mean"),
    (t.record(8, t.put("open", (1, 3), lambda v: 0)), "covered column"),
    (t.record(39, t.put("open", (1, t.NC - 9), lambda v: 1)), "open_m2s"),
    (t.record(8, t.put("open", (1, 3), lambda v: 3)), "mask"),
    (t.record(8, t.put("W_J", (1, 3), lambda v: np.nan)), "not finite"),
    (t.record(8, t.put("W_J", (1, 3), lambda v: -v)), "W_J differs"),
    (t.record(8, t.put("C_kg", (1, -1), lambda v: -v)), "negative"),
    (t.record(8, t.put("C_kg", (1, -1), lambda v: 1.0001 * v)), "C_kg differs"),
    (t.record(8, t.put("C_J", (1, -1), lambda v: 0)), "condensate energy"),
    (t.receipt(8, "C_J", lambda v: 1.0001 * v, 20), "C_J differs"),
    (t.flip_next_mask, "A_open"),
    (t.lost_segment, "segments"),
    (t.patch("run/e1_receipts.bin", -1, b"\1"), "same record"),
    (t.patch("run/e1_receipts.bin", -40, b"\1"), "same record"),
])
def test_refused(change, text, run, tmp_path):
    d = t.Path(t.shutil.copytree(run, tmp_path / "a"))
    change(d)
    with bad(text):
        serve(d)


def test_old_client(run, tmp_path):
    d = t.Path(t.shutil.copytree(run, tmp_path / "a"))
    t.patch("run/e1_receipts.bin", 20, b"\1")(d)
    with bad("version 2"):
        serve(d)


def test_overlaps_of_uneven_columns():
    """Rings inside one column, columns inside one ring, common edges, floor outside the target."""
    r = np.array([0.5, 1.5, 2.5, 3.5])
    i, k, A = w.overlaps(r, np.array([0, 0.25, 1, 3.5, 4, 5]))
    assert list(zip(i, k)) == [(0, 0), (1, 0), (2, 1), (2, 2), (2, 3), (3, 3)]
    np.testing.assert_allclose(np.bincount(k, A), np.pi * np.diff(np.arange(5.0) ** 2), rtol=1e-15)
