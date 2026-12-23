"""scripts/score_sync.py on synthetic runs whose norms and ledgers are known in closed form."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("score_sync", ROOT / "scripts/score_sync.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)

NB, W = 100, 0.5                                  # 50 ns in 0.5 ns bins
RC = (np.arange(60) + 0.5) * 0.5e-6               # columns to 30 um
R = np.linspace(0, 27.5e-6, 24)
BUDGET = ("t_ns,E_internal,E_kinetic,M_Cu,M_total,E_inc,E_gas_abs,E_targ_abs,E_esc,E_rad,M_src,E_src,E_wall,E_bd_transfer,M_recondensed,M_pe,"
          "M_pe_capped,M_pe_unplaced,Ekin_pe,Ekin_pe_unplaced,M_Cu_wall_unplaced,E_wall_unplaced,E_wall_refill").split(",")


def bins(f, trans, p, steps=5.0, t=None):
    t = np.arange(NB) * W if t is None else t
    v = np.column_stack([np.arange(NB), t, t + W, np.full(NB, W), np.full(NB, steps), trans, p])
    np.concatenate([[len(RC), W], RC, v.ravel()]).astype("<f8").tofile(f)


def make(d, trans=0.5, p=2e6, knight=2e-14, pe=8e-14, mass=1e-13, gas_abs=5e-5, targ=2e-5, wall_J=1e-6, dt=0.05, pe_on=(), veto=(), tstop=50.0):
    """A run with constant fields; every ledger closes unless an argument breaks it."""
    (d / "run").mkdir(parents=True)
    src = d / "source"
    src.mkdir()
    grid = np.ones((NB, len(RC)))
    bins(d / "run/gasbins.bin", trans * grid, p * grid)
    (d / "run/pluto.ini").write_text(f"tstop   {tstop}\nDROP_M   0.0\nDROP_A0   0.0\n")
    last = dict.fromkeys(BUDGET, 0.0) | dict(t_ns=tstop, E_inc=1e-4, E_gas_abs=gas_abs, E_targ_abs=2e-5, E_esc=8e-5 - gas_abs, E_rad=2e-6, E_wall=1e-6,
                                              M_recondensed=1e-14, M_src=knight + pe - 1e-14, M_Cu=knight + pe - 1e-14, M_pe=pe, Ekin_pe=1e-7,
                                              E_src=4e-6, E_internal=1e-3 + gas_abs + 4e-6 - 2e-6 - wall_J)
    first = dict.fromkeys(BUDGET, 0.0) | dict(E_internal=1e-3)
    (d / "run/budget.csv").write_text("\n".join([",".join(BUDGET)] + [",".join(repr(float(x[k])) for k in BUDGET) for x in (first, last)]) + "\n")
    n = round(tstop / dt)
    t = np.arange(n + 1) * dt * 1e-9
    f = np.zeros((n + 1, len(R)))
    mpe, over, blocked, kept = f.copy(), f.copy(), f.copy(), f.copy()
    for ring, a, b in pe_on:
        mpe[a:b, ring] = 1.0
        over[a:b, ring] = 1
    for ring, a, b in veto:
        over[a:b, ring] = blocked[a:b, ring] = 1
        kept[a:b, ring] = 10.0
    np.savez(src / "target_source.npz", t=t, r=R, mdot_pe=mpe, trans_used=f + trans, pwall_used=f + p)
    np.savez(src / "sync_rings.npz", t=t, r=R, over=over, veto=blocked, retained_J_m2=kept, outstanding_kg=np.zeros(len(R)))
    (src / "sync_ledger.csv").write_text("row,steps,held\n" + "".join(f"{k},{int(k > 1)},0\n" for k in [*range(1, n + 1), n]))
    tot = dict.fromkeys(("knight_beyond_kg", "settled_kg", "gas_to_wall_J", "cond_heat_J", "gas_knight_J", "gas_pe_J", "target_latent_J", "target_pe_J"), 0.0)
    sync = dict(complete=True, final=True, rows=n, rows_total=n, dt_ns=dt, wall_heat=False, knight_outstanding_kg=0.0, knight_outstanding_abs_kg=0.0,
                reference_J={}, totals=tot | dict(gas_knight_kg=knight, gas_pe_kg=pe))
    E = dict(abs=targ, stored=targ - 6e-7, vap_latent=5e-7, pe_latent=1e-7, overcap=0.0, mass=mass)
    (src / "source_meta.json").write_text(json.dumps(dict(sync=sync, budget_J=E, melt_depth_mean_m=1e-6)))
    return d


def test_closed_run_passes(tmp_path):
    x = sc.ledgers(make(tmp_path / "a"))
    assert x["pass"] and max(g["value"] for g in x["ledgers"].values()) < 1e-9


@pytest.mark.parametrize("change, name, value", [
    (dict(mass=1.02e-13), "mass_interface", 0.02 / 1.02), (dict(targ=2.2e-5), "target_absorption", 0.1), (dict(wall_J=2e-6), "energy_gas", 1e-6 / 5.4e-5)])
def test_broken_ledger_is_found(tmp_path, change, name, value):
    x = sc.ledgers(make(tmp_path / "a", **change))
    assert np.isclose(x["ledgers"][name]["value"], value, rtol=1e-6) and not x["pass"]
    assert [k for k, g in x["ledgers"].items() if not g["pass"]] == [name]


def test_incomplete_run_fails(tmp_path):
    d = make(tmp_path / "a")
    f = d / "source/sync_ledger.csv"
    f.write_text("\n".join(f.read_text().splitlines()[:-1]) + "\n")   # no final request
    x = sc.ledgers(d)
    assert not x["structure"]["pass"] and not x["pass"]


def test_norms_of_uniform_offsets(tmp_path):
    a = make(tmp_path / "a", trans=0.52, p=2.12e6, knight=2.5e-14, mass=1.05e-13, gas_abs=5.1e-5)
    b = make(tmp_path / "b", dt=0.025)
    x = sc.compare(a, b)
    want = dict(pwall_rel_l2=0.06, trans_rms=0.02, ring_impulse=0.06, vapour_mass=0.05, gas_absorbed=0.02)
    for k, v in want.items():
        assert np.isclose(x["gates"][k]["value"], v, rtol=1e-6), k
    assert x["pass"] and x["third_member"] == []
    used = x["report"]["fields_used_by_target"]
    assert np.isclose(used["pwall_rel_l2"], 0.06, rtol=1e-6) and np.isclose(used["trans_rms"], 0.02, rtol=1e-6)
    x = sc.compare(make(tmp_path / "c", p=2.16e6), b)
    assert x["pass"] and set(x["third_member"]) == {"pwall_rel_l2", "ring_impulse"}
    assert not sc.compare(make(tmp_path / "e", p=2.21e6), b)["pass"]


def test_weights(tmp_path):
    """A transmission error on some rings and bins is weighted with area and time; the pressure norm is not weighted."""
    a, b = make(tmp_path / "a"), make(tmp_path / "b")
    y, p = np.full((NB, len(RC)), 0.5), np.full((NB, len(RC)), 2e6)
    slope = RC / RC[-1]
    y[:NB // 4] += 0.1 * slope
    p[:NB // 4] *= 1 + 0.1 * slope
    bins(a / "run/gasbins.bin", y, p)
    r = np.maximum(R, RC[0]) / RC[-1]          # linear in r: the ring map is exact
    A = sc.ring_area(R)
    g = {k: v["value"] for k, v in sc.compare(a, b)["gates"].items()}
    assert np.isclose(g["trans_rms"], 0.1 * np.sqrt(0.25 * (A * r ** 2).sum() / A.sum()), rtol=1e-9)
    assert np.isclose(g["pwall_rel_l2"], 0.1 * np.sqrt(0.25 * np.mean(r ** 2)), rtol=1e-9)
    assert np.isclose(g["ring_impulse"], 0.1 * 0.25 * (A * r).sum() / A.sum(), rtol=1e-9)


def test_compare_refuses(tmp_path):
    a, b = make(tmp_path / "a"), make(tmp_path / "b")
    one = np.ones((NB, len(RC)))
    t = np.arange(NB) * W
    t[50:] += W                                 # a gap
    bins(a / "run/gasbins.bin", one, one, t=t)
    with pytest.raises(ValueError):
        sc.compare(a, b)
    bins(a / "run/gasbins.bin", one, one)
    bins(b / "run/gasbins.bin", one, 0 * one)   # zero denominator
    with pytest.raises(ValueError):
        sc.compare(a, b)


def test_target_decisions(tmp_path):
    rep = sc.ledgers(make(tmp_path / "a", pe_on=[(3, 100, 200), (3, 300, 400)], veto=[(3, 200, 300), (5, 10, 30)]))["report"]
    ring = rep["rings"][3]
    assert ring["pe_switches"] == 4 and np.allclose(ring["pe_switch_times_ns"], [4.95, 9.95, 14.95, 19.95])
    assert np.isclose(ring["veto_duty"], 1 / 3) and rep["rings"][5]["veto_duty"] == 1 and rep["rings"][0]["veto_duty"] is None
    A = sc.ring_area(R)
    assert np.isclose(rep["pe_mass_kg"], A[3] * 200 * 0.05e-9) and np.isclose(rep["retained_peak_J"], 10 * A[[3, 5]].max())


def test_cli(tmp_path, capsys):
    a, b = make(tmp_path / "a"), make(tmp_path / "b")
    assert sc.main([str(a), str(b), "--out", str(tmp_path / "s.json")]) == 0 and json.loads((tmp_path / "s.json").read_text())["pass"]
    assert sc.main([str(make(tmp_path / "c", mass=2e-13)), str(b)]) == 1
