# T078 v1x9 confirmation gate

## Run identity and duplicate resolution
Both live attempts used the same `D:\sim_runs\T078_it12.yaml`: it12 from T077 it11, relax 0.25, 800 ns, 16 ranks, and `-dec 16 1`. The run directories were distinct fresh paths (`..._r1\it12` and `..._r2\it12`); both source NPZs contained `Mpe_cum` and `Kpe_cum`, and both preflight logs confirmed source construction. Each MPI group had 16 ranks. Kept the earlier `r1` attempt as the original run; stopped the duplicate `r2` to remove redundant work, retaining all files. Stopped wrapper 53100, MPI parent 50448, and the 16 ranks launched 14:39:29 (PIDs 47460,21948,25464,47856,37728,54100,25908,13580,24904,24452,49224,7076,51820,44860,48300,45728).

## Validation
- Build: v1x9 build job exit 0.
- C-kernel tests: final correctly provisioned rerun: **2 passed**. An earlier attempt failed `tests/test_c_kernels.py::test_c_tables_match_python` because the reference `eos.bin` fixture was absent; it passed on the later rerun.
- MPI integration: **9 passed, 1 failed**. Sole assertion failure was `tests/test_wall_pe_mpi.py::test_restart_across_wall_transition[4-1e-08]`: `E_wall_unplaced` actual −2.964688e−26 vs reference −1.482344e−26 (the approved even-step roundoff).
- An earlier MPI attempt had a harness `KeyError: LIP_TABLES`; rerunning with `LIP_TABLES` set removed that setup failure.
- Full `pytest -q` did not complete: Python terminated during test collection with Windows fatal exception `0xc06d007f`, in `numpy.linalg.eigvalsh` called by `numpy.polynomial.legendre.leggauss`, while importing `tests/test_image.py` through `lipsim.image.forward` / `lipsim.optics.props`. No optics order test result was produced. This is an additional, unapproved validation failure (not either accepted test failure).

Per the test-gate instruction, stopped the remaining T078 run and retained its data. Stopped wrapper 54240, MPI parent 14244, and its 16 ranks launched 14:32:58 (PIDs 47272,54264,49652,10560,22660,44068,49168,53764,51796,17324,24180,7096,25304,44204,49028,54096). No T077 processes were touched. No T078 solver ranks remain active.
