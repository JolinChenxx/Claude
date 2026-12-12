"""Generate configs/batches/T076_stage1.yaml from frozen results/T076/radius_selection.json."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selection-json", type=Path, default=Path("results/T076/radius_selection.json"))
    ap.add_argument("--out", type=Path, default=Path("configs/batches/T076_stage1.yaml"))
    ap.add_argument("--procs", type=int, default=16)
    a = ap.parse_args(argv)

    sel = json.loads(a.selection_json.read_text(encoding="utf-8"))
    rp = int(sel["primary_R_um"])
    rb = int(sel["bracket_R_um"])

    text = f"""# T076 Stage 1 fixed-source single-factor radiative-transport matrix (PREREG_v0 'P2-rad (T076)').
# Auto-generated from {a.selection_json}: PRIMARY R_p = {rp} um, BRACKET R_p = {rb} um.
# Three members x {a.procs} MPI ranks = {3 * a.procs} cores (runs alongside 16-rank T075 on 64-core workstation).
name: T076_stage1
pluto_exe: D:/sim_tools/pluto_lip/build_v1x6/mpi/pluto.exe
mpiexec: C:/Program Files/Microsoft MPI/Bin/mpiexec.exe
tables: D:/sim_runs/tables/v1e_kz_R{rp}
root: D:/sim_runs/T076
numerics:
  runs:
    - {{id: PE_it8_R{rp}, case: configs/cases/v1rsxgpe_high.yaml, grid: G0wr, nec: trap, tables: D:/sim_runs/tables/v1e_kz_R{rp}, fixed_source_dir: D:/sim_runs/T072/high_xg4pe_C_G0wr/it8/source, tstop_ns: 800, procs: {a.procs}, picard: 8, start_it: 8, src_on: 1, rmax_par: 1000}}
    - {{id: PE_it8_R{rb}, case: configs/cases/v1rsxgpe_high.yaml, grid: G0wr, nec: trap, tables: D:/sim_runs/tables/v1e_kz_R{rb}, fixed_source_dir: D:/sim_runs/T072/high_xg4pe_C_G0wr/it8/source, tstop_ns: 800, procs: {a.procs}, picard: 8, start_it: 8, src_on: 1, rmax_par: 1000}}
    - {{id: C_it5_R{rp}, case: configs/cases/v1rsxgbd_high.yaml, grid: G0wr, nec: trap, tables: D:/sim_runs/tables/v1e_kz_R{rp}, fixed_source_dir: D:/sim_runs/T071/high_xg4bd_C_G0wr/it5/source, tstop_ns: 800, procs: {a.procs}, picard: 5, start_it: 5, src_on: 1, rmax_par: 1000}}
"""
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(text, encoding="utf-8")
    print(f"Wrote {a.out} (primary={rp} um, bracket={rb} um)")


if __name__ == "__main__":
    main()
