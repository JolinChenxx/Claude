"""E1 gas side against a scripted server: prescribed packets, no target physics (docs/E1_INTERFACE.md, docs/E1_WIRE.md).
LIP_E1_EXE: a serial build with --test-hooks; LIP_TABLES; optional LIP_E1_MPI (wrapper that starts several ranks), LIP_E1_PROD_EXE."""
import os
import socket
import threading
from pathlib import Path

import numpy as np
import pytest

from lipsim.target import e1_wire as w
from test_e1_kernels import SAT, Eos, psat
from test_sync_coupling import outputs, pluto_run

NR, BOX = 24, 30
R = (np.arange(NR) + 0.5) * 28.0978e-6 / NR
EDGE = np.r_[0, (R[1:] + R[:-1]) / 2, 1.5 * R[-1] - 0.5 * R[-2]]
AREA = np.pi * np.diff(EDGE ** 2)
S0 = -5.18976052e6
Q = {k: i for i, k in enumerate(w.RECEIPT)}
pytestmark = pytest.mark.skipif(not (os.getenv("LIP_E1_EXE") and os.getenv("LIP_TABLES")), reason="set LIP_E1_EXE and LIP_TABLES")


@pytest.fixture(scope="module")
def eos():
    return Eos(Path(os.environ["LIP_TABLES"]) / "eos.bin")


def packet(eos, Ts=300.0, A=0.1, J=0.0, Tlim=7100.0):
    Tlim = np.broadcast_to(np.asarray(Tlim, float), NR)
    rho = np.array([10 ** np.interp(np.log10(psat(T)), eos.at_T("p", T), eos.x) for T in Tlim])
    h = np.array([eos("e", r, T) + psat(T) / r for r, T in zip(rho, Tlim)])
    a = np.sqrt([eos.cs2(r, T) for r, T in zip(rho, Tlim)])
    return np.array([np.broadcast_to(x, NR) for x in (Ts, A, Tlim, rho, h, a, J)], float)


class Script(threading.Thread):
    """Serves packet(n), D(n), R(n) [m] and keeps every request."""
    def __init__(self, fields, geo=lambda n: (0.0, 0.0), spoil=None):
        super().__init__(daemon=True)
        self.fields, self.geo, self.spoil, self.got, self.error = fields, geo, spoil, [], None
        self.s = socket.create_server(("127.0.0.1", 0))
        self.port = self.s.getsockname()[1]
        self.start()

    def run(self):
        try:
            c = self.s.accept()[0]
            self.link = link = w.Link(c)
            hello = link.next()
            self.hello = hello
            link.welcome(S0, psat(0.999 * 7800), R, w.sha256(Path(os.environ["LIP_TABLES"]) / "eos.bin"))
            for n in range(hello.intervals + 1):
                m = link.next()
                assert isinstance(m, w.Settle) and m.n == n - 1
                self.got.append(m)
                if self.spoil == n:
                    link.fail()
                    return
                link.packet(*self.geo(n), None if n == hello.intervals else self.fields(n))
            self.end = link.next()
            link.confirm()
        except Exception as e:  # noqa: BLE001 (shown by the test)
            self.error = e


def go(d, fields, *, width=0.05, tstop=1.0, geo=lambda n: (0.0, 0.0), rc=0, exe="LIP_E1_EXE", spoil=None, deck=None, **e1):
    srv = Script(fields, geo, spoil)
    d.mkdir(parents=True, exist_ok=True)
    text = pluto_run(d, e1=dict(port=srv.port, intervals=round(tstop / width), dt_s=width * 1e-9, **e1), tstop=tstop, bins=True, box=BOX,
                     exe=exe, rc=rc, deck=deck)
    srv.join(20)
    srv.text = text
    if rc == 0:
        assert srv.error is None and not srv.is_alive(), srv.error
        srv.q = np.array([m.receipt for m in srv.got[1:]])           # [interval, field, ring]
        srv.led = np.genfromtxt(d / "e1_ledger.csv", names=True, delimiter=",")
        np.testing.assert_array_equal(list(srv.led[-1]), srv.end.totals)
        accounts(srv, width, tstop)
    return srv


def accounts(srv, width, tstop):
    """What must hold for every run: complete clock, one receipt per interval, zero tail, independent totals, closed gas balance."""
    m, L = srv.got[1:], srv.led[-1]
    np.testing.assert_allclose([x.covered for x in m], width * 1e-9, rtol=1e-9)
    assert [x.t_from for x in m[1:]] == [x.t_to for x in m[:-1]] and np.isclose(m[-1].t_to, tstop * 1e-9, rtol=1e-14)
    assert [x.first for x in m] == list(np.cumsum([0] + [x.segments for x in m[:-1]])) and min(x.segments for x in m) >= 1
    assert srv.end.n == srv.hello.intervals and srv.end.t == pytest.approx(tstop * 1e-9, rel=1e-12)
    assert 0 <= L["tally_defect"] < 1e-12
    for k in w.RECEIPT[:9]:
        assert (srv.q[:, Q[k]] >= 0).all()
    supply = L["L_g_J"] + L["K_J"] + L["P_J"] + abs(L["C_J"]) + abs(L["W_J"]) + L["D_J"]
    print({k: L[k] for k in ("K_kg", "P_kg", "C_kg", "W_J", "L_t_J", "O_J", "O_kg", "res_E_native_J", "res_Cu_kg", "res_M_kg", "leak_abs_kg",
                             "leak_abs_J", "clamp_n", "repair_n", "rho_outside_n", "tally_defect", "load_max", "pvte_min", "pvte_max")}, "supply", supply)
    srv.supply = supply
    assert L["clamp_n"] == L["repair_n"] == 0
    assert abs(L["res_M_kg"]) < 1e-12 * L["M_g_kg"] and abs(L["res_Cu_kg"]) < 1e-9 * max(L["K_kg"] + L["P_kg"], 1e-3 * L["M_g_kg"])
    assert abs(L["res_E_native_J"]) < 1e-9 * L["E_g_J"] and L["leak_abs_kg"] < 1e-12 * L["M_g_kg"]


def test_prescribed_emission(eos, tmp_path):
    """Hot axis with phase explosion next to cold rings: every packet arrives as offered, ring by ring."""
    J = np.where(np.arange(NR) < 5, 3e4, 0.0)
    Ts = np.where(np.arange(NR) < 5, 7100.0, np.where(np.arange(NR) < 12, 4500.0, 300.0))
    f = packet(eos, Ts=Ts, J=J, A=np.linspace(0.3, 0.05, NR))
    srv = go(tmp_path / "a", lambda n: f)
    q, L = srv.q, srv.led[-1]
    np.testing.assert_allclose(q[:, Q["open_m2s"]], np.broadcast_to(AREA * 5e-11, q[:, 0].shape), rtol=1e-9)
    np.testing.assert_allclose(q[:, Q["P_kg"]], J * q[:, Q["open_m2s"]], rtol=1e-12)
    u = J / f[3]
    np.testing.assert_allclose(q[:, Q["P_J"]], q[:, Q["P_kg"]] * (f[4] + u * u / 2), rtol=1e-12)
    np.testing.assert_allclose(q[:, Q["P_kin_J"]], q[:, Q["P_kg"]] * u * u / 2, rtol=1e-12)
    assert (q[:, Q["K_kg"], 5:12] > 0).all() and (q[:, Q["K_kg"], 12:] == 0).all() and (q[:, Q["C_kg"], :12] == 0).all()
    np.testing.assert_allclose(q[:, Q["L_J"]].sum(), L["L_t_J"], rtol=1e-12)
    assert q[:, Q["L_J"]].sum() > 0 and L["W_J"] < 0 and L["rejected_P_kg"] == 0
    np.testing.assert_allclose([m.A_open for m in srv.got], np.broadcast_to(AREA, (21, NR)), rtol=1e-12)
    # replay from the served record, no server: the same requests and the same gas
    d = tmp_path / "b"
    tab = d / "lip_tables"
    tab.mkdir(parents=True)
    (tab / "e1_served.bin").write_bytes((tmp_path / "a/e1_served.bin").read_bytes())
    pluto_run(d, e1=dict(intervals=20, dt_s=0.05 * 1e-9, replay=1), tstop=1.0, bins=True, box=BOX, exe="LIP_E1_EXE")
    for f in ("e1_receipts.bin", "e1_ledger.csv", "gasbins.bin"):
        assert (d / f).read_bytes() == (tmp_path / "a" / f).read_bytes(), f
    assert outputs(d) == outputs(tmp_path / "a")
