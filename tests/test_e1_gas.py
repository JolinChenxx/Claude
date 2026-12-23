"""E1 gas side against a scripted server: prescribed packets, no target physics (docs/E1_INTERFACE.md, docs/E1_WIRE.md).
LIP_E1_EXE: a serial build with --test-hooks; LIP_TABLES; optional LIP_E1_MPI (wrapper that starts several ranks), LIP_E1_PROD_EXE."""
import os
import socket
import struct
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pytest

from lipsim.target import e1_wire as w
from test_e1_kernels import SAT, Eos, psat
from test_sync_coupling import outputs, pluto_run

NR = 24
GRID = {f"X{d}-grid": "1 0 60 u 30" for d in (1, 2)}   # 60 cells to 30 um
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
    def __init__(self, fields, geo=lambda n: (0.0, 0.0), spoil=None, reset=False):
        super().__init__(daemon=True)
        self.fields, self.geo, self.spoil, self.reset, self.got, self.error = fields, geo, spoil, reset, [], None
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
            if self.reset:
                time.sleep(0.5)
                c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            else:   # as e1_server: until the gas is gone
                self.tail = c.recv(1)
            c.close()
        except Exception as e:  # noqa: BLE001 (shown by the test)
            self.error = e
            print("server:", type(e).__name__, e)
            if not isinstance(e, OSError):
                self.link.fail()   # otherwise the gas waits


def go(d, fields, *, width=0.05, tstop=1.0, geo=lambda n: (0.0, 0.0), rc=0, exe="LIP_E1_EXE", spoil=None, deck=None, clean=True, reset=False, **e1):
    srv = Script(fields, geo, spoil, reset)
    d.mkdir(parents=True, exist_ok=True)
    text = pluto_run(d, e1=dict(port=srv.port, intervals=round(tstop / width), dt_s=width * 1e-9, **e1), tstop=tstop, bins=True,
                     exe=exe, rc=rc, deck={**GRID, **(deck or {})})
    srv.join(1 if rc else 20)
    srv.text = text
    if rc == 0:
        assert srv.error is None and not srv.is_alive(), srv.error
        size = [(d / f).stat().st_size for f in ("e1_receipts.bin", "e1_served.bin")]
        end = "WITHOUT an answer" if reset else "by both sides"
        assert f"> lip_e1: connection closed {end}, {size[0]} bytes sent, {size[1]} received\n" in text and (reset or srv.tail == b"")
        srv.q = np.array([m.receipt for m in srv.got[1:]])           # [interval, field, ring]
        srv.led = np.genfromtxt(d / "e1_ledger.csv", names=True, delimiter=",")
        np.testing.assert_array_equal(list(srv.led[-1]), srv.end.totals)
        accounts(srv, width, tstop, clean)
    return srv


def accounts(srv, width, tstop, clean=True):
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
    assert abs(L["res_M_kg"]) < 1e-12 * L["M_g_kg"] and abs(L["res_Cu_kg"]) < 1e-9 * max(L["K_kg"] + L["P_kg"], 1e-3 * L["M_g_kg"])
    if clean:   # no state outside the EOS table
        assert L["clamp_n"] == L["repair_n"] == 0 and abs(L["res_E_native_J"]) < 1e-9 * L["E_g_J"]
    assert L["leak_abs_kg"] < 1e-12 * L["M_g_kg"]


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
    assert (q[:, Q["K_kg"], 5:12] > 0).all() and (q[:, Q["K_kg"], 12:] == 0).all()
    np.testing.assert_allclose(q[:, Q["L_J"]].sum(), L["L_t_J"], rtol=1e-12)
    assert q[:, Q["L_J"]].sum() > 0 and L["W_J"] < 0 and L["rejected_P_kg"] == 0
    np.testing.assert_allclose([m.A_open for m in srv.got], np.broadcast_to(AREA, (21, NR)), rtol=1e-12)
    # replay from the served record, no server: the same requests and the same gas
    d = tmp_path / "b"
    tab = d / "lip_tables"
    tab.mkdir(parents=True)
    (tab / "e1_served.bin").write_bytes((tmp_path / "a/e1_served.bin").read_bytes())
    pluto_run(d, e1=dict(intervals=20, dt_s=0.05 * 1e-9, replay=1), tstop=1.0, bins=True, deck=GRID, exe="LIP_E1_EXE")
    for f in ("e1_receipts.bin", "e1_ledger.csv", "gasbins.bin"):
        assert (d / f).read_bytes() == (tmp_path / "a" / f).read_bytes(), f
    assert outputs(d) == outputs(tmp_path / "a")


def test_heat_and_diffusion_through_outer_faces(eos, tmp_path):
    """Test-only hot half-copper gas outside: conduction and diffusion cross both outer faces, over many RKL stages, and the balance closes."""
    f = packet(eos, Ts=np.full(NR, 300.0), J=np.zeros(NR))
    srv = go(tmp_path / "a", lambda n: f, deck={"X1-end": "userdef", "X2-end": "userdef"})
    L = srv.led[-1]
    print({k: L[k] for k in ("Oh_r_J", "Oh_z_J", "Op_r_J", "Op_z_J", "Op_r_Cu", "Op_z_Cu", "Oh_r_Cu")})
    assert all(L[k] < 0 for k in ("Op_r_J", "Op_z_J", "Op_r_Cu", "Op_z_Cu"))
    moved = abs(L["Op_r_J"]) + abs(L["Op_z_J"])
    assert moved > 1e-3 * abs(L["O_J"]) and abs(L["res_E_native_J"]) < 1e-9 * moved
    assert abs(L["res_Cu_kg"]) < 1e-9 * (abs(L["Op_r_Cu"]) + abs(L["Op_z_Cu"]))


def test_moving_rim_parcels_and_outflow(eos, tmp_path):
    """A ring wall that grows and moves outwards covers and reopens offering rings; parcels evaporate; the shock leaves the box."""
    J = np.where(np.arange(NR) < 20, 5e4, 0.0)
    f = packet(eos, Ts=np.where(np.arange(NR) < 20, 7100.0, 300.0), J=J)
    n = 280
    geo = lambda k: (0.0, 0.0) if k < 20 else (min(4e-6, k * 2e-8), (2 + 14 * k / n) * 1e-6)
    drop = dict(DROP_M=5e-14, DROP_T0=1e-9, DROP_T1=9e-9, DROP_TB=2835, DROP_VD=344, DROP_A0=1e-7, DROP_TCAP=7020)
    srv = go(tmp_path / "a", lambda k: f, tstop=14.0, geo=geo, deck=drop)
    q, L = srv.q, srv.led[-1]
    shut = AREA * 5e-11 - q[:, Q["open_m2s"]]
    np.testing.assert_allclose(q[:, Q["P_kg"]], J * q[:, Q["open_m2s"]], rtol=1e-12)
    np.testing.assert_allclose(L["rejected_P_kg"], (J * shut).sum(), rtol=1e-9)
    assert (shut.max(axis=0)[2:18] > 0.9 * AREA[2:18] * 5e-11).sum() > 5 and L["covered_n"] > 0 and L["uncovered_n"] > 0
    assert L["D_kg"] > 0 and L["O_J"] > 1e-3 * L["P_J"] and L["O_Cu"] > 0
    assert L["Op_z_J"] == L["Op_r_J"] == 0   # zero-gradient boundary: no conduction through it
    assert abs(L["res_E_native_J"]) < 1e-9 * srv.supply and abs(L["res_M_kg"]) < 1e-9 * (L["P_kg"] + abs(L["O_kg"]))
    walls = np.genfromtxt(tmp_path / "a/e1_walls.csv", names=True, delimiter=",")
    assert (walls["t_wall_ns"] >= walls["knot"] * 0.05 * (1 - 1e-9)).all()
    still = 0
    for k in range(n):   # a wall that did not move in the interval: the exposure is the area announced before it, times its length
        if (srv.got[k].A_open == srv.got[k + 1].A_open).all() and srv.got[k].A_open.min() < 0.99 * AREA[srv.got[k].A_open.argmin()]:
            still += 1
            np.testing.assert_allclose(q[k, Q["open_m2s"]], srv.got[k].A_open * 5e-11, rtol=1e-9, atol=1e-12 * AREA.sum() * 5e-11)
    assert still > 50


def test_sealed_floor(eos, tmp_path):
    """Nothing crosses a covered overlap: no mass, no heat; offers are listed. Light still reaches the target under the rim."""
    f = packet(eos, Ts=7100.0, J=4e4)
    srv = go(tmp_path / "a", lambda n: f, geo=lambda n: (0.0, 0.0) if n < 1 else (29e-6, 1e-8), clean=False)
    k = 1 + max(i for i, m in enumerate(srv.got[1:]) if m.receipt[Q["open_m2s"]].max() > 0)   # first interval closed throughout
    q, late = srv.q, srv.q[k:]
    assert 1 <= k <= 3 and len(late) > 10 and srv.got[-1].A_open.max() == 0
    for name in w.RECEIPT[:10] + ("open_m2s",):
        assert (late[:, Q[name]] == 0).all(), name
    assert (late[:, Q["L_J"]] > 0).all()
    np.testing.assert_allclose(srv.led[-1]["rejected_P_kg"] + q[:, Q["P_kg"]].sum(), 4e4 * AREA.sum() * 1e-9, rtol=1e-9)


def test_step_over_several_knots(eos, tmp_path):
    """Gas steps longer than the interval: every interval still has its own receipt, with the packet of that interval only."""
    base = packet(eos, Ts=300.0)
    def fields(n):
        f = base.copy()
        f[6, n % NR] = 1e4
        return f
    srv = go(tmp_path / "a", fields, width=0.0005, tstop=0.25)
    steps = sum(m.segments for m in srv.got[1:]) - len(srv.got[1:]) + 1
    assert steps < 0.5 * len(srv.got[1:])                     # several knots per step
    on = np.eye(NR)[np.arange(500) % NR]
    np.testing.assert_allclose(srv.q[:, Q["P_kg"]], 1e4 * AREA * 5e-13 * on, rtol=1e-6, atol=0)
    np.testing.assert_allclose(srv.q[:, Q["trans_mean"]], 1, atol=1e-3)


def test_final_interval_only(eos, tmp_path):
    f, g = packet(eos, Ts=300.0), packet(eos, Ts=7100.0, J=3e4)
    srv = go(tmp_path / "a", lambda n: g if n == 19 else f)
    q, L = srv.q, srv.led[-1]
    assert (q[:-1, [Q["K_kg"], Q["P_kg"]]] == 0).all() and (q[-1, [Q["K_kg"], Q["P_kg"]]] > 0).all() and (q[-1, Q["W_J"]] < 0).all()
    np.testing.assert_allclose([L["P_kg"], L["K_J"]], [q[-1, Q["P_kg"]].sum(), q[-1, Q["K_J"]].sum()], rtol=1e-12)


def test_wall_heat_of_mixed_columns(eos, tmp_path):
    """One gas step from the uniform initial air against an independent solution for the common gas temperature of each column."""
    from lipsim.tables.build import read_bin
    from scipy.optimize import brentq
    Ts = np.where(np.arange(NR) % 2, 1200.0, 293.15)
    Ts[-1] = 1200.0
    width = 1e-5
    srv = go(tmp_path / "a", lambda n: packet(eos, Ts=Ts), width=width, tstop=width)
    ax, f = read_bin(Path(os.environ["LIP_TABLES"]) / "opt.bin")
    axe, fe = read_bin(Path(os.environ["LIP_TABLES"]) / "eos.bin")
    x, y = ax["log10_rho"], ax["log10_T"]
    air = lambda a, g, r, T: 10 ** np.interp(np.log10(r), a["log10_rho"], [np.interp(np.log10(T), a["log10_T"], v) for v in np.log10(g[:, :, 0])])
    T0, dr, dz = 293.15, 0.5e-6, 0.5e-6
    rho = brentq(lambda r: air(axe, fe["p"], r, T0) - 101325, 0.5, 2, xtol=1e-14)
    kappa, W, X = air(ax, f["kappa"], rho, T0), np.zeros(NR), 0.0
    for i in range(60):
        l, r = i * dr, (i + 1) * dr
        A = np.pi * np.diff(np.clip(np.r_[EDGE, 1.0], l, r) ** 2)
        G, T = kappa * A * width * 1e-9 / (dz / 2), np.r_[Ts, T0]
        m = rho * np.pi * (r * r - l * l) * dz
        e = lambda x: air(axe, fe["e"], rho, x)
        Tn = brentq(lambda x: m * (e(x) - e(T0)) - (G * (T - x)).sum(), 293.14, 1200.0, xtol=1e-12)
        w_ = -G * (T - Tn)
        W, X = W + w_[:-1], X + w_[-1]
    np.testing.assert_allclose(srv.q[0, Q["W_J"]], W, rtol=2e-6)
    np.testing.assert_allclose(srv.led[-1]["X_W_J"], X, rtol=2e-6)
    assert (W[::2] > 0).all() and (W[1::2] < 0).all() and X > 0      # cold rings take heat from the gas the hot ones warmed


def test_veto_is_recorded_only(eos, tmp_path):
    f = packet(eos, Ts=3000.0, J=2e4, Tlim=3000.0)      # p*(3000 K) is soon exceeded by the gas
    f[6] = np.minimum(f[6], 0.9 * f[3] * f[5])
    srv = go(tmp_path / "a", lambda n: f)
    L = srv.led[-1]
    np.testing.assert_allclose(L["P_kg"], (f[6] * AREA * 1e-9).sum(), rtol=1e-9)
    assert 0 < L["veto_P_kg"] <= L["P_kg"] and 0.8 < L["load_max"] < 2


def test_dark_equilibrium(eos, tmp_path):
    """Specification, no ejection: dark, uniform, radiation off, 1,000 steps. No transfer, no heating, temperature drift below 1e-12."""
    f = packet(eos, Ts=293.15, A=0.0)
    srv = go(tmp_path / "a", lambda n: f, tstop=30.0, radiation_off=1, deck={"E_PULSE": 0, "CFL": 0.02})
    q, L = srv.q, srv.led[-1]
    others = [i for k, i in Q.items() if k not in ("open_m2s", "p_mean", "trans_mean", "W_J")]
    assert (q[:, others] == 0).all() and L["R_g_J"] == 0 and abs(q[:, Q["W_J"]]).sum() < 1e-12 * L["E_g_J"]
    rows = [x.split() for x in (tmp_path / "a/dbl.out").read_text().splitlines()]
    first, last = (np.fromfile(tmp_path / f"a/data.{int(x[0]):04d}.dbl").reshape(len(x) - 6, -1) for x in (rows[0], rows[-1]))
    names, drift = rows[0][6:], lambda k: abs(last[names.index(k)] / first[names.index(k)] - 1).max()
    print("steps", rows[-1][3], "time", rows[-1][1], "drift T, rho, p", drift("T"), drift("rho"), drift("prs"))
    assert int(rows[-1][3]) >= 1000 and max(drift("T"), drift("rho"), drift("prs")) < 1e-12


def test_refusals(eos, tmp_path):
    f = packet(eos)
    text = go(tmp_path / "status", lambda n: f, spoil=3, rc=1).text
    assert "reported an error" in text and "exchange: settle, receiving, " in text
    go(tmp_path / "reset", lambda n: f, reset=True)   # after the terminal state: the records are complete, the log says how it ended
    for name, k, x in (("state", 3, f[3] * (1 + 1e-8)), ("sonic", 6, f[3] * f[5] * 1.001), ("absorptance", 1, 1.2), ("temperature", 0, 7200.0), ("nan", 4, np.nan)):
        g = f.copy()
        g[k] = x
        srv = go(tmp_path / name, lambda n: g, rc=1)
        assert ("non-finite" if name == "nan" else "packet refused") in srv.text
        srv.join(5)
        assert isinstance(srv.error, ConnectionError)
    assert "decreases" in go(tmp_path / "geo", lambda n: f, geo=lambda n: (0.0, 1e-6 * (n % 3)), rc=1).text
    assert "tstop" in go(tmp_path / "stop", lambda n: f, width=0.03, rc=1).text
    if os.getenv("LIP_E1_PROD_EXE"):
        assert "test options" in go(tmp_path / "prod", lambda n: f, exe="LIP_E1_PROD_EXE", radiation_off=1, rc=1).text
        assert "test options" in go(tmp_path / "prod2", lambda n: f, exe="LIP_E1_PROD_EXE", frozen_pressure=1, rc=1).text


@pytest.mark.skipif(not os.getenv("LIP_E1_MPI"), reason="set LIP_E1_MPI")
def test_ranks(eos, tmp_path):
    """Serial against several ranks: rings straddle rank boundaries and the rim moves."""
    f = packet(eos, Ts=np.linspace(7100, 3000, NR), J=np.linspace(6e4, 0, NR), A=0.2)
    geo = lambda k: (0.0, 0.0) if k < 10 else (2e-6, (4 + 0.2 * k) * 1e-6)
    a, b = (go(tmp_path / exe, lambda n: f, tstop=3.0, geo=geo, exe=exe) for exe in ("LIP_E1_EXE", "LIP_E1_MPI"))
    for name in w.RECEIPT:
        x, y = a.q[:, Q[name]], b.q[:, Q[name]]
        assert abs(x - y).sum() <= 1e-10 * abs(x).sum(), name
    for name in a.led.dtype.names:
        if name[:3] not in ("res", "lea", "tal"):
            np.testing.assert_allclose(b.led[-1][name], a.led[-1][name], rtol=1e-9, atol=1e-30, err_msg=name)
    # every column has one owner: the gathered records are those of the serial run
    (_, x, _), (_, y, _) = (recorded(tmp_path / exe) for exe in ("LIP_E1_EXE", "LIP_E1_MPI"))
    assert (x["m"]["segments"] == y["m"]["segments"]).all() and (x["now"] == y["now"]).all() and (x["now"] == 0).any()
    for n in range(x["N"]):
        g, h = x["seg"](n), y["seg"](n)
        assert (g["open"] == h["open"]).all()
        for k in ("duration", "p", "trans", "W_J", "C_kg", "C_J", "C_kin_J"):
            assert abs(g[k] - h[k]).sum() <= 1e-9 * abs(g[k]).sum(), (n, k)


# ---------------------------------------------------------------- PREREG E1-r2, gas half of checks 1 and 2 (astra_1223L_lag.md)
def recorded(d):
    """The run read back from its two files by the scorer's own parser."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import e1_channels
    import score_e1
    x = score_e1.wire(*(score_e1.raw(d / f) for f in ("e1_receipts.bin", "e1_served.bin")))
    it = score_e1.sc.Items(d.name)
    score_e1.segments_ok(it, x)
    assert it.passed, it.text()
    vap = e1_channels.Vapour(Path(os.environ["LIP_TABLES"]) / "eos.bin", x["s"])
    assert np.allclose(x["sat"], (vap.p0, vap.Lv, vap.Tb, vap.R), rtol=1e-12, atol=0)
    return e1_channels, x, vap


def rebuilt(d):
    """Knight and optical receipts from the served packets and the segment records: below 1e-9 of the throughput of each channel."""
    ch, x, vap = recorded(d)
    for k, v in ch.rebuild(x, vap, ch.pulse((d / "pluto.ini").read_text())).items():
        off, mag = abs(v - x["q"][k]).sum(), abs(x["q"][k]).sum()
        print(d.name, k, off / mag if mag else off)
        assert off <= 1e-9 * mag, k
    return x, vap


MESH = {"2 um": 15, "0.5 um": 60}
PROFILE = {"uniform": (101325.0, 101325.0), "split": (350e6, 230e6), "reversed": (230e6, 350e6)}


@pytest.mark.parametrize("profile", PROFILE)
def test_frozen_pressure(eos, profile, tmp_path):
    """Prescribed column pressures with a step at 8 um, on two meshes that both have an edge there. Hot rings alternate with cold ones, so that
    columns evaporate and condense at once; a rim covers and reopens columns; the packet changes with the interval."""
    inner, outer = PROFILE[profile]
    cap = 2835.0 if profile == "uniform" else 7420.0      # uniform: p*(Tb) = p exactly, no flux; choked well above it
    Ts = np.where(np.arange(NR) % 2, np.linspace(cap, 5200 if profile == "uniform" else 7100, NR), 300.0)
    Ts[1] = Ts[3] = cap
    J = np.where((np.arange(NR) % 6 == 5) & (profile != "uniform"), 3e4, 0.0)
    f, g = (packet(eos, Ts=x, J=J, Tlim=np.maximum(Ts, 7100.0), A=np.linspace(0.3, 0.05, NR)) for x in (Ts, np.where(Ts > 300, Ts - 100, Ts)))
    geo = lambda k: (0.0, 0.0) if k < 8 else (2e-6, (5 + 0.5 * (k - 8)) * 1e-6)
    got = {}
    for name, n in MESH.items():
        d = tmp_path / name
        (d / "lip_tables").mkdir(parents=True)
        x = (np.arange(n) + 0.5) * 30e-6 / n
        (d / "lip_tables/e1_pressure.txt").write_text("\n".join(repr(float(p)) for p in np.where(x < 8e-6, inner, outer)))
        srv = go(d, lambda k: g if k % 5 == 4 else f, geo=geo, frozen_pressure=1, clean=False, deck={f"X{a}-grid": f"1 0 {n} u 30" for a in (1, 2)})
        got[name], _ = rebuilt(d)
        q, L = srv.q, srv.led[-1]
        print(name, profile, "C", L["C_kg"], "limited", L["C_limited_n"], L["W_limited_n"], "K", L["K_kg"], "covered", L["covered_n"], L["uncovered_n"])
        assert (q[:, Q["K_kg"], ::2] == 0).all() and q[:, Q["K_kg"]].sum() > 0 and q[:, Q["C_kg"], ::2].sum() > 0
        assert L["covered_n"] > 0 and L["uncovered_n"] > 0
        still = q[1:4, Q["K_kg"]]                       # same packet, pressures, mask and interval length: the same flux
        np.testing.assert_allclose(still, np.broadcast_to(still[0], still.shape), rtol=1e-9, atol=1e-30)
        if profile == "uniform":
            assert (q[[0, 1, 2, 3], Q["K_kg"]][:, [1, 3]] == 0).all()   # p = p*(Ts)
    a, b = (x["q"] for x in got.values())
    n = 8                                               # before the rim: cutting columns of equal pressure changes nothing
    for k in ("K_kg", "K_J", "K_kin_J", "P_kg", "open_m2s"):
        np.testing.assert_allclose(a[k][:n], b[k][:n], rtol=1e-9, atol=1e-9 * b[k][:n].max(), err_msg=k)


def test_free_pressure_and_shared_limits(eos, tmp_path):
    """The solver's own pressures on both meshes. Every second ring turns cold in the last interval, with a test-only
    sticking factor of 3e4, so that the half-available-Cu limit acts; then floor rings below the lowest gas temperature for the energy limit.
    The records hold what was booked after the limits."""
    J = np.where(np.arange(NR) % 4 == 1, 5e4, 0)
    hot, cold = (packet(eos, Ts=np.where(np.arange(NR) % 2, 7100.0, T), J=J, Tlim=7100.0) for T in (7100.0, 300.0))
    for name, n in MESH.items():
        d = tmp_path / name
        srv = go(d, lambda k: cold if k > 48 else hot, width=0.002, tstop=0.1, clean=False, deck={"COND_SIG": 3e4, **{f"X{a}-grid": f"1 0 {n} u 28.1" for a in (1, 2)}})
        rebuilt(d)
        L = srv.led[-1]
        print("segments", srv.got[-1].first + srv.got[-1].segments)
        print(name, "C limited", L["C_limited_n"], L["C_limited_kg"], "of", L["C_kg"])
        assert L["C_limited_n"] > 0
        srv = go(d / "w", lambda k: packet(eos, Ts=150.0), clean=False, deck={f"X{a}-grid": f"1 0 {n} u 30" for a in (1, 2)})
        recorded(d / "w")
        print(name, "W limited", srv.led[-1]["W_limited_n"], srv.led[-1]["W_limited_J"], "of", srv.led[-1]["W_J"])
        assert srv.led[-1]["W_limited_n"] > 0


def test_lag_split(eos, tmp_path):
    """Space, delay and mask are told apart. Frozen pressures: no delay, so what remains is space, and the split is that of the registered example;
    a moving rim appears as mask only. Free pressures: the one-interval-old reading is late, the present one is the receipt itself."""
    step = np.where((np.arange(15) + 0.5) * 2e-6 < 8e-6, 350e6, 230e6)
    (tmp_path / "still/lip_tables").mkdir(parents=True)
    (tmp_path / "still/lip_tables/e1_pressure.txt").write_text("\n".join(map(repr, step.tolist())))
    f, deck = packet(eos, Ts=np.full(NR, 7420.0), Tlim=7420.0), {f"X{a}-grid": "1 0 15 u 30" for a in (1, 2)}
    go(tmp_path / "still", lambda k: f, frozen_pressure=1, clean=False, deck=deck, geo=lambda k: (0.0, 0.0) if k < 10 else (2e-6, 11e-6))
    ch, x, vap = recorded(tmp_path / "still")
    s = ch.lag_split(x, vap)
    K = x["q"]["K_kg"]
    still = np.array([(x["now"][n] == x["now"][0]).all() for n in range(x["N"] + 1)])
    a = int(np.argmin(still)) - 1                       # last interval that begins and ends with the first mask
    np.testing.assert_allclose(s["same_kg"][1:a], K[1:a], rtol=1e-9)
    assert abs(s["old_kg"][1:a] - s["same_kg"][1:a]).sum() < 1e-12 * K[1:a].sum() and (s["mask_kg"][1:a] == 0).all()
    np.testing.assert_allclose((s["centre_kg"] / (AREA * x["dt"]))[1:a], np.broadcast_to(vap.knight(np.full(NR, 7420.0), np.interp(R, x["x"], step))[0], (a - 1, NR)), rtol=1e-9, atol=1e-6)
    assert s["same_kg"][1:a].sum() > 1.01 * s["centre_kg"][1:a].sum()
    assert abs(s["mask_kg"][a:]).sum() > 0 and abs(s["old_kg"] - s["same_kg"])[a:].sum() < 1e-12 * K.sum()
    g = packet(eos, Ts=3000.0)                         # p* = 0.2 MPa: not choked
    go(tmp_path / "free", lambda k: g, clean=False, deck=deck)
    ch, x, vap = recorded(tmp_path / "free")
    s = ch.lag_split(x, vap)
    np.testing.assert_allclose(s["same_kg"], x["q"]["K_kg"], rtol=1e-9, atol=1e-30)
    assert abs(s["old_kg"] - s["same_kg"])[1:].sum() > 1e-6 * s["same_kg"].sum() and (s["mask_kg"] == 0).all()


def test_registered_example():
    """astra_1223L_lag.md: 350/230 MPa in the 2 um columns at 7 and 9 um. Pressure curve and kinetic law only, no table needed."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import e1_channels as ch
    vap = ch.Vapour(Path(os.environ["LIP_TABLES"]) / "eos.bin", S0)
    lo, hi = (k * 27.5e-6 / 23 for k in (6.5, 7.5))     # ring 7: 7.772 to 8.967 um
    part = (hi ** 2 - 8e-6 ** 2) / (hi ** 2 - lo ** 2)
    p = np.interp((lo + hi) / 2, [7e-6, 9e-6], [350e6, 230e6])
    T = 1 / (1 / vap.Tb - vap.R / vap.Lv * np.log(p / vap.p0))
    J = vap.knight(T, np.array([350e6, 230e6, p * (1 + 1e-12)]))[0]
    print(part, p, T, J, J[1] * part)
    assert part == pytest.approx(0.8201, abs=1e-4) and p == pytest.approx(267.83e6, rel=1e-4) and T == pytest.approx(7420, abs=1)
    assert J[0] == J[2] == 0 and J[1] * part == pytest.approx(2.01e4, rel=3e-3)
