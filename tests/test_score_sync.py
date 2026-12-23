"""scripts/score_sync.py on synthetic runs: the target side comes from the real server fed by a scripted client, the gas side is written
from closed-form numbers. Every guard is then shown one deliberately damaged input."""
import importlib.util
import json
import re
import shutil
import socket
import struct
import threading
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("score_sync", ROOT / "scripts/score_sync.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)
from lipsim import params as P  # noqa: E402
from lipsim.tables.build import write_bin  # noqa: E402
from lipsim.target import sync_server as ss  # noqa: E402

CASE = ROOT / "configs/cases/v1rsxgpe2_pr_high.yaml"
T, NC, SHAPE = 60.0, 64, (64, 24)
DR = 0.5e-6
RC = (np.arange(NC) + 0.5) * DR                    # 32 um: reaches beyond the last ring (28.1 um)
AREA = 2 * np.pi * RC * DR
INI = f"X1-grid    2  0.0  40  u  20.0  24  u  32.0\ntstop   {T:g}\nDROP_M   0.0\nDROP_A0   0.0\nP_AMB 101325\n"


def client(c, nt, dt, flags, trans, pw, knight, r):
    """Plays PLUTO: one solver step per interval; the phase-explosion mass and energy follow the served rows."""
    c.sendall(ss.MAGIC + struct.pack("<i", 0) + struct.pack("<2id", nt + 1, flags, dt))
    nf = 9
    head = ss._recv(c, 24)
    nr, nf = struct.unpack("<2i", head[16:])
    ss._recv(c, 8 + 8 * (nt + 1) + 8 * nr + 16 * nf + 8 * (2 + nf * nr))
    t = np.arange(nt + 1) * dt
    for n in [*range(1, nt + 1), nt + 1]:
        final = n > nt
        k = nt if final else n
        lo, hi = (t[n - 2], t[n - 1]) if n > 1 else (0.0, 0.0)
        v = np.zeros((1 + len(ss.COLS), NC))
        v[0] = RC
        f = {x: v[1 + i] for i, x in enumerate(ss.COLS)}
        f["area"][:], f["trans"][:], f["pwall"][:] = AREA, trans if n > 1 else 1.0, pw if n > 1 else 0.0
        f["I_top"][:], f["I_surf"][:] = 1.0, trans
        if n > 1 and hi * 1e9 > 25:
            f["knight_kg"][:] = knight * AREA * np.exp(-(RC / 9e-6) ** 2) * (hi - lo)
            f["knight_J"][:] = 2.4e6 * f["knight_kg"]
            f["wall_J"][:] = 1e9 * AREA * (hi - lo)
            f["cond_kg"][:] = 0.1 * f["knight_kg"]
            f["cond_J"][:] = 1e6 * f["cond_kg"]
        f["pe_kg"][0], f["pe_J"][0] = client.pe(n)
        c.sendall(ss.MAGIC + struct.pack("<i", 2 if final else 1) + struct.pack("<4i3d", k, NC, int(n > 1), 0, t[k], lo, hi) + v.tobytes())
        ss._recv(c, 24 + (0 if final else 8 * (2 + nf * nr)))
    c.close()


def make(d, dt_ns=0.05, trans=0.6, pw=2e6, knight=2e4, mode="live", scale=1.0):
    """A complete run folder whose books all close."""
    cfg = P.resolve(yaml.safe_load(CASE.read_text(encoding="utf-8")))
    src, run = d / "source", d / "run"
    src.mkdir(parents=True)
    (run / "lip_tables").mkdir(parents=True)
    ses = ss.Session(cfg, dt_ns * 1e-9, T * 1e-9)
    nt, A = ses.s.nt, ses.A
    o = ses.s.out

    def pe(n):   # admitted mass of the interval before the last served row
        m = float((o["mdot_pe"][n - 1] * A).sum() * ses.s.dt) if n > 1 else 0.0
        return m, 4e6 * m
    client.pe = pe
    a, b = socket.socketpair()
    th = threading.Thread(target=client, args=(a, nt, ses.s.dt, 2, trans, pw, knight, ses.r))
    th.start()
    with open(src / "sync_journal.bin", "wb") as j, open(src / "sync_ledger.csv", "w") as led:
        led.write(",".join(ss.LEDGER) + "\n")
        why = ss.serve(ses, b, j, led)
    th.join()
    b.close()
    assert ses.final, why
    ss.tb.write_outputs(src, cfg, ses.r, ses.s.result(), ses.trans, ses.pwall, ses.pe, ses.bp, 0, None,
                        {"sync": {"complete": True, "final": True, "rows": nt, "rows_total": nt, "dt_ns": dt_ns, "ended": why, "wall_heat": False,
                                  "knight_settle": True, "replay": None, **ses.summary()}})
    np.savez(src / "sync_rings.npz", t=ses.s.times, r=ses.r, D=ses.geo[:, 0], R=ses.geo[:, 1], outstanding_kg=ses.outstanding, **ses.rings)
    np.concatenate([[nt + 1], ses.s.times, *ses.geo.T]).astype("<f8").tofile(src / "crater_knots.bin")
    # gas side
    tab = run / "lip_tables"
    ax = {"log10_rho": np.linspace(-5, 3, 5), "log10_T": np.linspace(2, 5, 7), "Y_cu": np.array([0.0, 1.0])}
    write_bin(tab / "eos.bin", ax, {"e": np.full((5, 7, 2), 5e6)})
    (tab / "opt.bin").write_bytes(b"opt")
    (tab / "crown.txt").write_text("0 0\n1000 0\n")
    (tab / "gasbins.txt").write_text("0.5\n")
    keys = {"port": 5, "rows": nt + 1, "dt_s": ses.s.dt, "wall_heat": 0, "knight_settle": 1, "crater_table": 0}
    (tab / "sync.txt").write_text("".join(f"{k} {v!r}\n" for k, v in keys.items()))
    (run / "pluto.ini").write_text(INI)
    nb = round(T / 0.5)
    k = np.arange(nb)
    m = round(0.5 / dt_ns)
    np.concatenate([[NC, 0.5], RC, np.column_stack([k, k * 0.5, k * 0.5 + 0.5, np.full(nb, 0.5), np.full(nb, m), np.full((nb, NC), trans), np.full((nb, NC), pw)]).ravel()]).tofile(run / "gasbins.bin")
    L = ses.summary()["totals"]
    E = json.loads((src / "source_meta.json").read_text())["budget_J"]
    Mk, Mp, Mc = L["gas_knight_kg"], L["gas_pe_kg"], L["cond_kg"]
    KE = float((o["Kpe_cum"][-1] * A).sum())
    end = dict(M_src=Mk + Mp - Mc, M_recondensed=Mc, M_pe=Mp, Ekin_pe=KE, E_src=L["gas_knight_J"] + L["gas_pe_J"] - L["cond_J"], E_wall=L["gas_to_wall_J"],
               E_targ_abs=E["abs"], E_gas_abs=4e-5 * scale, E_esc=3e-5, E_rad=2e-6, M_wall_refill=1e-16, E_wall_refill=1e-9)
    end |= dict(E_inc=E["abs"] + end["E_gas_abs"] + end["E_esc"], M_Cu=end["M_src"], M_total=8e-9 + end["M_src"] + 1e-16, E_kinetic=1e-6)
    end["E_internal"] = 1e-3 + end["E_gas_abs"] + end["E_src"] - end["E_rad"] - end["E_wall"] + 1e-9 - 1e-6
    names = ("t_ns,E_internal,E_kinetic,M_Cu,M_total,E_inc,E_gas_abs,E_targ_abs,E_esc,E_rad,M_src,E_src,E_wall,E_bd_transfer,M_drop_airborne,M_recondensed,M_pe,M_pe_capped,"
             "M_pe_unplaced,Ekin_pe,Ekin_pe_capped,Ekin_pe_unplaced,M_wall_unplaced,M_Cu_wall_unplaced,E_wall_unplaced,M_wall_refill,E_wall_refill").split(",")
    zero = {"E_internal": 1e-3, "M_total": 8e-9}
    rows = [{x: zero.get(x, 0.0) + (end.get(x, 0.0) - zero.get(x, 0.0)) * q for x in names} | {"t_ns": T * q} for q in np.linspace(0, 1, 121)]
    write_budget(d, names, rows)
    sha = {x.name: sc.sha(x) for x in tab.iterdir() if x.name in ("eos.bin", "opt.bin", "crown.txt")}
    man = dict(mode=mode, conduction_fix=True, tstop_ns=T, dt_ns=None if dt_ns == 0.05 else dt_ns, wall_heat=False, knight_settle=True, case=f"D:\\x\\{CASE.name}",
               commit="83b49f23", exe_sha256="ab" * 32, archived_ini_sha256="cd", pluto_command=["mpiexec", "pluto.exe"], pluto_rc=0, server_rc=0,
               inputs={**sha, "pluto.ini": sc.sha(run / "pluto.ini"), "sync.txt": keys})
    (d / "run_manifest.json").write_text(json.dumps(man))
    return d


def write_budget(d, names, rows):
    (d / "run/budget.csv").write_text("\n".join([",".join(names)] + [",".join(f"{x[k]:.10e}" for k in names) for x in rows]) + "\n")


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    d = tmp_path_factory.mktemp("runs")
    return make(d / "a", trans=0.61, pw=2.05e6, mode="S1"), make(d / "b", 0.025, mode="S2", scale=1.01)


@pytest.fixture
def a(runs, tmp_path):
    return Path(shutil.copytree(runs[0], tmp_path / "a", copy_function=shutil.copy))


@pytest.fixture
def b(runs, tmp_path):
    return Path(shutil.copytree(runs[1], tmp_path / "b", copy_function=shutil.copy))


def edit_json(f, **kw):
    x = json.loads(f.read_text())
    for k, v in kw.items():
        *path, last = k.split("__")
        y = x
        for p in path:
            y = y[p]
        y[last] = v
    f.write_text(json.dumps(x))


def edit_budget(d, **kw):
    x = sc.table(d / "run/budget.csv")
    for k, f in kw.items():
        x[k][-1] = f(x[k][-1])
    write_budget(d, x.dtype.names, [{k: r[k] for k in x.dtype.names} for r in x])


def edit_npz(f, change):
    with np.load(f) as z:
        x = {k: z[k] for k in z.files}
    change(x)
    np.savez(f, **x)


def edit_bins(d, change):
    f = d / "run/gasbins.bin"
    b = np.fromfile(f)
    v = b[2 + NC:].reshape(-1, 5 + 2 * NC)
    x = change(b, v)
    (b if x is None else x).tofile(f)


def edit_message(d, n, change):
    """Change the client's message for row n (fields as an array: radii, then COLS)."""
    f = d / "source/sync_journal.bin"
    raw, k = bytearray(f.read_bytes()), 0
    while k < len(raw):
        size = struct.unpack("<I", raw[k + 1:k + 5])[0]
        m = k + 5
        if raw[k:k + 1] == b"C" and struct.unpack("<2i", raw[m + 8:m + 16])[1] == n and struct.unpack("<i", raw[m + 8:m + 12])[0] == 1:
            head, v = list(struct.unpack("<4i3d", raw[m + 12:m + 52])), np.frombuffer(bytes(raw[m + 52:m + size]), "<f8").reshape(-1, NC).copy()
            change(head, v)
            raw[m + 12:m + size] = struct.pack("<4i3d", *head) + v.tobytes()
        k = m + size
    f.write_bytes(raw)


def failed(res):
    return {r["item"] for r in (res.rows if hasattr(res, "rows") else res["items"]) if r["pass"] is False}


COL = {k: 1 + i for i, k in enumerate(ss.COLS)}


def set_(i, x):
    def f(_, v):
        v[i] = x(v[i])
    return f


def cut(f, n):
    f.write_bytes(f.read_bytes()[:-n])


def test_closed_runs_pass(runs):
    for d in runs:
        x = sc.ledgers(d, T, SHAPE)
        assert x["pass"], [r for r in x["items"] if r["pass"] is False]
        assert x["structure"]["pass"] and set(x["ledgers"]) >= {"mass_interface", "mass_total_gas", "pe_ekin_interface"}


DAMAGE = {   # item that must fail: how the folder is damaged
    "bin width 0.5 ns": lambda d: edit_bins(d, lambda b, v: b.__setitem__(1, 0.25)),
    "bin count": lambda d: edit_bins(d, lambda b, v: b[:-(5 + 2 * NC)]),
    "bin edges exact": lambda d: edit_bins(d, lambda b, v: v.__setitem__((slice(40, 41), 1), 20.0001)),
    "bins fully covered": lambda d: edit_bins(d, lambda b, v: v.__setitem__((7, 3), 0.49)),
    "bin fields physical": lambda d: edit_bins(d, lambda b, v: v.__setitem__((7, 9), 1.01)),
    "column axis = pluto.ini": lambda d: edit_bins(d, lambda b, v: b.__setitem__(slice(2, 2 + NC), b[2:2 + NC] + 5e-9)),   # inside allclose's default 10 nm
    "journal: time integrals = gas bins": lambda d: edit_bins(d, lambda b, v: v.__setitem__((30, 5 + NC), 2.06e6)),
    "journal: steps = gas bins": lambda d: edit_bins(d, lambda b, v: v.__setitem__((30, 4), 1000)),
    "bins readable": lambda d: cut(d / "run/gasbins.bin", 8),
    "budget complete and finite": lambda d: cut(d / "run/budget.csv", 9),
    "budget from 0 to end time": lambda d: edit_budget(d, t_ns=lambda x: 59.9),
    "solver exit code 0": lambda d: edit_json(d / "run_manifest.json", pluto_rc=1),
    "server exit code 0": lambda d: edit_json(d / "run_manifest.json", server_rc=1),
    "end time": lambda d: edit_json(d / "run_manifest.json", tstop_ns=59.0),
    "started from zero": lambda d: edit_json(d / "run_manifest.json", pluto_command=["pluto.exe", "-restart", "3"]),
    "input hashes = manifest": lambda d: (d / "run/lip_tables/opt.bin").write_bytes(b"other"),
    "lip_tables complete": lambda d: (d / "run/lip_tables/crater.txt").write_text("0 0 0\n"),
    "crown is zero": lambda d: (d / "run/lip_tables/crown.txt").write_text("0 0\n1000 3\n"),
    "server complete": lambda d: edit_json(d / "source/source_meta.json", sync__complete=False),
    "advances": lambda d: edit_json(d / "source/source_meta.json", sync__rows=1199),
    "interval and options agree": lambda d: edit_json(d / "source/source_meta.json", sync__knight_settle=False),
    "case": lambda d: edit_json(d / "source/source_meta.json", case="v1s_low"),
    "ring axis = case": lambda d: edit_npz(d / "source/target_source.npz", lambda x: x.update(r=x["r"] * (1 + 1e-7))),
    "time axis": lambda d: edit_npz(d / "source/target_source.npz", lambda x: x.update(t=x["t"] * (1 + 1e-9))),
    "source fields finite": lambda d: edit_npz(d / "source/target_source.npz", lambda x: x["Tv"].__setitem__((5, 5), np.nan)),
    "row 0 is zero": lambda d: edit_npz(d / "source/target_source.npz", lambda x: x["Ts"].__setitem__((0, 0), 300.0)),
    "target_source.bin = npz": lambda d: (d / "source/target_source.bin").write_bytes((d / "source/target_source.bin").read_bytes()[:-8] + struct.pack("<d", 1.5)),
    "rings and crater knots agree": lambda d: cut(d / "source/crater_knots.bin", 8),
    "journal": lambda d: cut(d / "source/sync_journal.bin", 5),
    "journal: totals = sync_ledger.csv": lambda d: (d / "source/sync_ledger.csv").write_text(
        re.sub(r"(?m)^(\d+,.*),([^,]+)$", r"\1,\2", (d / "source/sync_ledger.csv").read_text().replace("e-1", "e-2"))),
    "journal: steps = sync_ledger.csv": lambda d: (d / "source/sync_ledger.csv").write_text("\n".join((d / "source/sync_ledger.csv").read_text().splitlines()[:-1]) + "\n"),
    "target record": lambda d: (d / "source/sync_rings.npz").unlink(),
    "journal: served rows = source": lambda d: edit_npz(d / "source/target_source.npz", lambda x: x["mdot"].__setitem__((900, 3), 1.0)),
    "journal: columns owned once": lambda d: edit_message(d, 900, set_((COL["area"], 5), lambda x: 2 * x)),
    "journal: intervals contiguous": lambda d: edit_message(d, 900, lambda h, v: h.__setitem__(5, h[5] * 0.999)),
    "journal: empty intervals carry nothing": lambda d: edit_message(d, 1, set_((COL["pe_kg"], 0), lambda x: 1e-20)),
    "journal: messages physical": lambda d: edit_message(d, 900, set_((COL["trans"], 5), lambda x: 1.2)),
    "journal: feedback used = feedback sent": lambda d: edit_message(d, 900, set_(COL["pwall"], lambda x: x * 1.001)),
    "journal: totals = source_meta.json": lambda d: edit_message(d, 900, set_(COL["knight_J"], lambda x: x * 1.01)),
    "settlement = G(u) - P(u) - C": lambda d: edit_npz(d / "source/sync_rings.npz", lambda x: x["settled_kg"].__setitem__((900, 2), x["settled_kg"][900, 2] + 1e-20)),
    "ring identity G = P + C + out": lambda d: edit_npz(d / "source/sync_rings.npz", lambda x: x["outstanding_kg"].__setitem__(3, x["outstanding_kg"][3] + 1e-20)),
    "beyond the last ring": lambda d: edit_json(d / "source/source_meta.json", sync__totals__knight_beyond_kg=0.0),
    # books that no longer close
    "gas: phase explosion mass": lambda d: edit_budget(d, M_pe=lambda x: x * 1.001, M_src=lambda x: x),
    "gas: condensed mass": lambda d: edit_budget(d, M_recondensed=lambda x: x * 1.01),
    "gas: Knight + PE mass": lambda d: edit_budget(d, M_src=lambda x: x * 1.001),
    "gas: Knight + PE energy": lambda d: edit_budget(d, E_src=lambda x: x * 1.001),
    "gas: wall heat": lambda d: edit_budget(d, E_wall=lambda x: x * 1.1),
    "mass_interface": lambda d: edit_budget(d, M_pe_capped=lambda x: 2e-14),
    "mass_cu_gas": lambda d: edit_budget(d, M_Cu=lambda x: x * 0.98),
    "mass_total_gas": lambda d: edit_budget(d, M_total=lambda x: x + 1e-14),     # 1e-6 of the ambient gas, still found
    "energy_target": lambda d: edit_json(d / "source/source_meta.json", budget_J__stored=0.0),
    "energy_gas": lambda d: edit_budget(d, E_internal=lambda x: x - 1e-6),
    "laser_split": lambda d: edit_budget(d, E_esc=lambda x: x * 1.1),
    "pe_mass_unplaced": lambda d: edit_budget(d, M_pe_unplaced=lambda x: 2e-14),
    "pe_ekin_unplaced": lambda d: edit_budget(d, Ekin_pe_unplaced=lambda x: 1.0),
    "pe_ekin_interface": lambda d: edit_budget(d, Ekin_pe=lambda x: x * 1.02),
    "target_absorption": lambda d: edit_budget(d, E_targ_abs=lambda x: x * 1.06),
}


@pytest.mark.parametrize("item", DAMAGE)
def test_damage_is_found(item, a):
    DAMAGE[item](a)
    x = sc.ledgers(a, T, SHAPE)
    assert item in failed(x) and not x["pass"], failed(x)


@pytest.mark.parametrize("name", ["run/gasbins.bin", "run/budget.csv", "source/sync_ledger.csv", "source/sync_journal.bin", "source/source_meta.json",
                                  "source/target_source.npz", "source/target_source.bin", "source/crater_knots.bin", "run_manifest.json"])
def test_missing_file_fails(name, a):
    (a / name).unlink()
    x = sc.ledgers(a, T, SHAPE)
    assert not x["pass"] and not x["structure"]["pass"]


def test_expected_shape_and_end(a):
    assert "column count" in failed(sc.ledgers(a, T, (188, 24))) and "ring count" in failed(sc.ledgers(a, T, (64, 20)))
    assert "end time" in failed(sc.ledgers(a, 800.0, SHAPE))


def test_opposite_channel_errors_do_not_cancel(a):
    dm = 3e-14
    edit_budget(a, M_pe=lambda x: x + dm)
    x = sc.ledgers(a, T, SHAPE)
    assert "mass_interface" in failed(x) and "gas: phase explosion mass" in failed(x)


def parcels_on(d, evaporated=2e-15, e=5e6 - 4.73e6):
    """Enable parcels in a closed run: evaporated mass and its energy enter the gas."""
    ini = d / "run/pluto.ini"
    ini.write_text(ini.read_text().replace("DROP_M   0.0", "DROP_M   4e-12").replace("DROP_A0   0.0", "DROP_A0   3e-6") + "DROP_TCAP 7020\nDROP_LV 4730000\nCOND_TB 2835\n")
    edit_json(d / "run_manifest.json", inputs__pluto_x=None)
    x = json.loads((d / "run_manifest.json").read_text())
    del x["inputs"]["pluto_x"]
    x["inputs"]["pluto.ini"] = sc.sha(ini)
    (d / "run_manifest.json").write_text(json.dumps(x))
    edit_budget(d, M_drop_airborne=lambda x: 1e-12 - evaporated, M_src=lambda x: x + evaporated, M_Cu=lambda x: x + evaporated, M_total=lambda x: x + evaporated,
                E_src=lambda x: x + evaporated * e, E_internal=lambda x: x + evaporated * e)
    t = sc.table(d / "run/budget.csv")["t_ns"]
    row = lambda k, s: f"{s:.6e},1,{1e-12 if k else 0:.10e},{evaporated if k else 0:.10e},{1e-12 - evaporated if k else 0:.10e},0,0\n"  # noqa: E731
    (d / "run/droplets.csv").write_text("t_ns,n_parcels,M_launched,M_evaporated,M_airborne,z_top_half_um,z_front_um\n" + "".join(row(k == len(t) - 1, s) for k, s in enumerate(t)))


def test_parcels(a):
    parcels_on(a)
    x = sc.ledgers(a, T, SHAPE)
    assert x["pass"], failed(x)
    shifts = [r for r in x["items"] if r["item"].startswith("drop_")]
    assert len(shifts) == 2 and all(r["pass"] is None for r in shifts)   # S1, but not at 800 ns: reported only
    f = a / "run/droplets.csv"
    full = f.read_text()
    f.write_text("\n".join(full.splitlines()[:-1]) + "\n")   # ends early
    assert "droplets.csv agrees with budget" in failed(sc.ledgers(a, T, SHAPE))
    f.unlink()
    assert "droplets.csv" in failed(sc.ledgers(a, T, SHAPE))


def test_drop_gate_scope():
    cfg = P.resolve(yaml.safe_load(CASE.read_text(encoding="utf-8")))
    mass, depth = 1.2e-12, 3e-6
    m, r = dict(sc.batch.droplet_params(cfg, mass))["DROP_M"], sc.batch.droplet_radius(cfg, depth)
    c = {"cfg": cfg, "ini": f"DROP_M {m!r}\nDROP_A0 {r!r}\n", "tstop": 800.0, "man": {"mode": "S1"}}
    it = sc.Items()
    x = sc.drop_items(it, c, mass, depth * 1.06)
    assert x["drop_m"][0] == 0 and np.isclose(x["drop_a0"][0], 0.06) and not it.rows
    for change in ({"tstop": 60.0}, {"man": {"mode": "S2"}}, {"man": {"mode": "S0"}}):
        assert sc.drop_items(it, {**c, **change}, mass, depth * 1.06) == {}
    assert len(it.rows) == 6 and it.passed is False


# ---- comparisons
def test_norms_and_side_by_side_vapour(runs):
    x = sc.compare(*runs, SHAPE)
    g = {k: v["value"] for k, v in x["gates"].items()}
    assert np.isclose(g["pwall_rel_l2"], 0.025, rtol=1e-9) and np.isclose(g["trans_rms"], 0.01, rtol=1e-9) and np.isclose(g["ring_impulse"], 0.025, rtol=1e-9)
    side = x["report"]["vapour_mass_by_side"]
    assert set(side) == {"gas", "target"} and side["gas"] != side["target"] and g["vapour_mass"] == max(side.values())
    assert np.isclose(g["gas_absorbed"], 0.01 / 1.01, rtol=1e-6)


def test_weights(a, b):
    """The pressure norm is unweighted, the others carry area and time."""
    s = RC / RC[-1]

    def change(_, v):
        v[:30, 5:5 + NC] = 0.6 + 0.1 * s
        v[:30, 5 + NC:] = 2e6 * (1 + 0.1 * s)
        v[30:, 5:5 + NC], v[30:, 5 + NC:] = 0.6, 2e6
    edit_bins(a, change)
    g = {k: v["value"] for k, v in sc.compare(a, b, SHAPE)["gates"].items()}
    R = np.load(a / "source/target_source.npz")["r"]
    A, r = sc.ring_area(R), np.maximum(R, RC[0]) / RC[-1]
    assert np.isclose(g["trans_rms"], 0.1 * np.sqrt(0.25 * (A * r ** 2).sum() / A.sum()), rtol=1e-9)
    assert np.isclose(g["pwall_rel_l2"], 0.1 * np.sqrt(0.25 * np.mean(r ** 2)), rtol=1e-9)
    assert np.isclose(g["ring_impulse"], 0.1 * 0.25 * (A * r).sum() / A.sum(), rtol=1e-9)


def test_both_truncated_is_no_pass(a, b):
    for d in (a, b):
        edit_bins(d, lambda x, v: x[:-(5 + 2 * NC)])
    x = sc.compare(a, b, SHAPE)
    assert "bin count" in failed(x) and not x["pass"]


def pressure(d, f):
    """Scale the bins only; the comparison is tested here, not the journal agreement."""
    edit_bins(d, lambda b, v: v.__setitem__((slice(None), slice(5 + NC, None)), 2e6 * f))


@pytest.mark.parametrize("f, third, ok", [(1.05, False, True), (1 + 0.1 / 1.5, True, True), (1.09, True, True), (1.1000001, False, False)])
def test_third_member_trigger(a, b, f, third, ok):
    pressure(a, f)
    x = sc.compare(a, b, SHAPE)
    if f == 1 + 0.1 / 1.5:   # equality, not only above
        x["gates"]["pwall_rel_l2"]["value"] = sc.LIMITS["pwall_rel_l2"] / sc.MARGIN
        assert abs(sc.compare(a, b, SHAPE)["gates"]["pwall_rel_l2"]["value"] / x["gates"]["pwall_rel_l2"]["value"] - 1) < 1e-9
    assert x["pass"] == ok and (not third or f < 1.08 or "pwall_rel_l2" in x["third_member"]) and (third or ok is False or not x["third_member"])


def test_pair_status(runs, monkeypatch, tmp_path):
    a, b = runs
    it, _, status = sc.cmd_pair(a, b, shape=SHAPE, tstop=T)
    assert status == "PASS", failed(it)
    real = sc.compare
    third = lambda *x, **k: real(*x, **k) | {"third_member": ["pwall_rel_l2"]}  # noqa: E731
    monkeypatch.setattr(sc, "compare", third)
    it, _, status = sc.cmd_pair(a, b, shape=SHAPE, tstop=T)
    assert status == "REFINEMENT PENDING" and it.passed
    c = Path(shutil.copytree(b, tmp_path / "c"))
    it, _, status = sc.cmd_pair(a, b, finer=c, shape=SHAPE, tstop=T)   # not a 0.0125 ns run
    assert status == "FAIL" and {"mode", "interval"} <= failed(it)
    monkeypatch.setattr(sc, "cmd_pair", lambda *x, **k: (it, {}, "REFINEMENT PENDING"))
    assert sc.main(["pair", str(a), str(b)]) == 3   # never exit code 0


def test_pair_needs_one_setup(runs, a, b):
    edit_json(b / "run_manifest.json", exe_sha256="ef" * 32)
    it, _, status = sc.cmd_pair(a, b, shape=SHAPE, tstop=T)
    assert status == "FAIL" and failed(it) == {"same exe_sha256"}
    edit_json(b / "run_manifest.json", exe_sha256="ab" * 32, mode="S0", conduction_fix=False)
    assert {"mode", "registered interval", "build with conduction fix"} <= failed(sc.cmd_pair(a, b, shape=SHAPE, tstop=T)[0])
    assert {"mode"} <= failed(sc.cmd_pair(runs[1], runs[0], shape=SHAPE, tstop=T)[0])   # wrong order


def test_g3(a, b):
    for d in (a, b):
        edit_json(d / "run_manifest.json", mode="live")
    pressure_note = sc.cmd_g3(a, b, shape=SHAPE)
    assert pressure_note[2] == "PASS", failed(pressure_note[0])
    assert all(r["pass"] is None for r in pressure_note[0].rows if r["item"] in sc.LIMITS)   # shown, not gated
    edit_json(a / "run_manifest.json", knight_settle=False)
    assert {"knight_settle 1, wall_heat 0", "interval and options agree", "same knight_settle"} <= failed(sc.cmd_g3(a, b, shape=SHAPE)[0])


def test_replay(a, tmp_path):
    d = tmp_path / "rep"
    shutil.copytree(a / "run", d / "run")
    for k in ("target_source.bin", "crater_knots.bin"):
        shutil.copy(a / "source" / k, d / "run/lip_tables" / k)
    (d / "run/lip_tables/sync.txt").unlink()
    man = json.loads((a / "run_manifest.json").read_text())
    man["inputs"].pop("sync.txt")
    (d / "run_manifest.json").write_text(json.dumps(man | {"mode": "replay"}))
    it, res, status = sc.cmd_replay(d, a, shape=SHAPE, tstop=T)
    assert status == "PASS", failed(it)
    assert all(g["value"] == 0 for g in res["comparison"]["gates"].values())
    cut(d / "run/lip_tables/crater_knots.bin", 8)
    assert "source and knots are the recorded ones" in failed(sc.cmd_replay(d, a, shape=SHAPE, tstop=T)[0])


def test_target_decisions():
    """Emission switches and veto switches are counted apart; the duty refers to the time with over-cap energy."""
    n, R = 1000, np.linspace(0, 27.5e-6, 24)
    t, z = np.arange(n + 1) * 0.05e-9, np.zeros((n + 1, 24))
    pe, veto, kept = z.copy(), z.copy(), z.copy()
    pe[100:200, 3] = pe[300:400, 3] = 1
    veto[200:300, 3] = veto[10:30, 5] = 1
    kept[200:300, 3] = 10
    b = np.array([(0., 0, 0, 0, 0, 0, 0), (50., 1, 2, 3, 4, 5, 6)], dtype=[(k, float) for k in ("t_ns", "M_pe", "M_pe_capped", "M_pe_unplaced", "Ekin_pe", "Ekin_pe_capped", "Ekin_pe_unplaced")])
    x = sc.target_report({"bud": b, "src": {"mdot_pe": pe, "Mpe_cum": z + 1, "Kpe_cum": z + 2},
                          "rings": {"t": t, "r": R, "over": np.maximum(pe, veto), "veto": veto, "retained_J_m2": kept}})
    q = x["rings"][3]
    assert q["emission_switches"] == 4 and np.allclose(q["emission_switch_times_ns"], [4.95, 9.95, 14.95, 19.95])
    assert q["veto_switches"] == 2 and np.isclose(q["veto_duty"], 1 / 3) and x["rings"][5]["veto_duty"] == 1 and x["rings"][0]["veto_duty"] is None
    assert x["emission_switches"] == 4 and x["veto_switches"] == 4 and x["cumulative_history"]["gas_Ekin_pe_capped_unplaced"] == [0, 11]


def test_energy_gap(a, capsys):
    g = sc.energy_gap(a)
    y = json.loads((a / "source/source_meta.json").read_text())["sync"]
    k, p = g["rows"]
    T_, s = y["totals"], y["h_shift_J_per_kg"]
    assert np.isclose(p["gap_J"], (4e6 - s) * T_["gas_pe_kg"] - T_["target_pe_J"], rtol=1e-9)
    assert np.isclose(k["gap_J"], (2.4e6 - s) * T_["gas_knight_kg"] - T_["target_latent_J"], rtol=1e-9) and k["record_agrees"] and p["record_agrees"]
    assert sc.main(["energy", str(a)]) == 0 and "Knight" in capsys.readouterr().out


# ---- condition 2: gates against an archive
@pytest.fixture
def gates(runs, tmp_path):
    """An archive (120 ns), a G2 and a G1 folder cut at 60 ns; the server side of G1 is a journal in the older, shorter client format."""
    arc, dt, nr, n = tmp_path / "arc", 0.05, 24, 1201
    names = ["mdot", "Ts"]
    rng = np.random.default_rng(1)
    t, r = np.arange(2 * n - 1) * (dt * 1e-9), np.linspace(0, 27.5e-6, nr)
    f = {k: rng.random((len(t), nr)) for k in (*names, "trans_used")}
    for k in names:
        f[k][0] = 0
    (arc / "source").mkdir(parents=True)
    (arc / "lip_tables").mkdir()
    np.savez(arc / "source/target_source.npz", t=t, r=r, **f)
    for k in ("eos.bin", "opt.bin", "crown.txt", "crater.txt", "target_source.bin"):
        (arc / "lip_tables" / k).write_text(k)
    rec = ["t_ns,x\n"] + [f"{0.5 * k:.6e},{k}\n" for k in range(241)]
    (arc / "budget.csv").write_text("".join(rec))
    (arc / "pluto.ini").write_text("tstop   120.0\nCFL 0.4\n")
    out = []
    for mode in ("G2", "G1"):
        d = tmp_path / mode
        (d / "run").mkdir(parents=True)
        shutil.copytree(arc / "lip_tables", d / "run/lip_tables")
        (d / "run/budget.csv").write_text("".join(rec[:121]) + "6.000000e+01,7\n")
        (d / "run/pluto.ini").write_text("tstop   60\nCFL 0.4\n")
        (d / "run_manifest.json").write_text(json.dumps(dict(mode=mode, pluto_rc=0, server_rc=1, conduction_fix=False, commit="8341fb54", exe_sha256="ab" * 32)))
        out.append(d)
    g1 = out[1]
    (g1 / "run/lip_tables/target_source.bin").unlink()
    (g1 / "run/lip_tables/sync.txt").write_text("port 5\nrows 2401\ndt_s 5e-11\nwall_heat 0\ncrater_table 1\n")
    (g1 / "source").mkdir()
    np.savez(g1 / "source/target_source.npz", t=t[:n + 1], r=r, **{k: v[:n + 1] for k, v in f.items()})
    (g1 / "source/source_meta.json").write_text(json.dumps({"sync": dict(rows=n, rows_total=2400, dt_ns=dt, ended="client closed", complete=False, replay_max_abs_diff=0.0)}))
    row = lambda k: np.zeros(2).tobytes() + np.stack([f[x][k] for x in names]).tobytes()  # noqa: E731
    msg = [(b"C", struct.pack("<i2id", 0, len(t), 0, dt * 1e-9)),
           (b"S", struct.pack("<4id", 0, len(t), nr, 2, 1.0) + t.tobytes() + r.tobytes() + b"".join(k.encode().ljust(16, b"\0") for k in names) + row(0))]
    for k in range(1, n + 1):
        msg += [(b"C", struct.pack("<4i", 1, k, 2, 1) + bytes(24)), (b"S", struct.pack("<4i", 0, k, nr, 2) + row(k))]
    (g1 / "source/sync_journal.bin").write_bytes(b"".join(s + struct.pack("<I", len(m) + 8) + ss.MAGIC + m for s, m in msg))
    return out[0], g1, arc


def swap(f, x, y):
    s = f.read_text()
    assert x in s
    f.write_text(s.replace(x, y))


GATE_DAMAGE = {
    "header and archived records": lambda g2, g1: swap(g2 / "run/budget.csv", "2.950000e+01,59", "2.950000e+01,58"),
    "one terminal record": lambda g2, g1: swap(g2 / "run/budget.csv", "6.000000e+01,7\n", "6.000000e+01,7\n6.000000e+01,7\n"),
    "one terminal record ": lambda g2, g1: swap(g2 / "run/budget.csv", "6.000000e+01,7\n", ""),
    "one terminal record  ": lambda g2, g1: swap(g2 / "run/budget.csv", "6.000000e+01,7", "6.000000e+01,nan"),
    "one terminal record   ": lambda g2, g1: cut(g2 / "run/budget.csv", 1),
    "switches off, tables complete": lambda g2, g1: (g2 / "run/lip_tables/gasbins.txt").write_text("0.5\n"),
    "tables = archive": lambda g2, g1: (g1 / "run/lip_tables/crater.txt").write_text("x"),
    "pluto.ini = archive but tstop": lambda g2, g1: swap(g1 / "run/pluto.ini", "0.4", "0.3"),
    "build without conduction fix": lambda g2, g1: edit_json(g2 / "run_manifest.json", conduction_fix=True),
    "solver exit code 0": lambda g2, g1: edit_json(g2 / "run_manifest.json", pluto_rc=3),
    "same executable and commit": lambda g2, g1: edit_json(g2 / "run_manifest.json", commit="661e6a21"),
    "settlement and heat return off": lambda g2, g1: swap(g1 / "run/lip_tables/sync.txt", "wall_heat 0", "wall_heat 1"),
    "advances": lambda g2, g1: edit_json(g1 / "source/source_meta.json", sync__rows=1202),
    "server ended as expected": lambda g2, g1: edit_json(g1 / "source/source_meta.json", sync__ended="ERROR ValueError: x"),
    "server reports no difference": lambda g2, g1: edit_json(g1 / "source/source_meta.json", sync__replay_max_abs_diff=1e-300),
    "every recorded field": lambda g2, g1: edit_npz(g1 / "source/target_source.npz", lambda x: x["trans_used"].__setitem__((7, 7), 2.0)),
}


def test_gates_pass(gates):
    g2, g1, arc = gates
    it, _, status = sc.cmd_gates(g2, g1, archive=arc)
    assert status == "PASS", it.text()
    assert sc.main(["gates", str(g2), str(g1), "--archive", str(arc), "--commit", "8341"]) == 0
    assert sc.main(["gates", str(g2), str(g1), "--archive", str(arc), "--commit", "661e"]) == 1


@pytest.mark.parametrize("item", GATE_DAMAGE)
def test_gate_damage_is_found(item, gates):
    g2, g1, arc = gates
    GATE_DAMAGE[item](g2, g1)
    it, _, status = sc.cmd_gates(g2, g1, archive=arc)
    assert status == "FAIL" and item.strip() in failed(it), it.text()


@pytest.mark.parametrize("item, pos", [("row 0", 0), ("every served field", 600), ("time and radius axes", None)])
def test_served_rows_are_checked(item, pos, gates):
    g2, g1, arc = gates
    f = g1 / "source/sync_journal.bin"
    raw = bytearray(f.read_bytes())
    hello = 5 + 8 + 20
    first = hello + 5 + 8 + 16 + 8 + 8 * 2401 + 8 * 24 + 32
    at = hello + 5 + 8 + 16 + 8 + 8 * 100 if pos is None else first + 16 if pos == 0 else first + 400 + (pos - 1) * (5 + 8 + 40 + 5 + 8 + 16 + 400) + 5 + 8 + 40 + 5 + 8 + 16 + 16
    raw[at:at + 8] = struct.pack("<d", struct.unpack("<d", raw[at:at + 8])[0] + 1e-9)
    f.write_bytes(raw)
    it, _, status = sc.cmd_gates(g2, g1, archive=arc)
    assert status == "FAIL" and item in failed(it), it.text()
