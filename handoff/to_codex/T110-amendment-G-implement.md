# T110: implement S-v1a amendment G (owner: codex) — status: open
Engineering work, not scored. Spec: docs/PREREG_v0.md "S-v1a amendment G" (frozen 82c5dd36); background: results/S-v1a_gates/astra_1218G_review.md. Do not change any physics parameter, table, grid or source. Every launch goes through the Task Scheduler (DECISIONS 12-18 15:15); list solver PIDs before ending a turn.

## Part 0 (do first, read-only, about 15 min)
Count literal `! ConsToPrim: rhoe < 0 or T < T_CUT_RHOE`, `E < 0` and `rho < 0` lines in the archived reference run logs: **T078 r3 it15** (the user's reference) and the T108 ctrlW. Report per-rank totals, the first and last step/time, and the r,z range of the cells. Push as results/S-v1a_gates/T110_it15_c2p_census.md immediately and write handoff/to_claude/T110.md (one line). This decides how the M2 report describes it15.

## Part 1: code (branch off ws HEAD; overrides live in pluto/lip/)
- **G-1:** copy PLUTO/Src/HD/mappers.c into pluto/lip/ as an override, and change it as follows:
  - remove the gmm1 read on E < 0 for PVTE;
  - on E < 0, rho < 0, nonfinite U, or a GetEV_Temperature failure: no silent rewrite; set ifail and FLAG_CONS2PRIM_FAIL; count per operator and stage; log cell, stage and raw U (rate-limited to the first 20 per rank plus totals);
  - separate counters for "at a table edge, valid" and "below range (rho < 1e-5 or T < 200 K)";
  - a Cu bound check of 0 ≤ ρY ≤ ρ (1e-12 relative).
  Where the original code repaired, the new code returns failure to the caller so the stage can be rejected. If a hydro stage fails, fail closed with a clear message; do not add any repair.
- **G-2:** in pluto/lip/rkl.c and parabolic_update.c:
  - compute the stage count from the receiving-cell rate Σ A_f κ_f / (V ρ c_v Δx_cc), with an MPI global max, plus the Cu diffusion bound;
  - after each RKL call, check admissibility on all cells (an MPI allreduce);
  - on failure, restore the saved pre-RKL Uc on all ranks, split dt into 2 halves, recompute the coefficients, and retry recursively, up to 8 levels, then fail closed;
  - LipSource and the wall epoch must NOT be re-applied;
  - count retries and depth.
- **G-3:** in pluto/lip/plm_states.c:
  - after limiting and the thin-wall rule, for each gas cell, check that the L and R face values of ρ, p and the Cu fraction lie within [min, max] of the centre and the respective neighbour centre, and that p > 0 and ρ > 0;
  - on a violation, set both faces of that cell to the centre value for all variables;
  - apply the same rule to halo cells;
  - count activations per direction.
- Write all counters to a new per-rank log line every 100 steps and in the final summary.

## Part 2: unit and regression tests (local or 109C, serial plus 16 ranks)
1. PVTE: negative E → deterministic rejection, no NaN; both table edges; NaN input; ρY > ρ.
2. RKL: an insulated high-contrast diffusion slab (ρ ratio 1e4, T ratio 100) passes positivity with dt and dt/2 agreeing to second order; the X restart from dump 33 (T109 dryX_mC2) passes step 47045, or fails closed with a G-1 message giving the cell (report which).
3. PLM: the F restart from dump 17 (T109 dryF_pc2) passes 45.13 ns; repeat with the rank cut moved off r = 30 um (-dec 15 1 if the NGHOST rule allows, else 17 1).
4. The same-build, wall-disabled run vs the archived ctrl to 40 ns: report the per-field max |Δ| (expected nonzero if G-2 or G-3 activate; report the activation counts).
5. Re-run the amendment E gates: static thick (1/2/16), thin-wall MPI, piston advance/retreat coarse/fine, 6 restarts.

## Part 3: report and handoff
Commit the code to ws (message "S-v1a amendment G: ..."); results/S-v1a_gates/T110_report.md with the test table and counters; handoff/to_claude/T110.md. **Do not launch the 800 ns ctrl/dry runs yet** — astra reviews the diff first.

Let ctrlW800 and dryX_pc2 finish untouched (engineering evidence).
