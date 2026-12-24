"""Floor temperature jump together with the step-synchronous coupling (PREREG_v0, section SW): coarse live runs with laser, evaporation, phase
explosion, growing crater, target rings and exterior. LIP_SERIAL_EXE (this commit), LIP_TABLES with LIP_CONFIG; LIP_FROZEN_EXE and LIP_PARENT_EXE
(builds of f7a530dd and 83b49f23); LIP_MPI_EXE and MPIEXEC for ranks. Two runs at a time."""
import ctypes
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pytest
import yaml
from scipy.interpolate import RegularGridInterpolator

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
import score_sync  # noqa: E402
from lipsim import params as P  # noqa: E402
from lipsim.batch import make_ini  # noqa: E402
from lipsim.io import pluto, walljump  # noqa: E402
from lipsim.tables import wall_air  # noqa: E402
from lipsim.tables.build import read_bin  # noqa: E402
from lipsim.target import sync_server as ss  # noqa: E402

CASE = ROOT / "configs/cases/v1rsxgpe2_pr_high.yaml"
ALPHA = P.get("wall_accommodation_air")
T_END, DT, N = float(os.getenv("LIP_T_END", "60")), 0.05, 34   # ns, ns, cells of 1 um: the last target ring is at 27.5 um
GRID = f"2 0 {N} u {N} 24 s 500"   # the stretched part holds the shock, otherwise the gas ledgers of the scorer show the outflow
OFF = {"off": "LIP_SERIAL_EXE", "f7a530dd": "LIP_FROZEN_EXE", "83b49f23": "LIP_PARENT_EXE"}


def say(name, value, limit):
    print(f"\n  {name}: {value:.3g} (limit {limit:g})", end="")


def live(out, tables, exe, member=None, wall_heat=0, ranks=0):
    """One live run laid out as scripts/win/run_sync.py does, so that the scorer can read it. member: lo, hi or None (no wall_jump.txt)."""
    run, tab = out / "run", out / "run/lip_tables"
    tab.mkdir(parents=True)
    for n in ("eos.bin", "opt.bin") + (("wall_air.bin",) if member else ()):
        shutil.copyfile(tables / n, tab / n)
    if member:
        (tab / "wall_jump.txt").write_text(f"{ALPHA[member]!r}\n")
    (tab / "crown.txt").write_text("0 0\n1000 0\n")
    (tab / "gasbins.txt").write_text("0.5\n")
    ini = make_ini(P.resolve(yaml.safe_load(CASE.read_text())), "G0wr", "thin", T_END, 1, 1000, 0, 5.8e-6, 9.6e-6)
    for key, value in {"X1-grid": GRID, "X2-grid": GRID, "CROWN_ON": 1, "DROP_M": 0, "DROP_A0": 0}.items():
        ini, n = re.subn(rf"(?m)^{key}\s+[^\n]+", f"{key} {value}", ini)
        assert n == 1, key
    (run / "pluto.ini").write_text(ini)
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    pf = out / "port.json"
    with open(out / "server.log", "w") as log:
        srv = subprocess.Popen([sys.executable, "-m", "lipsim.target.sync_server", "--case", str(CASE), "--out", str(out / "source"), "--t-end-ns", str(T_END),
                                "--dt-ns", str(DT), "--port-file", str(pf)], env=env, stdout=log, stderr=subprocess.STDOUT)
    while not pf.exists():
        assert srv.poll() is None, (out / "server.log").read_text()
        time.sleep(0.05)
    keys = {**json.loads(pf.read_text()), "wall_heat": wall_heat, "knight_settle": 1}
    (tab / "sync.txt").write_text("".join(f"{k} {v!r}\n" for k, v in keys.items()))
    cmd = [os.environ[exe]] if not ranks else [os.environ["MPIEXEC"], "-n", str(ranks), os.environ[exe], "-dec", str(ranks), "1"]
    p = subprocess.run(cmd, cwd=run, env=env, capture_output=True, text=True)
    (out / "pluto.log").write_text(p.stdout + p.stderr)
    man = {"mode": "live", "pluto_rc": p.returncode, "server_rc": srv.wait(120), "tstop_ns": T_END, "dt_ns": DT, "wall_heat": bool(wall_heat), "knight_settle": True,
           "wall_jump_alpha": ALPHA[member] if member else None, "pluto_command": cmd, "case": str(CASE), "inputs": {f.name: score_sync.sha(f) for f in [*tab.iterdir(), run / "pluto.ini"] if f.name != "sync.txt"}}
    (out / "run_manifest.json").write_text(json.dumps(man))
    return out


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    if not (os.getenv("LIP_TABLES") and os.getenv("LIP_SERIAL_EXE")):
        pytest.skip("set LIP_TABLES and LIP_SERIAL_EXE")
    d = tmp_path_factory.mktemp("sw")
    shutil.copytree(os.environ["LIP_TABLES"], d / "tables")
    cfg = os.environ.get("LIP_CONFIG", str(ROOT / "configs/tables/v0_lowres.yaml"))
    assert wall_air.main(["--tables", str(d / "tables"), "--config", cfg, "--member", "lo"]) == 0
    todo = {"lo": ("LIP_SERIAL_EXE", "lo"), "hi": ("LIP_SERIAL_EXE", "hi"), "heat": ("LIP_SERIAL_EXE", "lo", 1), **{k: (v,) for k, v in OFF.items() if os.getenv(v)}}
    with ThreadPoolExecutor(2) as pool:
        jobs = {k: pool.submit(live, d / k, d / "tables", *a) for k, a in todo.items()}
    return {"tables": d / "tables", **{k: j.result() for k, j in jobs.items()}}


def complete(out):
    man = json.loads((out / "run_manifest.json").read_text())
    assert man["pluto_rc"] == 0 and man["server_rc"] == 0, (out / "pluto.log").read_text()[-1500:]


def books(out):
    """Last budget row, walljump record, and the journal's extensive columns: per request (advances, then FINAL) and column."""
    J = []
    for side, b in score_sync.journal(out / "source/sync_journal.bin"):
        if side == b"C" and struct.unpack("<i", b[:4])[0]:
            nc = struct.unpack("<4i", b[4:20])[1]
            J.append(np.frombuffer(b[44:], "<f8").reshape(1 + len(ss.COLS), nc))
    J = np.array(J)
    w = walljump.read(out / "run/walljump.bin") if (out / "run/walljump.bin").exists() else None
    b = np.genfromtxt(out / "run/budget.csv", names=True, delimiter=",")
    return b[-1], w, J[0, 0], {k: J[:, 1 + i] for i, k in enumerate(ss.COLS)}


@pytest.mark.parametrize("ref", ["f7a530dd", "83b49f23"])
def test_off_is_the_parent(runs, ref):
    """a) Without wall_jump.txt: solver output, feedback and source records byte for byte."""
    if ref not in runs:
        pytest.skip(f"set {OFF[ref]}")

    def files(out):
        complete(out)
        fs = [f for f in (out / "run").iterdir() if f.suffix == ".dbl" or f.name in ("budget.csv", "dbl.out", "gasbins.bin") or f.name.startswith("surftrans")]
        return {f.name: f.read_bytes() for f in fs + [out / "source" / n for n in ("sync_journal.bin", "sync_ledger.csv", "target_source.bin", "crater_knots.bin")]}
    a, b = files(runs["off"]), files(runs[ref])
    assert len(a) > 12 and a.keys() == b.keys() and [k for k in a if a[k] != b[k]] == []
    assert not (runs["off"] / "run/walljump.bin").exists()
    assert (runs["lo"] / "run/budget.csv").read_bytes() != a["budget.csv"]


@pytest.mark.parametrize("name", ["lo", "hi", "heat"])
def test_books(runs, name):
    """b) budget.csv, walljump.bin and the journal hold the same heat, in total and per column; supports add up; ledgers of the scorer."""
    out = runs[name]
    complete(out)
    b, w, rc, f = books(out)
    q = w["mol"] + w["other"]
    ab = np.abs(w["mol"]).sum() + np.abs(w["other"]).sum()
    h = walljump.histories(w)
    split = {s: h[s]["mol"].sum() + h[s]["other"].sum() for s in h}
    assert w["alpha"] == ALPHA["hi" if name == "hi" else "lo"] and np.array_equal(rc, w["r"]) and w["t1"][-1] == T_END and len(w["t0"]) == round(T_END / 0.5)
    err = {"walljump - budget": q.sum() - b["E_wall"], "journal - budget": f["wall_J"].sum() - b["E_wall"],
           "journal - walljump, columns": np.abs(f["wall_J"].sum(axis=0) - q.sum(axis=0)).sum(), "rings + exterior - budget": sum(split.values()) - b["E_wall"]}
    for k, x in err.items():
        say(f"{name}: {k}", abs(x) / ab, 1e-10)
    print(f"\n  E_wall {b['E_wall']:.4e} J (absolute {ab:.4e}), rings {split['target']:.4e}, exterior {split['exterior']:.4e}, molecular share "
          f"{np.abs(w['mol']).sum() / ab:.3f}, largest jump/delta {w['jump_over_delta'].max():.2f}", end="")
    assert all(abs(x) < 1e-10 * ab for x in err.values()) and np.isfinite(q).all()
    ext = w["r"] > w["r_support"]
    assert 3 < ext.sum() < len(ext) and np.abs(w["mol"][:, ext]).sum() > 0 and np.abs(q[:, ~ext]).sum() > 0 and b["M_pe"] > 0
    assert b["M_src"] + b["M_recondensed"] > b["M_pe"]   # Knight evaporation (M_src is net of condensation)
    used = np.abs(q[:, ext]) > 0
    assert np.allclose(w["Tw"][:, ext][used], 293.15, rtol=1e-9)
    res = score_sync.ledgers(out)
    bad = [r["item"] for r in res["items"] if r["pass"] is False]
    print(f"\n  scorer: {json.dumps({k: float(f'{v['value']:.3g}') for k, v in res['ledgers'].items()})}; failed items {bad}", end="")
    assert res["ledgers"] and all(v["pass"] for v in res["ledgers"].values())
    assert bad == []


def test_heat_return(runs):
    """c) wall_heat 1: every ring row gets the booked W heat (and the condensation heat) of the interval before; 0: nothing."""
    for name, on in (("lo", False), ("hi", False), ("heat", True)):
        complete(runs[name])
        _, w, rc, f = books(runs[name])
        meta = json.loads((runs[name] / "source/source_meta.json").read_text())
        got, E = meta["sync"]["totals"]["returned_J"], meta["budget_J"]
        if not on:
            assert got == 0 and E.get("gas_heat", 0.0) == 0
            continue
        r = np.load(runs[name] / "source/target_source.npz")["r"]
        h_cond = ss.Session(P.resolve(yaml.safe_load(CASE.read_text())), DT * 1e-9, T_END * 1e-9).h_cond
        area = f["area"][-1]
        wall, cond = f["wall_J"], f["cond_J"] - f["cond_kg"] * h_cond
        ring = [sum(ss.ring_sums(r, rc, area, x[n]) for n in range(len(x) - 1)) for x in (wall, cond)]   # FINAL is booked, not returned
        last = ss.ring_sums(r, rc, area, wall[-1]).sum()
        ab = np.abs(w["mol"]).sum() + np.abs(w["other"]).sum()
        say("returned heat = W heat + condensation heat on the rings", abs(got - ring[0].sum() - ring[1].sum()) / ab, 1e-10)
        say("target energy budget holds the same", abs(E["gas_heat"] - got) / ab, 1e-10)
        ext = w["r"] > w["r_support"]
        edge = ring[0].sum() + last - wall[:, ~ext].sum()   # booked at T_AMB in the gas, inside the last ring in the target
        print(f"\n  W heat to the rings {ring[0].sum():.4e} J, condensation {ring[1].sum():.4e} J, last interval not returned {last:.2e} J, "
              f"from exterior columns that overlap the last ring {edge:.2e} J", end="")
        assert ring[0].sum() != 0 and abs(got - ring[0].sum() - ring[1].sum()) < 1e-10 * ab and abs(E["gas_heat"] - got) < 1e-10 * ab
        assert abs(ss.ring_sums(r, rc, area, (w["mol"] + w["other"]).sum(axis=0)).sum() - ring[0].sum() - last) < 1e-10 * ab


def test_ranks(runs, tmp_path):
    """d) Heat and masses, serial against two ranks."""
    if not (os.getenv("LIP_MPI_EXE") and os.getenv("MPIEXEC")):
        pytest.skip("set LIP_MPI_EXE and MPIEXEC")
    out = live(tmp_path / "m2", runs["tables"], "LIP_MPI_EXE", "lo", ranks=2)
    complete(out)
    (b0, w0, _, f0), (b, w, _, f) = books(runs["lo"]), books(out)
    ab = np.abs(w0["mol"]).sum() + np.abs(w0["other"]).sum()
    own = max(abs((w["mol"] + w["other"]).sum() - b["E_wall"]), abs(f["wall_J"].sum() - b["E_wall"])) / ab
    err = {"heat per bin and column": max(np.abs(w[c] - w0[c]).sum() / ab for c in ("mol", "other")), "E_wall": abs(b["E_wall"] - b0["E_wall"]) / ab,
           **{k: abs(b[k] / b0[k] - 1) for k in ("M_src", "M_pe", "M_recondensed", "E_gas_abs")}}
    say("two ranks: books against each other", own, 1e-10)
    for k, x in err.items():
        say(f"two ranks against serial: {k}", x, 1e-8)
    assert own < 1e-10 and max(err.values()) < 1e-8


def test_sign(runs, tmp_path):
    """e) At the floor states of the run without jump, one exchange step by the solver's kernel: with the jump the same direction and less heat,
    and less for the smaller alpha."""
    cc = shutil.which("gcc") or shutil.which("cc")
    if cc is None:
        pytest.skip("no C compiler")
    subprocess.run([cc, "-O2", "-std=c99", "-shared", "-fPIC", "-o", str(tmp_path / "wall.so"), *(str(ROOT / "pluto/lip" / f) for f in ("lip_wall.c", "lip_tables.c")), "-lm"], check=True)
    c, D = ctypes.CDLL(str(tmp_path / "wall.so")), ctypes.c_double
    c.lip_wall_hfm.restype = c.lip_wall_series.restype = D
    eos = ctypes.create_string_buffer(4096)
    assert c.lip_eos_init(eos, str(runs["tables"] / "eos.bin").encode()) == 0
    ax, air = read_bin(runs["tables"] / "wall_air.bin")
    at = {k: RegularGridInterpolator(tuple(ax.values()), np.log10(v) if k == "kappa" else v) for k, v in air.items()}
    src = np.load(runs["off"] / "source/target_source.npz")
    steps = [x.split() for x in open(runs["off"] / "run/dbl.out")]
    Q = []
    for k, line in enumerate(steps[1:], 1):
        t, dt = float(line[1]) * 1e-9, float(line[2]) * 1e-9
        s = pluto.read_snapshot(runs["off"] / "run", k)
        v = {n: x[0] for n, x in s.vars.items()}   # [z, r]: floor cells
        for i in range(N):
            r, rho, T, Y = (i + 0.5) * 1e-6, float(v["rho"][i]), float(v["T"][i]), float(np.clip(v["tr1"][i], 0, 1))
            row = min(int(t / (DT * 1e-9)), len(src["t"]) - 1)
            Tw = max(293.15, float(np.interp(r, src["r"], src["Ts"][row]))) if r <= src["r"][-1] else 293.15
            x = (np.log10(rho), np.log10(T), Y)
            km, kap = at["km_share"](x).item(), 10 ** at["kappa"](x).item()
            km *= kap
            n = (D * 3)(*(rho * at[z](x).item() for z in ("N_N2", "N_O2", "N_NO")))
            if km <= 1e-3 * kap or abs(T - Tw) < 10:
                continue
            delta, dz, q = 0.5e-6, 1e-6, []
            for a in (None, ALPHA["hi"], ALPHA["lo"]):
                am = km / delta if a is None else c.lip_wall_series(D(km), D(c.lip_wall_hfm(D(a), D(T), n)), D(delta))
                Wm, Wo, Tn, sc = D(), D(), D(), D()
                assert c.lip_wall_step(eos, D(rho), D(T), D(Y), 1, ctypes.byref(D(Tw)), ctypes.byref(D(am * dt / dz)), ctypes.byref(D((kap - km) / delta * dt / dz)),
                                       D(1e300), ctypes.byref(Wm), ctypes.byref(Wo), ctypes.byref(Tn), ctypes.byref(sc)) == 0
                q.append(-(Wm.value + Wo.value) * np.sign(T - Tw))   # > 0: from hot to cold
            Q.append([T > Tw, *q])
    Q = np.array(Q)
    hot = Q[Q[:, 0] == 1]
    print(f"\n  {len(Q)} floor states, {len(hot)} with the gas hotter than the floor; heat with jump / without: hi {np.min(Q[:, 2] / Q[:, 1]):.4f}..{np.max(Q[:, 2] / Q[:, 1]):.4f}, "
          f"lo {np.min(Q[:, 3] / Q[:, 1]):.4f}..{np.max(Q[:, 3] / Q[:, 1]):.4f}", end="")
    assert len(hot) > 20 and (Q[:, 3] > 0).all() and (Q[:, 3] < Q[:, 2]).all() and (Q[:, 2] < Q[:, 1]).all()


def test_wall_tables_follow_the_manifest(tmp_path):
    """The scorer expects both wall files exactly when the manifest names a coefficient."""
    for alpha, files, ok in ((0.698, ("wall_jump.txt", "wall_air.bin"), True), (0.698, ("wall_jump.txt",), False), (0.698, (), False),
                             (None, (), True), (None, ("wall_jump.txt", "wall_air.bin"), False)):
        out = tmp_path / f"{alpha}_{len(files)}"
        tab = out / "run/lip_tables"
        tab.mkdir(parents=True)
        for n in (*score_sync.LIVE_TABLES, *files):
            (tab / n).write_text("0 0\n")
        (out / "run/pluto.ini").write_text("tstop 60\n")
        (out / "run_manifest.json").write_text(json.dumps({"mode": "live", "tstop_ns": 60, "dt_ns": 0.05, "pluto_rc": 0, "server_rc": 0, "pluto_command": [], "wall_jump_alpha": alpha, "inputs": {}}))
        items = {r["item"]: r["pass"] for r in score_sync.ledgers(out)["items"]}
        assert items["lip_tables complete"] is ok
