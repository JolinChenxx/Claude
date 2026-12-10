"""W4 target-model tests: V6 (constant-flux semi-infinite analytic solution) and energy conservation."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim.target import model as tm  # noqa: E402


class ConstMat(tm.Material):
    """Constant properties, no melting, no evaporation, constant absorptance."""
    def cp(self, T):
        return np.full_like(np.asarray(T, float), 400.0)

    def c_eff(self, T):
        return self.cp(T)

    def k(self, T):
        return np.full_like(np.asarray(T, float), 300.0)

    def absorptance(self, T):
        return np.full_like(np.asarray(T, float), 1.0)

    def knight(self, Ts):
        z = np.zeros_like(Ts)
        return z, z, z, z


class FlatLaser:
    def intensity(self, r, t):
        return np.full_like(np.asarray(r, float), 1e10)


def test_V6_constant_flux_semi_infinite():
    mat = ConstMat()
    o = tm.run(FlatLaser(), mat, np.array([0.0]), t_end=50e-9, dt=0.02e-9)
    t = o["t"][1:]
    exact = 2 * 1e10 * np.sqrt(t / (np.pi * 300.0 * mat.rho * 400.0))
    dT = o["Ts"][1:, 0] - mat.p0 * 0 - 293.15
    sel = t > 5e-9
    assert np.max(np.abs(dT[sel] / exact[sel] - 1)) < 0.01


def test_energy_conservation_high_fluence():
    from lipsim import params as P
    mat = tm.Material()
    las = tm.Laser(P.get("E_pulse_high"), P.get("D_beam_high"), P.get("tau_fwhm"))
    r = np.linspace(0, 25e-6, 6)
    o = tm.run(las, mat, r, t_end=150e-9, dt=0.05e-9)
    A = tm.ring_area(r)
    E = o["E_area"]
    absorbed = (E["abs"] * A).sum()
    out = ((o["stored_area"] + E["vap_latent"] + E["overcap"]) * A).sum()
    assert out == pytest.approx(absorbed, rel=0.01)


# ---------------------------------------------------------------- P2-PE (PREREG_v0 'P2-PE', 2026-12-07)
def test_p2pe_near_critical_source_conserves_overcap_energy():
    import numpy as np
    from lipsim.target import model as tm
    las = tm.Laser(0.4e-3, 22e-6, 60e-9)
    mat = tm.Material()
    r = np.array([0.0, 3e-6])
    sh = lambda rr, tt: np.ones_like(rr)  # noqa: E731
    o0 = tm.run(las, mat, r, t_end=120e-9, dt=0.1e-9, shielding=sh)
    o1 = tm.run(las, mat, r, t_end=120e-9, dt=0.1e-9, shielding=sh, phase_explosion="near_critical")
    E0, E1 = o0["E_area"], o1["E_area"]
    assert E0["overcap"][0] > 0
    # the over-cap energy of the reference splits into ejecta latent heat plus the remaining (capacity-limited) over-cap
    assert np.allclose(E1["pe_latent"] + E1["overcap"], E0["overcap"], rtol=1e-9)
    assert (o1["mdot_pe"] <= mat.pe_capacity * (1 + 1e-12)).all()
    assert E1["pe_mass"][0] > 0 and np.allclose(o1["mdot"], o0["mdot"])   # Knight fields unchanged
    # Watson latent heat at 0.9 T_c is below L_v(T_b)
    assert 0.3 * mat.Lv < mat.L_pe < mat.Lv


# ---------------------------------------------------------------- P2-PE v2 (PREREG_v0 'P2-PE v2', 2026-12-09)
def test_p2pe_v2_conserves_energy_and_never_discards_overcap():
    import numpy as np
    from lipsim.target import model as tm
    las = tm.Laser(0.4e-3, 22e-6, 60e-9)
    mat = tm.Material()
    r = np.array([0.0, 3e-6, 6e-6])
    sh = lambda rr, tt: np.ones_like(rr)  # noqa: E731
    for pmax in (3e8, 6e8):
        pw = lambda rr, tt, pmax=pmax: np.full_like(rr, pmax * np.exp(-((tt - 60e-9) / 40e-9) ** 2) + 1e5)  # noqa: E731
        o = tm.run(las, mat, r, t_end=200e-9, dt=0.1e-9, shielding=sh, phase_explosion="near_critical_v2", wall_pressure=pw)
        E = o["E_area"]
        mass = o["mdot_pe"][1:] * 0.1e-9
        temp = o["T_pe"][1:]
        rho = mat.psat(temp) * mat.m_atom / (tm.K_B * temp)
        kin = 0.5 * mass * (o["mdot_pe"][1:] / rho)**2
        np.testing.assert_array_equal(o["Mpe_cum"][-1], E["pe_mass"])
        np.testing.assert_allclose(o["Kpe_cum"][1:], np.cumsum(kin, axis=0), rtol=1.e-13)
        np.testing.assert_allclose(E["pe_latent"], (mass * mat.L_v_watson(temp)).sum(axis=0) + kin.sum(axis=0))
        assert np.allclose(E["overcap"], 0.0, atol=1e-12)          # nothing deleted
        resid = E["abs"] - E["vap_latent"] - E["pe_latent"] - o["stored_area"]
        assert np.all(np.abs(resid) <= 1e-9 * E["abs"])           # exact energy closure per ring
        assert (o["T_pe"][o["mdot_pe"] > 0] >= mat.T_cap - 1e-9).all() and (o["T_pe"] < mat.Tc).all()


def test_p2pe_v2_limit_equals_cap_below_psat_cap():
    import numpy as np
    from lipsim.target import model as tm
    mat = tm.Material()
    assert np.allclose(mat.T_lim(np.array([1e5, 0.5 * float(mat.psat(mat.T_cap))])), mat.T_cap)
    assert abs(float(mat.T_sat(mat.psat(7500.0))) - 7500.0) < 1e-6


def test_p2pe_v2_gate_interior_bound_and_release():
    """astra 1209-B: coexistence admits ejection (no roundoff gate); above the critical bound nothing leaves while the
    pressure is high; retained energy is released as ejecta after depressurisation."""
    import numpy as np
    from lipsim.target import model as tm
    las = tm.Laser(0.4e-3, 22e-6, 60e-9)
    mat = tm.Material()
    r = np.array([0.0, 3e-6])
    sh = lambda rr, tt: np.ones_like(rr)  # noqa: E731
    pmax = float(mat.psat(mat.T_lim_max))
    for p in (3.0e8, np.nextafter(3.0e8, 0.0)):   # interior coexistence pressures, adjacent floats
        o = tm.run(las, mat, r, t_end=120e-9, dt=0.1e-9, shielding=sh, phase_explosion="near_critical_v2",
                   wall_pressure=lambda rr, tt, p=p: np.full_like(rr, p))
        assert o["E_area"]["pe_mass"][0] > 0
    hi = lambda rr, tt: np.full_like(rr, 2.0 * pmax if tt < 150e-9 else 1e5)  # noqa: E731
    o = tm.run(las, mat, r, t_end=300e-9, dt=0.1e-9, shielding=sh, phase_explosion="near_critical_v2", wall_pressure=hi)
    t = o["t"]
    assert np.allclose(o["mdot_pe"][(t > 0) & (t < 149e-9)], 0.0)        # blocked while supercritical
    assert o["mdot_pe"][t > 151e-9].max() > 0                             # released afterwards
    assert np.allclose(o["E_area"]["overcap"], 0.0, atol=1e-12)
