"""Floor temperature jump for molecular air (docs/WALL_JUMP.md; acceptance items 1 and 2 of the specification): the C kernels, and
PLUTO runs with LIP_SERIAL_EXE, LIP_FROZEN_EXE (parent 2126881a), LIP_TABLES and LIP_CONFIG (its table configuration); LIP_MPI_EXE +
MPIEXEC for ranks. The kinetic benchmark (item 3) is not part of this file."""
import ctypes
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml
from scipy.linalg import expm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim import params as P  # noqa: E402
from lipsim.batch import make_ini  # noqa: E402
from lipsim.io import pluto, walljump  # noqa: E402
from lipsim.tables import wall_air  # noqa: E402
from lipsim.tables.build import read_bin, write_bin  # noqa: E402

KB, AMU, W = P.get("k_B"), P.get("amu"), P.get("atomic_weights_air")
MASS = np.array([2 * W["N"], 2 * W["O"], W["N"] + W["O"]]) * AMU
ALPHA = P.get("wall_accommodation_air")
CC = shutil.which("gcc") or shutil.which("cc")
D, V = ctypes.c_double, ctypes.POINTER(ctypes.c_double)
CV, RHO = 1000.0, 0.05   # J/kg/K, kg/m^3 of the synthetic constant-cv gas


def say(name, value, limit):
    print(f"\n  {name}: {value:.3g} (limit {limit:g})", end="")


class Kernel:
    def __init__(self, d):
        subprocess.run([CC, "-O2", "-std=c99", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC", "-o", str(d / "wall.so"),
                        *(str(ROOT / "pluto/lip" / f) for f in ("lip_wall.c", "lip_tables.c")), "-lm"], check=True)
        self.c = c = ctypes.CDLL(str(d / "wall.so"))
        c.lip_wall_hfm.restype = c.lip_wall_series.restype = D
        c.lip_wall_series.argtypes = [D, D, D]
        ax = {"log10_rho": np.array([-9.0, 3.0]), "log10_T": np.linspace(2, 5, 7), "Y_cu": np.array([0.0, 1.0])}
        T = np.broadcast_to(10 ** ax["log10_T"][None, :, None], (2, 7, 2))
        write_bin(d / "eos.bin", ax, {k: CV * T for k in ("e", "p", "ne")})   # e = cv T is exact in the log-log interpolation
        self.eos = ctypes.create_string_buffer(4096)
        assert c.lip_eos_init(self.eos, str(d / "eos.bin").encode()) == 0

    def hfm(self, a, T, n):
        return self.c.lip_wall_hfm(D(a), D(T), (D * 3)(*n))

    def series(self, k, h, d):
        return self.c.lip_wall_series(k, h, d)

    def step(self, T, Tw, am, ao, available=1e300, rho=RHO):
        n = len(Tw)
        arr = [(D * n)(*x) for x in (Tw, am, ao)]
        Wm, Wo, Tn, s = (D * n)(), (D * n)(), D(), D()
        assert self.c.lip_wall_step(self.eos, D(rho), D(T), D(0.0), n, *arr, D(available), Wm, Wo, ctypes.byref(Tn), ctypes.byref(s)) == 0
        return np.array(Wm), np.array(Wo), Tn.value, s.value


@pytest.fixture(scope="module")
def ker(tmp_path_factory):
    if CC is None:
        pytest.skip("no C compiler")
    return Kernel(tmp_path_factory.mktemp("k"))


N = np.array([4e24, 1e24, 2e23])   # 1/m^3


def one_way(T):
    """Energy flux [W/m^2] of the zero-drift half-range Maxwellian with two rotational degrees, by quadrature."""
    x, w = np.polynomial.legendre.leggauss(80)
    q = 0.0
    for n, m in zip(N, MASS):
        c = np.sqrt(2 * KB * T / m)
        u, wu = 5 * c * (x + 1), 5 * c * w                                   # normal speed, 0..10 c
        e, we = 25 * KB * T * (x + 1), 25 * KB * T * w                       # transverse or rotational energy, 0..50 kT
        fu = np.exp(-(u / c) ** 2) / (np.sqrt(np.pi) * c)
        g = we * np.exp(-e / (KB * T)) / (KB * T)                            # two degrees: exponential
        q += n * ((wu * fu * u * 0.5 * m * u * u).sum() * g.sum() + 2 * (wu * fu * u).sum() * (g * e).sum())
    return q


def test_energy_moment(ker):
    err = max(abs(ker.hfm(1.0, T, N) / 2 * T / one_way(T) - 1) for T in (293.15, 2000.0, 9000.0))   # alpha = 1: hFM = 2 h0
    say("half-range energy moment", err, 1e-9)
    assert err < 1e-9
    # two-flux closure: Tout = (1-a) Tin + a Tw, Tg = (Tin + Tout)/2, q = a h0 (Tin - Tw) = hFM (Tg - Tw)
    for a in ALPHA.values():
        h0, Tin, Tw = ker.hfm(1.0, 900.0, N) / 2, 1000.0, 300.0
        Tg = 0.5 * (Tin + (1 - a) * Tin + a * Tw)
        assert abs(ker.hfm(a, 900.0, N) * (Tg - Tw) / (a * h0 * (Tin - Tw)) - 1) < 1e-12


def test_unequal_plates(ker):
    """Collisionless gas between plates of different alpha: iterate the two streams, compare the two jumps in series."""
    h0, T1, T2, err = ker.hfm(1.0, 600.0, N) / 2, 900.0, 300.0, 0.0
    for a1, a2 in ((0.698, 0.823), (0.823, 0.2), (0.698, 0.698)):
        up, down = T1, T2
        for _ in range(500):
            up, down = (1 - a1) * down + a1 * T1, (1 - a2) * up + a2 * T2
        q = h0 * (up - down)
        jumps = (T1 - T2) / (1 / ker.hfm(a1, 600.0, N) + 1 / ker.hfm(a2, 600.0, N))
        err = max(err, abs(jumps / q - 1), abs(h0 * (T1 - T2) / (1 / a1 + 1 / a2 - 1) / q - 1))
    say("unequal plates", err, 1e-9)
    assert err < 1e-9


def test_limiting_laws(ker):
    d, h = 0.125e-6, ker.hfm(0.698, 3000.0, N)
    small, large = 1e-6 * h * d, 1e6 * h * d                                   # km for h d / km = 1e6 and 1e-6
    e1, e2 = abs(ker.series(small, h, d) / (small / d) - 1), abs(ker.series(large, h, d) / h - 1)
    say("Fourier and free-molecular limits", max(e1, e2), 2e-6)
    assert max(e1, e2) < 2e-6
    assert ker.series(large, h, d) == pytest.approx(ker.series(large, h, d / 2), rel=2e-6)   # independent of the spacing
    k = 1e6 * ker.hfm(0.823, 3000.0, N) * d                                    # fixed km: the rarefied limit is proportional to the density
    err = max(abs(ker.series(k, ker.hfm(0.823, 3000.0, N * s), d) / (s * ker.series(k, ker.hfm(0.823, 3000.0, N), d)) - 1) for s in (1e-2, 1e-1))
    say("density scaling at fixed km", err, 2e-6)
    assert err < 2e-6


def test_implicit_cell(ker):
    err = 0.0
    for T, Tw in ((5000.0, [293.15]), (400.0, [2800.0]), (1500.0, [2800.0, 293.15])):   # cooling, heating, a cell across the last ring edge
        for c in (1e-3, 1.0, 1e3):
            cov = np.array([1.0]) if len(Tw) == 1 else np.array([0.3, 0.7])
            am, ao = c * RHO * CV * 0.4 * cov, c * RHO * CV * 0.6 * cov
            Wm, Wo, Tn, s = ker.step(T, Tw, am, ao)
            exact = (RHO * CV * T + ((am + ao) * Tw).sum()) / (RHO * CV + (am + ao).sum())
            WT = (am + ao) * (np.array(Tw) - exact)
            err = max(err, abs(Tn / exact - 1), np.abs((Wm + Wo) / WT - 1).max(), abs((Wm + Wo).sum() / (RHO * CV * (exact - T)) - 1))
            assert s == 1 and min(T, *Tw) <= Tn <= max(T, *Tw)
            assert len(Tw) > 1 or np.sign((Wm + Wo).sum()) == np.sign(Tw[0] - T)
    say("implicit cell, constant cv", err, 1e-9)
    assert err < 1e-9


def test_zero_cases(ker):
    h = ker.hfm(0.698, 900.0, N)
    assert ker.hfm(0.0, 900.0, N) == 0 and ker.hfm(0.698, 900.0, [0, 0, 0]) == 0
    assert ker.series(0.0, h, 1e-7) == 0 and ker.series(0.1, 0.0, 1e-7) == 0
    Wm, Wo, Tn, s = ker.step(700.0, [700.0], [5.0], [3.0])                     # equal temperature
    assert Wm[0] == Wo[0] == 0 and Tn == 700.0 and s == 1
    Wm, Wo, Tn, s = ker.step(293.15, [np.nextafter(293.15, 0)], [5.0], [3.0])  # equal up to round-off (cold start of a run)
    assert abs(Wm[0] + Wo[0]) < 1e-11
    Wm, Wo, Tn, s = ker.step(700.0, [300.0], [0.0], [3.0])                     # no molecular channel
    assert Wm[0] == 0 and Wo[0] < 0
    Wm, Wo, Tn, s = ker.step(700.0, [300.0], [0.0], [0.0])                     # nothing active
    assert Wm[0] == Wo[0] == 0 and Tn == 700.0
    Wm, Wo, Tn, s = ker.step(700.0, [900.0, 500.0], [0.0, 3.0], [4.0, 1.0], available=0.0)   # hot and cold supports, zero net, no energy available
    assert abs(Wm.sum() + Wo.sum()) < 1e-9 * np.abs(Wm + Wo).sum() and s == 1
    say("zero net: |net|/absolute", abs(Wm.sum() + Wo.sum()) / 1600.0, 1e-9)
    Wm, Wo, Tn, s = ker.step(700.0, [900.0, 293.15], [0.0, 2.0], [0.0, 1.0])   # partial cover: a covered (inactive) support takes nothing
    assert Wm[0] == Wo[0] == 0 and Wm[1] < 0


def test_limiter(ker):
    Tw, am, ao = [2800.0, 293.15, 600.0], [10.0, 90.0, 40.0], [5.0, 30.0, 20.0]
    W0, V0, Tn0, _ = ker.step(1500.0, Tw, am, ao)
    net = -(W0 + V0).sum()
    assert net > 0 and (W0 + V0)[0] > 0 > (W0 + V0)[1]
    err = 0.0
    for part in (0.9, 0.3, 0.0):
        Wm, Wo, Tn, s = ker.step(1500.0, Tw, am, ao, available=part * net)
        assert s == pytest.approx(part, rel=1e-14) and Tn == Tn0
        err = max(err, np.abs(Wm - part * W0).max(), np.abs(Wo - part * V0).max(), abs((Wm + Wo).sum() + part * net))
    err /= np.abs(np.r_[W0, V0]).sum()
    say("limiter with mixed signs, balance / absolute transfer", err, 1e-10)
    assert err < 1e-10
    assert ker.step(400.0, [2800.0], [10.0], [5.0], available=0.0)[3] == 1   # net heating is never limited


def faces(kind, n, L):
    return np.linspace(0, L, n + 1) if kind == "uniform" else L * (np.expm1(np.linspace(0, 2, n + 1)) / np.expm1(2))


@pytest.mark.parametrize("kind", ["uniform", "stretched"])
def test_slab_two_jumps(ker, kind):
    """Steady molecular slab between two plates: flux = dT / (L/km + 1/h1 + 1/h2)."""
    km, L, T1, T2 = 0.05, 2e-6, 900.0, 300.0
    h1, h2 = ker.hfm(ALPHA["lo"], 600.0, N), ker.hfm(ALPHA["hi"], 600.0, N)
    err = 0.0
    for n in (8, 32):
        x = faces(kind, n, L)
        c = (x[1:] + x[:-1]) / 2
        G = km / np.diff(c)
        g1, g2 = ker.series(km, h1, c[0]), ker.series(km, h2, L - c[-1])
        A = np.diag(np.r_[g1, G] + np.r_[G, g2]) - np.diag(G, 1) - np.diag(G, -1)
        b = np.zeros(n)
        b[0], b[-1] = g1 * T1, g2 * T2
        T = np.linalg.solve(A, b)
        exact = (T1 - T2) / (L / km + 1 / h1 + 1 / h2)
        err = max(err, abs(g1 * (T1 - T[0]) / exact - 1), abs(g2 * (T[-1] - T2) / exact - 1))
    say(f"slab with two jumps, {kind}", err, 1e-8)
    assert err < 1e-8


def test_time_order(ker):
    """Column with conduction (exact in time) split from the wall step: heat to the wall against the unsplit exact solution."""
    n, L, km, Tw, tend = 20, 5e-6, 0.05, 300.0, 40e-9
    dz = L / n
    g = ker.series(km, ker.hfm(0.698, 1500.0, N), dz / 2) + 0.01 / (dz / 2)
    K = np.diag(np.full(n, -2.0)) + np.diag(np.ones(n - 1), 1) + np.diag(np.ones(n - 1), -1)
    K[0, 0] = K[-1, -1] = -1
    K *= km / dz ** 2 / (RHO * CV)
    full = K.copy()
    full[0, 0] -= g / dz / (RHO * CV)
    T0 = 1500 + 900 * np.cos(np.pi * (np.arange(n) + 0.5) / n)
    exact = (T0 - (Tw + expm(full * tend) @ (T0 - Tw))).sum()
    errs = []
    for m in (40, 80, 160, 320):
        dt, T = tend / m, T0.copy()
        S = expm(K * dt)
        for _ in range(m):
            Wm, Wo, Tn, _ = ker.step(T[0], [Tw], [0.6 * g * dt / dz], [0.4 * g * dt / dz])
            T[0] += (Wm + Wo)[0] / (RHO * CV)
            T = S @ T
        errs.append(abs((T0 - T).sum() - exact))
    order = np.log2(np.array(errs[:-1]) / errs[1:])
    print("\n ", errs / exact, order, end="")
    say("time order (kernel), last two halvings", order[1:].min(), 0.9)
    assert order[1:].min() >= 0.9


# ---- side table
@pytest.fixture(scope="module")
def side(tmp_path_factory):
    if not os.getenv("LIP_TABLES"):
        pytest.skip("set LIP_TABLES")
    d = tmp_path_factory.mktemp("side")
    for m in ("lo", "hi"):
        shutil.copytree(os.environ["LIP_TABLES"], d / m)
    cfg = os.environ.get("LIP_CONFIG", str(ROOT / "configs/tables/v0_lowres.yaml"))
    assert wall_air.main(["--tables", str(d / "lo"), "--config", cfg, "--member", "lo"]) == 0
    for f in ("wall_air.bin", "wall_air.json"):
        shutil.copy(d / "lo" / f, d / "hi" / f)
    (d / "hi/wall_jump.txt").write_text(f"{ALPHA['hi']}\n")
    return d


def test_side_table(side):
    ax, f = read_bin(side / "lo/wall_air.bin")
    _, opt = read_bin(side / "lo/opt.bin")
    assert f["kappa"].tobytes() == opt["kappa"].tobytes() and 0 <= f["km_share"].min() and f["km_share"].max() <= 1
    assert all((f[k][:, :, -1] == 0).all() for k in ("km_share", "N_N2", "N_O2", "N_NO"))      # pure Cu: exact zero
    x = P.get("air_mole_fractions")
    i = np.searchsorted(ax["log10_rho"], 0.0)
    cold = np.array([f[k][i, 0, 0] for k in ("N_N2", "N_O2")])
    m = (x["N2"] * MASS[0] + x["O2"] * MASS[1] + x["Ar"] * W["Ar"] * AMU)
    np.testing.assert_allclose(cold, np.array([x["N2"], x["O2"]]) / m, rtol=1e-6)               # cold air, per kg
    bad = side / "bad"
    shutil.copytree(side / "lo", bad)
    opt["kappa"] = opt["kappa"] * 1.001
    write_bin(bad / "opt.bin", ax, opt)
    before = (bad / "wall_air.bin").read_bytes()
    assert wall_air.main(["--tables", str(bad), "--config", str(ROOT / "configs/tables/v0_lowres.yaml"), "--member", "lo"]) == 1
    assert (bad / "wall_air.bin").read_bytes() == before


# ---- PLUTO: a box with hot gas at rest over target rings (Ts) and the cold exterior; no laser, no evaporation
R_BOX, Z_BOX, R_T = 8.0, 10.0, 4.0   # um; support of the target rings to R_T


def table(path, name):
    from scipy.interpolate import RegularGridInterpolator as RGI
    ax, f = read_bin(path)
    it = RGI(tuple(ax.values()), np.log10(f[name]))
    return ax, lambda *q: 10 ** it(np.stack(np.broadcast_arrays(*q), -1))


def box(d, tabs, tstop, nz=20, nr=16, hot=4000.0, Ts=1500.0, Y=0.0, jump=True, dt=None, exe="LIP_SERIAL_EXE", ranks=0, rc=0, floor=None):
    if not os.getenv(exe):
        pytest.skip(f"set {exe}")
    d.mkdir(parents=True)
    shutil.copytree(tabs, d / "lip_tables")
    if not jump:
        (d / "lip_tables/wall_jump.txt").unlink()
    r, t = np.arange(6) * R_T * 1e-6 / 5, np.array([0.0, 1e-6])
    src = {k: np.broadcast_to(v, (2, 6)) for k, v in dict(mdot=0.0, Tv=6000.0, rhov=1.0, uv=100.0, A=0.1, Ts=Ts).items()}
    write_bin(d / "lip_tables/target_source.bin", {"t": t, "r": r}, src)
    er, ez = np.linspace(0, R_BOX, nr + 1), np.linspace(0, Z_BOX, nz + 1)
    ax, p = table(d / "lip_tables/eos.bin", "p")
    rc_, zc = (er[1:] + er[:-1]) / 2, (ez[1:] + ez[:-1]) / 2
    T = np.broadcast_to(hot, (nz, nr)) if np.isscalar(hot) else hot(rc_[None, :], zc[:, None])
    lr = np.linspace(ax["log10_rho"][0], 1, 4000)
    rho = np.empty_like(T, dtype=float)
    for u in np.unique(T):                                                     # isobaric at the ambient pressure
        rho[T == u] = 10 ** np.interp(np.log10(P.get("p_ambient")), np.log10(p(lr, np.log10(u), Y)), lr)
    prs = p(np.log10(rho), np.log10(T), Y) * 1e-6
    (d / "remap_in").mkdir()
    for n, v in dict(rho=rho, vx1=0 * rho, vx2=0 * rho, prs=prs, tr1=Y + 0 * rho, tr2=0 * rho).items():
        v.astype("<f8").tofile(d / f"remap_in/{n}.dbl")
    from scripts_farfield import write_grid
    write_grid(d / "remap_in/grid0.out", er, ez)
    (d / "remap_in/remap.txt").write_text("0.0\n")
    case = P.resolve(yaml.safe_load((ROOT / "configs/cases/v1rsxgpe2_pr_high.yaml").read_text()))
    ini = make_ini(case, "G0wr", "thin", tstop, 0, 1000, 0, 1e-6, 1e-6)
    new = {"X1-grid": f"1 0 {nr} u {R_BOX}", "X2-grid": f"1 0 {nz} u {Z_BOX}", "E_PULSE": 0, "DROP_M": 0, "DROP_A0": 0, "COND_SIG": 0, "CROWN_ON": 0}
    if floor:
        new["T_FLOOR"] = floor
    if dt:
        new |= {"first_dt": dt, "CFL_max_var": 1}
    for key, value in new.items():
        ini, k = re.subn(rf"(?m)^{key}\s+[^\n]+", f"{key} {value}", ini)
        assert k == 1, key
    (d / "pluto.ini").write_text(ini)
    cmd = [os.environ[exe]] if not ranks else [os.environ["MPIEXEC"], "-n", str(ranks), os.environ[exe], "-dec", str(ranks), "1"]
    q = subprocess.run(cmd, cwd=d, capture_output=True, text=True)
    log = q.stdout + q.stderr + "".join(f.read_text() for f in d.rglob("pluto*.log"))
    assert (q.returncode == 0) == (rc == 0), log[-3000:]
    d.joinpath("all.log").write_text(log)
    return np.genfromtxt(d / "budget.csv", names=True, delimiter=",") if rc == 0 else log


@pytest.fixture(scope="module", autouse=True)
def farfield():
    import importlib.util
    s = importlib.util.spec_from_file_location("scripts_farfield", ROOT / "scripts/farfield_setup.py")
    sys.modules["scripts_farfield"] = m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)


def files(d):
    return {f.name: f.read_bytes() for f in d.iterdir() if f.suffix == ".dbl" or f.name in ("budget.csv", "dbl.out") or f.name.startswith("surftrans")}


def front(r, z):
    """Hot gas with a radial and axial structure, in a few levels."""
    return np.round((600 + 6000 * np.exp(-(r / 5) ** 2 - (z / 6) ** 2)) / 50) * 50


def test_off_is_the_parent(side, tmp_path):
    box(tmp_path / "off", side / "lo", 2.0, hot=front, jump=False)
    box(tmp_path / "parent", side / "lo", 2.0, hot=front, exe="LIP_FROZEN_EXE")          # the parent ignores the new files
    assert files(tmp_path / "off") == files(tmp_path / "parent") and not (tmp_path / "off/walljump.bin").exists()
    box(tmp_path / "on", side / "lo", 2.0, hot=front)
    assert files(tmp_path / "on") != files(tmp_path / "parent")


def test_pure_cu_is_the_parent(side, tmp_path):
    """Not bitwise: round-off of the advected tracer (1 - Y ~ 1e-15) opens the new branch, whose root is found to round-off, while the
    parent stops at 1e-9 of T. That tolerance is the limit here."""
    tol, v, b = 1e-9, [], []
    for name, exe in (("on", "LIP_SERIAL_EXE"), ("parent", "LIP_FROZEN_EXE")):
        b.append(box(tmp_path / name, side / "lo", 1.0, Y=1.0, hot=front, exe=exe)["E_wall"])
        v.append(pluto.read_snapshot(tmp_path / name, 1).vars)
    err = max(np.abs(v[0][k] - v[1][k]).max() / np.abs(v[1][k]).max() for k in ("rho", "vx1", "vx2", "prs", "tr1", "T"))
    err = max(err, abs(b[0][-1] / b[1][-1] - 1))
    w = walljump.read(tmp_path / "on/walljump.bin")
    say("pure Cu against the parent", err, tol)
    assert err < tol and abs(b[1][-1]) > 0 and np.abs(w["mol"]).sum() < 1e-12 * np.abs(w["other"]).sum()


@pytest.mark.parametrize("member", ["lo", "hi"])
def test_booking(side, tmp_path, member):
    """Channels and supports against the gas debit; hot rings heat the gas while the cold exterior cools it."""
    b = box(tmp_path / "a", side / member, 3.0, hot=1500.0, Ts=2800.0)
    w = walljump.read(tmp_path / "a/walljump.bin")
    h = walljump.histories(w)
    q = {s: h[s]["mol"].sum() + h[s]["other"].sum() for s in h}
    assert w["alpha"] == ALPHA[member] and q["target"] < 0 < q["exterior"] and h["exterior"]["mol"].sum() > 0
    ab = np.abs(w["mol"]).sum() + np.abs(w["other"]).sum()
    err = abs(q["target"] + q["exterior"] - b["E_wall"][-1]) / ab
    say(f"booked channels against the gas debit ({member})", err, 1e-10)
    assert err < 1e-10
    ext = w["r"] > w["r_support"]
    assert np.array_equal(ext, w["r"] > R_T * 1e-6) and np.allclose(w["Tw"][:, ext], 293.15) and np.allclose(w["Tw"][:, ~ext], 2800.0)
    parent = box(tmp_path / "p", side / member, 3.0, hot=1500.0, Ts=2800.0, jump=False)
    print(f"\n  E_wall {b['E_wall'][-1]:.4e} J, without jump {parent['E_wall'][-1]:.4e} J; jump/delta {w['jump_over_delta'].max():.2f}", end="")


def test_limiter_in_the_run(side, tmp_path):
    """One step with the floor of the available energy (T_FLOOR) just below the gas: less than the trial heat is available."""
    b = box(tmp_path / "a", side / "lo", 0.02, hot=4000.0, floor=3950.0, dt=0.02)
    w = walljump.read(tmp_path / "a/walljump.bin")
    part = [w[c] / (w[c] + w[c + "_held"]) for c in ("mol", "other")]
    assert len(b) == 2 and (w["mol_held"] > 0).all() and (part[0] < 1).all() and (part[0] >= 0).all()
    err = np.abs(part[0] - part[1]).max()
    say(f"applied part of the trial heat ({part[0].min():.3f}), channels against each other", err, 1e-10)
    assert err < 1e-10 and abs((w["mol"] + w["other"]).sum() - b["E_wall"][-1]) <= 1e-10 * (np.abs(w["mol"]) + np.abs(w["other"])).sum()


def test_ranks(side, tmp_path):
    if not (os.getenv("LIP_MPI_EXE") and os.getenv("MPIEXEC")):
        pytest.skip("set LIP_MPI_EXE and MPIEXEC")
    kw = dict(hot=front, Ts=2800.0)
    b0 = box(tmp_path / "s", side / "lo", 2.0, **kw)
    w0 = walljump.read(tmp_path / "s/walljump.bin")
    ab = np.abs(w0["mol"]).sum() + np.abs(w0["other"]).sum()
    err = 0.0
    for n in (2, 3):
        b = box(tmp_path / f"m{n}", side / "lo", 2.0, exe="LIP_MPI_EXE", ranks=n, **kw)
        w = walljump.read(tmp_path / f"m{n}/walljump.bin")
        err = max(err, *(np.abs(w[c] - w0[c]).sum() / ab for c in ("mol", "other", "mol_held", "other_held")),
                  abs(b["E_wall"][-1] - b0["E_wall"][-1]) / ab, abs((w["mol"] + w["other"]).sum() - b["E_wall"][-1]) / ab)
    say("serial against 2 and 3 ranks", err, 1e-10)
    assert err < 1e-10


def test_time_order_pluto(side, tmp_path):
    q = []
    for k in range(4):
        box(tmp_path / str(k), side / "lo", 1.0, dt=0.02 / 2 ** k, hot=4000.0)
        h = walljump.histories(walljump.read(tmp_path / f"{k}/walljump.bin"))
        q.append([h[s]["mol"].sum() + h[s]["other"].sum() for s in ("target", "exterior")])
    d = np.abs(np.diff(q, axis=0))
    order = np.log2(d[:-1] / d[1:])
    print("\n ", q, order, end="")
    say("time order (PLUTO), three halvings", order.min(), 0.9)
    assert order.min() >= 0.9


@pytest.mark.parametrize("member", ["lo", "hi"])
def test_floor_spacing(side, tmp_path, member):
    """Floor spacing 0.5, 0.25, 0.125 um at equal extent: absolute ring and exterior heat in 0.5 ns bins, L1 against the finer run."""
    H = []
    for nz in (20, 40, 80):
        box(tmp_path / str(nz), side / member, 10.0, nz=nz)
        h = walljump.histories(walljump.read(tmp_path / f"{nz}/walljump.bin"))
        H.append({s: np.abs(h[s]["mol"] + h[s]["other"]) for s in h})
    err = {s: [float(np.abs(a[s] - b[s]).sum() / b[s].sum()) for a, b in zip(H, H[1:])] for s in H[0]}
    print("\n ", member, err, end="")
    say("floor spacing, last pair", max(e[-1] for e in err.values()), 0.05)
    assert max(e[-1] for e in err.values()) < 0.05


def test_refusals(side, tmp_path):
    def broken(name, change, text):
        tabs = tmp_path / f"t_{name}"
        shutil.copytree(side / "lo", tabs)
        change(tabs)
        assert text in box(tmp_path / name, tabs, 0.1, rc=1)
    broken("alpha", lambda t: (t / "wall_jump.txt").write_text("1.2\n"), "coefficient in [0, 1]")
    broken("missing", lambda t: (t / "wall_air.bin").unlink(), "cannot read wall_air.bin")

    def other(t):
        ax, f = read_bin(t / "opt.bin")
        f["kappa"] = f["kappa"] * (1 + 1e-12)
        write_bin(t / "opt.bin", ax, f)
    broken("parent", other, "was not made for this opt.bin")
