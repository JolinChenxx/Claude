"""E1 gas-side kernels (pluto/lip/lip_tables.c, lip_physics.c) against an independent numpy evaluation of the same interpolant."""
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
from scipy.special import erfc
from scipy.optimize import brentq

from test_c_kernels import CC, _build
from lipsim import params as P
from lipsim.tables.build import read_bin, write_bin

pytestmark = pytest.mark.skipif(CC is None, reason="no C compiler")
KB, MCU = P.get("k_B"), P.get("A_Cu") * P.get("amu")
SAT = P.get("p_ambient"), P.get("cu_L_vap"), P.get("cu_T_boil"), KB / MCU
psat = lambda T: SAT[0] * np.exp(SAT[1] / SAT[3] * (1 / SAT[2] - 1 / T))


class Eos:
    """Pure Cu (last Y node) of an eos.bin, bilinear in the logarithms."""
    def __init__(self, path):
        self.ax, f = read_bin(path)
        self.x, self.y = self.ax["log10_rho"], self.ax["log10_T"]
        self.f = {k: np.log10(f[k][:, :, -1]) for k in ("e", "p")}

    def at_T(self, k, T):
        j = min(np.searchsorted(self.y, np.log10(T), "right") - 1, len(self.y) - 2)
        w = (np.log10(T) - self.y[j]) / (self.y[j + 1] - self.y[j])
        return (1 - w) * self.f[k][:, j] + w * self.f[k][:, j + 1]

    def __call__(self, k, rho, T):
        return 10 ** np.interp(np.log10(rho), self.x, self.at_T(k, T))

    def cs2(self, r, T, h=1e-3):
        d = lambda k, v: ((self(k, r * (1 + h), T) - self(k, r * (1 - h), T)) / (2 * h * r) if v == "r" else
                          (self(k, r, T * (1 + h)) - self(k, r, T * (1 - h))) / (2 * h * T))
        p = self("p", r, T)
        return np.clip((d("p", "r") + T * d("p", "T") ** 2 / (r * r * d("e", "T"))) * r / p, 1, 5 / 3) * p / r


def knight(M):
    m, b = M * np.sqrt(5 / 6), M * np.sqrt(5 / 6) / 8
    st = np.sqrt(1 + np.pi * b * b) - np.sqrt(np.pi) * b
    E = np.exp(m * m) * erfc(m)
    return st * st, ((m * m + 0.5) * E - m / np.sqrt(np.pi)) / st + 0.5 / st ** 2 * (1 - np.sqrt(np.pi) * m * E)


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    d = tmp_path_factory.mktemp("e1k")
    exe = _build(d, "test_lip_e1", "lip_physics.c", "lip_tables.c")

    def go(table, lines):
        (d / "pts").write_text("\n".join(lines))
        r = subprocess.run([str(exe), str(table), *map(repr, SAT), str(d / "pts")], capture_output=True, text=True, check=True)
        return [np.array(x.split()[1:], float) for x in r.stdout.splitlines()]
    return go


def ideal(path, p_of=lambda rho, T: rho * SAT[3] * T):
    x, y, Y = np.linspace(-5, 3, 17), np.linspace(2.3, 5.2, 30), np.linspace(0, 1, 3)
    rho, T = 10 ** x[:, None], 10 ** y[None, :]
    g = lambda a: np.repeat(np.broadcast_to(a, (17, 30))[:, :, None], 3, axis=2).copy()
    p = g(p_of(rho, T))
    write_bin(path, {"log10_rho": x, "log10_T": y, "Y_cu": Y}, {"e": g(1.5 * SAT[3] * T), "p": p, "ne": p})
    return path


@pytest.fixture(scope="module", params=["ideal", "table"])
def table(request, tmp_path_factory):
    if request.param == "ideal":
        return ideal(tmp_path_factory.mktemp("tab") / "eos.bin")
    if not os.getenv("LIP_TABLES"):
        pytest.skip("set LIP_TABLES")
    return Path(os.environ["LIP_TABLES"]) / "eos.bin"


def test_pe_state(run, table):
    eos = Eos(table)
    knots = 10 ** eos.y
    T = np.r_[np.linspace(4000, 7792.2, 60), 7020, 7020 * (1 - 1e-12), knots[(knots > 4000) & (knots < 7792)]]
    for Tk, o in zip(T, run(table, [f"P {x!r}" for x in T.tolist()])):
        p = psat(Tk)
        rho = 10 ** brentq(lambda x: np.interp(x, eos.x, eos.at_T("p", Tk)) - np.log10(p), -4.9, 2.99, xtol=1e-15, rtol=1e-15)
        assert o[0] == 0
        np.testing.assert_allclose(o[1:], [rho, eos("e", rho, Tk) + p / rho, np.sqrt(eos.cs2(rho, Tk)), p], rtol=1e-10)
        np.testing.assert_allclose(eos("p", o[1], Tk), p, rtol=1e-11)


def test_knight_state(run, table):
    eos = Eos(table)
    pts = [(T, float(x * psat(T))) for T in (2500., 3300., 5011.872336272725, 7020., 7792.2) for x in (1e-3, 0.2, 0.2061, 0.21, 0.5, 0.9, 0.999999, 1.0, 1.5)]
    for (T, p), o in zip(pts, run(table, [f"K {T!r} {p!r}" for T, p in pts])):
        x = p / psat(T)
        code, M, Tk, rho, u, J, h, pv = o
        assert code == 0
        if x >= 1:
            assert M == J == h == 0
            continue
        a = knight(1.0)
        want = 1.0 if x <= a[0] * a[1] else brentq(lambda m: np.prod(knight(m)) - x, 0, 1, xtol=1e-15)
        tr, rr = knight(want)
        np.testing.assert_allclose(M, want, atol=1e-13)
        np.testing.assert_allclose([Tk, rho], [tr * T, rr * psat(T) / (SAT[3] * T)], rtol=1e-12)
        np.testing.assert_allclose(J, rho * u, rtol=1e-15)
        np.testing.assert_allclose(u, M * np.sqrt(5 / 3 * SAT[3] * Tk), rtol=1e-14)
        np.testing.assert_allclose([h, pv], [eos("e", rho, Tk) + eos("p", rho, Tk) / rho, eos("p", rho, Tk) / (rho * SAT[3] * Tk)], rtol=1e-10)


def test_invalid_states_are_reported(run, tmp_path):
    good = ideal(tmp_path / "a.bin")
    code = lambda t, *l: [int(o[0]) for o in run(t, l)]
    assert code(good, "P 100", "P 3e5", "P nan", "P 900", "K 1500 1e-9", "K nan 1", "K 3000 -1") == [1, 1, 7, 2, 5, 7, 7]
    wavy = lambda rho, T: rho * SAT[3] * T * 10 ** (1.2 * np.sin(np.pi * np.log10(rho)))
    assert code(ideal(tmp_path / "b.bin", wavy), "P 2835") == [3]
    falling = lambda rho, T: 1e8 / rho * T / 7020
    assert code(ideal(tmp_path / "c.bin", falling), "P 7020") == [4]


def test_points_of_the_python_target(run, tmp_path):
    """C against the points and the table excerpt of the target side (scripts/e1_points.py): 1e-9, docs/E1_INTERFACE.md section 4."""
    data = Path(__file__).parent / "data"
    if not (data / "e1_points.json").exists():
        pytest.skip("tests/data/e1_points.json comes with the target side")
    d = json.loads((data / "e1_points.json").read_text())
    assert hashlib.sha256((data / "e1_eos_Y1.bin").read_bytes()).hexdigest() == d["table_sha256"]
    ax, f = read_bin(data / "e1_eos_Y1.bin")
    table = tmp_path / "eos.bin"
    write_bin(table, ax, {**f, "ne": f["p"]})   # the C reader also wants ne, unused here
    c = d["constants"]
    np.testing.assert_allclose(SAT, [c[k] for k in ("p0", "Lv", "Tb", "R")], rtol=1e-12)
    close = lambda got, want: np.testing.assert_allclose(got, want, rtol=1e-9)
    for x, o in zip(d["lookup"], run(table, [f"L {x['rho']!r} {x['T']!r} {x['Y']!r}" for x in d["lookup"]])):
        assert o[0] == 0
        close(o[1:], [x["e"], x["p"], x["cs2"]])
    for x, o in zip(d["phase_explosion"], run(table, [f"P {x['Tlim']!r}" for x in d["phase_explosion"]])):
        assert o[0] == 0
        close(o[1:], [x["rho_v"], x["h"], x["a"], x["p_star"]])
    for x, o in zip(d["knight"], run(table, [f"K {x['Ts']!r} {x['p']!r}" for x in d["knight"]])):
        code, M, T, rho, u, J, h, pv = o
        assert code == 0
        close([M, J], [x["M"], x["J"]])
        if J > 0:
            close([T, rho, u, h + u * u / 2, pv], [x["T"], x["rho"], x["u"], x["b"], x["p_ratio"]])
    for x, o in zip(d["condensate"], run(table, [f"C {x['rho']!r} {x['T']!r} {x['Y']!r} {x['v2']!r}" for x in d["condensate"]])):
        assert o[0] == 0 and bool(o[2]) == x["trace_density"]
        close(o[1], x["b_C"])
