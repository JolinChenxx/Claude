"""Numerical equivalence tests for optimized v3 axisymmetric & active-shell transfer."""
from __future__ import annotations

import numpy as np

from lipsim.eos import mixture as mx
from lipsim.image import forward as fw
from lipsim.optics import props


class _MockTab:
    f = {"dchi_eV": True}

    def __init__(self, rho_hot=0.1, T_hot=22000.0):
        self.st_hot = mx.equilibrium(rho_hot, T_hot, 1.0)
        self.st_cold = mx.equilibrium(1.2, 300.0, 0.0)

    def ion_charges(self):
        return [1, 2, 3]

    def __call__(self, name, rho_, T_, Y_):
        hot = T_ > 1000.0
        if name == "ne":
            return np.where(hot, self.st_hot.ne, max(self.st_cold.ne, 1e-300))
        if name == "dchi_eV":
            return np.where(hot, self.st_hot.dchi_eV, 0.0)
        if name.startswith("nion_z"):
            z = int(name[6:])
            vh = sum(float(self.st_hot.n.get(f"{el}+{z}", 0.0)) for el in ("Cu", "N", "O", "Ar"))
            return np.where(hot, max(vh, 1e-300), 1e-300)
        if name.startswith("nQ_"):
            el = name[3:-1]
            z = int(name[-1])
            vh = float(self.st_hot.n.get(f"{el}+{z}", 0.0)) / max(float(self.st_hot.Q.get(el, [1] * 6)[z]), 1e-300) if el in self.st_hot.Q else 0.0
            return np.where(hot, max(vh, 1e-300), 1e-300)
        return np.full_like(T_, 1e-300)


def test_v3_axisymmetry_active_shell_and_thin_bound():
    old_src = props.LINE_SOURCE
    try:
        props.set_line_source("nist")
        r_edges = np.linspace(0.0, 400e-6, 81)
        rc = 0.5 * (r_edges[1:] + r_edges[:-1])
        x = (np.arange(41) - 20) * 10e-6
        T = np.array([
            np.where(rc < 100e-6, 22000.0, 300.0),
            np.full_like(rc, 300.0),
        ])
        rho = np.where(T > 1000.0, 0.1, 1.2)
        Y = np.where(T > 1000.0, 1.0, 0.0)
        tab = _MockTab()
        sa = fw.band_image(r_edges, np.array([0.0, 1.0]), rho, T, Y, tab, (510.0, 12.0), x,
                           self_absorption=True, stark=True, spectral="v3")
        thin = fw.band_image(r_edges, np.array([0.0, 1.0]), rho, T, Y, tab, (510.0, 12.0), x,
                             self_absorption=False, stark=True, spectral="v3")
        # Exact mirror symmetry across x = 0
        assert np.array_equal(sa[:, ::-1], sa)
        # Self-absorbed never exceeds thin
        assert (sa <= thin * (1.0 + 1e-9)).all()
        # Rays outside active core radius are zero
        assert np.all(sa[0, np.abs(x) >= 100e-6] == 0.0)
        assert np.all(sa[1] == 0.0)
        # Positive emission inside core
        assert sa[0, 20] > 0.0
        # Compare positive half vs asymmetric x input (no symmetry deduplication)
        x_asym = np.array([0.0, 10e-6, 25e-6, 55e-6, 95e-6, 150e-6])
        sa_a = fw.band_image(r_edges, np.array([0.0]), rho[:1], T[:1], Y[:1], tab, (510.0, 12.0), x_asym,
                             self_absorption=True, stark=True, spectral="v3")
        assert np.allclose(sa_a[0, [0, 1, 5]], sa[0, [20, 21, 35]], rtol=1e-13, atol=0.0)
    finally:
        props.set_line_source(old_src)
