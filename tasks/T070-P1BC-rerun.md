---
id: T070
title: P1 polish Stages B and C, bug-fixed hydro of the adopted model, same-configuration Picard; plus complete Cu I-III lines (Kurucz)
owner: codex
status: running
started: 2026-12-06T14:24:58.1337159+08:00
depends: []
milestone: D2
est_time: build + tables ~1 h; each Picard iteration ~6-7 h (G0wr, 16 procs) / ~12 h (G0wrr, 32 procs); up to 3 iterations
priority: high (PREREG_v0 'P1 polish', review_1206; the user approved the restart and the Kurucz download on 2026-12-06)
---

## Background
Review 1206 found bugs in the source and wall coupling and in the target source. All are fixed in code, compiled only by a cloud syntax check:
- **S1:** the target table ended at 400 ns while PLUTO ran to 800 ns, so T_s stayed frozen from 400 ns on. The batch now passes tstop to the target build.
- **S2:** the Knight state was evaluated above the T_s cap.
- **S3:** the axis rings received transmission 1 and p_w 0.
- **S4:** radial momentum was created on evaporation.
- **S5:** wall pushes were lost in RKL sub-stages; the geometry is now frozen per full step.
- **S6:** the droplet vapour energy was wrong.
- **S7:** recondensation divided p/ρ below the table floor.
- **S8:** D_cuair was 0 at Y = 0 (table fix).
- **P1:** T060 was seeded from another configuration; this card runs a same-configuration Picard chain.

**N1:** the NEC was non-monotone in T because Cu lines were missing. Stage C adds Kurucz Cu I–III lines, frozen in `data/atomic/kurucz/` with SHA-256 (README).

## Steps
1. Wait for T069 step 1 (pause file removed, pytest green).
2. Build `D:/sim_tools/pluto_lip/build_v1x5` from current ws with exactly the flags of build_v1x4 (thermal conduction / RKL, internal boundary). Keep `build_provenance.json`. Run the C kernel tests.
3. Build the tables with `python -m lipsim.tables.build`, ~30 workers each, both at once:
   - `--config configs/tables/v1d_b.yaml --out D:/sim_runs/tables/v1d_b`;
   - `--config configs/tables/v1d_kz.yaml --out D:/sim_runs/tables/v1d_kz`.
   **Check:** in v1d_kz, nec_thin at log10 ρ = −1, Y = 1 rises monotonically from 12 kK to 35 kK. Report the values at 12/18/25/35/45 kK for both tables.
4. Run `configs/batches/T070.yaml`: three members in parallel, 16 + 16 + 32 = 64 cores.
   - Each chain is it3 → it5, seeded from T060 xg4 it2.
   - **After each iteration, compute and report per member:**
     - target-model absorbed energy (source_meta budget_J.abs) vs PLUTO E_targ_abs (budget.csv at the end);
     - vaporised mass, and its change from the previous iteration.
   - **Declared criterion:** absorption within 10% AND vaporised mass changes < 10%. When it is met, stop that chain; do not start further iterations. If it is not met by it5, stop and report it4/it5 as a bracket.
   - The G0wrr member stops at the iteration where C_G0wr met the criterion.
5. Image the final iteration of every member with `--t-offset-ns 28 --series high`:
   - B with `configs/imaging/v3_rim.yaml` and tables v1d_b;
   - C members with `configs/imaging/v3_rim_kz.yaml` and tables v1d_kz.
   Then run peak_lift.
6. Report, per member and final iteration:
   - the same metric set as T069;
   - the shock against Fig. 3d (log-RMSE, 21 points);
   - budget closure;
   - recovery-warning and clip counts.
7. Archive and write tasks/T070.report.md. Hand off with handoff/to_claude/T070.md. Also hand off briefly after the first iteration of all members (T070-it3.md) with the step-4 numbers, so the criterion can be checked early. Do not interpret.

## Acceptance
- Every run reaches 800 ns.
- The target source tables cover 0–800 ns: check source_meta / target_source t axis.
- Archived files match by SHA-256.

