"""Unit tests for Kurucz radiative/Stark damping preservation and uniform-sphere beta(t)."""
from __future__ import annotations

import numpy as np

from lipsim.eos import kurucz_io as kz, nist_io
from lipsim.optics import props


def test_kurucz_damping_preserved_and_merged():
    for z, code in kz.CODES.items():
        L = kz.read_gf(kz.KURUCZ / "src" / f"gf{code}.pos", f"Cu {z}")
        assert L.log_grad is not None and L.log_gstark is not None
        assert len(L.log_grad) == len(L.A) and len(L.log_gstark) == len(L.A)
        assert np.all(np.isfinite(L.log_gstark))
        assert np.all(L.log_gstark != 0.0)
    # Check merge preserves Kurucz damping on matched NIST Cu I / Cu II transitions
    for sp, code in (("I", "2900"), ("II", "2901")):
        n = nist_io.read_lines(props.NIST / f"Cu_{sp}_lines.tsv", f"Cu {sp}")
        k = kz.read_gf(kz.KURUCZ / "src" / f"gf{code}.pos", f"Cu {sp}")
        m = kz.merge(n, k)
        assert m.log_gstark is not None and len(m.log_gstark) == len(m.A)
        # Most NIST lines match Kurucz and inherit finite Stark damping
        matched_frac = float(np.isfinite(m.log_gstark[:len(n.A)]).mean())
        assert matched_frac > 0.85


def test_beta_sphere_asymptotics():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from rad_transport_bench import beta_sphere
    vals = beta_sphere([0.0, 1e-5, 1e-3, 100.0, 1e4])
    assert vals[0] == 1.0
    assert np.isclose(vals[1], 1.0 - 0.75e-5, rtol=1e-9)
    assert np.isclose(vals[2], 1.0 - 0.75e-3 + 0.4e-6, rtol=1e-7)
    assert np.isclose(vals[3], 0.75 / 100.0, rtol=1e-3)
    assert np.isclose(vals[4], 0.75 / 1e4, rtol=1e-5)
