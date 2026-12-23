# Locally implicit conduction and Cu diffusion for the S-v1a wall (branch wall-implicit)

Written before any test. Status of the tests: `results/WALL_IMPLICIT/`.

## Problem
At 84.0-84.5 ns one near-empty cell at (12.75, 2.625) um beside the moving wall has receiving rates of up to 5.4e7 /ns
(conduction) and 3.4e7 /ns (Cu diffusion). `NextTimeStep` limits dt to rmax_par cfl_par / max rate (rmax_par 1000,
cfl_par 0.4), so dt fell to 7.4e-6 ns while hydro and sources allow 2.8e-3 to 5.2e-3 ns (T117 frame-85 log). Both rates limit it, so
a heat-flux limiter alone would not help (astra 1223-C).

## Base
S-v1a at ws HEAD (`pluto/lip`, last solver commit 9f9153f6, T118). T115 production is 3e35f178 and frozen T117 is cce6d7c0;
rkl.c, parabolic_update.c and tc_flux.c are the same at cce6d7c0 and here. The T119 combined build adds
`results/S-v1a_gates/T119/H2/H2_on_combined.diff`, which this branch does not touch. All of them contain the lip_T_from_prim prototype.

## Method
On only if `lip_tables/implicit.txt` exists and contains `stiff_cells 1`. No model input changes.

1. **Stiff set.** At the start of each RKL call the existing receiving rates R (conduction and Cu) are evaluated once.
   A cell is stiff if `max(R) * dt * cfl_max_var > rmax_par * cfl_par`. This is exactly the condition under which the cell would keep the
   next step from growing. It uses only numerical controls. No location, time or physical result enters.
   A cell with a physical-boundary face that carries a non-zero gradient is not eligible and stays explicit.
2. **Faces.** All faces of stiff cells are implicit. Their flux and their rate contribution are zero in every explicit RKL stage, so each face is
   counted once. Wall faces stay closed to heat and Cu.
3. **Splitting.** Implicit faces dt/2, RKL on the other faces dt, implicit faces dt/2.
4. **Implicit step.** Unknowns are Cu density and internal energy of the stiff cells and their direct neighbours. Density and
   momentum are fixed, as in RKL. SDIRK2 (gamma = 1 - 1/sqrt 2, L-stable). The face flux is the formula of tc_flux.c: arithmetic
   face state, kappa, D and dh/dY from the tables, kinetic Cu limiter, and enthalpy flux dh F_Y. Each stage iterates:
   coefficients from the latest state, symmetric linear solve for Y, then for T with the table heat capacity.
   Convergence 1e-9 on Y, on T and on the cell energy balance.
5. **Conservation.** The state is updated only from the face transfers, added to one side and subtracted from the other.
6. **Admissibility.** 0 <= Y <= 1 and T inside the table, checked with the same conversion as RKL. On failure: backward Euler
   for that interval, then two halves (depth 8). If this fails too, the whole parabolic step is restored and done by the
   unchanged explicit RKL. Each such event is counted and logged.
7. **MPI.** Cells and faces of the set are gathered on all ranks, sorted by global index and solved identically on each rank, so
   the implicit result does not depend on the layout. **Restart:** no stored state; the set follows from the state and dt.

Log: `wall_implicit.log` (rank 0): step, t, dt, stiff cells, cells, faces, iterations, backward Euler intervals, splits, largest rate
before and after, fallback flag.

## Known limits
- The neighbours of a stiff cell exchange through it (implicit) and with the rest (explicit) in separate substeps. Where
  R dt >> 1 for a neighbour, the splitting is accurate only to the order shown by gate W3, not to round-off.
- Extra cost per step with the switch on: one rate evaluation (about 1/60 of RKL at the cap) plus small dense work.
- This removes the parabolic cap only. Hydro, source and wall-epoch costs are unchanged.

## Gates (fixed before the first run)

| Gate | Test | Tolerance |
|---|---|---|
| W0 | switch off: full solver run against the unmodified source; switch on without stiff cells | bitwise equal fields |
| W1 | implicit face operator against ParabolicRHS on the same state | relative difference <= 1e-12 |
| W2 | smooth profile, dt refinement, (a) all interior faces implicit, (b) a part of the cells implicit | observed order >= 1.8 (a), >= 1.5 (b) at the last refinement |
| W3 | near-empty cell between hot dense Cu and cool gas, R dt >= 1e5, against explicit RKL refined until its own change is <= 1e-4 | stiff cell T <= 2%, Y <= 0.02 absolute; neighbour internal energy <= 1e-3 relative; error falls with dt |
| W4 | Cu and total energy over the domain, W2, W3 and W5 | relative change <= 1e-13 |
| W5 | 2000 random pockets (density 2e-5 to 10 kg/m3, 300 to 60000 K, Y 0 to 1, 1 to 12 stiff cells, R dt up to 1e8) | no aborted case, all states admissible; fallbacks reported |
| W6 | record order shuffled, index origin shifted | bitwise equal |
| W7 | restart of a full run with an active stiff set | bitwise equal fields |
| W8 | walls: static thick and one-cell wall next to a stiff cell; existing piston, static and thin-sheet runs against unmodified source | zero transfer through wall faces; bitwise equal |
| W9 | pocket with the 84 ns rates, same end time, against the capped explicit solver | as W3; speed-up reported |

Only on 109C: MPI layouts (1, 2, 15, 16 ranks), dump-33 X replay to 90 ns against the archived explicit run, F rejection controls.
