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


def solve(directory, *args):
    subprocess.run([os.getenv("MPIEXEC", "mpiexec"), "-n", "2", os.environ["LIP_MPI_EXE"],
                    "-dec", "2", "1", *args], cwd=directory, check=True, timeout=60)
    segments = sorted(directory.glob("budget.seg*.csv"))
    budget = segments[-1] if segments else directory / "budget.csv"
    return np.genfromtxt(budget, names=True, delimiter=",")[-1]


def run(directory, crater, flux, temp, steps, times=None, cumulative=True, v2=True, first_dt=DT):
    if not (os.getenv("LIP_MPI_EXE") and os.getenv("LIP_TABLES")):
        pytest.skip("set LIP_MPI_EXE and LIP_TABLES for MPI integration")
    tab = directory / "lip_tables"
    tab.mkdir(parents=True)
    for name in ("eos.bin", "opt.bin"):
        shutil.copyfile(Path(os.environ["LIP_TABLES"]) / name, tab / name)
    (tab / "crater.txt").write_text(crater)
    (tab / "crown.txt").write_text("0 0\n1 0\n")
    fields = dict(mdot=0, Tv=6000, rhov=1, uv=100, A=.1, Ts=293.15)
    if v2:
        fields.update(mdot_pe=flux, T_pe=temp)
    times = np.array([0., 1.e-9]) if times is None else times
    fields = {k: np.broadcast_to(v, (len(times), len(R))) for k, v in fields.items()}
    if cumulative and v2:
        mass = fields["mdot_pe"] * np.diff(times, prepend=times[0])[:, None]
        mat = Material()
        rho = mat.psat(temp) * mat.m_atom / (K_B * temp)
        fields["Mpe_cum"] = np.cumsum(mass, axis=0)
        fields["Kpe_cum"] = np.cumsum(.5 * mass * (flux / rho)**2, axis=0)
    write_bin(tab / "target_source.bin", {"t": times, "r": R}, fields)
    case = P.resolve(yaml.safe_load((ROOT / "configs/cases/v1rsxgpe2_pr_high.yaml").read_text()))
    ini = make_ini(case, "G0wr", "thin", steps * DT, 1, 1000, 0, 1.e-6, 1.e-6)
    for key, value in {"X1-grid": "1 0 16 u 8", "X2-grid": "1 0 16 u 8", "first_dt": first_dt,
                       "CFL_max_var": 1, "analysis": "0.01 1", "E_PULSE": 0,
                       "DROP_M": 0, "COND_SIG": 0}.items():
        ini = re.sub(rf"(?m)^{key}\s+[^\n]+", f"{key} {value}", ini)
    (directory / "pluto.ini").write_text(ini)
    return solve(directory)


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
    cap = np.pi * (overlap @ mat.pe_capacity_at(temp)) * DT * 1.e-9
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


def test_release_books_ambient(tmp_path):
    b = run(tmp_path, f"0 .3 4\n{.5 * DT} .3 4\n{DT} 0 4\n1 0 4\n", 0., 7020., 4, v2=False)
    initial = np.genfromtxt(tmp_path / "budget.csv", names=True, delimiter=",")[0]
    for inventory, refill in [("M_total", "M_wall_refill"), ("E_internal", "E_wall_refill")]:
        assert b[refill] > 0
        np.testing.assert_allclose(b[inventory] - initial[inventory], b[refill], rtol=1.e-6, atol=0.)
    assert b["M_src"] == b["M_Cu"] == 0


def test_substep_pulse_and_inactive_donor(tmp_path):
    times = np.array([0., .2, .3, 1.]) * DT * 1.e-9
    flux = np.zeros((len(times), len(R)))
    flux[2, 3] = 1200.  # target row 2 owns (.2, .3]; both hydro endpoints see zero flux
    energies = []
    for inactive_T in [7020., 7780.]:
        temp = np.full_like(flux, inactive_T)
        temp[2, 3] = 7450.
        b = run(tmp_path / str(inactive_T), "0 0 4\n1 0 4\n", flux, temp, 2, times, cumulative=True)
        mass = flux[2, 3] * (times[2] - times[1]) * ring_area(R)[3]
        mat = Material()
        rho = mat.psat(temp[2, 3]) * mat.m_atom / (K_B * temp[2, 3])
        np.testing.assert_allclose([b["M_pe"], b["Ekin_pe"]], [mass, .5*mass*(flux[2, 3]/rho)**2],
                                   rtol=1.e-9, atol=0.)
        energies.append(b["E_src"] - b["Ekin_pe"])
    assert energies[0] > 0 and energies[0] == energies[1]


def test_v2_without_cumulative_fields_requires_rebuild(tmp_path):
    from lipsim.target.build import write_bin
    tab = tmp_path / "lip_tables"
    tab.mkdir()
    for name in ("eos.bin", "opt.bin"):
        shutil.copyfile(Path(os.environ["LIP_TABLES"]) / name, tab / name)
    (tab / "crater.txt").write_text("0 0 4\n1 0 4\n")
    (tab / "crown.txt").write_text("0 0\n1 0\n")
    fields = dict(mdot=0, Tv=6000, rhov=1, uv=100, A=.1, Ts=293.15, mdot_pe=1, T_pe=7020)
    write_bin(tab / "target_source.bin", {"t": np.array([0., 1.e-9]), "r": R},
              {k: np.full((2, len(R)), v) for k, v in fields.items()})
    (tmp_path / "pluto.ini").write_text(make_ini(
        P.resolve(yaml.safe_load((ROOT / "configs/cases/v1rsxgpe2_pr_high.yaml").read_text())),
        "G0wr", "thin", DT, 1, 1000, 0, 1.e-6, 1.e-6))
    proc = subprocess.run([os.environ["LIP_MPI_EXE"], "-dec", "1", "1"], cwd=tmp_path,
                          capture_output=True, text=True, timeout=30)
    assert proc.returncode != 0
    message = "\n".join(path.read_text(errors="replace") for path in tmp_path.glob("*.log"))
    assert "lacks Mpe_cum/Kpe_cum" in message


def test_pe_cap_is_invariant_to_target_row_split(tmp_path):
    mat = Material()
    times = np.array([0., .5, 1.]) * DT * 1.e-9
    flux = np.zeros((len(times), len(R)))
    temp = np.full_like(flux, mat.T_cap)
    flux[1] = .9 * mat.pe_capacity_at(temp[1])
    flux[2] = mat.pe_capacity_at(temp[2])
    crater = "0 0 4\n1 0 4\n"
    one = run(tmp_path / "one", crater, flux, temp, 1, times, first_dt=DT)
    split = run(tmp_path / "split", crater, flux, temp, 2, times, first_dt=.5*DT)
    for key in ("M_pe", "M_pe_capped", "Ekin_pe", "Ekin_pe_capped", "E_src"):
        np.testing.assert_allclose(one[key], split[key], rtol=2.e-6, atol=1.e-32, err_msg=key)


@pytest.mark.parametrize(("cut", "tolerance"), [(3, 2.e-6), (4, 1.e-8)])
def test_restart_across_wall_transition(tmp_path, cut, tolerance):
    crater = "".join(f"{t*DT} {depth} 4\n" for t, depth in
                     [(0, 0), (.9, 0), (1, .3), (1.9, .3), (2, 0), (cut-.1, 0), (cut, .3), (8, .3)])
    ref = run(tmp_path / "full", crater, 1000., 7020., 8)
    part = tmp_path / "restart"
    before = run(part, crater, 1000., 7020., cut)
    assert before["M_pe"] > 0 and before["M_wall_refill"] > 0
    ini = part / "pluto.ini"
    ini.write_text(re.sub(r"(?m)^tstop\s+[^\n]+", f"tstop {8*DT}", ini.read_text()))
    index = pluto.read_index(part / "dbl.out")[-1][0]
    resumed = solve(part, "-restart", str(index))
    for name in ref.dtype.names:
        np.testing.assert_allclose(resumed[name], ref[name], rtol=tolerance, atol=1.e-32, err_msg=name)
    def final_fields(directory):
        grid = pluto.read_grid(directory / "grid.out")
        last = pluto.read_index(directory / "dbl.out")[-1][0]
        return pluto.read_snapshot(directory, last, grid).vars
    expected, actual = final_fields(tmp_path / "full"), final_fields(part)
    for name in ("rho", "prs", "vx1", "vx2", "tr1"):
        field_tolerance = tolerance if cut % 2 else 1.e-10
        np.testing.assert_allclose(actual[name], expected[name], rtol=field_tolerance, atol=1.e-13, err_msg=name)


def test_moving_wall_restart_requires_checkpoint_sidecar(tmp_path):
    crater = "0 0 4\n1 0 4\n"
    run(tmp_path, crater, 0., 7020., 3, v2=False)
    sidecars = list(tmp_path.glob("lip_restart.*.txt"))
    assert sidecars
    sidecars[-1].unlink()
    ini = tmp_path / "pluto.ini"
    ini.write_text(re.sub(r"(?m)^tstop\s+[^\n]+", f"tstop {5*DT}", ini.read_text()))
    index = pluto.read_index(tmp_path / "dbl.out")[-1][0]
    with pytest.raises(subprocess.CalledProcessError):
        solve(tmp_path, "-restart", str(index))
    message = "\n".join(path.read_text(errors="replace") for path in tmp_path.glob("pluto.*.log"))
    assert "moving-wall restart requires lip_restart" in message
