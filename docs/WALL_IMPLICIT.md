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

---
Everything above was committed before the first run (46a0e058) and is unchanged. Everything below was written afterwards.

## Local results (serial, gcc 14.2, raw output `results/WALL_IMPLICIT/run_final.txt`)

| Gate | Measured | Tolerance | Result |
|---|---|---|---|
| W0 | 0 of 14, 22 and 22 dump files differ (dense, low density, wall) with the switch off; 0 of 14 and 14 with the switch on and no stiff cell (without and with wall); forced refusal equals the unchanged solver (0 values differ) | bitwise | pass |
| W1 | Cu 8.4e-16, energy 6.4e-16 | 1e-12 | pass |
| W2 (a) | Cu 2.00; **energy 1.48** (32 to 64 steps, the first run), 1.75 (256 to 512) | 1.8 | **fail (energy)** |
| W2 (b) | first run, 32 to 64 steps: energy 1.74, Cu 1.82; energy is irregular when refined further (1.76, 0.72, 3.31) | 1.5 | pass, irregular |
| W3 stiff cell | R dt 1.02e5: T 0.11 %, Y 2e-7; error falls with dt | 2 %, 0.02 | pass |
| W3 neighbour | **0.228** at R dt 1.02e5 (dt 6e-3 ns); 1.18e-3 at 16 times smaller dt | 1e-3 | **fail** |
| W4 | largest Cu 9.0e-15, energy 1.7e-14 | 1e-13 | pass |
| W5 | 2000 cases, no abort, 0 inadmissible, R dt to 1.7e8; 1 refused (explicit fallback), 1182 backward Euler intervals, 387 halvings | none aborted or inadmissible | pass |
| W6 | 0 differ (shuffled), 0 differ (shifted) | bitwise | pass |
| W7 | restart between two stiff steps: 0 of 6 dumps differ, without and with wall (15 and 12 later stiff steps) | bitwise | pass |
| W8 | wall of 1 and 4 cells with stiff cells on both sides: each side keeps Cu and energy to 4.4e-18, solid cells unchanged; piston advance and retreat, static wall (two inflows), one-cell sheet: 0 of 6 dumps differ, ledgers identical | zero transfer, bitwise | pass |
| W9 | stiff cell as W3 (pass), **neighbour 0.228 (fail)**; 3.5 s for 256 capped steps against 1.1 ms for one implicit step (parabolic part only) | as W3 | **fail (neighbour)** |

W9 did not reach the 84 ns rate: density stops at the table edge (1e-5 kg/m3), which gives 1.7e7 to 2.6e7 /ns instead of 5.4e7. R dt (1.0e5)
is close to that of 84 ns at the hydro step (5.4e7 x 2.8e-3 = 1.5e5).

### Reading of the two failures (controls added after the first run; they do not change the verdicts)
- **W3/W9 neighbour.** The unchanged explicit solver, taking the same single 6e-3 ns step, has a neighbour error of 0.189 and a stiff-cell T error of 40 %.
  Most of the neighbour error is thus the time error of a large step across a 60000 K / 3000 K contact, not of the implicit cells. But the
  capped production solver takes small steps and does not have this error. **With the switch on, the cells around the stiff cell are resolved
  only as well as the hydro step allows.** Whether this matters for the plume can be decided only by the dump-33 replay.
- **W2 energy.** Inside one cell of the property table the order is 2.00 for energy and Cu (mixed set: 1.68 to 2.23 from 64 to 512 steps). On the committed profile
  the unchanged solver is just as irregular (0.36 to 3.63). The cause is the kinks of the piecewise linear tables.
- **Full runs** (`accuracy.txt`, 24 x 24 cells, 0.2 ns): switching on changes density by up to 11 % and 14 % in single near-empty cells. Against a
  reference with 10 times more steps both have the same error (density L1 8.4e-5 on, 9.3e-5 off; with wall 1.21e-4 both).

### Tried and rejected
Step doubling with an error limit of 1e-4 inside the implicit step refused 1268 of the 2000 random cases (`run2_step_doubling_rejected.txt`). The committed method was
restored. In the first run the fixture's hot side was at 60000 K, raised from 20000 K so that R dt reaches 1e5.

### Compilation
All files of pluto/lip pass -Werror=implicit-function-declaration, incompatible-pointer-types and int-conversion (gcc 14.2, serial). lip_wi.c has no
-Wall -Wextra warning. Its PARALLEL branch passed a syntax check against a stub mpi.h only; **it has never been run**.
The committed piston test no longer links, also with the unmodified source, since wall_move.c needs two newer control hooks; run_gates.py adds stubs in its copy.

## Expected speed-up at 84-85 ns (estimate, not measured)
- T117 X: step 48121 at 84.1938 ns to step 64544 at 84.5000 ns, i.e. 16423 steps for 0.306 ns (1.9e-5 ns per step). At about 2.4 s per step
  (T115: 37 steps in 88.5 s, 16 ranks) this is about 11 h.
- Without the cap: 109 steps at 2.8e-3 ns (hydro/source limit) or 300 steps at 1.0e-3 ns (mean of T117 from 84.5 to 90 ns). **About 55 to 150 times fewer
  steps in the stall**, i.e. about 4 to 12 minutes at the same cost per step.
- Dump 33 to 90 ns as a whole: about 23800 steps to about 7600, **about 3 times**. After 90 ns the cap was within a factor of 2 of the hydro limit, so little is gained there.
- This assumes that the solver does not refuse the real state, and that no other limit appears.

## To run on 109C
The object list of every build needs `lip_wi.o`. A build without it does not link.
```
python scripts/build_pluto.py --problem pluto/lip --out D:/sim_tools/pluto_lip/build_wi/mpi --platform windows --mpi --eos pvte --tc --jobs 8 --extra-obj lip_tables.o lip_physics.o lip_glue.o lip_g.o wall_move.o lip_wi.o
```
(with the makefile, compatibility files and MS-MPI import library used for T117; the T119 combined build applies H2_on_combined.diff first.)

**1. MPI layouts.** Copy `f_wall_on` and `f_low_on` made by `run_gates.py --only full`; NX1 is 24, so 1, 2 and 4 ranks. For 15 and 16 ranks use step 2 cut to 200 steps.
```
mpiexec -n 1 D:/sim_tools/pluto_lip/build_wi/mpi/pluto.exe -dec 1 1 -maxsteps 400
mpiexec -n 2 D:/sim_tools/pluto_lip/build_wi/mpi/pluto.exe -dec 2 1 -maxsteps 400
mpiexec -n 4 D:/sim_tools/pluto_lip/build_wi/mpi/pluto.exe -dec 4 1 -maxsteps 400
```
Compare the stiff, cells and faces columns of wall_implicit.log, and the dumps. The implicit solve is layout independent for identical input; the rest of the solver has its own
layout agreement, so run the same layouts with the switch off as control.

**2. Dump-33 X replay.** Two new folders with the inputs, tables and dump 33 of `D:/sim_runs/T117/X_restart_90` (do not run in that folder); in one of them:
```
(echo stiff_cells 1)> lip_tables/implicit.txt
mpiexec -n 16 D:/sim_tools/pluto_lip/build_wi/mpi/pluto.exe -dec 16 1 -restart 33
```
First the folder without implicit.txt, for the first 200 steps: it must equal the same source without this change bitwise. Then the switch-on run to 90 ns against the archived run
(wall_epochs.log, budgets, dumps to 36). Read from wall_implicit.log: fallback (last column) should be 0, refused 0, and dt should follow the hydro limit.
**The agreement required at 90 ns is not fixed yet. It has to be fixed before this run.** The W3 neighbour failure makes this the deciding test.

**3. F controls.** F from dump 17, switch off and on, both layouts of T113/T115:
```
mpiexec -n 16 D:/sim_tools/pluto_lip/build_wi/mpi/pluto.exe -dec 16 1 -restart 17
mpiexec -n 15 D:/sim_tools/pluto_lip/build_wi/mpi/pluto.exe -dec 15 1 -restart 17
```
On the T115 source both layouts stop at step 13420, stage 2, (r, z) = (9.75, 0.125) um. Switch off must reproduce the outcome of the same source without this change; switch on must not
turn a source rejection into an accepted step or add a rejection.

## Separate finding: the source time-step limit is applied with the CFL number twice (not changed here)

- `pluto/lip/lip_glue.c:1982`: `Dts->invDt_hyp = MAX(Dts->invDt_hyp, inv_src * LIP_TIME_SI / RuntimeGet()->cfl)`. `inv_src` is already the inverse of the full allowed step (0.2 of the internal energy, 0.5 of
  the density, signal speed; lines 1250-1252 and 1811-1817).
- `pluto/lip/main.c:587,590`: `dt_hyp = 1/invDt_hyp`, then `dt_hyp *= runtime->cfl`. So the source limit becomes cfl^2 / inv_src: **0.09** of the documented step at cfl 0.3.
- `pluto/lip/update_stage.c` (first stage, `invDt_hyp /= INCLUDE_IDIR + INCLUDE_JDIR + INCLUDE_KDIR`) divides `invDt_hyp` by 2. `main.c:464-470` runs the source before hydro on odd steps and after it on even
  steps, so on odd steps the source rate is halved as well: **0.18**.

| Record | documented source step (ns) | step limit used (ns) | ratio |
|---|---|---|---|
| T117 X step 69934 (even) | 0.0265017 | 0.00238515 | 0.0900 |
| T117 X step 69935 (odd) | 0.0264804 | 0.00476647 | 0.1800 |
| T117 X step 69936 (even) | 0.0265078 | 0.00238570 | 0.0900 |
| T117 X step 64544 (even) | 0.0314302 | 0.00282872 | 0.0900 |

(`source` and `combined` in `results/S-v1a_gates/T117/X/{terminal,frame85}_rkl.log`.) The same lip_glue.c lines are in 91561f30 (it15). The limit is stricter than documented, never looser.
Not changed. A later change needs its own registration with a step-halving test; it would alter the step sequence of every run.

# Repair after astra 1223-E (registered before any code or run of this part)

Gates W0-W9 and their tolerances above stay as they are. Nothing below replaces them.

## Method
`lip_tables/implicit.txt` keeps `stiff_cells 1` and may add `parts N` (default 1) and `shell L` (default 0). N and L are numerical controls.

- **Global version (reference): `parts 32` or `parts 64`, `shell 0`.** The stiff set is chosen once, with the unmasked rates and the macro step dt, as before. The whole split operator (implicit h/2, RKL h, implicit
  h/2) is then repeated N times with h = dt/N and the same set.
- **Local version: `shell L` >= 1.** The implicit set is the stiff cells plus L layers of open neighbours, so all open faces of the pocket and of its direct neighbours leave the RKL pass. Each implicit half
  interval is divided into N/2 steps. RKL takes the other faces once over dt. A neighbour with a physical-boundary face that carries a gradient stays explicit.
- **Stage checks.** An implicit stage is accepted only if, with coefficients recomputed from its own final state, (1) no Cu flux exceeds the one-way flux of its donor (relative 1e-9 plus roundoff), (2) the Cu and
  energy balance of every cell closes to 1e-9 plus roundoff, (3) the raw conserved state with its momentum passes the G-1 conversion. This includes the first SDIRK stage.
- **Recovery.** A refusal at any point of the macro step restores U, V, flags, g_time, the timeStep record and the G counters, books the attempt separately, and runs the unchanged explicit RKL on the whole step.
  An RKL failure at depth 8 inside the attempt is a refusal, no longer an abort.
- **Switch.** All ranks must read the same settings; otherwise every rank stops at start-up.

## Additional gates (fixed before the first run)

| Gate | Test | Tolerance |
|---|---|---|
| R1 | every accepted stage of W5, recomputed by an independent function in the fixture; W5 states extended by trace Cu (1e-14 to 1e-6), and kinetic energy up to 1e4 times the internal energy | donor bound 1e-9 relative + roundoff; balances 1e-9 + roundoff; raw state admissible |
| R2a | the W5 cases refused by the solver, planted in a grid with the same cells, faces and implicit interval, run through RKL() | completes with admissible state, or the failure is reported |
| R2b | refusal forced at the first and second half of the first, a middle and the last part | U, V, flags, clock, timeStep record, G counters bitwise equal to switch off |
| R3 | settings visible to one rank only, or different between ranks | all ranks stop, no hang |
| R4 | 1, 2 and 3 ranks, stiff cells on either side of a cut and on both; wall present | same set, cells and faces; W4 1e-13; difference between layouts with the switch on not above 1e-10 relative, and the switch-off difference reported beside it |
| R5 | W7 with steps s-1 and s both stiff for a dump written before step s; the same with a moving wall and a mask change next to the dump | bitwise fields, clocks, wall epoch records and source ledgers |
| R6 | W2 with the reference refined until its own change is below 1 % of the smallest scored error, tracer error divided by the reference density | as W2 |
| R7 | W9 in the T117 geometry: r = 12.75 um, dr 0.5, dz 0.25, pocket closed on the left and top and open on the right and below, density 2.81e-7 kg/m3, T 24114 K, lower neighbour at the logged internal energy density (0.0064554) and energy flux (2.916); macro step 2.83e-3 ns; reference by capped explicit steps with the cap re-evaluated each step, and by half and quarter of these steps | as W3 |

Controls for W2, reported beside the gate and not in its place: tables whose logarithms are linear in log density, log temperature and Y (the interpolation has no kink); count of table-node crossings of
cells and faces; steps placed on these crossings.

The T117 tables are only on 109C. Locally the low-resolution tables are used; for R7 the same builder with the density axis continued to 1e-8 kg/m3 at 0.5 dex.

**Decision rule.** The smaller of 32 and 64 that passes W3, W9 and R7 is the reference. The local version is accepted if it passes the same gates and its neighbour and shell energies differ from the
global reference by no more than 1e-3. W2 is scored with the chosen setting.
