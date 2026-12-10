"""V10 (minimal): imaging geometry/transfer against analytic results; thin vs self-absorbed consistency."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lipsim.image import forward as fw  # noqa: E402
from lipsim.image.run import _average_subpixel_images, _pixel_ray_positions  # noqa: E402


def test_subpix_one_is_bit_identical_to_pixel_center_sampling():
    width, pixel_size = 7, 12.5e-6
    old = (np.arange(width) - (width - 1) / 2) * pixel_size
    new = _pixel_ray_positions(width, pixel_size, subpix=1)
    assert np.array_equal(new, old)
    image = np.arange(35, dtype=np.float64).reshape(5, 7)
    assert _average_subpixel_images(image, width, subpix=1) is image
    assert np.array_equal(_average_subpixel_images(image, width, subpix=1), image)


def test_subpix_four_ray_offsets_and_average():
    width, pixel_size = 2, 8.0
    centers = (np.arange(width) - (width - 1) / 2) * pixel_size
    expected = (centers[:, None] + np.array([-3, -1, 1, 3])[None, :] * (pixel_size / 8)).ravel()
    assert np.array_equal(_pixel_ray_positions(width, pixel_size, subpix=4), expected)
    rays = np.arange(16, dtype=float).reshape(2, 8)
    assert np.array_equal(_average_subpixel_images(rays, width, subpix=4), [[1.5, 5.5], [9.5, 13.5]])


@pytest.mark.parametrize("kappa", [1e-2, 1e2, 1e5])
def test_uniform_sphere_formal_solution(kappa):
    R = 100e-6
    r_edges = np.linspace(0, 200e-6, 801)
    rc = 0.5 * (r_edges[1:] + r_edges[:-1])
    inside = rc < R
    kap = np.where(inside, kappa, 0.0)[:, None]
    S = np.where(inside, 1.0, 0.0)[:, None]
    x = np.linspace(-90e-6, 90e-6, 13)
    I = fw._formal(kap, S, fw.chord_matrix(r_edges, x))[:, 0]
    exact = 1 - np.exp(-2 * kappa * np.sqrt(R ** 2 - x ** 2))
    assert np.allclose(I, exact, rtol=0.02, atol=1e-6)


def test_thin_equals_selfabsorbed_for_dilute_plasma():
    tab = fw.Tables(ROOT / "verify" / "ref" / "tables_v0_lowres")
    r_edges = np.linspace(0, 300e-6, 61)
    rc = 0.5 * (r_edges[1:] + r_edges[:-1])
    zc = np.array([50e-6])
    T = (6000 + 6000 * np.exp(-(rc / 100e-6) ** 2))[None]
    rho = np.full_like(T, 1e-6)  # genuinely thin (at 1e-3 kg/m3 Cu I 515 nm already has tau0 ~ 2)
    Y = np.full_like(T, 0.5)
    x = np.linspace(-250e-6, 250e-6, 11)
    a = fw.band_image(r_edges, zc, rho, T, Y, tab, (515.0, 5.0), x, self_absorption=True)
    b = fw.band_image(r_edges, zc, rho, T, Y, tab, (515.0, 5.0), x, self_absorption=False)
    assert np.allclose(a, b, rtol=0.03)


def test_line_frequency_grid_converged_when_thick():
    tab = fw.Tables(ROOT / "verify" / "ref" / "tables_v0_lowres")
    r_edges = np.linspace(0, 300e-6, 61)
    rc = 0.5 * (r_edges[1:] + r_edges[:-1])
    T = (6000 + 6000 * np.exp(-(rc / 100e-6) ** 2))[None]
    rho = np.full_like(T, 1e-2)
    Y = np.full_like(T, 0.5)
    x = np.linspace(-250e-6, 250e-6, 11)
    a = fw.band_image(r_edges, [0], rho, T, Y, tab, (515.0, 5.0), x)
    old = fw.NF
    try:
        fw.NF = 61
        b = fw.band_image(r_edges, [0], rho, T, Y, tab, (515.0, 5.0), x)
    finally:
        fw.NF = old
    assert np.allclose(a, b, rtol=0.03)


def test_component_split_is_additive_when_thin():
    """Diagnostic split (components=continuum/lines): without self-absorption the two parts add up to the total."""
    tab = fw.Tables(ROOT / "verify" / "ref" / "tables_v0_lowres")
    r_edges = np.linspace(0, 300e-6, 61)
    rc = 0.5 * (r_edges[1:] + r_edges[:-1])
    T = (6000 + 9000 * np.exp(-(rc / 100e-6) ** 2))[None]
    rho = np.full_like(T, 1e-2)
    Y = np.full_like(T, 0.5)
    x = np.linspace(-250e-6, 250e-6, 11)
    kw = dict(self_absorption=False, stark=True)
    tot = fw.band_image(r_edges, [0], rho, T, Y, tab, (510.0, 12.0), x, **kw)
    c = fw.band_image(r_edges, [0], rho, T, Y, tab, (510.0, 12.0), x, components="continuum", **kw)
    li = fw.band_image(r_edges, [0], rho, T, Y, tab, (510.0, 12.0), x, components="lines", **kw)
    assert np.allclose(c + li, tot, rtol=1e-10)
    assert (c > 0).all() and (li > 0).all()


def _e6_case(rho0):
    r_edges = np.linspace(0, 300e-6, 61)
    rc = 0.5 * (r_edges[1:] + r_edges[:-1])
    T = (4000 + 8000 * np.exp(-(rc / 100e-6) ** 2))[None]
    rho = np.full_like(T, rho0)
    Y = np.full_like(T, 0.9)
    x = np.linspace(-250e-6, 250e-6, 11)
    return r_edges, rho, T, Y, x


def test_e6_lower_ub_default_is_bit_identical():
    """E6 Phase A option off (None or empty) reproduces the production image exactly."""
    tab = fw.Tables(ROOT / "verify" / "ref" / "tables_v0_lowres")
    r_edges, rho, T, Y, x = _e6_case(1e-2)
    kw = dict(self_absorption=True, stark=True)
    a = fw.band_image(r_edges, [0], rho, T, Y, tab, (510.0, 12.0), x, **kw)
    b = fw.band_image(r_edges, [0], rho, T, Y, tab, (510.0, 12.0), x, lower_ub=None, **kw)
    c = fw.band_image(r_edges, [0], rho, T, Y, tab, (510.0, 12.0), x, lower_ub=[], **kw)
    assert np.array_equal(a, b) and np.array_equal(a, c)


def test_e6_lower_ub_selects_cu_i_lines_with_excited_lower_level():
    bl = fw.band_lines(498.0, 522.0)
    sel = sorted(round(float(bl.wl[i]) * 1e9, 3) for i in range(len(bl.wl)) if bl.el[i] == "Cu" and bl.z[i] == 0 and bl.El[i] > 0)
    assert 510.555 in sel and 515.324 in sel and 521.82 in sel


def test_e6_lower_ub_thin_limit_unchanged_and_thick_darker():
    """The bound leaves the thin emissivity unchanged: over a path so short that tau << 1 the image equals LTE.
    (The tables clip density at their lower edge, so 'thin' is made by a tiny chord, not a tiny density.)
    With real path lengths the bound can only absorb more and lower the source function: never brighter."""
    tab = fw.Tables(ROOT / "verify" / "ref" / "tables_v0_lowres")
    kw = dict(self_absorption=True, stark=True)
    r_edges, rho, T, Y, x = _e6_case(1e-1)
    s = 1e-7                                             # 0.03 nm radius: tau << 1 even for the bounded lines
    a = fw.band_image(r_edges * s, [0], rho, T, Y, tab, (510.0, 12.0), x * s, **kw)
    b = fw.band_image(r_edges * s, [0], rho, T, Y, tab, (510.0, 12.0), x * s, lower_ub=[("Cu", 0)], **kw)
    assert np.allclose(a, b, rtol=0.01)
    a = fw.band_image(r_edges, [0], rho, T, Y, tab, (510.0, 12.0), x, **kw)
    b = fw.band_image(r_edges, [0], rho, T, Y, tab, (510.0, 12.0), x, lower_ub=[("Cu", 0)], **kw)
    assert (b <= a * (1 + 1e-9)).all() and (b < a).any()


# ---------------------------------------------------------------- P1 polish (PREREG 2026-12-06, review_1206)
def _p1_rows():
    dr = 5e-6
    r_edges = np.arange(0, 450e-6 + dr / 2, dr)
    rc = 0.5 * (r_edges[1:] + r_edges[:-1])
    x = (np.arange(41) - 20) * 10.7e-6
    out = []
    for rho_core, rho_halo, T_halo in ((1.0, 3e-3, 8000), (0.1, 1e-3, 9000), (1e-3, 1e-4, 9000)):
        core, halo = np.exp(-(rc / 40e-6) ** 4), np.exp(-(rc / 220e-6) ** 4)
        T = 300 + (T_halo - 300) * halo + 12000 * core
        Y = np.clip(halo, 0, 1)
        out.append((1.2 * (1 - Y) + rho_halo * halo + rho_core * core, T, Y))
    rho, T, Y = (np.array([o[k] for o in out]) for k in range(3))
    return r_edges, x, rho, T, Y


def test_p1_v3_spectral_grid_converged_and_bounded_by_thin():
    tab = fw.Tables(ROOT / "verify" / "ref" / "tables_v0_lowres", trace_linear=True)
    r_edges, x, rho, T, Y = _p1_rows()
    kw = dict(stark=True, spectral="v3")
    a = fw.band_image(r_edges, np.zeros(3), rho, T, Y, tab, (510.0, 12.0), x, **kw)
    old = fw.SINH_DU
    try:
        fw.SINH_DU = old / 5
        ref = fw.band_image(r_edges, np.zeros(3), rho, T, Y, tab, (510.0, 12.0), x, **kw)
    finally:
        fw.SINH_DU = old
    thin = fw.band_image(r_edges, np.zeros(3), rho, T, Y, tab, (510.0, 12.0), x, self_absorption=False, **kw)
    assert np.abs(a / ref - 1).max() < 0.01
    assert (a <= thin * (1 + 1e-9)).all()        # absorption can only lower the emergent band radiance


def test_p1_v3_dilute_limit_equals_thin_without_stark():
    tab = fw.Tables(ROOT / "verify" / "ref" / "tables_v0_lowres", trace_linear=True)
    r_edges, x, rho, T, Y = _p1_rows()
    s = 1e-6
    kw = dict(stark=False, spectral="v3")
    a = fw.band_image(r_edges * s, [0], rho[2:], T[2:], Y[2:], tab, (510.0, 12.0), x * s, **kw)
    b = fw.band_image(r_edges * s, [0], rho[2:], T[2:], Y[2:], tab, (510.0, 12.0), x * s, self_absorption=False, **kw)
    assert abs(a[0, 20] / b[0, 20] - 1) < 0.01


def test_p1_uniform_lte_slab_tends_to_planck_times_band():
    tab = fw.Tables(ROOT / "verify" / "ref" / "tables_v0_lowres", trace_linear=True)
    r_edges = np.linspace(0, 0.05, 41)            # 5 cm: optically thick in lines and continuum
    rho = np.full((1, 40), 1.0); T = np.full((1, 40), 2.0e4); Y = np.ones((1, 40))
    a = fw.band_image(r_edges, [0], rho, T, Y, tab, (510.0, 12.0), np.array([0.0]), stark=True, spectral="v3")
    B = fw.planck_lambda(510e-9, 2.0e4) * 24e-9
    assert 0.9 < a[0, 0] / B <= 1.02


def test_p1_trace_linear_population_proportional_to_Y():
    tab = fw.Tables(ROOT / "verify" / "ref" / "tables_v0_lowres", trace_linear=True)
    ya = tab.axes[2]
    y1 = ya[1]
    rho, T = np.array([1.0]), np.array([1.0e4])
    full = tab("n_Cu0", rho, T, np.array([y1]))[0]
    half = tab("n_Cu0", rho, T, np.array([0.5 * y1]))[0]
    assert abs(half / full - 0.5) < 1e-9
    assert tab("n_Cu0", rho, T, np.array([0.0]))[0] == 0.0


def test_p1_gate_exact_linear_history():
    from lipsim.image import camera
    ts = np.array([0.0, 2.5, 5.0, 7.5, 10.0, 12.5]) * 1e-9
    fr = (3.0 + 2.0e9 * ts)[:, None, None] * np.ones((1, 2, 2))
    g = camera.gate_exact(ts, fr, 1.0e-9, 10e-9)
    assert np.allclose(g, 3.0 + 2.0e9 * 6.0e-9)


def test_p1_T_from_p_inverts_the_eos_table():
    from scipy.interpolate import RegularGridInterpolator
    from lipsim.image.run import T_from_p
    from lipsim.tables.build import read_bin
    d = ROOT / "verify" / "ref" / "tables_v0_lowres"
    ax, f = read_bin(f"{d}/eos.bin")
    lp = RegularGridInterpolator((ax["log10_rho"], ax["log10_T"], ax["Y_cu"]), np.log10(f["p"]))
    rho = np.array([1e-3, 0.1, 3.0]); T = np.array([800.0, 1.2e4, 4.0e4]); Y = np.array([0.0, 0.5, 0.97])
    p = 10.0 ** lp(np.stack([np.log10(rho), np.log10(T), Y], -1))
    assert np.allclose(T_from_p(d, rho, p, Y), T, rtol=1e-8)


def test_formal_foreground_after_opaque_shell():
    """astra 1209-A: an opaque inner shell must not erase the foreground depth of an outer emitting shell."""
    import numpy as np
    tau_sh = np.array([1e17, 1.0, 1.0])
    S = np.array([0.0, 1.0, 0.0])
    ds = np.ones((1, 3))
    out = fw._formal(tau_sh[:, None], S[:, None], ds)[0, 0]
    # near half: shell 1 emits (1 - e^-1) attenuated by shell 2 (e^-1); far half is behind the opaque core
    assert abs(out - (1 - np.exp(-1)) * np.exp(-1)) < 1e-12


def test_stark_widths_only_registry_cu1_lines():
    """astra 1210-G: Stark widths go to exactly the three registry Cu I transitions, never to Cu II/III neighbours."""
    from lipsim.image import forward as fw
    ne = np.array([1e23])
    old = fw.STARK_MATCH
    try:
        fw.STARK_MATCH = "strict"
        assert fw.stark_fwhm_m(515.3238e-9, ne, "Cu", 0)[0] > 0
        assert fw.stark_fwhm_m(515.2902e-9, ne, "Cu", 1)[0] == 0      # Cu II within 0.05 nm: excluded
        assert fw.stark_fwhm_m(515.2817e-9, ne, "Cu", 0)[0] == 0      # other Cu I transition 42 pm away: excluded
        assert fw.stark_fwhm_m(521.7825e-9, ne, "Cu", 2)[0] == 0      # Cu III
        fw.STARK_MATCH = "legacy"
        assert fw.stark_fwhm_m(515.2902e-9, ne)[0] > 0                 # pre-1210-G behaviour reproducible
    finally:
        fw.STARK_MATCH = old
