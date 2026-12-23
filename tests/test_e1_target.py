"""E1 target side: the tests of section 4 of the E1 specification with their registered limits. Each check prints value and limit
(pytest -s). Table: tests/data/e1_eos_Y1.bin, an excerpt of a table rebuilt with the repository's EOS (not the archived eos.bin,
whose check is scripts/e1_points.py --check)."""
import ctypes
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim import params as P  # noqa: E402
from lipsim.target import e1_eos as ee  # noqa: E402
from lipsim.target import e1_target as et  # noqa: E402
from lipsim.target import model as tm  # noqa: E402

TAB = ROOT / "tests/data/e1_eos_Y1.bin"
POINTS = json.loads((ROOT / "tests/data/e1_points.json").read_text())
CC = shutil.which("gcc") or shutil.which("cc")
DT = 0.05e-9
R = {k: i for i, k in enumerate(et.RECEIPT)}


def check(name, value, limit):
    print(f"\n  {name}: {value:.3g} (limit {limit:g})", end="")
    assert value < limit, f"{name}: {value:g} not below {limit:g}"


def rel(a, b):
    return float(np.max(np.abs(np.asarray(a) - b) / np.abs(b)))


class ConstMat(tm.Material):
    """Single phase, constant cp and k; every other registered value unchanged."""
    def __post_init__(self):
        super().__post_init__()
        self.cps, self.cp_l, self.Lm = np.full(len(self.Tcp), 495.0), 495.0, 0.0
        self.ks, self.kl = np.full(len(self.Tks), 200.0), np.full(len(self.Tkl), 200.0)


def make(mat=None, E=None, nr=24, dz=None):
    mat = tm.Material() if mat is None else mat
    las = tm.Laser(P.get("E_pulse_high") if E is None else E, P.get("D_beam_high"), P.get("tau_fwhm"))
    return et.E1Target(mat, las, np.linspace(0.0, 2.5 * las.w, nr), ee.E1Eos(TAB, mat, P.get("T_ambient")), dz)


@pytest.fixture(scope="module")
def tgt():
    return make()


def drive(t, n, p, tau=1.0, st=None, change=None, area=1.0, keep=None):
    """n intervals in which the gas takes the offer (change(rec, pk) may alter the receipt); p, tau: feedback of the next one."""
    st = t.initial() if st is None else st
    last = None if st.n == 0 else drive.last
    rows = []
    for _ in range(n):
        pk = t.predict(st, et.Feedback(area * t.A, last), st.t, DT)
        rec = pk.prov.copy()
        rec[R["p_mean"]], rec[R["trans_mean"]] = p, tau
        if change:
            rec = change(rec, pk)
        old = st
        st, row = t.settle(st, rec, pk)
        last = drive.last = rec
        rows.append(row)
        if keep is not None:
            keep.append((old, rec, pk, st))
    return st, rows


def energy(t, st):
    return t.mat.rho * (st.H * t.dz).sum(1) * t.A


@pytest.fixture(scope="module")
def run(tgt):
    """0-100 ns with a prescribed pressure pulse: heating (with condensate and signed wall heat), melting, Knight, PE below and
    at capacity, blocked, release."""
    keep, st, rows = [], None, []

    def early(rec, pk):
        if pk.n < 400:
            rec[R["C_kg"]], rec[R["C_J"]] = 1e-7 * tgt.A, 1e-7 * 3e6 * tgt.A
            rec[R["W_J"]] = (1.0 + 2.0 * np.sin(0.1 * pk.n)) * tgt.A
        elif pk.n == 400:   # the offer carries the last condensate on
            rec[R["C_kg"]:R["W_J"] + 1] = 0
        return rec
    for k in range(40):
        t = 50 * DT * k
        p = 1e5 + 3.6e8 * np.exp(-((t - 55e-9) / 12e-9) ** 2)
        st, r = drive(tgt, 50, p, 0.5, st, early, keep=keep)
        rows += r
    return keep, rows, st


# ------------------------------------------------------------------------------------- constitutive
@pytest.fixture(scope="module")
def clib(tmp_path_factory):
    if CC is None:
        pytest.skip("no C compiler")
    so = tmp_path_factory.mktemp("c") / "lip.so"
    subprocess.run([CC, "-O2", "-shared", "-fPIC", "-std=c99", "-o", so, *(ROOT / "pluto/lip" / s for s in ("lip_tables.c", "lip_physics.c")), "-lm"], check=True)
    lib = ctypes.CDLL(str(so))
    eos = ctypes.create_string_buffer(65536)   # larger than LipEOS
    assert lib.lip_eos_init(eos, str(TAB).encode()) == 0
    d = ctypes.c_double
    for f in ("lip_eos_e", "lip_eos_p", "lip_eos_cs2", "lip_vapour_enthalpy"):
        getattr(lib, f).restype, getattr(lib, f).argtypes = d, [ctypes.c_char_p, d, d, d]
    lib.lip_eos_T_from_e.argtypes = [ctypes.c_char_p, d, d, d, ctypes.POINTER(d)]
    lib.lip_knight_bp.restype, lib.lip_knight_bp.argtypes = d, [d] + [ctypes.POINTER(d)] * 3
    return lib, eos


def test_constitutive_against_c(clib):
    lib, eos = clib
    err = dict.fromkeys(("lookup", "root", "h", "a", "Knight", "Knight b", "T inversion"), 0.0)

    def up(k, v):
        err[k] = max(err[k], v)
    for q in POINTS["lookup"]:
        a = (q["rho"], q["T"], q["Y"])
        up("lookup", rel([lib.lip_eos_e(eos, *a), lib.lip_eos_p(eos, *a), lib.lip_eos_cs2(eos, *a)], [q["e"], q["p"], q["cs2"]]))
        T = ctypes.c_double()
        assert lib.lip_eos_T_from_e(eos, q["rho"], q["e"], q["Y"], ctypes.byref(T)) == 0
        up("T inversion", rel(T.value, q["T"]))
    for q in POINTS["phase_explosion"]:
        a = (q["rho_v"], q["Tlim"], 1.0)
        up("root", rel(lib.lip_eos_p(eos, *a), q["p_star"]))
        up("h", rel(lib.lip_vapour_enthalpy(eos, q["rho_v"], 0.0, q["Tlim"]), q["h"]))
        up("a", rel(np.sqrt(lib.lip_eos_cs2(eos, *a)), q["a"]))
    seen = set()
    c = POINTS["constants"]
    for q in POINTS["knight"]:
        M, tr, rr = (ctypes.c_double() for _ in range(3))
        ps = c["p0"] * np.exp(c["Lv"] / c["R"] * (1 / c["Tb"] - 1 / q["Ts"]))
        lib.lip_knight_bp(q["p"] / ps, M, tr, rr)
        seen.add(0 if q["M"] == 0 else 1 if q["M"] == 1 else 0.5)
        assert (M.value == 0) == (q["M"] == 0) and (q["J"] == 0) == (q["M"] == 0)
        if q["M"] > 0:
            T, rho = tr.value * q["Ts"], rr.value * ps / (c["R"] * q["Ts"])
            u = M.value * np.sqrt(5 * c["R"] * T / 3)
            up("Knight", rel([M.value, T, rho, rho * u], [q["M"], q["T"], q["rho"], q["J"]]))
            up("Knight b", rel(lib.lip_vapour_enthalpy(eos, rho, u, T), q["b"]))   # kinetic energy once: h(u) = e + p/rho + u^2/2
            up("Knight b", rel(lib.lip_vapour_enthalpy(eos, rho, 0.0, T) + 0.5 * u * u, q["b"]))
    assert seen == {0, 0.5, 1}
    for k, v in err.items():
        check(f"C against Python, {k}", v, 1e-9)


def test_points_file_and_anchor(tgt):
    E = tgt.eos
    sys.path.insert(0, str(ROOT / "scripts"))
    import e1_points
    new = e1_points.points(E)
    assert new["table_sha256"] == POINTS["table_sha256"]

    def flat(x):
        return [z for v in (x.values() if isinstance(x, dict) else x) for z in (flat(v) if isinstance(v, (dict, list)) else [v] if not isinstance(v, str) else [])]
    a, b = np.array(flat(new), float), np.array(flat(POINTS), float)
    check("points file", float(np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-300))), 1e-9)
    check("shift s against the specification (MJ/kg)", abs(E.s / 1e6 + 5.18976052), 1e-8)
    check("boiling anchor: 5/2 R Tb - s - H_l(Tb) = Lv", rel(2.5 * E.sat.R * E.mat.Tb - E.s - E.H_l(E.mat.Tb), E.mat.Lv), 1e-12)
    excess = E.e(E.root(E.mat.Tb), E.mat.Tb) + E.mat.p0 / E.root(E.mat.Tb) - 2.5 * E.sat.R * E.mat.Tb
    check("table enthalpy above 5/2 R Tb at p0 against 0.02727 MJ/kg", abs(excess / 1e6 - 0.02727), 1e-5)
    # T(H) of the target against the table, plateau included
    T = np.array([300.0, 1000.0, 1357.0, 1400.0, 5000.0, 60000.0])
    H = np.interp(T, E.Tg, E.hg)
    check("H -> T inversion", rel([tgt.T_top(np.full((1, 1), h))[0] for h in H], T), 1e-9)
    for h in (tgt.h_sol, tgt.h_sol + 0.5 * E.mat.Lm):
        assert tgt.T_top(np.full((1, 1), h))[0] == E.mat.Tm


def test_out_of_table_is_refused(tgt):
    E = tgt.eos
    for call in (lambda: E.e(1e-6, 5000.0), lambda: E.p(1.0, 1e6), lambda: E.cs2(1.0, 500.0), lambda: E.e(1.0, 5000.0, 1.1), lambda: E.root(7020.0, 1e13),
                 lambda: E.knight(1450.0, 1e-3), lambda: E.e(float("nan"), 5000.0)):
        with pytest.raises(ValueError, match="E1"):
            call()
    with pytest.raises(et.E1Error, match="enthalpy"):
        tgt._check_H(np.full((1, 2), 6e7), "test")


# ------------------------------------------------------------------------------------- discrete solve
def reference(t, st, rec, Tlim, i):
    """Plain Python solution of ring i of the predictor, written from the equations: numpy, brentq, dense Newton matrix."""
    mat, E, dx, rho = t.mat, t.eos, t.dz, t.mat.rho
    Hold, A = st.H[i], t.A[i]
    q = dict(zip(et.RECEIPT, rec[:, i]))
    qW, jC, BC = (x / q["open_m2s"] for x in (q["W_J"], q["C_kg"], q["C_J"] - E.s * q["C_kg"]))
    qI = q["trans_mean"] * t.pulse_mean(st.t, DT)[i]
    Hlim, (rv, h, a) = float(E.H_l(Tlim)), E.pe_state(Tlim)
    liq, nz = Hold >= t.h_sol, len(dx)
    warm = [Hold.copy()]

    def fluxes(H, j, F0):
        T = np.interp(H, E.hg, E.Tg - E.T0)
        k = np.where(liq, np.interp(T + E.T0, mat.Tkl, mat.kl), np.interp(T + E.T0, mat.Tks, mat.ks))
        g = 1 / (0.5 * dx[:-1] / k[:-1] + 0.5 * dx[1:] / k[1:])
        F = np.concatenate([[F0], g * (T[:-1] - T[1:]) - j * (H[1:] if j > 0 else H[:-1]), [-j * (0.0 if j > 0 else H[-1])]])
        return F, g

    def col(j, F0):
        H = warm[0].copy()
        for it in range(400):
            F, g = fluxes(H, j, F0)
            Rs = rho * dx * (H - Hold) - DT * (F[:-1] - F[1:])
            n = np.clip(np.searchsorted(E.hg, H, side="right") - 1, 0, len(E.hg) - 2)
            sl = (E.Tg[n + 1] - E.Tg[n]) / (E.hg[n + 1] - E.hg[n])
            up, dn = np.maximum(j, 0), np.maximum(-j, 0)
            J = np.diag(rho * dx)
            f = np.arange(nz - 1)
            J[f, f] += DT * (g * sl[:-1] + dn)
            J[f, f + 1] -= DT * (g * sl[1:] + up)
            J[f + 1, f] -= DT * (g * sl[:-1] + dn)
            J[f + 1, f + 1] += DT * (g * sl[1:] + up)
            J[-1, -1] += DT * dn
            d = np.linalg.solve(J, -Rs)
            w, r0 = 1.0, np.abs(Rs).sum()
            while it > 8 and w > 1e-4:
                F = fluxes(H + w * d, j, F0)[0]
                if np.abs(rho * dx * (H + w * d - Hold) - DT * (F[:-1] - F[1:])).sum() < r0:
                    break
                w /= 2
            H = H + w * d
            if np.abs(d).max() < 1e-11 * np.abs(H).max():
                warm[0] = H
                return H
        raise RuntimeError("reference did not converge")

    def trial(Ts, JP, sup):
        K = E.knight(Ts, q["p_mean"])
        JK, bK = (K["J"], K["b"]) if q["p_mean"] < E.psat(Ts) * (1 - 1e-12) else (0.0, 0.0)
        c = JP == 0 and JK == 0 and not sup
        F0 = float(mat.absorptance(Ts)) * qI + qW - JK * (bK - E.s) - JP * (h + 0.5 * (JP / rv) ** 2 - E.s) + c * BC
        return col(JK + JP - c * jC, F0)

    def surf(JP, sup):
        def phi(Ts):
            return min(np.interp(trial(Ts, JP, sup)[0], E.hg, E.Tg), Tlim) - Ts
        T0 = min(float(np.interp(Hold[0], E.hg, E.Tg)), Tlim)
        f0 = phi(T0)
        if f0 == 0:
            return T0
        nodes = [x for x in mat.Tr if x > T0 and x < Tlim] + [Tlim] if f0 > 0 else [x for x in mat.Tr[::-1] if x < T0] + [E.T0]
        lo = T0
        for hi in nodes:
            fh = phi(hi)
            if fh == 0:
                return hi
            if (fh < 0) == (f0 > 0):
                return brentq(phi, lo, hi, xtol=1e-11, rtol=1e-14)
            lo = hi
        raise RuntimeError("no surface temperature")

    def g(JP, sup=True):
        Ts = surf(JP, sup)
        return trial(Ts, JP, sup)[0] - Hlim, Ts
    g0, Ts = g(0.0, False)
    if q["p_mean"] >= E.p_b * (1 - 1e-12) or g0 <= 0:
        return Ts, 0.0, warm[0]
    gc, Ts = g(rv * a)
    if gc >= 0:
        return Ts, rv * a, warm[0]
    JP = brentq(lambda x: g(x)[0], 0.0, rv * a, xtol=1e-9, rtol=1e-14)
    return g(JP)[1], JP, warm[0]


def test_kernel_against_plain_python(tgt, run):
    keep, rows, _ = run
    want = {k: [] for k in range(4)}   # some intervals and rings of every branch
    for n in range(1, len(keep), 7):
        for i in range(24):
            b = int(keep[n][2].branch[i])
            want[b].append((n, i))
    pick = [(n, i) for v in want.values() for n, i in v[:: max(len(v) // 9, 1)][:9]]
    pick += [(n, i) for i in (0, 4, 9) for n in range(1, len(keep)) if (keep[n][0].H[i, 0] < tgt.h_sol) != (keep[n][2].H[i, 0] < tgt.h_sol)][:6]  # melting, condensate on
    eT = eJ = eH = 0.0
    for n, i in pick:
        old, _, pk, _ = keep[n]
        Ts, JP, H = reference(tgt, old, keep[n - 1][1], float(pk.Tlim[i]), i)
        eT, eH = max(eT, abs(Ts / pk.Ts[i] - 1)), max(eH, float(np.abs(H - pk.H[i]).max() / H.max()))
        eJ = max(eJ, abs(JP - pk.J_P[i]) / (pk.rho_v[i] * pk.a[i]))
    print(f"\n  branches {[len(v) for v in want.values()]}, compared {len(pick)}", end="")
    assert all(want[b] for b in range(4)) and any(keep[n][2].prov[R["C_kg"], i] > 0 for n, i in pick)
    check("kernel against plain Python, Ts", eT, 1e-9)
    check("kernel against plain Python, J_P / capacity", eJ, 1e-9)
    check("kernel against plain Python, H", eH, 1e-9)


def test_residuals_roots_and_ledger(tgt, run):
    keep, rows, st = run
    check("largest local FV residual, predictor and settlement", st.peak["fv"], 1e-9)
    root = 0.0
    for old, rec, pk, new in keep:
        on = pk.branch == 1
        if on.any():
            Hl = tgt.eos.H_l(pk.Tlim)
            root = max(root, float((np.abs(pk.H[:, 0] - Hl) / Hl)[on].max()))
            assert np.all((pk.J_P[on] > 0) & (pk.J_P[on] < (pk.rho_v * pk.a)[on]))
    check("active PE root / H_l(Tlim)", root, 1e-9)
    f = tgt.finish(st)
    # independent sums: stored energy and displacement of the final state against the receipts
    s = tgt.eos.s
    tot = sum(rec for _, rec, _, _ in keep)
    q = {k: tot[i] for k, i in R.items()}
    into = q["L_J"] + q["W_J"] - (q["K_J"] - s * q["K_kg"]) - (q["P_J"] - s * q["P_kg"]) + (q["C_J"] - s * q["C_kg"])
    check("ring energy ledger / absolute throughput", float(np.abs(energy(tgt, st) - into).sum() / f["totals"]["abs_J"]), 1e-10)
    m = q["K_kg"] + q["P_kg"] - q["C_kg"]
    check("ring mass ledger / throughput", float(np.abs(st.d * tgt.A * tgt.mat.rho - m).sum() / (q["K_kg"] + q["P_kg"]).sum()), 1e-10)
    for k, (v, lim) in f["checks"].items():
        check(f"finish: {k}", v, lim)
    assert f["failed"] == [] and st.d[0] > 0 and np.all(np.diff([r["D"] for r in rows]) >= 0)


def test_settle_starts_from_the_saved_state(tgt, run):
    """Predictor and settlement leave the saved state alone, and the offered amounts reproduce the predictor's end state."""
    old, rec, pk, new = run[0][1000]
    H = old.H.copy()
    a, _ = tgt.settle(old, rec, pk)
    b, row = tgt.settle(old, rec, pk)
    assert np.array_equal(a.H, b.H) and np.array_equal(a.H, new.H) and np.array_equal(old.H, H)
    check("settled with the offer against the predictor, H", float(np.abs(a.H - pk.H).max() / a.H.max()), 1e-9)
    check("settled amounts beyond the offer / offer", float(np.abs(row["settled"]).sum() / np.abs(pk.prov[:11]).sum()), 1e-10)


# ------------------------------------------------------------------------------------- no ejection
def test_equilibrium_stays_put():
    t = make(E=0.0)
    st, rows = drive(t, 1000, P.get("p_ambient"))
    assert np.all(st.d == 0) and all(np.all(st.cum[k] == 0) for k in et.RECEIPT[:11]) and np.all(st.H == 0) and st.D == 0
    check("T drift after 1000 dark steps", float(abs(rows[-1]["T_top"] / P.get("T_ambient") - 1).max()), 1e-12)


def test_prescribed_heat_pulses(tgt):
    """Ejection off: absorbed fluence and signed wall heat; then pure wall heat and its reverse."""
    rng = np.random.default_rng(0)

    def heat(rec, pk):
        rec[:] = 0
        n = pk.n
        rec[R["L_J"]] = 40.0 * tgt.A * np.exp(-((n - 100) / 40) ** 2)
        rec[R["W_J"]] = tgt.A * (0.5 if n < 60 else rng.uniform(-3, 3, 24) if n < 300 else -0.3)
        rec[R["open_m2s"]], rec[R["p_mean"]] = tgt.A * DT, 1e9
        total.append(rec[[R["L_J"], R["W_J"]]].copy())
        return rec
    total = []
    st, rows = drive(tgt, 500, 0, change=heat)
    x = np.array(total)
    check("dE_t + Q_bot - L_t - W over absolute supply", float(np.abs(energy(tgt, st) + st.cum["Q_bot_J"] - x.sum((0, 1))).sum() / np.abs(x).sum()), 1e-9)
    assert np.all(st.d == 0) and max(r["T_top"][0] for r in rows) > tgt.mat.Tm   # through melting and back
    e0 = energy(tgt, st)

    def wall(sign):
        def f(rec, pk):
            rec[:] = 0
            rec[R["W_J"]], rec[R["open_m2s"]], rec[R["p_mean"]] = sign * 0.8 * tgt.A, tgt.A * DT, 1e9
            return rec
        return f
    st, _ = drive(tgt, 50, 0, st=st, change=wall(1))
    st, _ = drive(tgt, 50, 0, st=st, change=wall(-1))
    check("wall heat and its reverse cancel", float(np.abs(energy(tgt, st) - e0).sum() / (80 * tgt.A.sum())), 1e-9)


# ------------------------------------------------------------------------------------- steady ablation
STEADY = {}


def steady(n, Hinf, pe):
    """One transit of lambda = k/(j cp) on 10 lambda with n cells per lambda and j dt/(rho dx) = 1/2; deep inlet Hinf."""
    t = make(ConstMat(), nr=2)
    E, m, rho, cp, k = t.eos, t.m, t.mat.rho, 495.0, 200.0
    Tlim = E.mat.T_cap
    rv, h, a = E.pe_state(Tlim)
    j = 0.3 * rv * a
    lam = k / (j * cp)
    dx = np.full(10 * n, lam / n)
    dt = 0.5 * rho * dx[0] / j
    Hs = float(E.H_l(Tlim))
    b = h + 0.5 * (j / rv) ** 2 - E.s
    q = j * (b - Hinf)
    x = np.concatenate([[0], np.cumsum(dx)]) / lam
    exact = Hinf + (Hs - Hinf) * (np.exp(-x[:-1]) - np.exp(-x[1:])) * n
    H, e0, taken, bottom, d = exact.copy(), None, 0.0, 0.0, 0.0
    e0 = H.sum() * rho * dx[0]
    W, liq = np.zeros((11, len(dx) + 1)), np.zeros(len(dx), bool)
    for _ in range(2 * n):
        old = H.copy()
        J = j
        if pe:
            r = et.Ring(0.0, 1.0, 0.0, 0.0, 0.0, 0.0, Tlim, rv, h, a, Hs, False, 0.0, q, True)
            # Hdeep = 0 in the PE solve: use Hinf = 0 here
            J = et.solve_ring(m, E.tab, E.sat, E.s, r, H, old, liq, dx, dt, Hs, et.first_cell_gain(m, dx, dt), W)[2]
        else:
            et.column(m, H, old, liq, dx, dt, j, q - j * b, Hinf, W)
        taken += J * dt * (h + 0.5 * (J / rv) ** 2 - E.s)
        bottom += -J * Hinf * dt
        d += J * dt / rho
    led = abs(H.sum() * rho * dx[0] - e0 + bottom + taken - q * dt * 2 * n) / (q * dt * 2 * n)
    return np.abs(H - exact).sum() / np.abs(exact - Hinf).sum(), abs(d / lam - 1), led


@pytest.mark.parametrize("name,Hinf,pe", [("H_inf = 0", 0.0, False), ("H_inf = 0.4 MJ/kg", 4e5, False), ("PE branch", 0.0, True)])
def test_steady_ablation(name, Hinf, pe):
    e = np.array([steady(n, Hinf, pe) for n in (16, 32, 64)])
    order = np.log2(e[1, 0] / e[2, 0])
    print(f"\n  {name}: L1 profile errors {e[:, 0]}, depth/mass errors {e[:, 1]}", end="")
    check(f"{name}: energy ledger", e[:, 2].max(), 1e-9)
    check(f"{name}: 0.9 - observed order", 0.9 - order, 1e-12)
    if pe:   # the specification names the integrated mass for this branch; its profile error: next test
        check(f"{name}: integrated mass, finest", e[2, 1], 0.01)
    else:
        check(f"{name}: depth", e[:, 1].max(), 1e-9)
        check(f"{name}: L1 profile error, finest", e[2, 0], 0.01)


@pytest.mark.xfail(strict=True, reason="REGISTERED FAILURE, 1.08% against 1% (review 1223-I): E1 is not released; e1_server.OPEN_GATES. "
                   "The registered condition holds the first cell mean, not the surface, at Tlim: half a cell, dx/(2 lambda) = 0.78%")
def test_steady_ablation_pe_profile():
    check("PE branch: L1 profile error, finest", steady(64, 0.0, True)[0], 0.01)


def test_steady_ablation_through_the_interface():
    """The same prescribed ablation as receipts of the full target (cold solid, H_inf = 0): depth and ledgers."""
    n = 64
    t0 = make(ConstMat(), nr=2)
    E = t0.eos
    Tl = E.mat.T_cap
    rv, h, a = E.pe_state(Tl)
    j = 0.3 * rv * a
    lam = 200.0 / (j * 495.0)
    t = make(ConstMat(), nr=2, dz=np.full(10 * n, lam / n))
    dt = 0.5 * t.mat.rho * t.dz[0] / j
    x = np.concatenate([[0], np.cumsum(t.dz)]) / lam
    st = t.initial()
    exact = float(E.H_l(Tl)) * (np.exp(-x[:-1]) - np.exp(-x[1:])) * n
    st.H = np.tile(exact, (2, 1))
    b = E.e(1.0, 5000.0)
    q = j * (b - E.s)
    e0 = energy(t, st)
    for _ in range(2 * n):
        rec = np.zeros((14, 2))
        rec[[R["K_kg"], R["K_J"], R["L_J"], R["open_m2s"], R["p_mean"]]] = [j * t.A * dt, j * b * t.A * dt, q * t.A * dt, t.A * dt, [1e5] * 2]
        pk = et.Packet(st.t, dt, st.n, np.stack([np.full(2, v) for v in (Tl, 0.1, Tl, rv, h, a, 0.0)]), 0.0, 0.0, 0 * rec, np.zeros(2, int),
                       np.ones(2, bool), st.H, 0.0, None, 0.0)
        st, _ = t.settle(st, rec, pk)
    check("depth", rel(st.d, lam), 1e-9)
    check("energy ledger", float(np.abs(energy(t, st) - e0).max() / (q * t.A * dt * 2 * n).max()), 1e-9)
    check("L1 profile error", float(np.abs(st.H - exact).sum() / (2 * exact.sum())), 0.01)


# ------------------------------------------------------------------------------------- recession, deposit
def test_uniform_state_and_reversing_flux(tgt):
    H0 = float(tgt.eos.H_l(1000.0))
    H, W, liq = np.full(len(tgt.dz), H0), tgt._work(), np.zeros(len(tgt.dz), bool)
    for k in range(400):
        j = 3e4 * np.cos(k)   # changes sign
        old = H.copy()
        et.column(tgt.m, H, old, liq, tgt.dz, DT, j, -j * H0, H0, W)
    check("uniform H carried through reversing flux", rel(H, H0), 1e-9)


def test_deposit_only_packet(tgt):
    m, b = 5e-5, 3.4e6   # kg/m2, native J/kg

    def dep(rec, pk):
        rec[:] = 0
        rec[R["open_m2s"]], rec[R["p_mean"]] = tgt.A * DT, 1e9
        if pk.n < 5:
            rec[R["C_kg"]], rec[R["C_J"]] = m * tgt.A, m * b * tgt.A
        return rec
    st, rows = drive(tgt, 40, 0, change=dep)
    check("deposit: displacement", rel(st.d, -5 * m / tgt.mat.rho), 1e-9)
    check("deposit: stored energy", rel(energy(tgt, st), 5 * m * (b - tgt.eos.s) * tgt.A), 1e-9)
    assert np.all(st.cum["gross_kg_m2"] == 0) and np.allclose(st.cum["deposit_kg_m2"], 5 * m, rtol=1e-12)


def test_translation_of_a_tagged_layer():
    """No conduction: the centroid of a warm layer keeps its depth in the sample while the surface recedes."""
    mat = ConstMat()
    mat.ks, mat.kl = mat.ks * 1e-30, mat.kl * 1e-30
    t = make(mat, nr=2, dz=np.full(400, 10e-9))
    x = t.zface[:-1] + 0.5 * t.dz
    H, W, liq = 1e5 * np.exp(-((x - 2e-6) / 1e-7) ** 2), t._work(), np.zeros(400, bool)
    c0, s0, j, n = (H * x).sum() / H.sum(), H.sum(), 5e4, 2000
    for _ in range(n):
        et.column(t.m, H, H.copy(), liq, t.dz, DT, j, -j * H[0] * 0, 0.0, W)
    d = n * j * DT / mat.rho
    check("tagged layer: centroid + d", abs((H * x).sum() / H.sum() + d - c0) / d, 1e-9)
    check("tagged layer: energy", abs(H.sum() / s0 - 1), 1e-9)


# ------------------------------------------------------------------------------------- cap, veto, release
def hot(t, H0, depth=1e-6):
    """A state of the full target with a uniform hot surface layer."""
    st = t.initial()
    st.H = np.where(t.zface[:-1] < depth, H0, 0.0) * np.ones((24, 1))
    return st


def feedback(t, p, area=1.0, **kw):
    rec = np.zeros((14, 24))
    rec[R["open_m2s"]], rec[R["p_mean"]], rec[R["trans_mean"]] = t.A * DT, p, 1.0
    for k, v in kw.items():
        rec[R[k]] = v
    return et.Feedback(area * t.A, rec)


def at(st):
    st.n = 1
    return st


def test_cap_veto_sealed_and_partial():
    t = make(E=0.0)
    E = t.eos
    Hl = float(E.H_l(E.mat.T_cap))
    st = at(hot(t, 1.01 * Hl))
    pk = t.predict(st, feedback(t, 1.5e8), 0.0, DT)
    assert np.all(pk.branch == 1) and np.all(pk.J_P > 0)
    check("open: T_top at the limit", float(np.abs(pk.H[:, 0] / Hl - 1).max()), 1e-9)
    # sonic cap
    big = t.predict(at(hot(t, 2 * Hl)), feedback(t, 1.5e8), 0.0, DT)
    assert np.all(big.branch == 2) and np.all(big.H[:, 0] > Hl) and np.all(big.Ts == E.mat.T_cap)
    check("sonic cap", rel(big.J_P, big.rho_v * big.a), 1e-15)
    # veto at p_b, not just below it; equality p = p*(Tlim) below p_b is no veto
    Hb = float(E.H_l(E.mat.T_lim_max))
    veto = t.predict(at(hot(t, 1.05 * Hb)), feedback(t, E.p_b), 0.0, DT)
    near = t.predict(at(hot(t, 1.05 * Hb)), feedback(t, E.p_b * (1 - 1e-6)), 0.0, DT)
    coex = t.predict(at(hot(t, 1.05 * Hb)), feedback(t, 2.8e8), 0.0, DT)
    assert np.all(veto.J_P == 0) and np.all(veto.branch == 3) and np.all(veto.prov[[R["K_kg"], R["P_kg"]]] == 0) and np.all(near.J_P > 0) and np.all(coex.J_P > 0)
    check("limit follows the pressure: p*(Tlim) = p", rel([E.psat(x) for x in coex.Tlim], 2.8e8), 1e-9)
    # sealed floor: no exchange at all, the excess stays
    seal = t.predict(st, feedback(t, 1.5e8, 0.0, W_J=1e-12, C_kg=1e-20, C_J=1e-13), 0.0, DT)
    ex = [R[k] for k in et.RECEIPT[:10]]
    assert np.all(seal.J_P == 0) and np.all(seal.prov[ex] == 0) and np.all(seal.branch == 4)
    rec = seal.prov.copy()
    new, row = t.settle(st, rec, seal)
    assert np.all(new.d == 0) and np.all(row["excess_J_m2"] > 0)
    check("sealed: energy kept", rel(energy(t, new), energy(t, st)), 1e-10)
    for k in ("K_kg", "P_kg", "C_kg", "W_J"):
        bad = rec.copy()
        bad[R[k]] = 1e-15
        with pytest.raises(et.E1Error, match="sealed"):
            t.settle(st, bad, seal)
    # partial opening: mass and energy follow the exposed fraction with the energies of the packet
    f = np.linspace(0.05, 1.0, 24)
    part = t.predict(st, feedback(t, 1.5e8, f), 0.0, DT)
    m = part.J_P * f * t.A * DT
    check("partial opening: mass", rel(part.prov[R["P_kg"]], m), 1e-12)
    check("partial opening: energy", rel(part.prov[R["P_J"]], m * (part.h + 0.5 * (part.J_P / part.rho_v) ** 2)), 1e-12)
    # the needed rate per exposed area is higher on a smaller opening, up to the sonic cap
    assert np.all(np.diff(part.J_P) <= 1e-6) and part.J_P[0] > part.J_P[-1]


def test_blocked_excess_is_kept_and_released():
    """Heating against p >= p_b stores the excess without a debit; after the pressure drops it leaves as vapour or conducts away."""
    t = make()

    def heat(rec, pk):
        rec[R["L_J"]] = 80.0 * t.A if pk.n < 500 else 0.0
        return rec
    st, rows = drive(t, 500, 4e8, change=heat)
    E_in = st.cum["L_J"]
    assert np.all(st.cum["P_kg"] == 0) and np.all(st.cum["K_kg"] == 0) and np.all(st.excess > 0) and np.all(rows[-1]["blocked"])
    check("retained energy carries no extra debit", rel(energy(t, st), E_in), 1e-9)
    top = st.excess.copy()
    # path 1: released
    a, ra = drive(t, 400, 1e5, st=st, change=heat)
    assert np.all(a.cum["P_kg"] > 0) and {2, 1} <= {int(r["branch"][0]) for r in ra} and np.all(a.excess <= 1e-6 * top)
    paid = (a.cum["P_J"] + a.cum["K_J"]) - t.eos.s * (a.cum["P_kg"] + a.cum["K_kg"])
    check("release: energy ledger", float(np.abs(energy(t, a) - a.cum["L_J"] + paid).sum() / a.cum["abs_J"].sum()), 1e-10)
    check("release: mass ledger", rel(a.d * t.mat.rho * t.A, a.cum["P_kg"] + a.cum["K_kg"]), 1e-10)
    # path 2: still blocked until conduction has removed the excess, then no phase explosion
    drive.last[R["p_mean"]] = 4e8
    b, _ = drive(t, 4000, 4e8, st=st, change=heat)
    assert np.all(b.excess == 0)
    c, _ = drive(t, 5, 2.02e8, st=b, change=heat)
    assert np.all(c.cum["P_kg"] == 0)
    check("cooled away: energy ledger", rel(energy(t, c), c.cum["L_J"] - c.cum["K_J"] + t.eos.s * c.cum["K_kg"]), 1e-9)


def test_simultaneous_channels_lag_and_records():
    """The gas takes half of the PE offer (half the exposure), more Knight mass, and condenses at the same time; ledgers, overdraw and lag check."""
    t = make(E=0.0)
    Hl = float(t.eos.H_l(t.mat.T_cap))
    st = at(hot(t, 1.01 * Hl))
    pk = t.predict(st, feedback(t, 1.5e8), 0.0, DT)
    same, _ = t.settle(st, pk.prov, pk)
    check("lag check with the offer taken", float(same.cum["lag_J"].sum() / same.cum["P_J"].sum()), 1e-9)
    assert np.all(same.cum["overdraw_J"] == 0)

    def mod(sP, sK, W=-2.0):
        r = pk.prov.copy()
        r[3:6] *= sP
        r[R["open_m2s"]] *= sP   # the offer stands per exposed area: less is taken only where less is exposed
        r[0:3] *= sK
        r[6], r[7] = 1e-5 * t.A, 30.0 * t.A
        r[R["W_J"]] = W * t.A
        return r
    half, row = t.settle(st, mod(0.5, 1.1), pk)
    s = t.eos.s
    r = mod(0.5, 1.1)
    into = r[10] + r[9] - (r[1] - s * r[0]) - (r[4] - s * r[3]) + r[7] - s * r[6]
    check("three channels: energy", rel(energy(t, half) - energy(t, st), into), 1e-9)
    check("three channels: mass", rel(half.d * t.mat.rho * t.A, r[0] + r[3] - r[6]), 1e-9)
    assert np.all(half.excess > 0) and np.all(half.cum["excess_unsat_J"] > 0) and np.all(half.cum["lag_J"] > 0)
    over, _ = t.settle(st, mod(1.0, 1.0, -100.0), pk)
    assert np.all(over.cum["overdraw_J"] > 0)
    f = t.finish(half)
    assert "lag_defect" in f["failed"]   # a failed lag check fails the member


def test_final_interval_and_clock(tgt):
    """Only the last interval exchanges anything: it is settled like all others; order and duplicates are refused."""
    st, _ = drive(tgt, 3, 1e5, 0.0, change=lambda rec, pk: np.where(np.arange(14)[:, None] >= R["open_m2s"], rec, 0.0))
    base = energy(tgt, st)
    pk = tgt.predict(st, et.Feedback(tgt.A, np.where(np.arange(14)[:, None] >= 11, drive.last, 0.0)), st.t, DT)
    rec = pk.prov.copy()
    rec[[0, 1, 9]] = np.array([5e-5, 5e-5 * 2e6, 500.0])[:, None] * tgt.A
    new, _ = tgt.settle(st, rec, pk)
    f = tgt.finish(new)
    check("final interval: energy", rel(energy(tgt, new) - base, rec[10] + rec[9] - rec[1] + tgt.eos.s * rec[0]), 1e-9)
    check("settlement tail", f["checks"]["settlement_tail"][0], 1e-10)
    with pytest.raises(E1 := et.E1Error, match="different intervals"):
        tgt.settle(new, rec, pk)
    with pytest.raises(E1, match="from a state"):
        tgt.predict(new, et.Feedback(tgt.A, rec), new.t + DT, DT)
    with pytest.raises(E1, match="missing"):
        tgt.predict(new, et.Feedback(tgt.A), new.t, DT)


def test_refused_receipts(tgt, run):
    old, rec, pk, _ = next(k for k in run[0] if k[2].branch[0] == 1)
    for match, k, f in (("negative", "K_kg", -1), ("differs from the offer", "P_kg", 1.001), ("differs from the offer", "P_kg", 0.999),
                        ("phase-explosion kinetic", "P_kin_J", 0.5), ("pressure", "p_mean", 0.0), ("phase-explosion energy", "P_J", 1.0001), ("wrong shape", "L_J", np.nan),
                        ("area-time", "open_m2s", 1.01), ("kinetic", "K_kin_J", 1e6), ("transmission", "trans_mean", 3.0)):
        bad = rec.copy()
        bad[R[k]] *= f
        with pytest.raises(et.E1Error, match=match):
            tgt.settle(old, bad, pk)
    for fb in (et.Feedback(tgt.A[:5], rec), et.Feedback(tgt.A, rec[:, :5]), et.Feedback(tgt.A, np.where(np.arange(14)[:, None] == R["p_mean"], 0.0, rec))):
        with pytest.raises(et.E1Error, match="exposed area|feedback"):
            tgt.predict(old, fb, old.t, DT)
    with pytest.raises(et.E1Error, match="recession"):
        big = rec.copy()
        big[0:3] += np.array([1.0, 2e6, 0.0])[:, None] * tgt.A
        big[10] += 1e7 * tgt.A
        tgt.settle(old, big, pk)


def test_condensation_switch_without_solution_is_refused():
    """Predicted condensate heats the surface above the temperature where evaporation starts, without it the surface stays below."""
    t = make(E=0.0)
    st = at(hot(t, float(t.eos.H_l(5000.0))))
    fb = feedback(t, t.eos.psat(5002.0), C_kg=1e-3 * t.A, C_J=1e-3 * 9e6 * t.A)
    with pytest.raises(et.E1Error, match="exclude each other"):
        t.predict(st, fb, 0.0, DT)
    Tl = 7300.0
    st = at(hot(t, float(t.eos.H_l(Tl - 1.0))))
    fb = feedback(t, t.eos.psat(Tl), C_kg=1e-3 * t.A, C_J=1e-3 * 9e6 * t.A)
    with pytest.raises(et.E1Error, match="condensation switch"):
        t.predict(st, fb, 0.0, DT)


def test_limits_are_kernel_arguments(monkeypatch):
    """No disk cache, no module limit inside a compiled function; a limit changed from outside does not outlive its target."""
    kernels = [f for mod in (ee, et) for f in vars(mod).values() if hasattr(f, "py_func")]
    assert len(kernels) > 15
    for f in kernels:
        assert type(f._cache).__name__ == "NullCache" and not {"TOL", "LIMIT"} & set(f.py_func.__code__.co_names)
    t = make(E=0.0)
    st = at(hot(t, float(t.eos.H_l(5000.0))))
    fb = feedback(t, t.eos.psat(5002.0), C_kg=1e-3 * t.A, C_J=1e-3 * 9e6 * t.A)
    monkeypatch.setattr(et, "LIMIT", 1.0)
    make(E=0.0).predict(st, fb, 0.0, DT)   # accepts the missing root
    monkeypatch.undo()
    with pytest.raises(et.E1Error, match="exclude each other"):
        make(E=0.0).predict(st, fb, 0.0, DT)


def test_time_per_interval(tgt, run):
    keep = run[0]
    pick = keep[1::20]
    tgt.settle(keep[1][0], keep[1][1], tgt.predict(keep[1][0], et.Feedback(tgt.A, keep[0][1]), keep[1][0].t, DT))   # compiled
    t0 = time.perf_counter()
    for n in range(1, len(keep), 20):
        old, rec, _, _ = keep[n]
        pk = tgt.predict(old, et.Feedback(tgt.A, keep[n - 1][1]), old.t, DT)
        tgt.settle(old, rec, pk)
    check("seconds per interval, 24 rings, predict + settle", (time.perf_counter() - t0) / len(pick), 0.2)
