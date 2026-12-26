"""Unit tests for T076 self-absorbed radiative-transport NEC (props.nec_esc & wing-converged overlap)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.special import voigt_profile

from lipsim.eos import mixture as mx
from lipsim.optics import props

REPO = Path(__file__).resolve().parents[1]


def test_beta_sphere_limits():
    assert abs(props.beta_sphere(0.0) - 1.0) < 1e-12
    t_small = np.array([1e-6, 1e-4, 1e-3])
    expected_small = 1.0 - 0.75 * t_small + 0.4 * t_small ** 2 - t_small ** 3 / 6.0
    assert np.allclose(props.beta_sphere(t_small), expected_small, rtol=1e-6)
    t_large = np.array([1e3, 1e5])
    assert np.allclose(props.beta_sphere(t_large), 0.75 / t_large, rtol=1e-3)


def test_voigt_wing_normalization():
    u, w = props._voigt_u_grid(240, 21.0)
    for av in (0.0, 0.1, 1.0, 10.0, 100.0, 1000.0):
        hw = 0.5346 * av + np.sqrt(0.2166 * av ** 2 + np.log(2.0))
        x = hw * u
        px = voigt_profile(x, 1.0 / np.sqrt(2.0), av)
        norm = 2.0 * float(np.sum(px * w * hw))
        assert 0.998 <= norm <= 1.003, f"Voigt norm out of bounds for av={av}: {norm}"


def test_nec_esc_positivity_monotonicity_and_thin_limit():
    props.set_line_source("nist+kurucz")
    radii = [25e-6, 50e-6, 100e-6]
    for rho, T, Y in ((0.226, 14600.0, 0.9), (0.5, 25000.0, 0.9), (0.05, 8000.0, 0.8), (1e-3, 1500.0, 0.5)):
        st = mx.equilibrium(rho, T, Y)
        thin = props.nec(st, "thin")
        r0 = props.nec_esc(st, 0.0)
        assert abs(r0 - thin) / max(thin, 1e-300) < 1e-12

        vals_fast, tl, cn = props.nec_esc_multi(st, radii, include_cont_opacity=True, use_table=True)
        vals_exact, _, _ = props.nec_esc_multi(st, radii, include_cont_opacity=True, use_table=False, n_grid=240, s_max=21.0)
        assert np.all(np.isfinite(vals_fast)) and np.all(vals_fast > 0.0)
        assert vals_fast[2] <= vals_fast[1] <= vals_fast[0] <= thin * (1.0 + 1e-12)
        assert np.allclose(vals_fast, vals_exact, rtol=3e-3), f"fast vs exact diff at ({rho},{T}): {vals_fast} vs {vals_exact}"
        assert abs((tl + cn) - thin) / max(thin, 1e-300) < 1e-12


def test_cu2_missing_stark_cowley_fallback():
    props.set_line_source("nist+kurucz")
    cu2 = props.spectrum_lines("Cu", "II")
    gL, is_cow = props.line_gamma_L_hz(cu2.log_grad, cu2.log_gstark, cu2.Ek, mx.species("Cu").chi_eV[1], 1, 1e24, 15000.0)
    assert int(np.sum(is_cow)) == 15, f"Expected 15 Cu II entries with missing/zero Stark, got {int(np.sum(is_cow))}"
    assert np.all(np.isfinite(gL)) and np.all(gL > 0.0)


def test_wing_converged_overlap_monotonicity_200ns():
    sys.path.insert(0, str(REPO / "scripts"))
    import rad_transport_bench as rtb
    entries = rtb._load_all_lines()
    ov = rtb._sphere_overlap_check(0.226, 14600.0, 0.90, entries, R_list_um=(25.0, 50.0, 100.0))
    for r in (25, 50, 100):
        assert ov[f"ovlp_noC_R{r}"] <= ov[f"iso_R{r}"] + 2e-3, (
            f"Overlap exceeded isolated at R={r} um: ovlp={ov[f'ovlp_noC_R{r}']:.4f} vs iso={ov[f'iso_R{r}']:.4f}"
        )
        assert ov[f"ovlp_lineC_R{r}"] <= ov[f"ovlp_noC_R{r}"] + 2e-3
