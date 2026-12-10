# T078 v1x9 test gate — update

- Date: 2026-12-10 (UTC+8)
- Ruling: The earlier `0xc06d007f` failure is treated as an environment fault per user decision. r1/r2 data and state were retained; the clean r3 attempt below uses the same v1x9 settings and source.

## Fresh full-suite retry
A fresh PowerShell process ran `pytest -q` with `OPENBLAS_NUM_THREADS=1` and `MKL_NUM_THREADS=1` against checkout `D:\sim_tools\T078_fix_91561` (commit `91561f303b63a2399aac9665ebacfe71a0d03278`). Collection still aborted with Windows fatal exception `0xc06d007f` in NumPy `linalg.eigvalsh` called by `numpy.polynomial.legendre.leggauss` during `tests/test_image.py` import. Limiting BLAS threads did not resolve the environment fault. Logs: `D:\sim_runs\T078_pytest_limited.stdout.log` and `D:\sim_runs\T078_pytest_limited.stderr.log`.

## Requested fallback checks
- `pytest -q tests/test_image.py`: **16 passed** (fresh PowerShell, both thread limits set).
- `python -c "import numpy; numpy.polynomial.legendre.leggauss(8)"`: **exit 0**, `NUMPY_LEGGAUSS_OK` (same thread limits).

## New clean solver attempt
Launched with `scripts/win/job.ps1` as job `T078_picard_r3`, using a distinct config `D:\sim_runs\T078_it12_r3.yaml` and clean output `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it12`. Configuration is v1x9, seeded from `D:\sim_runs\T077\pe2_thin_G0wr\it11`, relax 0.25, 16 ranks, `-dec 16 1` through the existing Picard driver. No r1/r2 data was modified. At report time, the driver had completed source construction and MPI had started; initial budget advanced to about 28.5 ns. 32 T077 ranks were also live, for 48 solver ranks total; no T077 process was changed. No real assertion failure was observed, so the run was not stopped.
