# S-v1a gate 3: analytic piston (partial). Cloud, serial, 2026-12-17 ~19:00

**Code.** ws 31dc84c4 (wall_move.c steps 1 and 2) with the production path:
- the v2 table reader;
- the geometry epoch;
- the conservative transaction;
- the piston flux hook;
- the wall-frame mirror.

**Test problem.** pluto/tests/piston (planar axial piston on the cylindrical grid, r ∈ [0, 0.04] with 4 cells):
- ideal gas, γ = 1.4, ρ0 = 1, c0 = 1;
- HLLC, PLM, RK2, CFL 0.3;
- T = 0.5;
- passive Cu = 0.25.

Analysis: pluto/tests/piston/analyse.py. The thresholds are the frozen ones (PREREG S-v1a amendment B).

| run | Δz | frame interval | shock speed | plateau p / jump | plateau v | plateau ρ / jump | impulse | work | Cu err | counters | max transaction residual |
|---|---|---|---|---|---|---|---|---|---|---|---|
| advance w = +0.2 | 1/400 | Δz/4w | 0.45% | 0.84% | 0.74% | 0.73% | 0.006% | 0.006% | 0 | all 0 | 1.4e-16 |
| retreat w = −0.2 | 1/400 | Δz/4w | (tail) | 0.41% | 0.44% | 0.40% | 0.085% | 0.085% | 0 | all 0 | 3.7e-16 |
| advance | 1/800 | Δz/4w | 0.14% | 0.36% | 0.32% | 0.35% | 0.017% | 0.017% | 0 | all 0 | 1.8e-16 |
| retreat | 1/800 | Δz/4w | (tail) | 0.38% | 0.44% | 0.40% | 0.028% | 0.028% | 0 | all 0 | 0 |
| advance | 1/400 | Δz/2w | 0.71% | 1.47% | 1.27% | 1.27% | 0.096% | 0.096% | 0 | all 0 | 5.9e-17 |
| retreat | 1/400 | Δz/2w | (tail) | 1.06% | 1.11% | 1.02% | 0.23% | 0.23% | 0 | all 0 | 3.5e-16 |

**Limits:**

| | shock | p | v | ρ | impulse / work |
|---|---|---|---|---|---|
| coarse | 3% | 6% | 5% | 8% | 5% |
| fine | 2% | 4% | 3% | 5% | 3% |

All pass.

**Conservation** (piston.log):
- Gas mass and Cu drift ≤ 1.6e-15, relative.
- Energy change equals the booked wall work: advance 1.50375e-3 − 1.42857e-3 = 7.518e-5 = W. Retreat −4.298e-5.
- Momentum: z momentum equals the impulse minus the far-boundary p0·T term (9.02e-5 per radian, advance).

**Still to do for gate 3:**
- profile L1 refinement ratio;
- the geometric residual R_V;
- advance–reverse runs with switches across an MPI cut, plus split restarts (needs an MPI build on a workstation);
- the cylindrical annulus test (radial piston and axis).

Gates 1 and 2 on the production it15 PVTE/RKL configuration go to a workstation card.

## Re-run after the astra 1217-D B1–B3 fixes (19:20)
- **B1:** first order in gas cells next to a wall face; mirror source/destination bounded by np_tot−1.
- **Signed zero:** w = 0 takes the exact −v branch.
- **B2:** union-find donor groups, mixed once from the snapshot.
- **B3:** staged conversion, round-trip residual, collective abort.

Coarse runs after the fixes:
- **Advance:** shock 0.44%, p 0.83%, v 0.73%, ρ 0.72%, impulse and work 0.0013%.
- **Retreat:** p 0.44%, v 0.48%, ρ 0.44%, impulse and work 0.075%.
- Counters 0 in both; maximum round-trip residual 1.7e-16.

These are still preliminary runs. B4 (restart), B5 (diagnostics, R_V) and B6 (union preflight) are open.

## B4/B5 fixes (20:20): per-step epoch records, restart restore, R_V
- **wall_epochs.log.** Rank 0 writes one line per epoch: step, time, frame, changed cells, SUM-reduced ledgers (impulse r/z, work, P_w floors, swept volume ∫ s_f w A dt), transaction counters, and V_gas.
- **Restart.** A step jump is detected. The geometry is rebuilt from the last record strictly before the restart time, and the ledgers are restored from the record at the restart time. No transaction runs for the restore.
- **Serial coarse advance, uninterrupted against a restart from t = 0.25 (dbl #1):**
  - the t = 0.5 fields (ρ, v_z, p, Cu) are **bitwise identical**;
  - the final ledgers are identical.
- **R_V** = ΔV_gas + ∫ s_f w A dt. Maximum |R_V| = 0.62 Δz·A, against the frozen limit Δz.
- **The 16-radial-cell serial advance passes**: shock 0.40%, p 0.84%, impulse 0.004%. The earlier 4 × 1 MPI difference is attributed to 1 radial cell per rank being fewer than NGHOST = 2; the MPI recheck uses 16 radial cells.

## Amendment D fallbacks, synthetic test (21:00)
**Setup.** 16 × 500 cylindrical cells, a 1-cell solid shell around a 5 × 5 gas pocket.
- Frame 1 covers the whole pocket: trapped.
- Frame 2 re-opens it inside the shell: donorless.

**Result.**
- fb_cover = 25 (maximum distance 4 cells), fb_groups = 1, no abort.
- Maximum transaction round-trip residual 3.0e-16.

**Harness caveat.** In a closed 0.04 µm-wide cylindrical box with an initial flow, gas mass oscillates at about 1e-5 relative **even with no internal solids at all**: table mask all zero, so our wall code is inert. This is a test-harness or boundary artifact (radial reflective boundary at r = 0.04, reached immediately), not the wall code. In the piston runs, where no wave reaches a boundary, mass is conserved to 1e-15. The formal gate-1 runs must use far boundaries that waves do not reach, or include the boundary fluxes in the ledger. Open item.

## astra 1217-E fixes (21:40)
- **B6 runtime clock.** VOF cells are clipped at z_P < D_P(t) on the control clock (lip_crater_depth), so the floor overlap is 0 at runtime by construction.
- **Stationary reconstruction.** First order is applied only where the adjacent solid run is no thicker than NGHOST and has gas behind it. Thick walls keep the reference PLM. This is to be verified by gate 2.2 on 109C.
- **B4 restart.** Phase-0 (pre-transaction) and phase-1 (post) records. Geometry comes from the last phase-1 record before the restart time; ledgers and counters from the phase-0 record at the restart time; missing records fail closed; later records are truncated. The first epoch's records are held until the run is known not to be a restart.
  - Test: restarts from ten consecutive checkpoints, including #2 at a switch step (4 changed cells). The final covers, transactions, impulse and work are identical to the uninterrupted run. Fields are bitwise identical at two further checkpoints.
- **B5.** Terminal record (phase 2, from Analysis); covered, uncovered and fallback volumes; finite checks; stable tie sort; table length and coordinate checks.
- **Piston regression, 16 radial cells:**

| case | shock | plateau p | impulse | counters | max residual |
|---|---|---|---|---|---|
| advance, coarse | 0.40% | 0.84% | 0.010% | 0 | 3e-16 |
| retreat, coarse | — | 0.47% | 0.081% | 0 | 2e-16 |
| advance, fine | 0.12% | 0.34% | 0.011% | 0 | 2e-16 |
| retreat, fine | — | 0.39% | 0.028% | 0 | 2e-16 |

**Still open before the formal gates:** the full gate-1 balance (actual boundary fluxes, sources, geometry terms, PVTE/RKL); static mass, tracer and energy flux diagnostics; gate-2.2 stationary runs on 109C; the source-first parcel-weight exclusion; adversarial fallback tests; and, before any scored run, source replay.
