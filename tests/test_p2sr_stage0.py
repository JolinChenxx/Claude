"""P2-SR Stage 0 analysis on synthetic data: with x_p = 0.9 F_p everywhere, all three projections must give
pwall_rel_l2 ~= 0.1, and with no covered columns the covered share must be zero."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("scipy")
REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("p2sr_stage0", REPO / "scripts/p2sr_stage0.py")
s0 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s0)


def P(t, r):
    return 1e8 * (1 + np.sin(t / 3e-9)) * np.exp(-(r / 20e-6) ** 2)


def test_stage0_synthetic(tmp_path, capsys):
    run = tmp_path / "run"
    run.mkdir()
    tg = np.arange(0, 20.0001, 0.05) * 1e-9
    rg = np.linspace(0, 30e-6, 16)
    T, R = np.meshgrid(tg, rg, indexing="ij")
    np.savez(tmp_path / "src.npz", t=tg, r=rg, pwall_used=0.9 * P(T, R), trans_used=np.ones_like(T))
    ru = (np.arange(12) + 0.5) * 2.5e-6
    with open(run / "surftrans_000.txt", "w") as f:
        for t in np.arange(0, 20.0001, 0.5) * 1e-9:
            for r in ru:
                f.write(f"{t:.6e} {r:.6e} 0.9 {P(t, r):.6e}\n")
    with open(run / "obs_source_000.txt", "w") as f:
        for t in np.arange(0, 20e-9, 0.013e-9):
            for r in ru:
                f.write(f"{t:.9e} 1.3e-11 {r:.6e} 0.9 {P(t + 0.65e-11, r):.6e} 0 0\n")
    out = tmp_path / "rep.md"
    s0.main([str(run), str(tmp_path / "src.npz"), "--out", str(out)])
    rows = [ln for ln in out.read_text().splitlines() if ln.startswith("| A") or ln.startswith("| B") or ln.startswith("| C")]
    assert len(rows) == 3
    for ln in rows:
        cells = [c.strip() for c in ln.strip("|").split("|")]
        support, rel, share_cov = float(cells[1]), float(cells[2]), float(cells[4])
        assert support > 0.9
        assert abs(rel - 0.1) < 0.02, ln
        assert share_cov == 0.0
