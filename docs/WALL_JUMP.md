# Floor temperature jump for molecular air (variant W, branch wall-jump)

On only when `lip_tables/wall_jump.txt` (alpha) exists; without it the solver is commit 2126881a, bit for bit. Runs with a
source table and, since branch sync-wall, with the step-synchronous coupling (`sync.txt`); refused on restart. Registration: PREREG_v0
"W: temperature jump" (2026-12-23) and "SW" (2026-12-24, both together).

**Law** (`pluto/lip/lip_wall.c`). delta = floor spacing / 2, all coefficients frozen at the gas state before the exchange:

    h_FM = [2 alpha/(2 - alpha)] sum_s n_s sqrt(k T/(2 pi m_s)) 3 k      s = N2, O2, NO
    H_m  = 1/(delta/kappa_m + 1/h_FM)                                    0 if either factor is 0
    rho [e(T') - e(T)] dz = -dt [H_m + kappa_other/delta] (T' - T_w)     one gas temperature, root to round-off

kappa_m = share x the unchanged interpolated kappa; kappa_other (Cu, N, O, Ar, electrons) keeps the parent law. If the net cooling
exceeds the energy left after radiation, both channels are scaled by the same ratio. alpha: registry `wall_accommodation_air`,
0.698 (C1W-lo) and 0.823 (C1W-hi), always both. Cells without molecules run the parent's
code; with round-off traces of air (1 - Y ~ 1e-15) the root is only found more tightly than the parent's 1e-9.

**Side table** (`python -m lipsim.tables.wall_air`). Same nodes and equilibrium as opt.bin: `km_share`, molecules per kg of gas
(`N_N2`, `N_O2`, `N_NO`; times rho gives n_s and keeps the density scaling between nodes), a copy of the parent's kappa and a trailer
with version and SHA-256 of the parent. The solver refuses a table whose axes or kappa differ from the loaded opt.bin. The command
recomputes kappa, p and e at every node, prints the difference from the archived tables and writes nothing above 1e-6 (numerical).

**Record** `walljump.bin` (0.5 ns bins, per floor column): applied and withheld heat of each channel, T_w, T_g, jump length/delta,
v_z/sqrt(2kT/m_N2), molecular share of the air. Columns with centre beyond the last target ring are the exterior (T_AMB), as in the
parent. `python -m lipsim.io.walljump <run>` prints the totals by support and channel against `E_wall`.

## Run recipe (109C, both members, same inputs as C1)

C1 = `D:\sim_runs\SYNC_1223\C1\run_16x1`; repository at the tip of this branch, usual lipsim Python with `PYTHONPATH=src`, same compiler as C1.

1. Build: `python scripts/build_pluto.py --problem pluto/lip --out <build> --platform windows --mpi --eos pvte --tc --extra-obj
   lip_tables.o lip_physics.o lip_glue.o`. `build_provenance.json` must show `lip_T_from_prim_read_as: double`.
2. For each of `C1W_lo`, `C1W_hi`, `C1W_off` make a new directory with copies of C1's `pluto.ini`, `lip_tables` and `source`; check them
   against C1's `input_sha256.csv`. No output files of C1.
3. Side table, once per member (about 13 CPU minutes, so 1 minute on 16 cores):
   `python -m lipsim.tables.wall_air --tables <dir>\lip_tables --config configs/tables/v1d_kz.yaml --member lo --workers 16` (`hi` for the other).
   Exit code 0 required; keep the printed parent difference. `wall_air.bin` must have the same hash in both members.
4. Parent check: run `C1W_off` (no `wall_jump.txt`) with `tstop 60` in its `pluto.ini`. All `budget.csv` rows before 60 ns must equal C1's byte
   for byte (the last row differs, the final step is clipped). Stop here if not.
5. In `C1W_lo` and `C1W_hi`: `mpiexec -n 16 <build>\pluto.exe -dec 16 1`, tstop 800 as archived, as a one-shot scheduled task. C1 took 2.3 h.
   The log must show `floor temperature jump for molecular air, alpha = ...`.
6. `python -m lipsim.io.walljump <dir>` for both; `difference_over_absolute` must be below 1e-10. Then image and score as C1. Report both members together.

## Verification (`tests/test_wall_jump.py`)

Kernels need a C compiler; the PLUTO part needs `LIP_SERIAL_EXE`, `LIP_FROZEN_EXE` (build of 2126881a), `LIP_TABLES` (with `LIP_CONFIG`), and
`LIP_MPI_EXE`, `MPIEXEC` for ranks. 23 December, low-resolution tables, value (limit): energy moment 1.2e-14 (1e-9), implicit cell 4.4e-13
(1e-9), limiting laws 1.0e-6 (2e-6), slab with two jumps 8e-14 (1e-8), limiter 7e-17 (1e-10), booking against the gas debit 1.8e-11
(1e-10), 2 and 3 ranks 1.5e-11 (1e-10), time order 0.90 and 0.96 on the rings, 0.95 and 0.97 outside (0.9), floor spacing last pair
4.1% lo, 3.2% hi (5%). Off = parent byte for byte, also over 45 ns with laser, evaporation and crater.

**With the synchronous coupling** (`tests/test_sync_wall.py`; builds of f7a530dd and 83b49f23 as `LIP_FROZEN_EXE`, `LIP_PARENT_EXE`). Live runs to 60 ns at 0.05 ns,
1 um cells, no droplets: without `wall_jump.txt` byte for byte both references; `budget.csv`, `walljump.bin` and the journal's `wall_J` agree to 1.4e-11 of the
absolute heat (1e-10); with `wall_heat 1` the rings get back exactly the booked heat of every interval but the last, with 0 none. `scripts/score_sync.py`
fails such a run on "lip_tables complete" only, because it does not list `wall_jump.txt` and `wall_air.bin`; `scripts/win/run_sync.py` does not copy them.

Limits of the claim:
- **No kinetic benchmark** (item 3 of the specification) has been made. The members are a sensitivity pair.
- **No grid limit of its own.** Both channels share one gas temperature, and kappa_other has no jump. As delta falls below the jump length,
  kappa_other/delta grows without bound and carries the heat that the molecular channel no longer does. In the test box (4000 K air, alpha
  0.698) the exterior share of kappa_other is 0.33, 0.33, 0.36, 0.41 at floor spacings 0.5, 0.25, 0.125, 0.0625 um, and successive
  heat histories differ by 2.4, 2.7, 3.5% (exterior) and 3.6, 4.0, 4.8% (rings): inside the 5% gate, but not decreasing. The
  effect of W therefore belongs to the spacing of C1 (0.25 um).
- The 16x1 ledger check, the spacing refinement on the production grid and the re-evaluation with a heated exterior are workstation work.
