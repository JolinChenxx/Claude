"""MPI integration tests. Set LIP_MPI_EXE to a freshly built lip PLUTO and
LIP_TABLES to a table directory containing eos.bin and opt.bin. MPIEXEC defaults to mpiexec.
"""
import os
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
import yaml

from lipsim import params as P
from lipsim.batch import make_ini
from lipsim.io import pluto
from lipsim.tables.build import write_bin
from lipsim.target.model import K_B, Material, ring_area

ROOT = Path(__file__).resolve().parents[1]
DT = 1.e-4  # solver ns
R = np.arange(7) * 1.1e-6


def run(directory, crater, flux, temp, steps):
    if not (os.getenv("LIP_MPI_EXE") and os.getenv("LIP_TABLES")):
        pytest.skip("set LIP_MPI_EXE and LIP_TABLES for MPI integration")
    tab = directory / "lip_tables"
    tab.mkdir()
    for name in ("eos.bin", "opt.bin"):
        shutil.copyfile(Path(os.environ["LIP_TABLES"]) / name, tab / name)
    (tab / "crater.txt").write_text(crater)
    (tab / "crown.txt").write_text("0 0\n1 0\n")
    fields = dict(mdot=0, Tv=6000, rhov=1, uv=100, A=.1, Ts=293.15, mdot_pe=flux, T_pe=temp)
    write_bin(tab / "target_source.bin", {"t": np.array([0., 1.e-9]), "r": R},
              {k: v * np.ones((2, len(R))) for k, v in fields.items()})
    case = P.resolve(yaml.safe_load((ROOT / "configs/cases/v1rsxgpe2_pr_high.yaml").read_text()))
    ini = make_ini(case, "G0wr", "thin", steps * DT, 1, 1000, 0, 1.e-6, 1.e-6)
    for key, value in {"X1-grid": "1 0 16 u 8", "X2-grid": "1 0 16 u 8", "first_dt": DT,
                       "CFL_max_var": 1, "analysis": "0.01 1", "E_PULSE": 0,
                       "DROP_M": 0, "COND_SIG": 0}.items():
        ini = re.sub(rf"(?m)^{key}\s+[^\n]+", f"{key} {value}", ini)
    (directory / "pluto.ini").write_text(ini)
    subprocess.run([os.getenv("MPIEXEC", "mpiexec"), "-n", "2", os.environ["LIP_MPI_EXE"],
                    "-dec", "2", "1"], cwd=directory, check=True, timeout=60)
    return np.genfromtxt(directory / "budget.csv", names=True, delimiter=",")[-1]


@pytest.mark.parametrize("change_ns", [0.5 * DT, 1.5 * DT])
def test_wall_split_order(tmp_path, change_ns):
    crater = f"0 0 4\n{change_ns} 0 4\n{change_ns + .01 * DT} .3 4\n1 .3 4\n"
    b = run(tmp_path, crater, 1000., 7020., 5)
    assert b["M_src"] > 0 and b["M_Cu_wall_unplaced"] == 0
    assert b["M_Cu"] == pytest.approx(b["M_src"], rel=1.e-8, abs=0)


def test_pe_annular_closure(tmp_path):
    mat = Material()
    temp = np.where(np.arange(len(R)) % 2, mat.T_cap, .995 * mat.Tc)
    flux = mat.pe_capacity_at(temp)
    b = run(tmp_path, "0 1.5 3.5\n1 1.5 3.5\n", flux, temp, 1)
    edges = np.r_[0., (R[:-1] + R[1:]) / 2, R[-1] + (R[-1] - R[-2]) / 2]
    faces = np.arange(17) * .5e-6
    r = (faces[:-1] + faces[1:]) / 2
    lo = np.maximum(faces[:-1, None], edges[:-1])
    hi = np.minimum(faces[1:, None], edges[1:])
    overlap = np.maximum(0., hi**2 - lo**2)
    overlap[(r >= 3.5e-6) & (r < 5.e-6)] = 0
    open_area = overlap.sum(axis=0)
    share = np.divide(overlap, open_area, out=np.zeros_like(overlap), where=open_area > 0)
    mass = flux * ring_area(R) * DT * 1.e-9
    rho = mat.psat(temp) * mat.m_atom / (K_B * temp)
    kin = .5 * mass * (flux / rho)**2
    remapped = share @ mass
    cap = np.pi * np.diff(faces**2) * mat.pe_capacity_at(np.interp(r, R, temp)) * DT * 1.e-9
    admitted = np.minimum(remapped, cap)
    fraction = np.divide(admitted, remapped, out=np.zeros_like(r), where=remapped > 0)
    for prefix, delivered, clipped, masked in [
        ("M_pe", admitted.sum(), (remapped - admitted).sum(), mass[open_area == 0].sum()),
        ("Ekin_pe", fraction @ (share @ kin), (1 - fraction) @ (share @ kin), kin[open_area == 0].sum()),
    ]:
        assert min(delivered, clipped, masked) > 0
        np.testing.assert_allclose([b[prefix], b[prefix+"_capped"], b[prefix+"_unplaced"]],
                                   [delivered, clipped, masked], rtol=1.e-8, atol=0)
    grid = pluto.read_grid(tmp_path / "grid.out")
    last = pluto.read_index(tmp_path / "dbl.out")[-1][0]
    v = pluto.read_snapshot(tmp_path, last, grid).vars
    column_cu = ((v["rho"] * v["tr1"]).sum(axis=0) * .5e-6) * np.pi * np.diff(faces**2)
    np.testing.assert_allclose(column_cu, admitted, atol=mass.sum()*1.e-6, rtol=1.e-5)
