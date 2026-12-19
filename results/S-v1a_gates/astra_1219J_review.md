# T117 independent ruling 1219-J | Slow advancing piston

2026-12-19 UTC+8 · ws 4801fde2 · Offline inspection of the registration, archived tables, terminal DBLs and wall epochs. No solver, fixture or build launched. No code changes.

**FAIL the recorded case and keep amendment B Gate 3 open.** I found no documented slow-advance density pass. T110 already missed at 0.997537. The frame interval halves as B requires. The fixture has a demonstrable centre-equality error that changes the staircase timing under refinement. The measured loss of convergence is concentrated near the piston. The records cannot establish that fixing the input alone will remove it. Keep 0.85 and all four motion/cadence pairs. Require a dated, independently reviewed fixture correction before a new qualification run. No G-6 regression or production-physics change is established.

## 1. Historical record

I applied the same terminal profile calculation to every complete advancing pair available on the workstation. For each final `data.0001.dbl` at T = 0.5 I used all 32 radial columns, gas centres z ≥ 0.1, weights r Δr Δz, and the [registered states](../../docs/PREREG_v0.md#L1378) on either side of z = 0.5635871325. This is the volume mean absolute error in `D:/sim_tools/T113/collect_piston_mirror.py:21–39`. The mask at the final frame agrees with the analytic gas selection on both grids.

| Saved slow advance | Coarse ρ L1 | Fine ρ L1 | Fine/coarse | Final DBL SHA-256 prefixes, coarse / fine |
|---|---:|---:|---:|---|
| T110, T113 original and T113 mirror | 0.006574404918 | 0.006558215163 | **0.997537** | `b074585bf906a5` / `b3709655303f8e` |
| T115 mirror and T117 | 0.006706843949 | 0.006661835990 | **0.993289** | `11b347740d1b81` / `b3aeb93bfbeb8d` |

Raw roots are `D:/sim_runs/{T110,T113,T115,T117/be_piston_v2}/`, with `[mirror_]piston_adv_{500,1000}_slow/`. The [T110 report](T110_report.md#L35) explicitly left spatial L1 unverified. Its [metrics](T110/piston_metrics.csv) measure plateau and integral diagnostics. The [T113 original](T113/piston_qualification.csv#L6) and [mirror](T113/mirror_piston_qualification.csv#L6) rows contain the miss. The collector writes individual norms without enforcing their ratio. The [T115 exits and restarts](T115_report.md#L19) likewise establish no L1 pass. The [T117 result](T117_report.md#L95) is reproduced.

The [December 17 serial record](gate3_piston.md#L18) has both native resolutions but only **coarse** doubled-cadence runs and [lists profile refinement as outstanding](gate3_piston.md#L41). T107 and T108 moving tables have 500 axial cells and native Δt_f = 0.003125. Their [MPI](T107_report.md#L35) and [restart](T108_report.md#L15) comparisons provide no slow pair. Earlier “pass” statements for those quantities cannot close this gate.

## 2. B already refines time with space

The original registration (commit `76208f42`, [B §2](../../docs/PREREG_v0.md#L1348), [Gate 3 setup and limits](../../docs/PREREG_v0.md#L1378)) fixes Δt_f = Δz/(4|w|) and twice that interval on **each** grid. The domain length is 1.25. The 500 and 1000 cells give exactly 1/400 and 1/800 nominal spacing. The headers give native 0.003125 → 0.0015625 and slow 0.00625 → 0.003125. Thus the slow wall travels half a cell per frame on each mesh. Its absolute temporal sampling interval shrinks. This is a joint space/time staircase test. There is no fixed physical cadence floor in this setup and no slow-case exception to [line 1403](../../docs/PREREG_v0.md#L1400).

**Independent fixture finding.** The original [generator](../../pluto/tests/piston/make_table.py#L1) (commit `aab576bc`) specifies strict z_c < w t_k. Before looking at any hydro result, let N be the axial count, j a zero-based axial index, m = 4 native or 2 slow, and σ = sign(w). Here z_c/Δz = j + ½ − N/5 and w t_k/Δz = σk/m. The exact mask is therefore

    solid iff m × [2(j − N/5) + 1] < 2σk.

Equality is gas. With positive speed and m = 2 every odd frame hits a centre exactly. The first cover must be at k = 2 and subsequent covers two frames apart. [Lines 9–15](../../pluto/tests/piston/make_table.py#L9) instead compare two separately rounded floating-point coordinates. On the fine grid at k = 1, j = 200, the stored centre is 0.0006249999999999867 and the computed wall coordinate is 0.000625. The table marks the cell solid although both ideal coordinates equal 1/1600. At k = 3 the tie goes the other way. This defect can be reproduced entirely from the prescribed grid and generator, without a solution or error threshold.

I checked all eight masks against the generator arithmetic and found zero bit differences. [The T117 launcher](T117_report.md#L95) copies the T110 inputs (`D:/sim_tools/T117/be_piston.py:34–44`). The two slow advance wall hashes start `ab92841c551ffe` and `cae52cc1a539b3` across all builds. Through T = 0.5 the integer comparison gives the following differences, counting each planar row once.

| Slow advance | Early covers at exact ties | First six actual cover frames | Gaps of 1 / 2 / 3 frames |
|---|---:|---|---|
| 500 | 14 of 40 | 2, 4, 5, 7, 9, 11 | 2 / 35 / 2 |
| 1000 | 21 of 80 | 1, 4, 5, 8, 9, 12 | 20 / 38 / 21 |

Every cover frame matches a phase-1 change of 32 cells in the corresponding `wall_epochs.log`. [Nearest-frame selection](../../pluto/lip/wall_move.c#L510) and [step-start commitment](../../pluto/lip/wall_move.c#L610) carry those shifts into the solve. A one-frame shift is half a cell of travel for slow and a quarter for native. The fine slow case has 41 irregular spacings out of 79 versus four out of 39 coarse. Both masks still finish at the right volume. Across all epoch rows the maximum |ΔV + swept volume|/(A Δz) is 0.784 coarse and 0.800 fine. Terminal cancellation alone misses the timing differences.

## 3. What prevents the measured improvement

These are additive contributions to the **unchanged full-gas norm** from the T117 slow advance DBLs. The cuts are diagnostic only.

| Axial band | Coarse | Fine | Fine − coarse |
|---|---:|---:|---:|
| 0.10 ≤ z < 0.15 | 0.00146701 | 0.00318428 | +0.00171727 |
| 0.15 ≤ z < 0.55 | 0.00391145 | 0.00299065 | −0.00092080 |
| z ≥ 0.55, including the shock | 0.00132839 | 0.00048691 | −0.00084148 |

The near-wall increase cancels almost all the improvement elsewhere. It accounts for 48% of the fine error. First-gas-cell density rises from 1.40746 to 1.64358 against 1.21571, while pressure changes only from 1.08733 to 1.09219. The entropy proxy p/ρ^1.4 falls from 0.674 to 0.545 against 0.715. This is a substantial density disturbance beyond the pressure fluctuation. The last cover is at a similar phase on each grid (0.232 and 0.233 cell-travel times before output). Radial density spread is below 1.5e−14. As a diagnostic, integrating the exact shock over its cut cell also leaves a miss (0.00644628 → 0.00662280).

The [original design](../../docs/S-v1a_code_design.md#L50) anticipates continuous wall work on a fixed volume between discrete covers. [Wall flux](../../pluto/lip/wall_move.c#L70) carries zero mass and work P_w w, then [the cover transaction](../../pluto/lip/wall_move.c#L312) adds the covered inventory to persistent gas. The mean traction from consecutive booked impulse differences divided by A Δt jumps across covers from 0.763 to 1.685 coarse and 0.773 to 1.630 fine. Irregular dwell times change the relaxation between these compressions. That is a credible mechanism for the near-wall disturbance. These histories confound tie timing, hydro timestep and spatial truncation. They do not establish a unique cause or an asymptotic error floor.

## 4. Disposition and deciding check

**The criterion is well specified. The analytic mask generator mishandles ties.** Keep the original failures visible. I recommend a dated amendment before any rerun specifying the exact integer predicate above solely for this analytic fixture. Preserve the registered speed, frame clock and phase, both spatial grids, terminal time, solver, references, gas domain, volume weights, per-field 0.85 limit and all other B gates. No tolerance band around equality, cadence substitution, near-wall exclusion or choice of favourable output phase.

1. Before hydro, verify every mask against the exact predicate for both signs, both cadences and both grids. Assert equality is gas, planar rows, correct initial and terminal volumes and uniformly spaced interior switches every m frames. Keep both old and corrected hashes and an explicit frame-difference list.
2. On the same frozen solver repeat the eight cases. Verify the actual phase-1 frame sequence, full-history geometry residual, plateaux, speeds, impulse, work, Cu, ledgers and counters. Have the collector explicitly fail on **any** required fine/coarse L1 miss. Retain all restart, reversal, cut and annulus requirements.
3. Compare the original and corrected full profiles and switch histories. If the corrected suite passes, report a fixture correction and the old failure together. If slow advance still misses, the staircase/remap convergence limitation remains open under B. Investigate the local compression and entropy budget before proposing any solver change. No 800 ns or scoring clearance follows from this review.
