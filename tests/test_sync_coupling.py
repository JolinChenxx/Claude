"""Step-synchronous target coupling (docs/SYNC_COUPLING.md): the stepper and build.py against the frozen v1x9 sources, the C
client against the real server, and (LIP_SERIAL_EXE + LIP_TABLES set) a serial PLUTO run."""
import csv
import importlib.util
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


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def session(case):
    return ss.Session(P.resolve(yaml.safe_load(case.read_text())), 0.05 * 1e-9, T_END * 1e-9)


def test_manual_stepping_bitwise(built, short_case):
    o = np.load(built / "old_out/target_source.npz")
    s = session(short_case).s
    for tau, pw in zip(o["trans_used"][1:], o["pwall_used"][1:]):
        s.step(tau, pw)
    res = s.result()
    assert all(res[k].tobytes() == o[k].tobytes() for k in o.files if k in res)


def stepped(s, v, rc):
    """Constant means; the sums per interval come in the hot second half only (nt - nt//2 rows and the final ledger)."""
    t = s.s.times
    for n in range(1, s.s.nt + 1):
        s.message(1, n, int(n > 1), 0, (t[n], t[max(n - 2, 0)], t[n - 1]), rc, v if n > s.s.nt // 2 else v * QUIET)
    s.message(2, s.s.nt, 1, 0, (t[-1], t[-2], t[-1]), rc, v)


QUIET = np.array([k in ("trans", "pwall", "area") for k in ss.COLS], float)[:, None]


@pytest.mark.parametrize("mode", ["wall_heat", "knight_settle", "off"])
def test_options_conserve_mass_and_energy(short_case, mode):
    s = session(short_case)
    setattr(s, mode, True)
    rc = (np.arange(80) + 0.5) * 0.5e-6
    col = {k: np.zeros(len(rc)) for k in ss.COLS}
    col["area"] = area = 2 * np.pi * rc * 0.5e-6
    col["trans"], col["pwall"] = 0.7 + 0 * rc, 1e6 + 0 * rc
    col["wall_J"] = area * 2e10 * np.exp(-(rc / 4e-6) ** 2) * s.s.dt
    col["cond_kg"][:50] = 1e-19   # columns inside the target rings (r < 28 um)
    col["knight_kg"] = area * 4e5 * np.exp(-(rc / 5e-6) ** 2) * s.s.dt
    col["knight_J"] = 7e6 * col["knight_kg"]
    v = np.stack([col[k] for k in ss.COLS])
    stepped(s, v, rc)
    E, A, nt = s.s.E, s.A, s.s.nt - s.s.nt // 2 + 1
    net = E["abs"] + E.get("gas_heat", 0) - E["vap_latent"] - E["pe_latent"] - E["overcap"]
    assert E["pe_mass"].max() > 0
    np.testing.assert_allclose((s.s.result()["stored_area"] * A).sum(), (net * A).sum(), rtol=1e-9)
    gas = nt * col["knight_kg"].sum()
    knight = ((E["mass"] - E["pe_mass"]) * A).sum()
    L = s.summary()
    if mode == "wall_heat":
        np.testing.assert_allclose((E["gas_heat"] * A).sum(), (nt - 1) * (col["wall_J"] - col["cond_kg"] * s.h_cond).sum(), rtol=1e-12)
    if mode == "knight_settle":   # the target's mass, ring by ring, is the gas transfer less what is still outstanding
        ring = nt * ss.ring_sums(s.r, rc, area, col["knight_kg"])
        np.testing.assert_allclose((E["mass"] - E["pe_mass"]) * A, ring - s.outstanding, rtol=0, atol=1e-13 * gas)
        assert abs(L["knight_outstanding_kg"]) < 0.01 * gas and abs(E["settle_mass"] * A).sum() > 0.01 * gas
        np.testing.assert_allclose(E["vap_latent"], (E["mass"] - E["pe_mass"]) * s.s.mat.Lv, rtol=1e-12)
    else:
        assert "settle_mass" not in E and abs(knight + L["knight_outstanding_kg"] - gas) < 1e-12 * gas
        assert abs(knight - gas) > 0.01 * gas
    # reference term of the Knight transfer: 7 MJ/kg given to the gas, Lv paid, zeros shifted by the cohesive enthalpy
    np.testing.assert_allclose(L["reference_J"]["knight"], gas * (7e6 - s.s.mat.Lv - s.h_shift), rtol=1e-12)
    assert 5.0e6 < -s.h_shift < 5.6e6   # cohesive enthalpy of Cu, 5.3 MJ/kg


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
    v = np.zeros((len(o["t"]) - 1, len(ss.COLS) * nc))
    v[:, :nc], v[:, nc:2 * nc] = o["trans_used"][1:], o["pwall_used"][1:]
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
    rc, v, dt = np.array([1e-6, 3e-6]), np.ones((len(ss.COLS), 2)), s.s.dt
    v[-1] = 2 * np.pi * rc * 2e-6
    bad = v.copy()
    bad[0, 1] = 1.1
    gap = v.copy()
    gap[-1, 1] *= 2
    good = dict(kind=1, n=1, steps=0, held=0, t=(dt, 0., 0.), rc=rc, v=v)
    for change in (dict(n=2), dict(v=v * np.nan), dict(v=-v), dict(v=bad), dict(v=gap), dict(rc=rc[::-1]), dict(rc=rc * 1e6), dict(kind=2),
                   dict(t=(2 * dt, 0., 0.)), dict(t=(dt, 0., dt)), dict(steps=3), dict(held=1), dict(t=(dt, dt, dt)), dict(steps=3, t=(dt, 0., 2 * dt))):
        with pytest.raises(ValueError):
            s.message(**{**good, **change})
    assert s.s.n == 0
    s.message(**good)


def test_server_death_stops_client(client, feedback, short_case, tmp_path):
    feedback[0](tmp_path / "fb.bin")
    srv = Server(short_case, tmp_path)
    c = drive(client, srv, tmp_path / "fb.bin", tmp_path / "rows.bin")
    assert c.stdout.readline() == "half\n"
    srv.p.kill()
    text = c.communicate(timeout=60)[0]
    assert c.returncode == 12 and "connection lost" in text, text


# ---- PLUTO (LIP_SERIAL_EXE: an executable or a wrapper script; LIP_TABLES)
T_PL = 45.0   # ns


def pluto_run(d, sync=None, source=None, crater=None, knots=None, bins=False, tstop=T_PL, rc=0, exe="LIP_SERIAL_EXE", box=20, e1=None, deck=None):
    if not (os.getenv(exe) and os.getenv("LIP_TABLES")):
        pytest.skip(f"set {exe} and LIP_TABLES for the PLUTO runs")
    tab = d / "lip_tables"
    tab.mkdir(parents=True, exist_ok=e1 is not None)
    for n in ("eos.bin", "opt.bin"):
        shutil.copyfile(Path(os.environ["LIP_TABLES"]) / n, tab / n)
    (tab / "crown.txt").write_text("0 0\n1000 0\n")
    for src, name in ((source, "target_source.bin"), (knots, "crater_knots.bin")):
        if src:
            shutil.copyfile(src, tab / name)
    if crater:
        (tab / "crater.txt").write_text(crater)
    if bins:
        (tab / "gasbins.txt").write_text("0.5\n")
    if sync:
        (tab / "sync.txt").write_text("".join(f"{k} {v}\n" for k, v in sync.items()))
    if e1:
        (tab / "e1.txt").write_text("".join(f"{k} {v!r}\n" for k, v in e1.items()))
    ini = make_ini(P.resolve(yaml.safe_load(CASE.read_text())), "G0wr", "thin", tstop, 1, 1000, 0, 5.8e-6, 9.6e-6)
    for key, value in {"X1-grid": f"1 0 {box} u {2 * box}", "X2-grid": f"1 0 {box} u {2 * box}", "CROWN_ON": 1, "DROP_M": 0, **(deck or {})}.items():
        ini = re.sub(rf"(?m)^{key}\s+[^\n]+", f"{key} {value}", ini)
    (d / "pluto.ini").write_text(ini)
    p = subprocess.run([os.environ[exe]], cwd=d, capture_output=True, text=True)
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


def read_bins(f):
    b = np.fromfile(f)
    nc = int(b[0])
    return b[2:2 + nc], b[2 + nc:].reshape(-1, 5 + 2 * nc)


@pytest.fixture(scope="module")
def table(built, tmp_path_factory):
    d = tmp_path_factory.mktemp("table") / "run"
    pluto_run(d, source=built / "old_out/target_source.bin", crater=crater_table(built / "old_out"))
    return d


def test_pluto_table_run_unchanged(table, built, tmp_path):
    """G2: the frozen solver gives the same run; the bin record changes nothing."""
    kw = dict(source=built / "old_out/target_source.bin", crater=crater_table(built / "old_out"))
    pluto_run(tmp_path / "bins", bins=True, **kw)
    assert outputs(tmp_path / "bins") == outputs(table)
    b = read_bins(tmp_path / "bins/gasbins.bin")[1]
    assert np.array_equal(b[:, 0], np.arange(2 * T_PL)) and np.allclose(b[:, 3], 0.5, rtol=0, atol=1e-9)
    pluto_run(tmp_path / "frozen", exe="LIP_FROZEN_EXE", **kw)
    assert outputs(tmp_path / "frozen") == outputs(table)


def test_pluto_replay_feedback(table, built, short_case, tmp_path):
    """G1: rows served from the recorded feedback, crater.txt geometry = table run byte for byte."""
    src = built / "old_out"
    srv = Server(short_case, tmp_path, "--replay", src / "target_source.npz")
    pluto_run(tmp_path / "run", sync={**srv.info, "crater_table": 1}, crater=crater_table(src))
    assert srv.p.wait(60) == 1   # the solver stops before the end of the table
    assert outputs(tmp_path / "run") == outputs(table)
    y = json.loads((srv.out / "source_meta.json").read_text())["sync"]
    assert y["replay_max_abs_diff"] == 0.0 and y["replay_fields_differing"] == 0 and y["ended"] == "client closed"


@pytest.mark.parametrize("option", ["plain", "knight_settle", "wall_heat"])
def test_pluto_live(option, short_case, tmp_path):
    srv = Server(short_case, tmp_path, t_end=T_PL)
    sync = {**srv.info, **({} if option == "plain" else {option: 1})}
    pluto_run(tmp_path / "run", sync=sync, bins=True)
    assert srv.p.wait(60) == 0
    y = json.loads((srv.out / "source_meta.json").read_text())
    E, y = y["budget_J"], y["sync"]
    T = y["totals"]
    led = np.genfromtxt(srv.out / "sync_ledger.csv", names=True, delimiter=",")
    b = np.genfromtxt(tmp_path / "run/budget.csv", names=True, delimiter=",")[-1]
    print(option, y)
    assert y["complete"] and len(led) == y["rows_total"] + 1 and led["steps"].sum() > 0
    # the per-column books against PLUTO's own totals
    np.testing.assert_allclose(T["gas_pe_kg"], b["M_pe"], rtol=1e-9)
    np.testing.assert_allclose(T["gas_knight_kg"], b["M_src"] + b["M_recondensed"] - b["M_pe"], rtol=1e-6)
    np.testing.assert_allclose(T["gas_knight_J"] + T["gas_pe_J"] - T["cond_J"], b["E_src"], rtol=1e-8)
    np.testing.assert_allclose(T["gas_to_wall_J"], b["E_wall"], rtol=1e-8)
    np.testing.assert_allclose(T["target_pe_kg"], b["M_pe"] + b["M_pe_capped"] + b["M_pe_unplaced"], rtol=1e-8)
    # closed endpoint: gas transfer = target debit + corrections + what is listed as outstanding (and beyond the last ring)
    gap = T["gas_knight_kg"] - T["knight_beyond_kg"] - (E["mass"] - E["pe_mass"]) - y["knight_outstanding_kg"]
    assert abs(gap) < 1e-12 * E["mass"]
    before = abs(T["gas_knight_kg"] - T["target_knight_kg"])
    if option == "knight_settle":
        assert T["settled_kg"] != 0 and y["knight_outstanding_abs_kg"] < 0.01 * E["mass"]
    else:
        assert T["settled_kg"] == 0 and np.isclose(abs(y["knight_outstanding_kg"] + T["knight_beyond_kg"]), before, rtol=1e-6)
    np.testing.assert_allclose(E["stored"], E["abs"] + E.get("gas_heat", 0) - E["vap_latent"] - E["pe_latent"] - E["overcap"], rtol=1e-9)
    assert (T["returned_J"] != 0) == (option == "wall_heat")
    # the feedback used on the rings against PLUTO's own transmission samples (surftrans), which bypass the coupling
    used = np.load(srv.out / "target_source.npz")
    s = np.concatenate([np.loadtxt(f) for f in sorted((tmp_path / "run").glob("surftrans_*.txt"))])
    err = []
    for t in np.unique(s[:, 0]):
        x = s[s[:, 0] == t]
        x = x[np.argsort(x[:, 1])]
        n = min(int(round(t / srv.info["dt_s"])) + 1, len(used["t"]) - 1)
        err.append(np.interp(used["r"], x[:, 1], x[:, 2]) - used["trans_used"][n])
    assert np.ptp(used["trans_used"], axis=1).max() > 0.1 and np.sqrt(np.mean(np.square(err))) < 0.05
    if option != "knight_settle":
        return
    # the bins hold the same time integral as the interval means of the journal
    raw, k, total = (srv.out / "sync_journal.bin").read_bytes(), 0, 0.0
    while k < len(raw):
        m = raw[k + 5:k + 5 + struct.unpack("<I", raw[k + 1:k + 5])[0]]
        if raw[k:k + 1] == b"C" and struct.unpack("<i", m[8:12])[0]:
            nc, t = struct.unpack("<i", m[16:20])[0], struct.unpack("<3d", m[28:52])
            total = total + np.frombuffer(m[52:], "<f8").reshape(-1, nc)[1:3] * (t[2] - t[1]) * 1e9
        k += 5 + len(m)
    rc, bins = read_bins(tmp_path / "run/gasbins.bin")
    np.testing.assert_allclose(bins[:, 5:].sum(axis=0) * 0.5, total.ravel(), rtol=1e-9)
    # criterion 2: the recorded source and crater knots, coupling off, give the same gas
    pluto_run(tmp_path / "replay", source=srv.out / "target_source.bin", knots=srv.out / "crater_knots.bin", bins=True)
    assert outputs(tmp_path / "replay") == outputs(tmp_path / "run")
    assert (tmp_path / "replay/gasbins.bin").read_bytes() == (tmp_path / "run/gasbins.bin").read_bytes()


def test_pluto_refuses_stale_source(built, tmp_path):
    text = pluto_run(tmp_path / "stale", sync=dict(port=9, rows=11, dt_s=5e-11), source=built / "old_out/target_source.bin", rc=1)
    assert "remove target_source.bin" in text


@pytest.fixture(scope="module")
def archive(built, tmp_path_factory):
    """An archive laid out as a batch run directory, made with the build under test."""
    d = tmp_path_factory.mktemp("archive") / "it"
    pluto_run(d, tstop=T_END, source=built / "old_out/target_source.bin", crater=crater_table(built / "old_out"))
    shutil.copytree(built / "old_out", d / "source")
    return d


@pytest.mark.parametrize("mode", ["G2", "G1", "S0", "S1", "S2"])
def test_launcher(mode, archive, short_case, tmp_path):
    def launch(mode, out, *extra):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/win/run_sync.py"), "--mode", mode, "--archive", str(archive),
                            "--exe", os.environ["LIP_SERIAL_EXE"], "--out", str(tmp_path / out), "--case", str(short_case),
                            "--mpiexec", "", *extra], capture_output=True, text=True)
        man = tmp_path / out / "run_manifest.json"
        return r, json.loads(man.read_text()) if man.exists() else None
    # G1, G2 and S0 want the build without the conduction fix, S1 and S2 the one with it
    fixed = "lip_glue.h" in (Path(os.environ["LIP_SERIAL_EXE"]).parent / "parabolic_update.c").read_text()
    r, man = launch(mode, mode, "--tstop", "45")
    if fixed != (mode in ("S1", "S2")):
        assert "conduction fix" in r.stderr and man is None
        return
    assert man, r.stderr
    print(json.dumps(man["verdict"]))
    assert man["pluto_rc"] == 0 and man["registry_matches_archive"] and man["conduction_fix"] == fixed
    assert man["inputs"].get("sync.txt", {}).get("rows") in (None, 901, 1501, 1801)
    if mode in ("G1", "G2"):
        assert man["pass"] and r.returncode == 0
    else:   # the box of this test is too small and coarse for the registered limits: the verdict must be formed, the interface must close
        v = man["verdict"]
        assert v["structure"]["pass"] and v["ledgers"]["energy_target"]["pass"] and v["ledgers"]["laser_split"]["pass"]
        r2, rep = launch("replay", "rep", "--from", str(tmp_path / mode))   # criterion 2: the recorded source and knots, coupling off
        assert rep and rep["pass"] and r2.returncode == 0, r2.stdout + r2.stderr
        assert all(g["value"] == 0 for g in rep["verdict"]["comparison"].values())
        assert (r.returncode == 0) == man["pass"] == all(g["pass"] for g in v["ledgers"].values())
    assert launch(mode, mode)[0].returncode != 0   # existing directory


def test_verdicts(tmp_path):
    """The gate verdicts accept nothing but the full prefix, the terminal record and an exact replay."""
    rs = load(ROOT / "scripts/win/run_sync.py")
    rec = ["t_ns,x\n"] + [f"{0.5 * k:.6e},{k}\n" for k in range(21)]   # 0 to 10 ns
    arc, run = tmp_path / "arc", tmp_path / "run"
    arc.mkdir()
    run.mkdir()
    (arc / "budget.csv").write_text("".join(rec))

    def verdict(lines, tstop):
        (run / "budget.csv").write_text("".join(lines))
        return rs.budget_prefix(run, arc, tstop)["pass"]
    last = "5.000000e+00,99\n"
    assert verdict(rec[:11] + [last], 5.0) and verdict(rec, 10.0)
    for bad in (rec[:6] + [last], rec[:11], rec[1:11] + [last], rec[:11] + [last, last], rec[:11] + ["4.9e+00,99\n"], rec[:11] + [last[:-3]],
                rec[:5] + ["2.0,7\n"] + rec[6:11] + [last], rec[:1], []):
        assert not verdict(bad, 5.0)
    assert not verdict(rec[:-1] + ["1.000000e+01,7\n"], 10.0)
    y = dict(rows=101, rows_total=200, dt_ns=0.05, ended="client closed", complete=False, replay_max_abs_diff=0.0, replay_fields_differing=0)
    ok = lambda rc=1, t=10.0, **k: rs.replay_verdict({**y, **k}, rc, 5.0, t)["pass"]  # noqa: E731
    assert ok() and ok(rc=0, t=5.0, complete=True, rows=200)
    for bad in (dict(rows=99), dict(rows=150), dict(ended="ValueError: x"), dict(replay_max_abs_diff=1e-300), dict(replay_fields_differing=1),
                dict(rc=0), dict(complete=True), dict(t=5.0), dict(replay_max_abs_diff=None)):
        assert not ok(**bad)
