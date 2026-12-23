"""Step-synchronous target coupling (docs/SYNC_COUPLING.md): the stepper and build.py against the frozen v1x9 sources, the C
client against the real server, and (LIP_SERIAL_EXE + LIP_TABLES set) a serial PLUTO run."""
import csv
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim import params as P  # noqa: E402
from lipsim.batch import make_ini  # noqa: E402
from lipsim.tables.build import read_bin  # noqa: E402
from lipsim.target import build as tb  # noqa: E402
from lipsim.target import sync_server as ss  # noqa: E402

FROZEN = "91561f303b63a2399aac9665ebacfe71a0d03278"
CASE = ROOT / "configs/cases/v1rsxgpe2_pr_high.yaml"
T_END = 75.0   # ns: past the peak, with phase explosion
CC = shutil.which("gcc") or shutil.which("cc")


def cli(module, *args, src=ROOT / "src", **kw):
    return subprocess.run([sys.executable, "-m", module, *map(str, args)], env={**os.environ, "PYTHONPATH": str(src)},
                          capture_output=True, text=True, **kw)


@pytest.fixture(scope="module")
def short_case(tmp_path_factory):
    cfg = yaml.safe_load(CASE.read_text(encoding="utf-8"))
    cfg["numerics"]["t_end_ns"] = T_END
    f = tmp_path_factory.mktemp("case") / "case.yaml"
    f.write_text(yaml.safe_dump(cfg))
    return f


@pytest.fixture(scope="module")
def built(short_case, tmp_path_factory):
    """A second Picard iterate (shielding and wall pressure on) by the frozen and by the present build.py."""
    d = tmp_path_factory.mktemp("built")
    tar = subprocess.run(["git", "-C", str(ROOT), "archive", FROZEN, "src", "configs", "data"], capture_output=True)
    if tar.returncode:
        pytest.skip("frozen commit not in this clone")
    (d / "old").mkdir()
    subprocess.run(["tar", "-x", "-C", str(d / "old")], input=tar.stdout, check=True)
    fb = d / "fb"
    r = cli("lipsim.target.build", "--case", short_case, "--out", fb / "source")
    assert r.returncode == 0, r.stderr
    t, rc = np.arange(0.5, T_END, 0.5) * 1e-9, (np.arange(80) + 0.5) * 0.5e-6
    env = np.exp(-(((t - 60e-9) / 15e-9) ** 2))[:, None] * np.exp(-((rc / 9e-6) ** 2))
    np.savez(fb / "surface_transmission.npz", t=t, r=rc, trans=1 - 0.6 * env, pwall=1.0e5 + 4e7 * env)
    for name, src in (("old_out", d / "old/src"), ("new_out", ROOT / "src")):
        r = cli("lipsim.target.build", "--case", short_case, "--out", d / name, "--shielding", fb, src=src)
        assert r.returncode == 0, r.stderr
    return d


def test_build_bitwise_unchanged(built):
    """run() goes through the stepper and build.py through the shared helpers: same files as the frozen code."""
    a, b = np.load(built / "old_out/target_source.npz"), np.load(built / "new_out/target_source.npz")
    assert a.files == b.files and all(a[k].tobytes() == b[k].tobytes() for k in a.files)
    assert a["mdot_pe"].max() > 0 and a["pwall_used"].max() > 1e7 and a["trans_used"].min() < 0.75 and a["Kpe_cum"].max() > 0
    for f in ("target_source.bin", "melt_history.csv", "source_meta.json"):
        assert (built / "old_out" / f).read_bytes() == (built / "new_out" / f).read_bytes(), f


def session(case, wall_heat=False):
    s = ss.Session(P.resolve(yaml.safe_load(case.read_text())), 0.05 * 1e-9, T_END * 1e-9)
    s.wall_heat = wall_heat
    return s


def test_manual_stepping_bitwise(built, short_case):
    o = np.load(built / "old_out/target_source.npz")
    s = session(short_case).s
    for tau, pw in zip(o["trans_used"][1:], o["pwall_used"][1:]):
        s.step(tau, pw)
    res = s.result()
    assert all(res[k].tobytes() == o[k].tobytes() for k in o.files if k in res)


def test_wall_heat_conserves_energy(short_case):
    s = session(short_case, True)
    rc = (np.arange(80) + 0.5) * 0.5e-6
    v = np.zeros((len(ss.COLS), len(rc)))
    area = 2 * np.pi * rc * 0.5e-6
    v[0], v[1], v[-1] = 0.7, 1e6, area
    v[ss.COLS.index("wall_J")] = area * 2e10 * np.exp(-(rc / 4e-6) ** 2) * s.s.dt
    v[ss.COLS.index("cond_kg"), :50] = 1e-19   # columns inside the target rings (r < 28 um)
    for n in range(1, s.s.nt + 1):
        s.message(1, n, 1, (0.0, 0.0, 0.0), rc, v)
    E, A = s.s.E, s.A
    net = E["abs"] + E["gas_heat"] - E["vap_latent"] - E["pe_latent"] - E["overcap"]
    assert E["pe_mass"].max() > 0
    np.testing.assert_allclose((s.s.result()["stored_area"] * A).sum(), (net * A).sum(), rtol=1e-9)
    sent = s.s.nt * (v[7] - v[8] * s.h_cond).sum()
    np.testing.assert_allclose((E["gas_heat"] * A).sum(), sent, rtol=1e-12)


class Server:
    def __init__(self, case, d, *extra, t_end=T_END):
        self.out = d / "srv"
        pf = d / "port.json"
        self.p = subprocess.Popen([sys.executable, "-m", "lipsim.target.sync_server", "--case", str(case), "--out", str(self.out),
                                   "--t-end-ns", str(t_end), "--port-file", str(pf), *map(str, extra)],
                                  env={**os.environ, "PYTHONPATH": str(ROOT / "src")}, stdout=subprocess.PIPE, text=True)
        while not pf.exists():
            assert self.p.poll() is None
            time.sleep(0.05)
        self.info = json.loads(pf.read_text())


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    if CC is None:
        pytest.skip("no C compiler")
    exe = tmp_path_factory.mktemp("c") / "sync_client"
    subprocess.run([CC, "-O2", "-std=c99", "-Wall", "-Wextra", "-Werror", f"-I{ROOT / 'pluto/lip'}", "-o", str(exe),
                    str(ROOT / "pluto/tests/sync_client.c"), str(ROOT / "pluto/lip/lip_sync_io.c"), "-lm"], check=True)
    return exe


@pytest.fixture(scope="module")
def feedback(built):
    """The recorded feedback rows, sent as if the target rings were the PLUTO columns."""
    o = np.load(built / "old_out/target_source.npz")
    nc = len(o["r"])
    v = np.zeros((len(o["t"]) - 1, 3 + len(ss.COLS) * nc))
    v[:, 0] = o["t"][1:]
    v[:, 3:3 + nc], v[:, 3 + nc:3 + 2 * nc] = o["trans_used"][1:], o["pwall_used"][1:]
    return lambda f, w=v: f.write_bytes(np.concatenate([[nc], o["r"], w.ravel()]).astype("<f8").tobytes()), v


def drive(client, srv, fb, out, *extra, **kw):
    i = srv.info
    return subprocess.Popen([str(client), str(i["port"]), str(i["rows"]), repr(i["dt_s"]), "0", str(fb), str(out), *map(str, extra)],
                            stdout=subprocess.PIPE, text=True, **kw)


def test_client_replay_bitwise(client, feedback, built, short_case, tmp_path):
    feedback[0](tmp_path / "fb.bin")
    srv = Server(short_case, tmp_path)
    c = drive(client, srv, tmp_path / "fb.bin", tmp_path / "rows.bin")
    text = c.communicate(timeout=300)[0]
    assert c.returncode == 0, text
    assert srv.p.wait(60) == 0
    ax, f = read_bin(built / "old_out/target_source.bin")
    nr = len(ax["r"])
    got = np.fromfile(tmp_path / "rows.bin").reshape(len(ax["t"]), 2 + len(f) * nr)
    for k, name in enumerate(f):
        assert got[:, 2 + k * nr:2 + (k + 1) * nr].tobytes() == np.ascontiguousarray(f[name]).tobytes(), name
    for name in ("target_source.bin", "melt_history.csv"):   # the server's own outputs, D and R included
        assert (srv.out / name).read_bytes() == (built / "old_out" / name).read_bytes(), name
    meta = json.loads((srv.out / "source_meta.json").read_text())
    assert meta["sync"]["complete"] and meta["sync"]["rows"] == len(ax["t"]) - 1
    assert sum(1 for _ in open(srv.out / "sync_ledger.csv")) == len(ax["t"]) + 1   # header, rows, final


def test_client_rejects_nan_and_wrong_row(client, feedback, short_case, tmp_path):
    write, v = feedback
    bad = v.copy()
    bad[20, 5] = np.nan
    for name, w, extra, code in (("nan", bad, (), 17), ("index", v, (30,), 14)):   # 10 + SYNC_INPUT, 10 + SYNC_STATUS
        d = tmp_path / name
        d.mkdir()
        write(d / "fb.bin", w)
        srv = Server(short_case, d)
        c = drive(client, srv, d / "fb.bin", d / "rows.bin", *extra)
        text = c.communicate(timeout=60)[0]
        assert c.returncode == code, text
        assert srv.p.wait(60) == 1
        assert not json.loads((srv.out / "source_meta.json").read_text())["sync"]["complete"]


def test_server_rejects_bad_feedback(short_case):
    s = session(short_case)
    rc, v = np.array([1e-6, 2e-6]), np.ones((len(ss.COLS), 2))
    for change in (dict(n=2), dict(v=v * np.nan), dict(v=-v), dict(rc=rc[::-1]), dict(rc=rc * 1e6), dict(kind=2)):
        a = {**dict(kind=1, n=1, samples=1, t=(0., 0., 0.), rc=rc, v=v), **change}
        with pytest.raises(ValueError):
            s.message(**a)
    assert s.s.n == 0


def test_server_death_stops_client(client, feedback, short_case, tmp_path):
    feedback[0](tmp_path / "fb.bin")
    srv = Server(short_case, tmp_path)
    c = drive(client, srv, tmp_path / "fb.bin", tmp_path / "rows.bin")
    assert c.stdout.readline() == "half\n"
    srv.p.kill()
    text = c.communicate(timeout=60)[0]
    assert c.returncode == 12 and "connection lost" in text, text


# ---- serial PLUTO
def pluto_run(d, tstop, sync=None, source=None, crater=None, level="G0wr", rc=0):
    if not (os.getenv("LIP_SERIAL_EXE") and os.getenv("LIP_TABLES")):
        pytest.skip("set LIP_SERIAL_EXE and LIP_TABLES for the PLUTO runs")
    tab = d / "lip_tables"
    tab.mkdir(parents=True)
    for n in ("eos.bin", "opt.bin"):
        shutil.copyfile(Path(os.environ["LIP_TABLES"]) / n, tab / n)
    (tab / "crown.txt").write_text("0 0\n1000 0\n")
    if source:
        shutil.copyfile(source, tab / "target_source.bin")
    if crater:
        (tab / "crater.txt").write_text(crater)
    if sync:
        (tab / "sync.txt").write_text("".join(f"{k} {v}\n" for k, v in sync.items()))
    case = P.resolve(yaml.safe_load(CASE.read_text()))
    ini = make_ini(case, level, "thin", tstop, 1, 1000, 0, 5.8e-6, 9.6e-6)
    for key, value in {"X1-grid": "1 0 20 u 40", "X2-grid": "1 0 20 u 40", "CROWN_ON": 1, "DROP_M": 0}.items():
        ini = re.sub(rf"(?m)^{key}\s+[^\n]+", f"{key} {value}", ini)
    (d / "pluto.ini").write_text(ini)
    p = subprocess.run([os.environ["LIP_SERIAL_EXE"]], cwd=d, capture_output=True, text=True)
    assert (p.returncode == 0) == (rc == 0), p.stdout[-2000:] + p.stderr
    return p.stdout + "".join(f.read_text() for f in d.rglob("pluto*.log"))


def outputs(d):
    names = ("budget.csv", "droplets.csv", "dbl.out")
    files = [f for f in d.rglob("*") if f.name in names or f.name.startswith("surftrans") or f.suffix == ".dbl"]
    assert len(files) >= 4
    return {f.name: f.read_bytes() for f in files}


def crater_table(source_dir):
    rows = list(csv.DictReader(open(source_dir / "melt_history.csv")))
    return "".join(f"{float(r['t_ns']):.4f} {float(r['D_m']) * 1e6:.5f} {float(r['R_m']) * 1e6:.5f}\n" for r in rows)


def test_pluto_replay_and_live(built, short_case, tmp_path):
    """G1 (replayed feedback, crater.txt geometry) = table run byte for byte; then a live run closes its ledgers."""
    src = built / "old_out"
    table = tmp_path / "table"
    pluto_run(table, T_END, source=src / "target_source.bin", crater=crater_table(src))
    if os.getenv("LIP_FROZEN_EXE"):   # G2: the frozen solver gives the same run without sync.txt
        exe, os.environ["LIP_SERIAL_EXE"] = os.environ["LIP_SERIAL_EXE"], os.environ["LIP_FROZEN_EXE"]
        pluto_run(tmp_path / "frozen", T_END, source=src / "target_source.bin", crater=crater_table(src))
        os.environ["LIP_SERIAL_EXE"] = exe
        assert outputs(tmp_path / "frozen") == outputs(table)
    (tmp_path / "g1").mkdir()
    srv = Server(short_case, tmp_path / "g1", "--replay", src / "target_source.npz")
    pluto_run(tmp_path / "g1/run", T_END, sync={**srv.info, "crater_table": 1}, crater=crater_table(src))
    assert srv.p.wait(60) == 0
    assert outputs(tmp_path / "g1/run") == outputs(table)
    assert json.loads((srv.out / "source_meta.json").read_text())["sync"]["replay_max_abs_diff"] == 0.0
    for wall_heat in (0, 1):
        d = tmp_path / f"live{wall_heat}"
        d.mkdir()
        srv = Server(short_case, d)
        pluto_run(d / "run", T_END, sync={**srv.info, "wall_heat": wall_heat})
        assert srv.p.wait(60) == 0
        led = np.genfromtxt(srv.out / "sync_ledger.csv", names=True, delimiter=",")
        b = np.genfromtxt(d / "run/budget.csv", names=True, delimiter=",")
        print(wall_heat, {k: float(led[k].sum()) for k in led.dtype.names[7:]}, b.dtype.names, b[-1])
        assert led["samples"][0] == 0 and led["samples"][1:].min() == 1
        assert np.all(np.abs(led["t_from_ns"][1:] - led["t_to_ns"][:-1]) < 1e-9)
        assert (led["returned_J"].sum() != 0) == bool(wall_heat)
        # the feedback used on the rings against PLUTO's own transmission samples (surftrans), which bypass the coupling
        used = np.load(srv.out / "target_source.npz")
        s = np.concatenate([np.loadtxt(f) for f in sorted((d / "run").glob("surftrans_*.txt"))])
        err = []
        for t in np.unique(s[:, 0]):
            x = s[s[:, 0] == t]
            x = x[np.argsort(x[:, 1])]
            n = min(int(round(t / srv.info["dt_s"])) + 1, len(used["t"]) - 1)
            err.append(np.interp(used["r"], x[:, 1], x[:, 2]) - used["trans_used"][n])
        err = np.array(err)
        assert np.ptp(used["trans_used"], axis=1).max() > 0.3 and np.sqrt(np.mean(err ** 2)) < 0.05, np.sqrt(np.mean(err ** 2))
    text = pluto_run(tmp_path / "stale", 1.0, sync=srv.info, source=src / "target_source.bin", rc=1)
    assert "remove target_source.bin" in text


def test_launcher(built, short_case, tmp_path):
    """run_sync.py on an archive laid out as a batch run directory: G2, G1 and a live run; a second start is refused."""
    arc, src = tmp_path / "archive", built / "old_out"
    pluto_run(arc, T_END, source=src / "target_source.bin", crater=crater_table(src))
    shutil.copytree(src, arc / "source")

    def launch(mode, *extra):
        return subprocess.run([sys.executable, str(ROOT / "scripts/win/run_sync.py"), "--mode", mode, "--archive", str(arc),
                               "--exe", os.environ["LIP_SERIAL_EXE"], "--out", str(tmp_path / mode), "--case", str(short_case),
                               "--mpiexec", "", "--tstop", "45", *extra], capture_output=True, text=True)
    # the archive is made with the build under test; G1, G2 and S0 want it without the conduction fix, S1 and S2 with it
    fixed = "lip_glue.h" in (Path(os.environ["LIP_SERIAL_EXE"]).parent / "parabolic_update.c").read_text()
    for mode in ("S1", "S2") if fixed else ("G2", "G1", "S0"):
        r = launch(mode)
        assert r.returncode == 0, r.stdout + r.stderr
        man = json.loads((tmp_path / mode / "run_manifest.json").read_text())
        assert man["pass"] and man["registry_matches_archive"]
        assert man["conduction_fix"] == fixed and man["inputs"].get("sync.txt", {}).get("rows") in (None, 901, 1501, 1801)
    assert launch(mode).returncode != 0   # existing directory
    assert "conduction fix" in launch("G2" if fixed else "S1").stderr
