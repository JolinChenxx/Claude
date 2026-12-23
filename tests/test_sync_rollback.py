"""Iteration inside each coupling interval (docs/SYNC_ROLLBACK.md): the server against a constructed gas, and serial and parallel PLUTO runs
(LIP_SERIAL_EXE, LIP_MPI_EXE: a wrapper that starts three ranks, LIP_PARENT_EXE: a build of 2126881a; LIP_TABLES)."""
import csv
import json
import os
import struct
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parent))
import test_sync_coupling as tc  # noqa: E402
from lipsim import params as P  # noqa: E402
from lipsim.target import sync_server as ss  # noqa: E402

HOT = 560   # row (28 ns): the surface is over the cap on the axis
NC = 40
RC = (np.arange(NC) + 0.5) * 1e-6
AREA = 2 * np.pi * RC * 1e-6


def feedback(p, tau=0.9, knight=None):
    """One request's arrays: wall pressure per column, uniform transmission, Knight mass per column."""
    c = {k: np.zeros(NC) for k in ss.COLS}
    c["area"], c["trans"], c["pwall"] = AREA, tau + 0 * RC, p + 0 * RC
    if knight is not None:
        c["knight_kg"], c["knight_J"] = knight, 7e6 * knight
    return np.stack([c[k] for k in ss.COLS])


class Gas:
    """The client's side of the protocol with a made-up gas: measure(session, k) gives the arrays of trial k."""

    def __init__(self, hot):
        self.s, self.last = hot, feedback(1e6)

    def interval(self, measure):
        s, t = self.s, self.s.s.times
        n = s.s.n + 1
        s.message(1, n, 1, 0, (t[n], t[n - 2], t[n - 1]), RC, self.last)
        for k in range(1, 40):
            v = measure(s, k)
            if s.trial(n, 1, (t[n], t[n - 1], t[n]), RC, v, n, k, 0):
                self.last = v
                return k
        raise AssertionError("no end")


@pytest.fixture
def hot():
    cfg = yaml.safe_load(tc.CASE.read_text())
    s = ss.Session(P.resolve(cfg), 0.05e-9, 40e-9)
    s.knight_settle, t = True, s.s.times
    for n in range(1, HOT):
        s.message(1, n, int(n > 1), 0, (t[n], t[max(n - 2, 0)], t[n - 1]), RC, feedback(1e6))
    s.rollback = True
    return Gas(s)


def state(s):
    x = s.s
    return b"".join([x.T.tobytes(), x.H.tobytes(), x.melt_max.tobytes(), *(x.E[k].tobytes() for k in sorted(x.E)), s.row(), s.settled.tobytes(),
                     s.gas_mass.tobytes(), np.array(s.ledger[-1]).tobytes()])


def test_constant_gas_is_accepted_at_the_second_trial(hot):
    s = hot.s
    assert hot.interval(lambda s, k: feedback(1e6)) == 2
    assert s.s.n == HOT and s.trial_log[-1][-1] == "accepted"
    a = state(s)
    s.recompute(lambda g: (g["tau"], g["pw"]))   # the same feedback again: the same bytes
    assert state(s) == a


def test_iteration_converges_and_keeps_the_books(hot):
    """A contracting gas; Knight mass that follows the served row. One trial is in the books, whatever the number of trials."""
    s, counts = hot.s, []

    def gas(s, k):
        m = s.s.out["mdot_bp"][s.s.n]
        return feedback(1e6, 0.9 - 0.1 * np.interp(RC, s.r, m / (m + 1e3)), np.interp(RC, s.r, m, right=0) * AREA * s.s.dt)
    for _ in range(40):
        counts.append(hot.interval(gas))
    assert 3 <= max(counts) < 32
    E, A = s.s.E, s.A
    net = E["abs"] - E["vap_latent"] - E["pe_latent"] - E["overcap"]
    np.testing.assert_allclose((s.s.result()["stored_area"] * A).sum(), (net * A).sum(), rtol=1e-9)
    assert E["pe_mass"].max() > 0 and len(s.ledger) == s.s.n
    x = np.array(s.ledger)[:, ss.LEDGER.index("target_knight_kg")]
    np.testing.assert_allclose(x.sum(), (s.s.out["mdot_bp"] * A).sum() * s.s.dt, rtol=1e-12)
    np.testing.assert_allclose((E["mass"] - E["pe_mass"]) * A, s.debit[s.s.n] + s.settled, rtol=1e-12, atol=1e-30)
    last = [x for x in s.trial_log if x[-1] == "accepted"]
    assert [x[2] for x in last] == counts and all(np.nanmax(x[6:16]) <= 1e-8 for x in last)


def veto_gas(s, k):
    """Ejecta raise the wall pressure of the first ring above the block pressure; without them it is low: no consistent state."""
    p = np.full(NC, 1e6)
    if s.s.out["mdot_pe"][s.s.n][0] > 0:
        p[0] = 1.5 * s.p_block
    return feedback(p)


def test_veto_two_cycle_is_named(hot, tmp_path):
    s = hot.s
    before = s.s.n
    with pytest.raises(ss.Unconverged) as e:
        hot.interval(veto_gas)
    assert e.value.status == 2 and s.stopped["trials"] == 4 and s.stopped["result"] == "two-cycle"
    assert "veto:0/0" in s.stopped["flips"] and 2 in s.stopped["repeats_trials"]
    ss.write_stopped(tmp_path, s)
    x = json.loads((tmp_path / "sync_twocycle.json").read_text())
    assert {m["veto"][0][0] for m in x["members"]} == {True, False} and x["rows"] == [HOT, HOT]
    assert np.load(tmp_path / "sync_twocycle.npz")["m_pwall"].shape == (4, len(s.r))
    s.drop()
    assert s.s.n == before   # nothing of the interval is kept


def test_trial_limit(hot):
    with pytest.raises(ss.Unconverged) as e:
        hot.interval(lambda s, k: feedback(1e6 * (1 + 0.5 * 0.95 ** k)))
    assert e.value.status == 3 and hot.s.stopped["trials"] == 32


def test_damped_alternation_is_not_a_two_cycle(hot):
    assert hot.interval(lambda s, k: feedback(1e6 * (1 + 0.1 * (-0.5) ** k))) == 25


def test_protocol_order(hot):
    s, t = hot.s, hot.s.s.times
    s.message(1, HOT, 1, 0, (t[HOT], t[HOT - 2], t[HOT - 1]), RC, hot.last)
    T = (t[HOT], t[HOT - 1], t[HOT])
    for bad in (dict(k=2), dict(first=HOT - 1), dict(n=HOT + 1)):
        a = {**dict(n=HOT, first=HOT, k=1), **bad}
        with pytest.raises(ValueError):
            s.trial(a["n"], 1, T, RC, hot.last, a["first"], a["k"], 0)
    v = feedback(1e6)
    assert not s.trial(HOT, 1, T, RC, v, HOT, 1, 0) and s.trial(HOT, 1, T, RC, v, HOT, 2, 0)
    with pytest.raises(ValueError, match="accepted"):   # the next request must carry what was accepted
        s.message(1, HOT + 1, 1, 0, (t[HOT + 1], t[HOT - 1], t[HOT]), RC, feedback(1.1e6))


# ---- PLUTO
SAME = '''import sys
from lipsim.target import sync_server as ss
N = int(sys.argv.pop(1))
def trial(self, n, steps, t, rc, v, first, k, moves):
    raw = (steps, t[1], t[2], v.tobytes(), moves)
    if k == 1:
        self.first_raw = raw
    if raw != self.first_raw:
        raise ValueError(f"row {n}, trial {k}: not the same bytes")
    self.trial_log.append((first, n, k, 0., 0., steps, *[0.] * len(ss.MEASURES), "", "accepted" if k == N else "again"))
    if k == N:
        self.accepted = raw[:4]
        return True
    self.recompute(lambda g: (g["tau"], g["pw"]))
    return False
ss.Session.trial = trial
raise SystemExit(ss.main())
'''


class SameServer(tc.Server):
    """Serves every interval N times with the rows of its first trial."""

    def __init__(self, case, d, repeats, t_end):
        d.mkdir(parents=True, exist_ok=True)
        (d / "same.py").write_text(SAME)
        real = tc.subprocess.Popen

        def popen(cmd, **kw):
            return real([cmd[0], str(d / "same.py"), str(repeats), *cmd[3:]], **kw)
        tc.subprocess.Popen = popen
        try:
            super().__init__(case, d, t_end=t_end)
        finally:
            tc.subprocess.Popen = real


T_RB = 32.0   # ns: past the start of phase explosion, droplets from 20 ns
DROPS = {"DROP_M": 2e-12, "DROP_T0": 20e-9, "DROP_T1": 28e-9, "DROP_A0": 0.3e-6}


@pytest.fixture
def drops(monkeypatch):
    real = tc.make_ini

    def ini(*a, **k):
        s = real(*a, **k)
        for key, v in DROPS.items():
            s = tc.re.sub(rf"(?m)^{key}\s+[^\n]+", f"{key} {v}", s)
        return s
    monkeypatch.setattr(tc, "make_ini", ini)
    sub = tc.re.sub   # pluto_run switches the droplets off after make_ini
    monkeypatch.setattr(tc, "re", type("R", (), {"sub": staticmethod(lambda p, r, s: s if "DROP_M" in p else sub(p, r, s))}))


def books(srv, run):
    names = ("target_source.bin", "crater_knots.bin", "sync_ledger.csv")
    npz = np.load(srv.out / "sync_rings.npz")
    raw = (srv.out / "sync_journal.bin").read_bytes()
    n = struct.unpack("<I", raw[1:5])[0]   # the greeting differs in the flags only
    return {**tc.outputs(run), "bins": (run / "gasbins.bin").read_bytes(), "journal": raw[5 + n:], **{k: (srv.out / k).read_bytes() for k in names},
            **{k: npz[k].tobytes() for k in npz.files}}


@pytest.mark.parametrize("exe", ["LIP_SERIAL_EXE", "LIP_MPI_EXE"])
def test_restore_is_bitwise(exe, short_case, drops, tmp_path):
    """Every interval three times with the same supplies = the run without rollback, byte for byte, in all outputs and books."""
    if not os.getenv(exe):
        pytest.skip(f"set {exe}")
    out = []
    for name, extra in (("plain", {}), ("same", {"rollback": 1})):
        run, d = tmp_path / name, tmp_path / f"{name}_target"
        d.mkdir()   # each server starts right before its solver: it waits 600 s for the connection
        srv = SameServer(short_case, d, 3, T_RB) if extra else tc.Server(short_case, d, t_end=T_RB)
        tc.pluto_run(run, sync={**srv.info, "knight_settle": 1, **extra}, bins=True, tstop=T_RB, exe=exe)
        assert srv.p.wait(60) == 0
        out.append(books(srv, run))
    drop = np.genfromtxt(tmp_path / "plain/droplets.csv", names=True, delimiter=",")
    assert drop["M_evaporated"][-1] > 0 and np.genfromtxt(tmp_path / "plain/budget.csv", names=True, delimiter=",")["M_pe"][-1] > 0
    assert out[0].keys() == out[1].keys() and [k for k in out[0] if out[0][k] != out[1][k]] == []


def test_off_is_the_parent(short_case, tmp_path):
    if not os.getenv("LIP_PARENT_EXE"):
        pytest.skip("set LIP_PARENT_EXE")
    out = []
    for exe in ("LIP_PARENT_EXE", "LIP_SERIAL_EXE"):
        (tmp_path / exe).mkdir()
        srv = tc.Server(short_case, tmp_path / exe, t_end=T_RB)
        tc.pluto_run(tmp_path / exe / "run", sync={**srv.info, "knight_settle": 1}, bins=True, tstop=T_RB, exe=exe)
        assert srv.p.wait(60) == 0
        out.append(books(srv, tmp_path / exe / "run"))
    assert [k for k in out[0] if out[0][k] != out[1][k]] == []


def test_live_iteration_closes_its_books(short_case, tmp_path):
    """The real gas up to 26 ns: every interval accepted, PLUTO's own totals = the accepted trials' books."""
    srv = tc.Server(short_case, tmp_path, t_end=26.0)
    tc.pluto_run(tmp_path / "run", sync={**srv.info, "knight_settle": 1, "rollback": 1}, bins=True, tstop=26.0)
    assert srv.p.wait(60) == 0
    y = json.loads((srv.out / "source_meta.json").read_text())
    E, y = y["budget_J"], y["sync"]
    T, b = y["totals"], np.genfromtxt(tmp_path / "run/budget.csv", names=True, delimiter=",")[-1]
    trials = list(csv.DictReader(open(srv.out / "sync_trials.csv")))
    k = [int(r["trial"]) for r in trials if r["result"] == "accepted"]
    assert y["complete"] and len(k) == y["rollback"]["intervals_accepted"] and min(k) == 2 and max(k) > 2 and b["M_pe"] > 0
    np.testing.assert_allclose(T["gas_pe_kg"], b["M_pe"], rtol=1e-9)
    np.testing.assert_allclose(T["target_pe_kg"], b["M_pe"] + b["M_pe_capped"] + b["M_pe_unplaced"], rtol=1e-8)
    np.testing.assert_allclose(T["gas_knight_kg"], b["M_src"] + b["M_recondensed"] - b["M_pe"], rtol=1e-6)
    np.testing.assert_allclose(T["gas_knight_J"] + T["gas_pe_J"] - T["cond_J"], b["E_src"], rtol=1e-8)
    gap = T["gas_knight_kg"] - T["knight_beyond_kg"] - (E["mass"] - E["pe_mass"]) - y["knight_outstanding_kg"]
    assert abs(gap) < 1e-12 * E["mass"]
    np.testing.assert_allclose(E["stored"], E["abs"] - E["vap_latent"] - E["pe_latent"] - E["overcap"], rtol=1e-9)
    # the recorded source without coupling gives the same gas: the accepted rows are the ones the gas used
    tc.pluto_run(tmp_path / "replay", source=srv.out / "target_source.bin", knots=srv.out / "crater_knots.bin", bins=True, tstop=26.0)
    assert (tmp_path / "replay/gasbins.bin").read_bytes() == (tmp_path / "run/gasbins.bin").read_bytes()
    assert tc.outputs(tmp_path / "replay") == tc.outputs(tmp_path / "run")


@pytest.fixture(scope="module")
def short_case(tmp_path_factory):
    cfg = yaml.safe_load(tc.CASE.read_text(encoding="utf-8"))
    cfg["numerics"]["t_end_ns"] = tc.T_END
    f = tmp_path_factory.mktemp("case") / "case.yaml"
    f.write_text(yaml.safe_dump(cfg))
    return f
