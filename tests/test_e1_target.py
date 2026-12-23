"""E1 target side: the tests of section 4 of the E1 specification with their registered limits. Each check prints value and limit
(pytest -s). Table: tests/data/e1_eos_Y1.bin, an excerpt of a table rebuilt with the repository's EOS (not the archived eos.bin,
whose check is scripts/e1_points.py --check)."""
import ctypes
import json
import shutil
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim import params as P  # noqa: E402
from lipsim.target import e1_eos as ee  # noqa: E402
from lipsim.target import e1_target as et  # noqa: E402
from lipsim.target import e1_wire as ew  # noqa: E402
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
    check("H -> T inversion", rel(tgt.T_of(H), T), 1e-9)
    for h in (tgt.h_sol, tgt.h_sol + 0.5 * E.mat.Lm):
        assert tgt.T_of([h])[0] == E.mat.Tm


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

    kT = np.unique(np.concatenate([[E.T0], mat.Tks, mat.Tkl, [mat.Tm, 1e5]]))
    kT = kT[kT >= E.T0]

    def K(T):   # integral of k from T0, straight from the tables
        e = np.append(kT[kT < T], T)
        mid, w = 0.5 * (e[1:] + e[:-1]), np.diff(e)
        return float(np.sum(w * np.where(mid < mat.Tm, np.interp(mid, mat.Tks, mat.ks), np.interp(mid, mat.Tkl, mat.kl))))

    def trial(Ts, JP, Hf):
        k = E.knight(Ts, q["p_mean"])
        evap = q["p_mean"] < E.psat(Ts)
        JK, bK = (k["J"], k["b"]) if evap else (0.0, 0.0)
        c = JP == 0 and not evap
        F0 = float(mat.absorptance(Ts)) * qI + qW - JK * (bK - E.s) - JP * (h + 0.5 * (JP / rv) ** 2 - E.s) + c * BC
        j = JK + JP - c * jC
        H = col(j, F0)
        return K(np.interp(Hf, E.hg, E.Tg)) - K(np.interp(H[0], E.hg, E.Tg)) - 0.5 * dx[0] * (j * Hf + F0)

    def up(Hf):
        return trial(min(np.interp(Hf, E.hg, E.Tg), Tlim), 0.0, Hf)
    H0, hi = st.Hf[i], None
    f0 = up(H0) if H0 < Hlim else 1.0
    knots = sorted({float(E.H_l(x)) for x in mat.Tr if E.T0 < x < Tlim} | {t.h_sol, t.h_sol + mat.Lm, 0.0, Hlim})
    if f0 != 0:   # nearest solution seen from the saved trace, J_P = 0
        way = [x for x in knots if x > H0] if f0 < 0 else [x for x in knots[::-1] if x < min(H0, Hlim)]
        lo = min(H0, Hlim)
        if f0 > 0 and H0 >= Hlim and up(Hlim) < 0:
            way = []
        for x in way:
            if (up(x) >= 0) == (f0 < 0):
                H0 = hi = brentq(up, lo, x, xtol=1e-9, rtol=1e-15)
                break
            lo = x
    if f0 == 0 or hi is not None:
        up(H0)
        return min(np.interp(H0, E.hg, E.Tg), Tlim), 0.0, warm[0], H0
    J = 0.0
    if q["p_mean"] < E.p_b * (1 - 1e-12):
        J = rv * a
        if trial(Tlim, J, Hlim) > 0:
            J = brentq(lambda x: trial(Tlim, x, Hlim), 1e-300, J, xtol=1e-9, rtol=1e-14)
            trial(Tlim, J, Hlim)
            return Tlim, J, warm[0], Hlim
    H0 = brentq(lambda x: trial(Tlim, J, x), Hlim, 1e8, xtol=1e-9, rtol=1e-15)
    return Tlim, J, warm[0], H0


def test_kernel_against_plain_python(tgt, run):
    keep, rows, _ = run
    want = {k: [] for k in range(4)}   # some intervals and rings of every branch
    for n in range(1, len(keep), 7):
        for i in range(24):
            b = int(keep[n][2].branch[i])
            want[b].append((n, i))
    pick = [(n, i) for v in want.values() for n, i in v[:: max(len(v) // 9, 1)][:9]]
    pick += [(n, i) for i in (0, 4, 9) for n in range(1, len(keep)) if (keep[n][0].H[i, 0] < tgt.h_sol) != (keep[n][2].H[i, 0] < tgt.h_sol)][:6]  # melting, condensate on
    pick += [(n, i) for i in (0, 4, 7) for n in range(1, len(keep)) if keep[n][2].evals[i, 0] > 1][::3]   # several solutions, one continuation
    eT = eJ = eH = eF = 0.0
    for n, i in pick:
        old, _, pk, _ = keep[n]
        Ts, JP, H, Hf = reference(tgt, old, keep[n - 1][1], float(pk.Tlim[i]), i)
        eT, eH = max(eT, abs(Ts / pk.Ts[i] - 1)), max(eH, float(np.abs(H - pk.H[i]).max() / H.max()))
        eF = max(eF, abs(Hf / pk.Hf[i] - 1))
        eJ = max(eJ, abs(JP - pk.J_P[i]) / (pk.rho_v[i] * pk.a[i]))
    print(f"\n  branches {[len(v) for v in want.values()]}, compared {len(pick)}", end="")
    assert all(want[b] for b in range(4)) and any(keep[n][2].prov[R["C_kg"], i] > 0 for n, i in pick)
    check("kernel against plain Python, Ts", eT, 1e-9)
    check("kernel against plain Python, J_P / capacity", eJ, 1e-9)
    check("kernel against plain Python, H", eH, 1e-9)
    check("kernel against plain Python, trace", eF, 1e-9)


def test_residuals_roots_and_ledger(tgt, run):
    keep, rows, st = run
    check("largest local FV residual, predictor and settlement", st.peak["fv"], 1e-9)
    check("largest surface residual, predictor and settlement", st.peak["face"], 1e-9)
    root = 0.0
    for old, rec, pk, new in keep:
        on = pk.branch == 1
        if on.any():
            Hl = tgt.eos.H_l(pk.Tlim)
            root = max(root, float((np.abs(pk.Hf - Hl) / Hl)[on].max()))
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
    check("settled with the offer against the predictor, trace", rel(a.Hf, pk.Hf), 1e-9)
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
            r = et.Ring(0.0, 1.0, 0.0, 0.0, et.NONE, Tlim, rv, h, a, Hs, False, 0.0, q, True)
            # Hdeep = 0 in the PE solve: use Hinf = 0 here
            J = et.solve_ring(m, E.tab, E.sat, E.s, r, H, old, liq, dx, dt, Hs, et.first_cell_gain(m, dx, dt), W, et.E1Target._pieces(r.S))[2]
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
    print(f"\n  {name}: L1 profile errors {e[:, 0]}, depth/mass errors {e[:, 1]}, order {order:.3f}", end="")
    check(f"{name}: energy ledger", e[:, 2].max(), 1e-9)
    check(f"{name}: 0.9 - observed order", 0.9 - order, 1e-12)
    check(f"{name}: L1 profile error, finest", e[2, 0], 0.01)
    if pe:
        check(f"{name}: integrated mass, finest", e[2, 1], 0.01)
    else:
        check(f"{name}: depth", e[:, 1].max(), 1e-9)


def through(n):
    """PE branch through predict and settle: absorbed light alone drives it, Knight and deposition are off at p = p*(Tlim)."""
    t0 = make(ConstMat(), nr=2)
    E, Tl = t0.eos, t0.mat.T_cap
    rv, h, a = E.pe_state(Tl)
    j = 0.3 * rv * a
    lam, b = 200.0 / (j * 495.0), h + 0.5 * (j / rv) ** 2 - E.s
    t = make(ConstMat(), nr=2, dz=np.full(10 * n, lam / n))
    dt = 0.5 * t.mat.rho * t.dz[0] / j
    x = np.concatenate([[0], np.cumsum(t.dz)]) / lam
    Hs = float(E.H_l(Tl))
    exact = Hs * (np.exp(-x[:-1]) - np.exp(-x[1:])) * n
    st = t.initial()
    st.H, st.Hf, st.n, st.t = np.tile(exact, (2, 1)), np.full(2, Hs), 1, 0.0
    q = j * b
    t.pulse_mean = lambda *_: np.full(2, q / float(t.mat.absorptance(Tl)))
    e0, last = energy(t, st), np.zeros((14, 2))
    last[[R["open_m2s"], R["p_mean"], R["trans_mean"]]] = [t.A * dt, [E.psat(Tl)] * 2, [1.0] * 2]
    for _ in range(2 * n):
        pk = t.predict(st, et.Feedback(t.A, last), st.t, dt)
        assert np.all(pk.branch == 1) and np.all(pk.prov[[R["K_kg"], R["C_kg"]]] == 0) and np.allclose(pk.Tlim, Tl, rtol=1e-12)
        last = pk.prov.copy()
        st, _ = t.settle(st, last, pk)
    paid = st.cum["P_J"] - E.s * st.cum["P_kg"]
    led = np.abs(energy(t, st) - e0 + paid - st.cum["L_J"]).max() / st.cum["L_J"].max()
    return np.abs(st.H - exact).sum() / (2 * exact.sum()), rel(st.cum["P_kg"], j * t.A * dt * 2 * n), led, rel(st.cum["L_J"], q * t.A * dt * 2 * n)


def test_steady_ablation_with_solved_rate_through_the_interface():
    e = np.array([through(n) for n in (16, 32, 64)])
    order = np.log2(e[1, 0] / e[2, 0])
    print(f"\n  through predict and settle: L1 {e[:, 0]}, mass {e[:, 1]}, order {order:.3f}", end="")
    check("forcing as prescribed", e[:, 3].max(), 1e-9)
    check("energy ledger", e[:, 2].max(), 1e-9)
    check("0.9 - observed order", 0.9 - order, 1e-12)
    check("L1 profile error, finest", e[2, 0], 0.01)
    check("integrated mass, finest", e[2, 1], 0.01)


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
                       np.ones(2, bool), st.H, st.Hf, 0.0, 0.0, None, 0.0, (np.full((1, 2), t.mat.p0), np.ones((1, 2))), np.zeros((3, 2)), np.zeros((len(et.ROOT), 2)), [])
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
    st.Hf = st.H[:, 0].copy()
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
    check("open: surface at the limit", float(np.abs(pk.Hf / Hl - 1).max()), 1e-9)
    # sonic cap
    big = t.predict(at(hot(t, 2 * Hl)), feedback(t, 1.5e8), 0.0, DT)
    assert np.all(big.branch == 2) and np.all(big.Hf > Hl) and np.all(big.Ts == E.mat.T_cap)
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
    assert np.all(same.cum["overdraw_m2s"] == 0)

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
    assert np.all(half.excess > 0) and np.all(half.cum["unsat_m2s"] > 0) and np.all(half.cum["lag_J"] > 0)
    over, _ = t.settle(st, mod(1.0, 1.0, -100.0), pk)
    assert np.all(over.cum["overdraw_m2s"] > 0)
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
    with pytest.raises(et.E1Error, match="exclude each other"):
        t.predict(st, fb, 0.0, DT)


# ------------------------------------------------------------------------------------- surface trace and branch guards
def test_column_solver_on_hard_states(tgt):
    """Random melting profiles, both signs of the mass flux up to 0.9 cell per step, any start: converged, or an error with more than
    5000 K between two cells, where the slope of k makes the equations lose their monotony."""
    rng, worst, its, far = np.random.default_rng(3), 0.0, [], []
    for k in range(3000):
        dz = np.repeat(tgt.dz / 2, 2) if k % 2 else tgt.dz
        x = np.cumsum(dz) - dz
        Hold = float(tgt.eos.H_l(rng.uniform(1300, 6000))) * np.exp(-x / 10 ** rng.uniform(-7, -5))
        if k % 3 == 0:
            Hold = np.clip(Hold + rng.normal(0, 3e4, len(x)), 0, None)     # rough
        dt = DT * 10 ** rng.uniform(-1, 1)
        j = rng.uniform(-0.9, 0.9) * tgt.mat.rho * dz[0] / dt
        F0 = rng.uniform(-1, 1) * 10 ** rng.uniform(9, 13) - j * Hold[0]
        W = np.zeros((11, len(dz) + 1))
        start = Hold.copy() if k % 4 else rng.uniform(0, 3e6, len(x))
        H = start.copy()
        try:
            its.append(et.column(tgt.m, H, Hold, Hold >= tgt.h_sol, dz, dt, j, F0, 0.0, W))
        except ValueError:
            far.append(np.abs(np.diff(W[0, :len(dz)])).max())
            continue
        if H.min() >= 0:
            worst = max(worst, et.fv_residual(tgt.m, H, Hold, Hold >= tgt.h_sol, dz, dt, j, F0, 0.0, W))
    print(f"\n  iterations: mean {np.mean(its):.1f}, max {max(its)}; not converged {len(far)} of 3000, jumps from {min(far, default=0):.0f} K", end="")
    assert min(far, default=9e9) > 5000 and len(far) < 30
    check("largest cell residual", worst, 1e-9)


def test_first_cell_at_zero_enthalpy(tgt):
    """Trial states of the search that take a cold column just to T0: a relative accuracy of the near-zero cell itself does not exist."""
    rng, n, worst = np.random.default_rng(5), 0, 0.0
    for k in range(60):
        Hold = float(tgt.eos.H_l(rng.uniform(300, 1200))) * np.exp(-tgt.zface[:-1] / 10 ** rng.uniform(-7, -5))
        dt, liq, W = DT * [1, 0.5, 0.25][k % 3], Hold >= tgt.h_sol, tgt._work()
        j = rng.uniform(0, 0.5) * tgt.mat.rho * tgt.dz[0] / dt

        def first(F0):
            H = Hold.copy()
            et.column(tgt.m, H, Hold, liq, tgt.dz, dt, j, F0, 0.0, W)
            return H
        F = brentq(lambda x: first(x)[0], -1e15, 1e13, xtol=1e-3, rtol=1e-15)
        for e in (0.0, 1e-13, -1e-13, 1e-10, -1e-10, 1e-7, -1e-7, 1e-3):
            H = first(F * (1 + e))
            worst, n = max(worst, et.fv_residual(tgt.m, H, Hold, liq, tgt.dz, dt, j, F * (1 + e), 0.0, W)), n + 1
    check(f"largest cell residual of {n} states", worst, 1e-9)


def test_face_closure(tgt):
    """Half-cell conduction alone: profiles whose surface value is known, both signs, melting inside the half cell, plateau."""
    m, E, dl = tgt.m, tgt.eos, 1e-6
    ks = lambda T: np.interp(T, tgt.mat.Tks, tgt.mat.ks)   # noqa: E731
    con = make(ConstMat())
    for q in (3e7, -3e7):   # linear profile, k = 200: T_f = T_1 + q dl / k
        Hf = et.face(con.m, float(con.eos.H_l(1000.0)), 0.0, q, dl)
        check("constant k, linear profile", rel(np.interp(Hf, con.eos.hg, con.eos.Tg), 1000.0 + q * dl / 200.0), 1e-12)
    Tm, T1, Tf = tgt.mat.Tm, 1250.0, 1700.0   # solid and liquid in series
    z = np.linspace(T1, 1357.0, 100001)
    solid = np.trapezoid(ks(z), z) + 330.0 * (Tm - 1357.0)
    kl = lambda T: np.interp(T, tgt.mat.Tkl, tgt.mat.kl)   # noqa: E731
    q = (solid + 0.5 * (kl(Tm) + kl(Tf)) * (Tf - Tm)) / dl
    check("series profile through the melting point", rel(np.interp(et.face(m, float(E.H_l(T1)), 0.0, q, dl), E.hg, E.Tg), Tf), 1e-9)
    check("the same with the opposite sign", rel(np.interp(et.face(m, float(E.H_l(Tf)), 0.0, -q, dl), E.hg, E.Tg), T1), 1e-9)
    # plateau: a deposit fixes the molten fraction of the trace; without mass flux it is a label taken from the cell
    hs, Lm, H1 = tgt.h_sol, tgt.mat.Lm, float(E.H_l(1300.0))
    q0 = et._kint(m, 1300.0 - E.T0, Tm - E.T0) / dl
    for fr in (0.0, 0.25, 1.0):
        check("plateau with deposit", rel(et.face(m, H1, -10.0, q0 + 10.0 * (hs + fr * Lm), dl), hs + fr * Lm), 1e-9)
    H1 = hs + 0.3 * Lm
    assert et.face(m, H1, 0.0, 0.0, dl) == H1 and et.face(m, hs, 0.0, 0.0, dl) == hs
    with pytest.raises(ValueError, match="three surface traces"):
        et.face(m, float(E.H_l(1300.0)), 10.0, q0 - 10.0 * (hs + 0.5 * Lm), dl)
    for j in (30.0, -30.0):   # uniform state carried through the surface
        for H0 in (2e5, hs + 0.4 * Lm if j < 0 else 3e5, 2e6):
            check("uniform advection: trace = cell", rel(et.face(m, H0, j, -j * H0, dl), H0), 1e-9)
    with pytest.raises(ValueError, match="below T0"):
        et.face(m, 1e3, 0.0, -1e10, dl)
    with pytest.raises(ValueError, match="not unique"):
        et.face(m, 1e6, 1e6, 0.0, 1e-6)


def ring(t, **kw):
    """Inputs of a ring for the kernel: a limit from the pressure unless given. src: rows weight, pressure, condensate, its energy;
    otherwise one source at p with jC and BC."""
    jC, BC, src = kw.pop("jC", 0.0), kw.pop("BC", 0.0), kw.pop("src", None)
    p = kw.pop("p", 1e5)
    Tl = kw.pop("Tlim", float(t.eos.Tlim(p)))
    rv, h, a = t.eos.pe_state(Tl)
    d = dict(qI=0.0, f=1.0, p=p, qW=0.0, S=None, Tlim=Tl, rv=rv, h=h, a=a, Hl=float(t.eos.H_l(Tl)), blocked=p >= t.eos.p_b, j0=0.0, F0=0.0, fixed=False)
    d.update(kw)
    if src is None:
        src = [] if d["fixed"] else [(d["f"], p, jC, BC)]
    d["S"] = np.array(sorted([(*map(float, x), 0.0) for x in src], key=lambda x: x[1])).reshape(-1, 5)
    return et.Ring(**d)


def solve(t, r, Hold, Hfold=0.0, record=None):
    """record: gets the record of the search, also of a failed one."""
    H, W, B, why = Hold.copy(), t._work(), t._pieces(r.S), None
    try:
        return (*et.solve_ring(t.m, t.eos.tab, t.eos.sat, t.eos.s, r, H, Hold, Hold >= t.h_sol, t.dz, DT, Hfold, t._gain(DT), W, B), H)
    except ValueError as e:
        why = str(e)
        raise
    finally:
        if record is not None:
            record.update(json.loads(json.dumps(t.branches(0, 0, "packet", r.S, W, B, Hfold, why))))


def oracle(t, r, Hold, n=1500):
    """All sign changes of the residual along the path by brute force: (kind, number of sources that evaporate, unknown). Jumps are none."""
    H, W, liq, thl, cap = Hold.copy(), t._work(), Hold >= t.h_sol, r.Tlim - t.eos.T0, r.rv * r.a

    def f(kind, on, x, up=True):
        W[10, 0] = 0
        return et._res(t.m, t.eos.tab, t.eos.sat, t.eos.s, r, H, Hold, liq, t.dz, DT, W, kind, on, x, up)
    out, thm, ps = [], t.mat.Tm - t.eos.T0, r.S[:, 1]
    count = lambda th: int((ps < t.eos.psat(t.eos.T0 + th)).sum())   # noqa: E731
    if not r.fixed:
        starts = [1 / (1 / t.eos.sat.Tb - t.eos.sat.R / t.eos.sat.Lv * np.log(x / t.eos.sat.p0)) - t.eos.T0 for x in ps]
        knots = np.unique(np.concatenate([np.linspace(0, thl, n), np.linspace(1356.9, 1357.1, 101) - t.eos.T0, [thm],
                                          [x + e for x in starts for e in (-1e-7, 1e-7) if 0 < x + e < thl]]))
        evap = np.array([count(x) for x in knots])
        for on in sorted(set(evap)):
            prev = None
            for y in knots[evap == on]:
                for up in (False, True) if y == thm else (True,):
                    v = f(et.TF, on, y, up)
                    if prev is not None and prev[1] * v < 0:
                        out.append((et.MELT if y == thm and up else et.TF, on, 0.5 * (prev[0] + y)))
                    prev = (y, v)
    if r.f > 0 and not r.blocked:
        x = np.linspace(0, cap, 300)
        v = [f(et.JP_, len(ps), y) for y in x]
        out += [(et.JP_, len(ps), 0.5 * (x[i] + x[i + 1])) for i in range(len(x) - 1) if v[i] * v[i + 1] < 0]
        if v[-1] < 0:
            out.append((et.HOT, len(ps), cap))
    elif f(et.JP_, count(thl), 0.0) < 0:
        out.append((et.HOT, count(thl), 0.0))
    return out


def profile(t, rng):
    """Random saved cell means: diffusive, uniform, or superheated below the surface."""
    x = t.zface[:-1]
    H = float(t.eos.H_l(rng.choice([400.0, 1340.0, 1356.0, 1358.5, 3000.0, 7000.0, 9000.0]))) * np.exp(-x / 10 ** rng.uniform(-7, -5.5))
    return H + (10 ** rng.uniform(5.5, 7.3) * np.exp(-((x - 1e-7) / 1e-7) ** 2) if rng.random() < 0.25 else 0.0)


def test_random_rings_against_brute_force(tgt):
    """The number of solutions, the condensation switch and the solution taken, for inputs far beyond the runs."""
    rng, seen, taken = np.random.default_rng(1), {}, 0
    for k in range(600):
        Hold = profile(tgt, rng)
        p = 10 ** rng.uniform(4.5, 8.75)
        jC = 10 ** rng.uniform(-1, 3) if rng.random() < 0.4 else 0.0
        if k % 4 == 1:      # close to melting under light
            Hold, p, jC = float(tgt.eos.H_l(rng.uniform(1000, 1360))) * np.exp(-tgt.zface[:-1] / 1e-6), 1e5, jC if rng.random() < 0.2 else 0.0
        elif k % 4 == 2:    # evaporation starts near the present temperature, strong condensate
            p, jC = min(max(tgt.eos.psat(float(tgt.T_of(Hold[:1])[0]) + rng.uniform(-300, 100)), 3e4), 5.6e8), 10 ** rng.uniform(4, 6)
        fixed = rng.random() < 0.2
        r = ring(tgt, p=p, qI=0.0 if rng.random() < 0.1 else 10 ** rng.uniform(12, 14) if k % 4 == 1 else 10 ** rng.uniform(10, 14), qW=rng.uniform(-1, 1) * 10 ** rng.uniform(8, 12.5), jC=0.0 if fixed else jC,
                 BC=0.0 if fixed else jC * rng.uniform(0 if k % 8 == 2 else 5.5e6, 9e6), f=rng.choice([1.0, 0.3]), fixed=bool(fixed), F0=rng.uniform(-1, 5) * 1e12 if fixed else 0.0)
        if k >= 400 and not fixed:     # several columns and segments: a spread of pressures, some with condensate
            w = rng.dirichlet(np.ones(rng.integers(2, 9))) * r.f
            q = np.minimum(p * np.exp(rng.normal(0, rng.choice([1e-3, 0.3]), len(w))), 5.8e8)
            c = np.where(rng.random(len(w)) < 0.4, jC * w, 0.0)
            r = r._replace(S=ring(tgt, src=zip(w, q, c, c * rng.uniform(5.5e6, 9e6))).S)
        want = oracle(tgt, r, Hold)
        d = {}
        try:
            Tf, Hf, J, on, br, n, H = solve(tgt, r, Hold, Hold[0], d)
        except ValueError as e:
            what = str(e)
            assert d["failure"] == what
            sides = {int((r.S[:w[1], 2] > 0).sum()) for w in want}
            assert ("exclude each other" in what and not want) or ("below T0" in what and not want) or ("both sides" in what and len(sides) > 1) \
                or ("no unique continuation" in what and len(want) > 1) or "unresolved" in what or "three surface traces" in what, (what, want, r)
            seen[what[4:30]] = seen.get(what[4:30], 0) + 1
            continue
        if r.fixed:
            want = [w for w in want if w[2] > 0]
            assert len(want) == (J > 0) and (not want or abs(J - want[0][2]) <= r.rv * r.a / 299 or J == want[0][2]), (J, want, r)
        else:
            assert n == len(want) == d["roots"] == sum(d["holds_root"]), (n, want, r)
            taken_root(d)
            x = J if br in (1, 2) else Hf if Hf > r.Hl else Tf - tgt.eos.T0
            assert min(abs(x - w[2]) / (r.rv * r.a if w[0] in (2, 3) and J > 0 else r.Tlim) for w in want) < 5e-3 or br == 3 or Tf == tgt.mat.Tm, (x, want, r)
        taken += 1
        seen[n] = seen.get(n, 0) + 1
    print("\n ", seen, end="")
    assert taken > 250 and seen.get(3, 0) > 5 and any('no surface' in str(x) for x in seen)   # both sides at once: next but one test


def taken_root(d):
    """What 1224-A asks of the root taken, from the record alone; returns its piece."""
    i = d["taken"]
    assert d["holds_root"][i] and d["direction"][i] == 1 and d["r_lo"][i] <= 0 <= d["r_hi"][i] and d["failure"] is None
    assert d["kind"][i] == "fixed rate" or d["lo"][i] <= d["x"] <= d["hi"][i]
    if d["roots"] > 1:      # from the saved trace: rising and between the same switches all the way
        a, b = sorted((i, d["saved_piece"]))
        assert all(x == 1 for x in d["direction"][a:b + 1]) and len({*d["switched"][a:b + 1], *d["switched_end"][a:b + 1]}) == 1
        assert sum(d["holds_root"][a:b + 1]) == 1
    return i


# --- the cases named by 1224-A, section 3, each with its record
def warm(t):
    return float(t.eos.H_l(1300.0)) * np.exp(-t.zface[:-1] / 1e-6)


def test_unrelated_disconnected_roots_are_accepted(tgt):
    """A solid and a liquid root of one heating step and the falling one between them: each saved trace has one rising continuation."""
    Hold, r, cold, hot_ = warm(tgt), ring(tgt, qI=1e13), {}, {}
    a, b = solve(tgt, r, Hold, Hold[0], cold), solve(tgt, r, Hold, float(tgt.eos.H_l(2000.0)), hot_)
    assert a[0] < 1357.0 and b[0] > tgt.mat.Tm and cold["roots"] == hot_["roots"] == 3 == len(oracle(tgt, r, Hold))
    i, k = taken_root(cold), taken_root(hot_)
    n = [q for q, x in enumerate(cold["holds_root"]) if x]
    assert [i, k] == [n[0], n[2]] and cold["direction"][n[1]] == -1 and cold["r_saved"] < 0 < hot_["r_saved"]
    assert {x: cold[x] for x in ("lo", "hi", "r_lo", "r_hi")} == {x: hot_[x] for x in ("lo", "hi", "r_lo", "r_hi")}    # the search does not depend on the choice


def test_multiple_continuations_are_refused(tgt):
    """The saved trace on the falling stretch between the two rising roots: both are reached from it."""
    d = {}
    with pytest.raises(ValueError, match="no unique continuation"):
        solve(tgt, ring(tgt, qI=1e13), warm(tgt), float(tgt.eos.H_l(1357.005)), d)
    assert d["roots"] == 3 and d["taken"] is None and d["direction"][d["saved_piece"]] == -1 and "no unique continuation" in d["failure"]


def test_hidden_turn_is_refused(tgt):
    """Light so weak that the residual has a smooth minimum inside the 0.01 K; wall heat moves it through zero (3 roots to 1). Where the two
    roots can no longer be separated the search says so; next to that it counts right."""
    Hold, q, d = warm(tgt), 1.6803e9, {}

    def n(W):
        solve(tgt, ring(tgt, qI=q, qW=W), Hold, Hold[0], d)
        return d["roots"]
    edge = brentq(lambda W: et._res(tgt.m, tgt.eos.tab, tgt.eos.sat, tgt.eos.s, ring(tgt, qI=q, qW=W), Hold.copy(), Hold, Hold >= tgt.h_sol, tgt.dz, DT, tgt._work(),
                                    et.TF, 0, 1357.0 - tgt.eos.T0, True), 1e11, 1e12, xtol=1.0, rtol=1e-15)    # the solid root at the start of the stretch
    lo, hi = edge - 4e4, edge - 1e6
    assert n(lo) == 3 and n(hi) == 1
    with pytest.raises(ValueError, match="turning point"):
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if n(mid) == 3 else (lo, mid)
    assert d["taken"] is None and "turning point" in d["failure"] and d["direction"][-1] is None and 0 < d["hi"][-1] - d["lo"][-1] < 1e-8
    assert abs(d["r_lo"][-1]) < 1e-9 * abs(d["r_lo"][0])


def test_roots_across_a_switch_are_refused(tgt):
    """Three ways: the continuation passes a condensation switch, roots on both sides of one, a change of sign only by the jump."""
    d, Hold = {}, warm(tgt)
    r = ring(tgt, qI=1e13, p=1e5, jC=1.0, BC=8e6)       # evaporation starts far above the three roots
    solve(tgt, r, Hold, float(tgt.eos.H_l(1500.0)), d)
    assert d["roots"] == 3 and d["switched"][taken_root(d)] == 0
    with pytest.raises(ValueError, match="no unique continuation"):
        solve(tgt, r, Hold, float(tgt.eos.H_l(5000.0)), d)
    n = [i for i, x in enumerate(d["holds_root"]) if x]
    assert len(n) == 3 and d["switched_end"][d["saved_piece"]] == 1 and all(d["switched"][i] == 0 for i in n) and d["r_saved"] > 0
    Hold = float(tgt.eos.H_l(5000.0)) * np.exp(-tgt.zface[:-1] / 1e-6)
    base = solve(tgt, ring(tgt, p=3e8), Hold, Hold[0])[0]
    r = lambda p, BC: ring(tgt, p=p, jC=1e5, BC=BC, Tlim=float(tgt.eos.Tlim(tgt.eos.psat(base))))   # noqa: E731
    with pytest.raises(ValueError, match="both sides"):
        solve(tgt, r(tgt.eos.psat(base - 0.5), 0.0), Hold, Hold[0], d)
    assert {d["switched"][i] for i, x in enumerate(d["holds_root"]) if x} == {0, 1} and d["taken"] is None
    with pytest.raises(ValueError, match="exclude each other"):
        solve(tgt, r(tgt.eos.psat(base + 1.0), 1e5 * 9e6), Hold, Hold[0], d)
    assert d["roots"] == 0 and d["r_lo"][0] < 0 < d["r_hi"][-1] and d["taken"] is None      # below on one side, above on the other
    # no root although the sign changes: the pieces show the jump
    i = next(i for i in range(len(d["r_lo"]) - 1) if d["r_hi"][i] < 0 < d["r_lo"][i + 1])
    assert d["switched_end"][i] == 0 and d["switched"][i + 1] == 1


def test_three_traces_at_the_melting_point_are_refused(tgt):
    """Net outflow with the first cell just below Tm; through settle(), with the record."""
    t = make(E=0.0)
    st = at(hot(t, float(t.eos.H_l(1300.0)), 1.0))
    pk = t.predict(st, feedback(t, 1e5), st.t, DT)
    j, dl = 10.0, 0.5 * t.dz[0]
    q0 = et._kint(t.m, 1300.0 - t.eos.T0, t.mat.Tm - t.eos.T0) / dl - j * (t.h_sol + 0.5 * t.mat.Lm)     # F_0 with the plateau in the middle
    rec = pk.prov.copy()
    rec[R["K_kg"]], rec[R["K_J"]] = j * t.A * DT, j * 6e6 * t.A * DT
    # the first cell warms during the interval: the wall heat that puts it back
    def left(F):
        H = st.H[0].copy()
        et.column(t.m, H, st.H[0], st.H[0] >= t.h_sol, t.dz, DT, j, F, 0.0, t._work())
        return et._kint(t.m, et._temp(t.m, H[0], et._guess(t.m, H[0]))[0], t.m.tg[t.m.im]) / dl - j * (t.h_sol + 0.5 * t.mat.Lm) - F
    F = brentq(left, -q0, 3 * q0)
    rec[R["W_J"]] = (F + j * (6e6 - t.eos.s)) * t.A * DT
    with pytest.raises(et.E1Error, match="three surface traces") as e:
        t.settle(st, rec, pk)
    d = e.value.state["pieces"]
    assert d["stage"] == "settlement" and "three surface traces" in d["failure"] and d["Hf_saved"] == st.Hf[0] and d["taken"] is None


def test_falling_root_would_be_refused(tgt, monkeypatch):
    """No input inside the gas table gives a single falling root (evaporation cannot start below about 1500 K there), so the guard is tried by hand."""
    solve_ring = et.solve_ring

    def turned(*a):
        y = solve_ring(*a)
        a[-1][int(a[-2][9, 3]), 4] = -1
        return y
    st = tgt.initial()
    tgt.predict(st, et.Feedback(tgt.A), 0.0, DT)
    monkeypatch.setattr(et, "solve_ring", turned)
    with pytest.raises(et.E1Error, match="does not rise"):
        tgt.predict(st, et.Feedback(tgt.A), 0.0, DT)


# --- raw surface residual and its allowance
def exact_face(t, H1, Hf, j, F0, dl):
    """Surface residual at these doubles without rounding, and the conductivity integrals; W/m2."""
    m = t.m
    hg, tg, kx, ka, kg = ([Fraction(float(x)) for x in y] for y in (m.hg, m.tg, m.kx, m.ka, m.kg))

    def th(H):
        i = min(int(np.searchsorted(m.hg, H, side="right")) - 1, len(hg) - 2)
        return tg[i] + (Fraction(float(H)) - hg[i]) * (tg[i + 1] - tg[i]) / (hg[i + 1] - hg[i])

    def K(x):
        s = Fraction(0)
        for i in range(len(ka)):
            y = min(x, kx[i + 1])
            if y > kx[i]:
                s += (y - kx[i]) * (ka[i] + kg[i] * ((kx[i] + y) / 2 - kx[i]))
        return s
    a, b = K(th(H1)), K(th(Hf))
    return float((b - a) / Fraction(dl) - Fraction(float(j)) * Fraction(float(Hf)) - Fraction(float(F0))), float(a + b) / dl


def test_allowance_covers_roundoff_only(tgt):
    """Against exact rational arithmetic: the residual before the allowance is above 1e-9 only by roundoff, below 1 eps of the conductivity
    integrals; an error that the 64 eps would cover, but double precision resolves, is refused."""
    rng, dl, own, left, n, hidden = np.random.default_rng(0), 0.5 * tgt.dz[0], 0.0, 0.0, 0, 0
    for _ in range(3000):
        H1, j = float(tgt.eos.H_l(rng.uniform(305, 30000))), rng.choice([0, 1]) * rng.uniform(-1, 1) * 10 ** rng.uniform(-6, 3)
        F0 = rng.uniform(-1, 1) * 10 ** rng.uniform(-6, 12) - j * H1
        Hf = et.face(tgt.m, H1, j, F0, dl)
        x = et.face_residual(tgt.m, H1, Hf, j, F0, abs(F0), dl)
        ex, K = exact_face(tgt, H1, Hf, j, F0, dl)
        terms = abs(F0) + abs(j * Hf)
        got = x[0] * (abs(et._kint(tgt.m, et._temp(tgt.m, H1, 0)[0], et._temp(tgt.m, Hf, 0)[0]) / dl) + abs(j * Hf) + abs(F0))
        own = max(own, abs(got - abs(ex)) / (et.EPS * (K + 4 * terms)))
        assert et.resolved(np.array(x)[:, None]) < 1e-9 and x[1] < 1e-9
        if x[0] > 1e-9:
            n, left = n + 1, max(left, abs(ex) / (et.EPS * K))
        # wrong by 6 to 60 eps of the integrals
        e = rng.uniform(6, 60) * et.EPS * K
        y = np.array(et.face_residual(tgt.m, H1, Hf, j, F0 + e, abs(F0), dl))
        if e > 2e-9 * (2 * terms + e):
            assert y[1] < 1e-9 < et.resolved(y[:, None]), (y, e)      # covered by the allowance, seen by the other limit
            hidden += 1
    print(f"\n  raw above 1e-9 in {n} of 3000 states, injected errors {hidden}", end="")
    assert n > 500 and hidden > 500
    check("rounding of the computed residual, eps", own, 1.0)
    check("exact residual of the solver where the raw one exceeds 1e-9, eps", left, 1.0)
    assert et.face_residual(tgt.m, 1e6, 1e6, 0.0, 0.0, 0.0, dl) == (0.0, 0.0, 0.0)      # nothing flows: exactly zero
    a = np.array(et.face_residual(tgt.m, 1e6, 1e6 * (1 + 1e-13), 0.0, 0.0, 0.0, dl))
    assert np.isinf(a[0]) or a[0] == 1.0
    assert et.resolved(a[:, None]) > 1e-9


def test_wrong_trace_is_refused_whatever_the_allowance(tgt, monkeypatch):
    """A nearly dark interval whose trace is wrong by 5e-15 of its enthalpy: the normalised residual is zero, the member fails."""
    t = make(E=0.0)
    st = at(hot(t, float(t.eos.H_l(3000.0)), 1.0))
    pk = t.predict(st, feedback(t, 5e8), st.t, DT)
    face, seen = et.face, []
    new, row = t.settle(st, pk.prov, pk)
    assert row["face_raw"].shape == (2, 24) and new.peak["face_resolved"] < 1e-9
    residual = et.face_residual
    monkeypatch.setattr(et, "face_residual", lambda *a: seen.append(residual(*a)) or seen[-1])
    monkeypatch.setattr(et, "face", lambda *a: face(*a) * (1 + 5e-15))
    with pytest.raises(et.E1Error, match="before the allowance"):
        t.settle(st, pk.prov, pk)
    assert max(x[1] for x in seen) == 0 and max(x[0] for x in seen) > 1e-9


def test_several_solutions_and_their_continuation(tgt):
    """The absorptance rises 0.01 K wide below Tm: solid and liquid solutions of one step, and the unstable one between them."""
    Hold = float(tgt.eos.H_l(1300.0)) * np.exp(-tgt.zface[:-1] / 1e-6)
    count = lambda q: len(oracle(tgt, ring(tgt, qI=q), Hold, 300))   # noqa: E731
    q = np.geomspace(1e12, 1e14, 60)
    n = [count(x) for x in q]
    three = [x for x, k in zip(q, n) if k == 3]
    assert set(n) == {1, 3} and three
    r = ring(tgt, qI=three[len(three) // 2])
    cold, hot_ = solve(tgt, r, Hold, Hold[0]), solve(tgt, r, Hold, float(tgt.eos.H_l(2500.0)))
    assert cold[5] == hot_[5] == 3 and cold[0] < 1357.0 and hot_[0] > tgt.mat.Tm
    with pytest.raises(ValueError, match="no unique continuation"):   # saved trace inside the reversed stretch
        solve(tgt, r, Hold, float(tgt.eos.H_l(1357.005)))
    # turning point: the number of solutions changes from 3 to 1; next to it the solution is right or refused, never another one
    lo, hi = three[-1], q[list(q).index(three[-1]) + 1]
    for _ in range(45):
        mid = 0.5 * (lo + hi)
        try:
            k = solve(tgt, ring(tgt, qI=mid), Hold, Hold[0])
        except ValueError:
            break
        lo, hi = (mid, hi) if k[0] < 1357.0 else (lo, mid)
    for x in (lo * (1 - 1e-7), hi * (1 + 1e-7)):
        got, w = solve(tgt, ring(tgt, qI=x), Hold, Hold[0]), oracle(tgt, ring(tgt, qI=x), Hold)
        assert (got[0] < 1357.0) == (x < lo) and got[5] in (len(w), 3)
    check("turning point located", hi / lo - 1, 1e-6)


def test_equality_and_capacity(tgt):
    """A limit reached exactly at zero rate, and exactly at capacity, is one solution; above capacity no interior one is reported."""
    Hold = 1.001 * float(tgt.eos.H_l(7300.0)) * np.exp(-tgt.zface[:-1] / 1e-6)
    r0 = ring(tgt, p=2.5e8, f=1.0)
    H, W, liq = Hold.copy(), tgt._work(), Hold >= tgt.h_sol

    def f(q, J):
        return et._res(tgt.m, tgt.eos.tab, tgt.eos.sat, tgt.eos.s, r0._replace(qW=q), H, Hold, liq, tgt.dz, DT, tgt._work(), et.JP_, 1, J, True)
    cap = r0.rv * r0.a
    for J, lower, upper in ((0.0, 0, 1), (cap, 1, 2)):
        q = brentq(lambda x: f(x, J), -1e14, 1e14, xtol=1e-3, rtol=1e-15)
        for e, br in ((-1e-8, lower), (0.0, None), (1e-8, upper)):
            got = solve(tgt, r0._replace(qW=q + e * 1e13), Hold, Hold[0])
            assert got[5] == 1 and (br is None or got[4] == br), (J, e, got[:6])
            check("surface at the limit", abs(got[1] / r0.Hl - 1), 1e-6)
            check("rate next to the end of its range", abs(got[2] - J) / cap, 1e-5)
    # the limit pressure itself: p = p*(Tlim) below p_b, a condensate is on up to Tlim and off for any positive rate
    r = ring(tgt, p=2.5e8, jC=50.0, BC=50.0 * 8e6, qW=2e12)
    got = solve(tgt, r, Hold, Hold[0])
    assert got[4] == 1 and got[3] == 1 and got[5] == 1


def test_switch_with_two_or_no_solutions(tgt):
    """Condensation and evaporation exclude each other: a condensate that heats leaves a gap, one that cools gives two answers."""
    Hold = float(tgt.eos.H_l(5000.0)) * np.exp(-tgt.zface[:-1] / 1e-6)
    base = solve(tgt, ring(tgt, p=3e8), Hold, Hold[0])[0]
    r = lambda p, BC: ring(tgt, p=p, jC=1e5, BC=BC, Tlim=float(tgt.eos.Tlim(tgt.eos.psat(base))))   # noqa: E731
    with pytest.raises(ValueError, match="exclude each other"):
        solve(tgt, r(tgt.eos.psat(base + 1.0), 1e5 * 9e6), Hold, Hold[0])
    with pytest.raises(ValueError, match="both sides"):
        solve(tgt, r(tgt.eos.psat(base - 0.5), 0.0), Hold, Hold[0])


def test_blocked_storage_reopening_during_condensation(tgt):
    """Energy stored under a pressure block, then a drop of the pressure while condensate and a reversed wall heat are predicted: a
    solution of one side or a refusal; what is stored is never paid twice."""
    t, seen = make(), {}

    def heat(rec, pk):
        rec[R["L_J"]] = 80.0 * t.A
        return rec
    hold, _ = drive(t, 500, 4e8, change=heat)
    assert np.all(hold.excess > 0) and np.all(hold.Hf > hold.Hlim)
    for p in (3.99e8, 3e8, 2e8, 1e8, 1e7, 1e5):
        for m, W in ((1e-7, 5.0), (1e-6, -5.0), (1e-5, -100.0), (1e-5, 100.0)):
            fb = feedback(t, p, C_kg=m * t.A, C_J=m * 3e6 * t.A, W_J=W * t.A)
            try:
                pk = t.predict(hold, fb, hold.t, DT)
            except et.E1Error as e:
                seen["refused"] = seen.get("refused", 0) + 1
                assert e.state["ring"] == 0 and len(e.state["H_saved"]) == len(t.dz)
                continue
            assert np.all((pk.prov[R["C_kg"]] == 0) | ((pk.prov[R["K_kg"]] == 0) & (pk.prov[R["P_kg"]] == 0)))
            st, row = t.settle(hold, pk.prov, pk)
            G = et.shifted(pk.prov, t.eos.s)
            check("energy", rel(energy(t, st) - energy(t, hold), G[7] + G[6] - G[1] - G[3] + G[5]), 1e-8)
            check("excess: threshold and storage add up", float(np.abs(row["excess_reclass_J_m2"] + row["excess_change_J_m2"] - (st.excess - hold.excess)).max() / hold.excess.max()), 1e-12)
            assert np.all(row["excess_reclass_J_m2"] >= 0) and (p > 3.9e8 or np.any(row["excess_reclass_J_m2"] > 0) or np.all(pk.Tlim == hold.Hlim))
            check("first cell: storage = F_0 - F_3/2", rel(row["F0_J_m2"] - row["F32_J_m2"], t.mat.rho * t.dz[0] * (st.H[:, 0] - hold.H[:, 0])), 1e-6)
            for b in pk.branch:
                seen[int(b)] = seen.get(int(b), 0) + 1
    print("\n ", seen, end="")
    assert seen.get(1, 0) + seen.get(2, 0) > 0


def test_phase_lag_is_first_order():
    """R1: the interior conductivity table follows the saved phase. Through both ends of the plateau, up and down, the error falls with dt."""
    t = make()

    def end(n):
        T, H, Hf, W, liq = 20e-9, np.zeros(len(t.dz)), [], t._work(), None
        dt, crossed = T / n, set()
        for i in range(n):
            q = 6e11 if (i + 0.5) * dt < 0.5 * T else -1.5e11
            old = H.copy()
            liq = old >= t.h_sol
            crossed |= {(bool(liq[0]), bool(old[0] >= t.h_sol + t.mat.Lm))}
            et.column(t.m, H, old, liq, t.dz, dt, 0.0, q, 0.0, W)
        return H, crossed
    H = [end(n) for n in (200, 400, 800, 6400)]
    assert H[2][1] == {(False, False), (True, False), (True, True)} and H[2][0][0] < t.h_sol
    e = np.array([np.abs((h - H[3][0]) * t.dz).sum() / np.abs(H[3][0] * t.dz).sum() for h, _ in H[:3]])
    print(f"\n  L1 error of the stored energy at 0.1, 0.05, 0.025 ns: {e}, orders {np.log2(e[:-1] / e[1:])}", end="")
    check("0.7 - order of the last halving", 0.7 - np.log2(e[1] / e[2]), 1e-12)


# ------------------------------------------------------------------------------------- E1-r2: the gas columns
class Columns:
    """Gas on its own columns with prescribed pressures and masks. It exchanges as the solver does: Knight from the served Ts and the
    pressure of each segment, condensate and wall heat where given, light sampled at the segment start. Built without the target's sums."""
    def __init__(self, t, edges, centres=None):
        self.x, self.e = 0.5 * (edges[1:] + edges[:-1]) if centres is None else centres, edges
        t.columns(self.x, edges)
        self.t, self.ov = t, ew.overlaps(t.r, edges)

    def interval(self, pk, p, on, tau, dur, W=0.0, C=0.0, bC=3e6, now=None):
        """p, on, tau: [segment, column]; W, C per area and second; bC native. Returns receipt, segment records and exposed areas."""
        t, (col, ring, A), E = self.t, self.ov, self.t.eos
        p, on, tau = (np.broadcast_to(np.asarray(x, float), (len(dur), len(self.x))) for x in (p, on, tau))
        g, rec = np.zeros(len(dur), ew.segment_dtype(len(self.x), len(A))), np.zeros((len(et.RECEIPT), len(t.r)))
        g["duration"], g["p"], g["trans"], g["open"] = dur, p, tau, on
        W, C = (np.broadcast_to(np.asarray(x, float), p.shape) for x in (W, C))
        sg, w, tm_ = t.laser.fwhm / (2 * np.sqrt(2 * np.log(2))), t.laser.w, pk.t
        for m, d in enumerate(dur):
            peak = t.laser.E / (sg * np.sqrt(2 * np.pi)) * np.exp(-0.5 * ((tm_ - t.laser.t_peak) / sg) ** 2) * 2 / (np.pi * w * w)
            for q, (i, k, a) in enumerate(zip(col, ring, A)):
                rec[R["L_J"], k] += pk.A[k] * a * d * tau[m, i] * peak * np.exp(-2 * self.x[i] ** 2 / w ** 2)
                if not on[m, i]:
                    continue
                rec[R["open_m2s"], k] += a * d
                kn, J = E.knight(pk.Ts[k], p[m, i]) if p[m, i] < E.psat(pk.Ts[k]) else dict(J=0.0, b=0.0, u=0.0), pk.J_P[k]
                u = J / pk.rho_v[k]
                rec[:6, k] += a * d * np.array([kn["J"], kn["J"] * kn["b"], kn["J"] * 0.5 * kn["u"] ** 2, J, J * (pk.h[k] + 0.5 * u * u), J * 0.5 * u * u])
                g["W_J"][m, q] = W[m, i] * a * d
                if kn["J"] == 0 and J == 0 and C[m, i] > 0:
                    g["C_kg"][m, q], g["C_J"][m, q], g["C_kin_J"][m, q] = C[m, i] * a * d * np.array([1.0, bC, 0.01 * bC])
            tm_ += d
        for c in ew.OVERLAP:
            rec[R[c]] = np.bincount(ring, g[c].sum(0), len(t.r))
        for c, v in (("p_mean", p), ("trans_mean", tau)):
            rec[R[c]] = ew.at_rings(t.r, self.x, dur @ v / dur.sum())
        now = on[-1] if now is None else now
        Ao = np.bincount(ring, A * now[col], len(t.r))
        n = pk.n
        ew.check_settle(ew.Settle(n, 0, len(dur), 1, pk.t, pk.t + dur.sum(), dur.sum(), rec, Ao, now.astype("u1"), g), t.r, self.x, self.e, self.ov)
        return rec, g, et.Feedback(Ao, rec, now, g)


def grid(h, n=None):
    return np.arange(int(30e-6 / h) + 1) * h if n is None else np.linspace(0, 30e-6, n + 1)


def test_frozen_two_column_example():
    """1223-L: 350 and 230 MPa at 7 and 9 um, both open. The ring pressure gives no evaporation at the limit, the outer column does."""
    t = make()
    gas = Columns(t, grid(2e-6))
    k = 7   # 7.772 to 8.967 um
    e = ew.ring_edges(t.r)
    i = [q for q in range(len(gas.ov[0])) if gas.ov[1][q] == k]
    share = gas.ov[2][i] / t.A[k]
    p = np.where(gas.x < 8e-6, 3.5e8, 2.3e8)
    pr = np.interp(t.r, gas.x, p)
    Tl = float(t.eos.Tlim(pr[k]))
    X = t.knight(np.full(24, Tl), p[None], np.ones((1, len(p)))) * gas.ov[2]
    J = t.sum(X[0])[k] / t.A[k]
    print(f"\n  ring {e[k] * 1e6:.3f}-{e[k + 1] * 1e6:.3f} um, p {pr[k] / 1e6:.2f} MPa, Tlim {Tl:.1f} K, outer share {share[1]:.4f}, J {J:.4g}", end="")
    check("ring edges", max(abs(e[k] * 1e6 - 7.772), abs(e[k + 1] * 1e6 - 8.967)), 1e-3)
    check("ring pressure (MPa)", abs(pr[k] / 1e6 - 267.83), 0.01)
    check("Tlim (K)", abs(Tl - 7420), 1.0)
    check("outer share", abs(share[1] - 0.8201), 1e-4)
    check("Mach number of the outer column", abs(t.eos.knight(Tl, 2.3e8)["M"] - 0.07984), 1e-5)
    check("evaporation of the ring against 2.01e4", abs(J / 2.01e4 - 1), 3e-3)
    assert t.eos.knight(Tl, float(t.eos.psat(Tl)))["J"] == 0


CASES = {   # pressures per column, mask, condensate, wall heat; three segments
    "uniform": lambda x: (np.full((3, len(x)), 2.5e8), None, 0.0, 3e11),
    "split": lambda x: (np.tile(np.where(x < 8e-6, 3.5e8, 2.3e8), (3, 1)), None, 0.0, 3e11),
    "reversed": lambda x: (np.tile(np.where(x < 8e-6, 2.3e8, 3.5e8), (3, 1)), None, 0.0, -1e11),
    "changing in time": lambda x: (np.array([1.0, 1.1, 0.8])[:, None] * np.where(x < 8e-6, 3e8, 2e8), None, 0.0, 1e11),
    "choked": lambda x: (np.full((3, len(x)), 1e5), None, 0.0, 0.0),
    "rim": lambda x: (np.tile(np.where(x < 8e-6, 3e8, 2e8), (3, 1)), x < 11e-6, 0.0, 2e11),
    "mixed condensation": lambda x: (np.tile(np.where(x < 8e-6, 5.5e8, 1e8), (3, 1)), None, np.where(x < 8e-6, 200.0, 0.0), 1e11),
    "blocked": lambda x: (np.full((3, len(x)), 5.9e8), None, 300.0, 1e11),
}


@pytest.mark.parametrize("h", [2e-6, 0.5e-6])
@pytest.mark.parametrize("name", CASES)
def test_same_quadrature_as_the_gas(name, h):
    """Repeated frozen forcing: the predictor's Knight, condensate and wall heat are those of the gas, on aligned and split columns."""
    t = make(E=0.0)
    gas = Columns(t, grid(h))
    p, on, C, W = CASES[name](gas.x)
    on, dur = np.ones(len(gas.x)) if on is None else on * 1.0, DT * np.array([0.2, 0.5, 0.3])
    st, fb, worst = at(hot(t, 1.3 * float(t.eos.H_l(7300.0)))), None, np.zeros(4)
    used = np.zeros(8)
    for n in range(4):
        if fb is None:
            fb = gas.interval(t.predict(t.initial(), et.Feedback(t.A), 0.0, DT), p, on, 1.0, dur, W, C)[2]
            fb.last[R["P_kg"]:R["P_kin_J"] + 1] = 0
        try:
            pk = t.predict(st, fb, st.t, DT)
        except et.E1Error as e:
            assert "exclude" in str(e) and name == "mixed condensation"
            pytest.skip("R4: " + str(e))
        rec, seg, fb = gas.interval(pk, p, on, 1.0, dur, W, C)
        a, b = et.shifted(rec, t.eos.s), et.shifted(pk.prov, t.eos.s)
        used = np.maximum(used, a.sum(1))
        for q, c in enumerate(((0, 1), (2, 3), (4, 5), (6,))):
            size = max(np.abs(a[list(c)]).sum(1).max() if len(c) == 1 else np.abs(a[c[1]]).sum(), 1e-300)
            worst[q] = max(worst[q], np.abs(a[c[-1]] - b[c[-1]]).sum() / size if np.any(a[c[-1]]) or np.any(b[c[-1]]) else 0.0)
        assert np.all((a == 0) == (b == 0)), "inactive exchange is exactly zero on both sides"
        st, row = t.settle(st, rec, pk, seg)
        check("staged lag", max(row[k].sum() for k in ("lag0_J", "lag1_J", "lag_J")) / max(np.abs(a[[1, 3, 5, 6]]).sum(), 1e-300), 1e-9)
    print(f"\n  {name}: exchanged K {used[1]:.3g} P {used[3]:.3g} C {used[5]:.3g} W {used[6]:.3g} J", end="")
    assert used[1] > 0 or used[3] > 0 or used[5] > 0
    f = t.finish(st)
    for q, c in enumerate(("Knight energy", "phase explosion", "condensate", "wall heat")):
        check(c, worst[q], 1e-9)
    check("rebuilt Knight mass, energy", max(f["checks"][k][0] for k in ("K_miss_kg", "K_miss_J")), 1e-9)
    if name == "reversed" or name == "split" and h > 1e-6:    # fine columns: the limit is that of the low side, the high side gives nothing
        assert st.cum["K_space_J"].sum() > 0.01 * st.cum["K_same_J"].sum() and st.cum["K_delay_J"].sum() < 1e-9 * st.cum["K_same_J"].sum()


def test_split_columns_change_nothing():
    """The same pressures on columns cut in halves: one ring result."""
    got = []
    for n in (15, 30):
        t = make(E=0.0)
        gas = Columns(t, grid(None, n))
        p = np.where(gas.x < 8e-6, 3.5e8, 2.3e8)
        pc = np.interp(t.r, gas.x, p)
        fb = gas.interval(t.predict(t.initial(), et.Feedback(t.A), 0.0, DT), p[None], 1.0, 1.0, np.array([DT]), 1e11)[2]
        fb.last[R["p_mean"]] = 2.6e8 if n else pc     # the cap is held fixed
        got.append(t.predict(at(hot(t, float(t.eos.H_l(7300.0)))), fb, 0.0, DT))
    check("packet", float(np.abs(got[0].v - got[1].v).max(1).max() / 1e4), 1e-9)
    check("receipts", float((np.abs(got[0].prov - got[1].prov).sum(1) / np.maximum(np.abs(got[0].prov).sum(1), 1e-300)).max()), 1e-9)


def test_light_of_the_columns():
    """Absorbed light: all overlaps, covered ones too, at the column centres, with the segments' transmission on the interval ahead."""
    t = make()
    gas = Columns(t, grid(2e-6))
    n = round(t.laser.t_peak / DT) - 100
    st = at(t.initial())
    st.n, st.t = n, n * DT
    dur, tau = DT * np.array([0.5, 0.2, 0.3]), np.array([0.9, 0.5, 0.1])[:, None] * np.linspace(1, 0.5, len(gas.x))
    pk = t.predict(st, gas.interval(_zero(t, st), 1e5, 1.0, tau, dur)[2], st.t, DT)
    sg = t.laser.fwhm / (2 * np.sqrt(2 * np.log(2)))
    P = lambda x: t.laser.E / (sg * np.sqrt(2 * np.pi)) * np.exp(-0.5 * ((x - t.laser.t_peak) / sg) ** 2)   # noqa: E731
    z, wz = np.polynomial.legendre.leggauss(20)
    a = st.t + np.concatenate([[0], np.cumsum(dur)])
    I = sum(tau[m] * 0.5 * dur[m] * (wz @ P(a[m] + 0.5 * dur[m] * (1 + z))) for m in range(3)) * 2 / (np.pi * t.laser.w ** 2) * np.exp(-2 * gas.x ** 2 / t.laser.w ** 2)
    want = np.bincount(gas.ov[1], gas.ov[2] * I[gas.ov[0]], 24) * pk.A
    check("light of the interval ahead", rel(pk.prov[R["L_J"]], want), 1e-9)
    cov = gas.interval(_zero(t, st), 1e5, (gas.x < 9e-6) * 1.0, tau, dur)[2]
    check("the rim does not shade the target", rel(t.predict(st, cov, st.t, DT).prov[R["L_J"]], pk.prov[R["L_J"]]), 1e-12)


def _zero(t, st):
    """A packet without exchange, in the interval of st."""
    v = np.zeros((7, len(t.r)))
    v[0], v[1], v[3] = t.eos.T0, 0.3, 200.0
    return et.Packet(st.t, DT, st.n, v, 0.0, 0.0, np.zeros((14, len(t.r))), None, None, None, None, 0.0, 0.0, None, 0.0, (), np.zeros((3, len(t.r))), np.zeros((len(et.ROOT), len(t.r))), [])


def test_reopened_columns_and_history():
    """Weights: exposed segments of a column alone; a column that was covered all the time enters with its pressures and nothing else;
    a mask that changed at the end of the interval counts for the prediction."""
    t = make(E=0.0)
    gas = Columns(t, grid(2e-6))
    st, nc, dur = at(hot(t, 1.0 * float(t.eos.H_l(7300.0)))), len(gas.x), DT * np.array([0.25, 0.75])
    p = np.where(gas.x < 6e-6, 1.0, 1.3) * np.array([[2.0e8], [3.0e8]])
    on = np.array([gas.x < 8e-6, gas.x < 12e-6]) * 1.0
    now = (gas.x < 20e-6) * 1.0
    fb = gas.interval(_zero(t, st), p, on, 1.0, dur, 2e11, 0.0, now=now)[2]
    S, W, qI, (ph, w) = t._sources(fb, np.minimum(fb.A_open / t.A, 1), 0.0, DT)
    check("weights add up", float(np.abs(w.sum(0) - 1).max()), 1e-14)
    for x, want in ((3e-6, [0.25, 0.75]), (9e-6, [0.0, 1.0]), (15e-6, [0.25, 0.75]), (25e-6, [0.25, 0.75])):
        np.testing.assert_allclose(w[:, np.argmin(abs(gas.x - x))], want, atol=1e-15)
    check("sources cover the exposed area", float(np.abs([q[:, 0].sum() for q in S] - fb.A_open / t.A).max()), 1e-12)
    once = np.bincount(gas.ov[1], gas.ov[2] * ((gas.x < 12e-6) * now)[gas.ov[0]], 24) / t.A
    check("wall heat per exposed time, none on fresh columns", float(np.abs(W - 2e11 * once).max() / 2e11), 1e-12)
    with pytest.raises(et.E1Error, match="exposed columns"):
        t.predict(st, et.Feedback(fb.A_open, fb.last, np.ones(nc), fb.seg), 0.0, DT)
    with pytest.raises(et.E1Error, match="missing"):
        t.predict(st, et.Feedback(fb.A_open, fb.last, now), 0.0, DT)
    with pytest.raises(et.E1Error, match="cover the rings"):
        t.columns(gas.x[:5], gas.e[:6])


def test_lag_of_a_moving_pressure_is_first_order():
    """Smooth moving pressures on 2 um columns with phase explosion: what is left of the lag halves with the interval, and nearly none is spatial."""
    def run_(m):
        t = make()
        gas, dt, fb, st = Columns(t, grid(2e-6)), DT / m, None, hot(t, float(t.eos.H_l(7020.0)))
        t.laser.E *= 0.02
        for n in range(20 * m):
            tn = n * dt
            dur = np.full(4, dt / 4)
            tt = tn + np.arange(4) * dt / 4
            p = np.array([np.where(gas.x < 8e-6, 3.0e8, 2.0e8) * (1 + 0.2 * np.sin(2 * np.pi * x / 1e-9)) for x in tt])
            pk = t.predict(st, et.Feedback(t.A) if fb is None else fb, st.t, dt)
            rec, seg, fb = gas.interval(pk, p, 1.0, 0.8, dur, 4e11 * (1 + 0.3 * np.sin(2 * np.pi * tt / 1e-9))[:, None])
            st, row = t.settle(st, rec, pk, seg)
            if n == m - 1:      # the first DT starts without history
                first = st.cum
        c = {k: st.cum[k] - first[k] for k in st.cum}
        return {k: float(c[k].sum()) for k in ("lag_J", "lag_switch_J", "lag_switch_n", "lag0_J", "lag1_J", "K_space_J", "K_delay_J", "K_same_J", "P_J")}
    a, b, c = run_(1), run_(2), run_(4)
    print("\n ", *(str({k: f"{v:.3g}" for k, v in x.items()}) for x in (a, b, c)), sep="\n  ", end="")
    assert a["P_J"] > 0
    check("0.7 - order of the lag, last halving", 0.7 - np.log2(b["lag_J"] / c["lag_J"]), 1e-12)
    check("0.7 - order of the pressure delay", 0.7 - np.log2(b["K_delay_J"] / c["K_delay_J"]), 1e-12)
    check("spatial part unchanged by the interval", abs(b["K_space_J"] / c["K_space_J"] - 1), 0.2)


def test_limits_are_kernel_arguments(monkeypatch):
    """No disk cache, no module limit inside a compiled function; a tolerance changed from outside does not outlive its target."""
    kernels = [f for mod in (ee, et) for f in vars(mod).values() if hasattr(f, "py_func")]
    assert len(kernels) > 15
    for f in kernels:
        assert type(f._cache).__name__ == "NullCache" and not {"TOL", "LIMIT"} & set(f.py_func.__code__.co_names)
    t = make(E=0.0)
    st, fb = at(hot(t, 1.01 * float(t.eos.H_l(t.mat.T_cap)))), feedback(t, 1.5e8)
    J = t.predict(st, fb, 0.0, DT).J_P
    monkeypatch.setattr(et, "TOL", 1e-4)
    with pytest.raises(et.E1Error, match="no solution|residual"):   # a coarse root is caught by the registered limit
        make(E=0.0).predict(st, fb, 0.0, DT)
    monkeypatch.undo()
    assert np.array_equal(make(E=0.0).predict(st, fb, 0.0, DT).J_P, J)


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
