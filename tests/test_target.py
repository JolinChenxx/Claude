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
