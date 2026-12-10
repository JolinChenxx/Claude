"""Unit tests for T075 wall-pressure Picard relaxation in lipsim.target.build."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import yaml

from lipsim.target import build as tb
from lipsim.tables.build import read_bin


def _write_case(path: Path, relax: bool) -> Path:
    cfg = {
        "name": "test_pwall_relax",
        "laser": {"energy": "@E_pulse_high", "diameter_1e2": "@D_beam_high", "fwhm": "@tau_fwhm"},
        "target": {"back_pressure": True, "phase_explosion": "near_critical"},
        "numerics": {"rings": 4, "r_max_over_w": 2.5, "t_end_ns": 5.0, "dt_ns": 0.5,
                     "picard_relax": 0.5, "pwall_relax": relax},
    }
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    return path


def _make_run_dir(root: Path, p_const: float, prev_p_used: float | None = None,
                  shielding_from: Path | None = None, it: int = 0) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    src = root / "source"
    src.mkdir(exist_ok=True)
    t = np.linspace(0.0, 5.0e-9, 11)
    r = np.linspace(0.0, 2.5 * 1.1e-5, 4)
    trans = np.ones((len(t), len(r)))
    pwall = np.full((len(t), len(r)), p_const)
    np.savez_compressed(root / "surface_transmission.npz", t=t, r=r, trans=trans, pwall=pwall)
    npz_kwargs = {"t": t, "r": r, "trans_used": trans}
    if prev_p_used is not None:
        npz_kwargs["pwall_used"] = np.full((len(t), len(r)), prev_p_used)
    np.savez_compressed(src / "target_source.npz", **npz_kwargs)
    meta = {"picard_iteration": it, "shielding_from": str(shielding_from) if shielding_from else None}
    (src / "source_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    return root


def test_pwall_relax_and_legacy_fallback(tmp_path: Path):
    # 1. Default (pwall_relax=False) keeps unrelaxed pwall and persists pwall_used
    c_off = _write_case(tmp_path / "case_off.yaml", relax=False)
    r_prev = _make_run_dir(tmp_path / "run_it0", p_const=100.0e6, prev_p_used=20.0e6, it=0)
    out_off = tmp_path / "out_off"
    tb.main(["--case", str(c_off), "--out", str(out_off), "--shielding", str(r_prev)])
    d_off = np.load(out_off / "target_source.npz")
    m_off = json.loads((out_off / "source_meta.json").read_text())
    assert "pwall_used" in d_off.files
    _, binary = read_bin(out_off / "target_source.bin")
    for name in ("Mpe_cum", "Kpe_cum"):
        np.testing.assert_array_equal(binary[name], d_off[name])
    assert np.allclose(d_off["pwall_used"], 100.0e6)
    assert m_off["wall_pressure_relaxed"] is False
    assert m_off["pwall_prev_source"] == "unrelaxed"

    # 2. Relaxed with pwall_used present -> 0.5 * (20 + 100) = 60 MPa
    c_on = _write_case(tmp_path / "case_on.yaml", relax=True)
    out_on = tmp_path / "out_on"
    tb.main(["--case", str(c_on), "--out", str(out_on), "--shielding", str(r_prev)])
    d_on = np.load(out_on / "target_source.npz")
    m_on = json.loads((out_on / "source_meta.json").read_text())
    assert np.allclose(d_on["pwall_used"], 60.0e6)
    assert m_on["wall_pressure_relaxed"] is True
    assert m_on["pwall_prev_source"] == "prev_npz:pwall_used"
    assert np.isclose(m_on["pwall_max_diff_Pa"], 80.0e6)

    # 3. Legacy restart without pwall_used in prev npz reconstructs from shielding_from
    r_old = _make_run_dir(tmp_path / "run_legacy_it7", p_const=40.0e6, prev_p_used=None, it=7)
    r_it8 = _make_run_dir(tmp_path / "run_legacy_it8", p_const=200.0e6, prev_p_used=None,
                          shielding_from=r_old, it=8)
    out_leg = tmp_path / "out_leg"
    tb.main(["--case", str(c_on), "--out", str(out_leg), "--shielding", str(r_it8)])
    d_leg = np.load(out_leg / "target_source.npz")
    m_leg = json.loads((out_leg / "source_meta.json").read_text())
    assert np.allclose(d_leg["pwall_used"], 120.0e6)
    assert m_leg["pwall_prev_source"] == "legacy_shielding_from"
    assert np.isclose(m_leg["pwall_max_diff_Pa"], 160.0e6)


@pytest.mark.parametrize("source", ["pwall_used", "legacy pwall"])
def test_invalid_historical_pressure(tmp_path, source):
    case = _write_case(tmp_path / "case.yaml", relax=True)
    old = _make_run_dir(tmp_path / "older", p_const=float("nan"))
    prev = _make_run_dir(tmp_path / "prev", p_const=1e5, shielding_from=old,
                         prev_p_used=-1.0 if source == "pwall_used" else None)
    with pytest.raises(ValueError, match=source):
        tb.main(["--case", str(case), "--out", str(tmp_path / "out"), "--shielding", str(prev)])


def test_surface_feedback_uses_latest_restart_segment(tmp_path):
    from lipsim.batch import merge_surftrans
    (tmp_path / "surftrans_000.txt").write_text("0 1 0.1 10\n")
    (tmp_path / "surftrans_seg000010_000.txt").write_text("0 1 0.2 20\n")
    (tmp_path / "surftrans_seg000008_000.txt").write_text("0 1 0.8 80\n")
    result = np.load(merge_surftrans(tmp_path))
    assert result["trans"][0, 0] == .2
    assert result["pwall"][0, 0] == 20
