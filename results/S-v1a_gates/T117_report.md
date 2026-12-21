# T117 final common-build requalification

Frozen from commit `cce6d7c054ab8034f2e50d12b2abb42c888aadb7`, pluto/lip tree `f773e50349bbc69cda0268d81175d20db6ec8fdf`.

| Build | Compiler task PID | Binary SHA-256 |
|---|---:|---|
| mpi | 45620 | `54e173b5a31ddf0f7eba5899d6a8acacf9bca79205df13f453471027999925d6` |
| serial | 42696 | `e04892027601d3dc0444b09266cd0496e6319872ee59a9914e9bc7456586d941` |

The two builds use the clean Windows MPI and serial makefiles and compatibility sources staged from T116. Source files were extracted directly from the frozen Git tree. Both builds completed before the first solver launch.

## X launch and initial fixture attempt

Task Scheduler `PlasmaPlume-T117-X` launched dump 33 to 90 ns as MPI PID 70180, decomposition 16×1, projected host load 60.13/128 logical CPUs. The launch used the frozen MPI SHA above with `LIP_RKL_RATE_AUDIT=1`. The rate and face audit rows are present from step 46106. At the check the latest completed wall epoch was 82.546136652050748 ns, step 46133, frame 83. Frames 85 and 86 remain pending. T115 X MPI PID 58132 remained live. Raw files are under `D:/sim_runs/T117/X_restart_90`.

| Source-free fixture | MPI PID | Result |
|---|---:|---|
| Radial 2×1 | 10248 | Exit 0. Opposite ranks own the flagged solids at (0.484375, 0.328125) and (0.515625, 0.328125) µm, with records in both RK stages and both sweeps. |
| Axial 1×2 | 45756 | Exit 1. Opposite ranks reached both RK stages and sweeps at the flagged solids (0.328125, 0.484375) and (0.328125, 0.515625) µm. Both then aborted through the full-z-column guard in LipSource. |

The guard runs before the source-off path even with SRC_ON=0. Both axial owners flushed “LipSource: run with -dec N 1 (full z columns per rank).” The production site audit records center primitives and flags. The shared topology is established, but the post-mirror scratch vectors and active flux/timestep identity remain unverified. Raw fixture logs and outcomes are in `D:/sim_runs/T117/shared_{radial,axial}`. The ordered 1219-I §4 checks paused while the fixture setup was corrected. Both X runs continue, and no 800 ns run was launched.

## Shared inactive-face fixture rerun

LipSource requires full z columns. The prior axial exit was a fixture setup issue. As in the T113 G-5A axial suite, the rerun omitted the LipSource call for **every layout and control** in this source-free fixture. The fixture binaries derive from the frozen MPI build with full-bit logging added and, for the isolated-face control, the scratch fill disabled. The frozen production binaries used for X were preserved.

Both shared cases covered the two target cells at the frame-1 epoch change (step 1, 0.00001 ns). The post-mirror left and right scratch vectors matched bitwise between both MPI owners and the one-rank local reference in both RK stages. Density and pressure were positive and all scratch components finite. The shared-face flux, pressure and wave-speed records also matched. In the isolated-solid cases with no solid–solid pair, all 8,576 active face records and four rank-local inverse hydro timestep records per orientation matched bitwise with and without the scratch fill. This identity check applies to the no-pair fixture.

| Orientation | Shared MPI PID | Local MPI PID | Isolated fill / control MPI PIDs | Result |
|---|---:|---:|---:|---|
| Radial 2×1 | 73148 | 36372 | 66180 / 50112 | Pass |
| Axial 1×2 | 12692 | 69188 | 4824 / 71024 | Pass |

Fixture build PIDs were 15668 (fill, SHA-256 `8f5b42110f3d5d48b2301ebe421669fcfde32026b99748afd764089d372f4d03`) and 5716 (control, SHA-256 `9c61542efac2cef7775b90475ed01c426ac1e74112fca76a10527aa1a65d39d7`). Raw outputs are in `D:/sim_runs/T117/shared_v2`. The [fixture harness](T117_shared_fixture.py) and [binary64 comparison](T117_shared_comparison.json) are retained here.

Both X runs continued. T115 PID 58132 reached 84.452238331184162 ns (step 59505, frame 84). T117 PID 70180 reached 82.945920458356042 ns (step 46323, frame 83). The ordered RKL regression was submitted next through Task Scheduler. T114's December 20 noon refresh retains priority.

## RKL recurrence, rollback and fatal audit

- Serial and 16-rank fixtures passed all zero-RHS counts from 2 through 65 for both Cu bounds and the point one ULP below the upper bound. The sampled T115 X logs maxed at 63 stages. T117 X had no sampled `Nrkl` line when the tests launched, so maximum-count coverage remains open for that live history. Both fixtures transported trace Cu and printed zero volume-weighted Cu and energy residuals in each of six stages.
- Serial and MPI smooth N=4:N=8 ratios were 3.91622741, 4.00503673 and 3.83423744 for fixed 2, fixed 6 and adaptive stages. All are within the registered order tolerance.
- One forced rank-1 RKL stage rejection restored once and exited 0 (MPI PID 44292). Repeated rank-1 rejection restored nine times, reached depth 8 and exited 1 (PID 21300). The final rank-1 row was the complete 10-column collective rollback record.
- A separate rank-1 source candidate with negative energy exited 1 (PID 71584). Its final source check-1 row and 17-column terminal G-6C guard row were complete after abort.
- Isolated-solid fill and control outputs also matched byte-for-byte for final DBL fields, budget and wall-epoch ledgers in both orientations. The DBL time index matched, including the terminal timestep.

RKL fixture build PIDs were 35624 (serial) and 39112 (MPI). Run PIDs were 74892 and 71312 (serial increment and smooth), then 52772 and 26140 (MPI increment and smooth). The fatal fixture build PID was 68520, SHA-256 `c3be95313434da7f92716b5dcb383c056ed63813eba66210a96b1041a953d69e`. The first fatal fixture setup hit Windows' default code-page decode error before compilation. The UTF-8 retry passed.

Archived [serial hooks](T117_rkl_serial.diff), [MPI hooks](T117_rkl_mpi.diff), [fatal hooks](T117_fatal.diff) and [parsed final rows](T117_fatal_audit.json). These are instrumented fixtures derived from the frozen tree. The inherited row started with G-1 guards, cold expansion and diffusion slab, in that order, under Task Scheduler. Further inherited and B/E checks remain open.

## Inherited G and stiff-slab disposition

| Check | Result |
|---|---|
| G-1 common-table guard | All 11 cases passed on serial (PID 68328) and 16 ranks (PID 44924), including high-kinetic endpoints, inward/outward probes and unchanged U. |
| Cold expansion | Both layouts reached 0.01 ns at step 49 with byte-identical final DBL fields (PIDs 45212 and 53872). Minima were 0.96282444 kg/m³, 27,460.465 Pa and 99.341234 K. The final below-old-limit fractions were 0.978583 by mass, 0.959335 by energy and 0.885865 by emission. Rank 0 reported no true table-edge or below-table events. The fixture supplies endpoint inventories. Transport fractions and edge derivatives remain open. |
| Stiff diffusion slab | Serial exited 0 (PID 13800). Against N=512, the L∞ errors were 0.3552994511 and 0.2286032296, giving **1.554218861 versus the required 3.5**. Final successive L1 and L∞ orders were 0.626356 and 0.628274. The paired 16-rank repeat (PID 43940) also exited 0 and reproduced the same L∞ ratio to all printed digits. |

The original guard and slab staging inherited the older T110 table pack. The corrected repeats use the extended EOS and optics from final-build X (SHA-256 `9c1d07ff811d3106ed6580ffdac6ccc12f7ef2c119a8f7608a75d8cf4626d1bd` and `66f620dc97f7312b0d41d24b101b227c8641055f29ebfaf3833f046d80f3af27`). The earlier outputs remain under `D:/sim_runs/T117/inherited_v1`. The cold fixture used the common pack on its first run. Common-table evidence is in [the gate results](T117_common_table_gates.json).

Stiff slab 1.554 (serial and 16 ranks); smooth test passed; regime property per PREREG G-5; 3.5 criterion missed and recorded. The prior stop was lifted under the registered slab rule. Forced-rejection equivalence and stage-time checks were submitted as the first follow-up before the later inherited gates.

### Slab follow-up and resumed inherited gates

- Forced stage-2 rejection matched its prescribed split with zero owned U, V, flag and restored-clock differences in serial (70888) and at 16 ranks (73700, injection on rank 1). The nested cases (48788 and 52764) also matched, with two restores and depth 2. Exhaustion (9300 and 27080) exited 1 at depth 8. The rank-1 terminal log records nine retries and the final G-2 rejection.
- For each decomposition the observed RHS stage clocks matched the RKL2 offsets, including w1/3, for all 13 simple-rollback, 20 nested and 15 exhaustion records. Completed intervals also checked their final stage endpoint. The fixture hooks and raw logs are in D:/sim_runs/T117/slab_followup_v2. Fixture build PIDs 47988 and 74644. An earlier fixture compile needed the standard float.h include, with no solver launched on that attempt.
- On the frozen X MPI binary, 636 paired rate and timestep audit rows reproduced the cap as 1000 × (0.4 / winning rate) to at most 2.26e-16 relative difference. The selected timestep stayed within the cap and exactly equaled it on 129 rows.
- The ordered F replay resumed with the frozen MPI binary through Task Scheduler. F 16×1 PID 58932 was admitted at 68.32/128 logical CPUs. Shifted 15×1 is queued after its result. Both use dump 17, the common EOS and optics, and a 46 ns stop to cover the 45.13 ns check. This is launch evidence. The triplet and later gate results remain pending.

### Inherited gate continuation and X status

- F 16×1 (PID 58932) exited 0 at 46 ns, step 15696. Its new dump 18 index is step 15244 at 44.99881 ns. Shifted F 15×1 (PID 70376) is live. The two-layout dump comparison and 45.13 ns owner audit remain pending.
- Cold expansion regional residence agrees between serial and 16 ranks. At 0 ns the below-old-range mass, energy and thin emission fractions are each 1 in the floor and bulk. At 0.01 ns they are each 0 on the floor and 1 in bulk. The adjacent-wall region is empty. These are the two sampled inventories. Flux fractions and continuum sensitivity remain open.
- On the common tables, an offline secant check at the 191.013, 200.000 and 209.409 K nodes across sampled density endpoints and old density join found finite positive cv (196.262–715.211 J/kg/K), derived sound speeds (204.094–290.267 m/s), thermal conductivity and Cu diffusivity. Secants taken inward at the true temperature endpoints were also positive in the sampled states. This is a table-level check, with production endpoint interpolation and detailed flux sensitivity still open.
- Task Scheduler now has dependent stages for the 1–4-solid stencil cases (both orientations, 0/20 m/s, 1/2/15 ranks), saved X flux copies, owner ledger linkage and trace Cu, then disabled identity and first static/radial B/E cases. Stencil fixture build PID 34276 completed. Instrumented sources and logs are under D:/sim_runs/T117 and D:/sim_tools/T117. Independent cases within a stage are admitted in parallel under the 90% cap. A prior-stage failure withholds downstream launches.
- Final-build X (PID 70180) was live at 84.193786919797404 ns, step 48121, frame 84. The frame-85 and frame-86 milestones remain pending.

The F triplet observation replays started in parallel as PIDs 37688 (16×1) and 39804 (15×1), at projected 79.86 and 94.86 of 128 logical CPUs. Both use new T117 dump 18 and an observation-only derivative of the frozen MPI binary. The archived diff in D:/sim_runs/T117/f_triplet checks rho, pressure and Cu at (31.25, 0.625) µm in both sweeps and RK stages against the actual neighbors after G-3. It also validates the two reconstructed PVTE faces. Outcomes are pending.

### F triplet and G-4 endpoint evidence

- The F triplet observation passed. PIDs 37688 and 39804 both exited 0. The logs contain 390 and 260 bounded triplet/reconstruction records, respectively, covering both RK stages and sweeps from 44.998807861899735 to 45.14944207822078 ns. Both reconstructed faces passed the PVTE check. The checkpoint observations use the newly written dump 18 from F 16×1. The full shifted frozen replay (PID 70376) is still running, so its independent dump comparison remains open.
- The standalone G-4 endpoint probe linked the unmodified frozen lip_tables.c to the common EOS and optics. All 48 samples across true endpoints, both old joins and three Cu fractions gave finite positive inward/centered cv, production sound speed, conductivity and diffusivity. Across these samples cv ranged 196.26–4735.40 J/(kg K) and sound speed 50.09–33781.43 m/s. Compiler PID 55220 and probe PID 42768, both through Task Scheduler. Raw coordinates, values and fixture source are in D:/sim_runs/T117/g4_edges and D:/sim_tools/T117/g4_edges.c. This covers sampled endpoints, with flux fractions still open.
- Staged the 1000-step thin-static flux, zero-work, speed and cross-layout comparisons behind the first B/E stage. No thin-static solver has launched.

### Frozen F results, stencils and first B/E checks

- Both frozen F replays exited 0 at 46 ns, step 15696 (PIDs 58932 and 70376). New dump 18 at step 15244 is bitwise identical, SHA-256 402d1ff5ba00ad5f3076aaf6a2b501eeb35b4efa47308cd7091160fc63eb2c. Both layouts had 6067 unique site-owner records linked to the corresponding commit and source ledger. The (22,3) records bracket 42.51152 ns and (63,5) records bracket 45.13 ns.
- Every 1–4-solid synthetic case at 0 and 20 m/s in both directions passed across 1, 2 and 15 ranks. Relative flux-copy and one-rank comparison errors were zero. MPI PIDs: radial 68248/32396/35288 and 50720/38476/31700; axial 42844/48732/13168 and 28020/70412/67948. The saved X radial moving stencil also passed, including six identical shared copies at 16 ranks (PIDs 53872, 73132, 40860).
- Trace-Cu fixture PIDs 71168 and 71836 returned 6.9884588563373666e-111 for the positive bounded face, with antisymmetric reverse slope, zero turning slope and two risk counts. No owner duplicates were found in the sampled F records.
- Both same-build disabled controls matched fields, clocks and budget bitwise (PIDs 47428/74664 and 74756/24860). Thick-static legacy/table fields and radial 0/20 m/s layout comparisons also matched bitwise at 1, 2 and 16 ranks. Raw PIDs and outputs are in D:/sim_runs/T117/be_first.
- Thin-static PIDs 68204, 8372 and 74472 exited 0 after 1000 steps without a flux assertion or nonzero work. The fixture had only retained the initial DBL because the output cadence exceeded its capped run length. This is an output setup issue. A rerun uses the same observation executable and writes a step-1000 DBL; the piston batch waits for that result.

The second thin-static attempt (42652, 41580, 51604) again exited 0. The step-1000 DBL was skipped because the driver sets its last-step flag at the maxsteps limit before evaluating in-loop output, then advances to 1001, which is not on the 1000-step output cadence. The third attempt uses the same binary and cadence with maxsteps=1001, making step 1000 an interior output. The postprocessor selects that exact step. The piston wrapper initially held on the missing evidence, then hit a pre-existing empty staging directory on retry. It now uses a fresh directory and remains gated on the thin-static result. No piston solver launched.

### Thin-static pass and piston convergence miss

Thin-static PIDs 49716, 63180 and 71132 exited 0 and retained the step-1000 fields. Static flux checks stayed within 1e-13, work was zero, v/c0 was zero, and cross-layout L∞ was zero.

All eight cylindrical-grid axial piston cases reached 0.5 ns and exited 0. Ideal fixture build PID 48764, SHA-256 04401f8279f16b1d4a6cc2f8c6b569ea0adc92ac5bdc32493ffa227bf352b863. The frozen-tree fixture diff and raw outputs are in D:/sim_runs/T117/be_piston_v2. Advance PIDs were 47936, 31204, 37340 and 75684; retreat PIDs were 25860, 34384, 65388 and 41660, ordered coarse native, coarse slow, fine native, fine slow.

| Motion / cadence | Fine/coarse density L1 | Axial velocity L1 | Pressure L1 |
|---|---:|---:|---:|
| Advance / native | 0.771475 | 0.647452 | 0.660282 |
| Advance / slow | **0.993289** | 0.797639 | 0.805750 |
| Retreat / native | 0.606549 | 0.495224 | 0.493087 |
| Retreat / slow | 0.580705 | 0.482314 | 0.472005 |

The slow advance density L1 is 0.006706843949 on the 500-cell grid and 0.006661835990 on the 1000-cell grid. Both use the same analytic reference and cylindrical-volume weighting over gas, following the T113 collector. The registered fine/coarse limit is 0.85. The independent calculation reproduced the miss from the final DBLs. Across all eight cases the maximum gas Cu error was 1.37e-15, geometry length residual 6.44e-15, and remap residual 3.55e-16, with zero created/failed/C2P counters. Those checks pass. Complete analytic plateau, impulse and work qualification and later annulus, switch/native split and balance gates remain open. No later batch launched. Both existing X runs were left alone.

### B-1 exact mask verification and rerun

Under [1219-J §4](astra_1219J_review.md#4-disposition-and-deciding-check), the original slow-advance density L1 ratio of 0.993289 remains a miss. Before rerunning, all eight regenerated tables passed a read-back check against the scalar integer predicate on every row and frame, including equality as gas and radial planarity. Interior switches are uniformly spaced every m frames. Initial gas volume is 0.0008 per radian. At t=0.5 it is 0.00072 for advance and 0.00088 for retreat. Grid coordinates, frame count, frame clock, and velocities are preserved. The first preflight attempt stopped on a NumPy unsigned velocity conversion for retreat, before any solver launch. The signed conversion was fixed and the entire preflight repeated.

The old and new SHA-256 values and the explicit changed frame/row list (with old and new bits) are retained in D:/sim_runs/T117/be_piston_b1_v2/preflight.json. Before launch the runner matched the original ideal fixture executable SHA-256 04401f8279f16b1d4a6cc2f8c6b569ea0adc92ac5bdc32493ffa227bf352b863. The eight cases are queued under Task Scheduler PlasmaPlume-T117-be-piston-b1, with parallel admission under the 90% cap. First MPI PID 69860. The collector will compare the original and corrected field norms and fail on any ratio above 0.85. Hydro evidence is pending.

### B-1 piston results

All eight corrected cases exited 0 on the unchanged binary. Fine/coarse volume-weighted L1 ratios below use the registered full gas domain and analytic references, in density / axial velocity / pressure order.

| Motion / cadence | Original | B-1 corrected |
|---|---|---|
| Advance / slow | 0.993289 / 0.797639 / 0.805750 | **0.638440 / 0.582512 / 0.582928** |
| Advance / native | 0.771475 / 0.647452 / 0.660282 | 0.636795 / 0.575476 / 0.574807 |
| Retreat / slow | 0.580705 / 0.482314 / 0.472005 | 0.643297 / 0.610057 / 0.587370 |
| Retreat / native | 0.606549 / 0.495224 / 0.493087 | 0.602996 / 0.686418 / 0.640144 |

The slow advance corrected density norms are 0.002304860279 coarse and 0.001471516118 fine. All 12 corrected ratios meet 0.85. The collector explicitly fails on any per-field miss. The corrected cases also passed the actual phase-1 frame and switch sequence, endpoint volumes, full-history geometry residual, plateau and advance shock diagnostics, impulse/work, Cu, endpoint balance, remap and failure-counter checks. Full results are in D:/sim_runs/T117/be_piston_b1_v2/comparison.json.

The scheduled solver batch finished all cases before its child analyzer exited with Windows status 0xC06D007F. With the existing DBLs, a single-threaded collector rerun replaced the plateau dot product with an explicit weighted sum. The convergence norm calculation and thresholds were unchanged. The analyzer exited 0. No solver rerun or solver change was made. The native advance PIDs were 22064/69860, slow advance 38404/73572, native retreat 54268/74948, and slow retreat 39216/48524 (coarse/fine). Remaining B/E gates stay open.

### Remaining B/E fixture preparation

Verified that the B-1 comparison has no failures. Its eight cases already cover the planar axial piston on the cylindrical grid. The next distinct case is the radial annulus. PREREG and gate3_piston.md name the annulus test, but the reviewed files and prior piston run directories provide no radial fixture or reference solution for its convergence and plateau errors. The planar shock and plateau references cannot be reused for radial flow. The existing T113 advance–reverse restart fixture was staged as a runner at D:/sim_tools/T117/be_switch.py, with the B-1 executable hash pinned and new continuous/split checkpoint comparisons. No restart solver was launched ahead of the annulus check.

### Restart and balance continuation

The annulus reference is assigned to astra 1219-K. The existing switch checkpoint seed proved advance-only (256 covers, zero uncovers), despite the earlier advance–reverse description. The unchanged ideal fixture reached 0.1 ns at step 256 (MPI PID 37340, exit 0). Split 1 exited 0 (11144); split 2 launched (51796). The remaining split comparisons are pending. A separate reversal fixture is staged with the same grid, wall speed magnitude and clock, reversing at frame 16 (0.05 ns) and selecting checkpoints on both sides. It uses the B-1 integer mask convention and preserves the ideal executable. That fixture is queued under Task Scheduler.

The frozen production native split task waits on the switch results. It compares the evolved continuous and reloaded fields, wall epochs and every post-restart owner source row. The subsequent ledger task queues an analysis-only derivative of the frozen ideal fixture for consecutive global inventories. It will assess the ideal step limit of 1e-10 and cumulative limit of 1e-9 and the remap limit of 1e-12. The production source-only analysis tests the 1e-6 cumulative threshold for explicitly measured transfers. It does not establish a full production balance until the boundary and transport terms are accounted for. No annulus reference or solver was started.

### Restart and balance evidence

- Advance-only reference PID 37340 and all six switch splits passed. Fields matched bitwise and the largest terminal epoch difference was 4.07e-20. The advance–reverse reference (48656) and eight splits (16968, 58188, 53004, 41944, 65276, 48596, 51020, 27308) also passed, with zero field difference and maximum epoch difference 3.39e-20. These include checkpoints on both sides of the reversal.
- Production native restart PIDs 47644 and 49480 passed. The split at checkpoint 19, step 15260, matched uninterrupted fields bitwise, all subsequent owner source rows and the terminal wall epoch exactly at 45.15 ns.
- The archived ideal analysis-only derivative (build PID 75480) verified 1160 advancing and 1100 retreating inventories (PIDs 38936 and 66552). Maximum normalized step residual 1.61e-15, cumulative residual 1.61e-14 and remap residual 1.93e-16 pass 1e-10, 1e-9 and 1e-12. Across 2286 production source calls per F layout, maximum normalized step source residual was 4.72e-11, cumulative 2.77e-14 and remap 2.71e-16. All booked source/opposite entries cancel. The production source checks are within their thresholds. Full-domain production balance across boundary and transport terms is still open.

### B-2 annulus preflight and reference

- The B-2 specification hash matched its registration. All eight generated tables passed independent read-back before reference integration. The stored masks matched rational ring counts, treated exact ties as gas, and had the prescribed ring switches, planar-in-z velocity, native/slow decimation and 0.0300 initial gas volume. Terminal gas volumes were 0.0288 and 0.0308 for advance and retreat. Each change was a single connected 32-cell ring with a persistent gas neighbor. The production 2 ns subsample has no pair within this fixture's 0.5 ns. Full masks, frame lists, volume changes and input hashes are in D:/sim_runs/T117/annulus_b2/preflight.json and input_manifest.json.
- The separate moving-grid Euler reference is running under Task Scheduler. Advance reference PIDs 61376 (M=2000), 66272 (4000) and 36736 (8000) completed their numerical checks, then the mask-independent settling test advanced to PID 75376 (16000). No two consecutive refinements have qualified yet. Reference code, level checks and histories are in D:/sim_tools/T117/annulus_reference* and D:/sim_runs/T117/annulus_b2.
- The eight scored runs and observation-only cylindrical ledger companion are queued behind certified references for both signs. The runner pins the B-1 ideal SHA, keeps the observation diff, checks DBL and wall epoch identity, and evaluates all 12 inequalities and scalar decisions with both the certified level and its predecessor. No scored annulus solver has launched.

The advance reference completed M=16000 and 32000 with normalized step residuals at most 2.622e-12 and cumulative residuals at most 1.130e-12 through M=32000. The 32000-to-16000 comparison on the 500-cell grid gave density, radial velocity and pressure changes of 2.663e-5, 2.493e-5 and 2.743e-5, above their 1e-5, 1e-5 and 7.143e-6 bounds. There are zero consecutive refinements meeting all conditions at M=32000. The final registered level M=64000 (PID 61612) remains live. Even one passing comparison at that level cannot supply two consecutive passes. The registered sequence is continuing to its cap. Scored annulus cases have yet to launch.

### B-2 result: reference inconclusive at the registered cap

The advance reference completed M=64000 (PID 61612, exit 0, 102401 integration steps). Normalized maximum step and cumulative conservation residuals were 5.695e-12 and 1.443e-12. There were zero consecutive qualifying refinements at the cap.

| M=64000 vs 32000 | Density | Radial velocity | Pressure |
|---|---:|---:|---:|
| 500-cell projected L1 change | 4.16812e-5 | 3.83220e-5 | 4.31362e-5 |
| 1000-cell projected L1 change | 4.02124e-7 | 3.30612e-7 | 3.51651e-7 |
| Registered bound | 1.00000e-5 | 1.00000e-5 | 7.14286e-6 |

Window indices matched on both grids. The relative changes in impulse, work and shock speed were 4.323e-7, 4.323e-7 and 6.728e-6. The advance result is reference inconclusive under the registered two-consecutive-refinement rule. The reference task exited 1 on that criterion. The hydro task stopped at its reference-status guard before spawning any solver. The retreat reference, eight scored solver runs, reference sensitivity decisions, 12 scored L1 inequalities and cylindrical hydro ledgers remain unevaluated. Gate 3 stays open. Full-domain production balance remains an evidence gap. Frozen numerics and thresholds were unchanged.

Raw reference evidence is in D:/sim_runs/T117/annulus_b2/ref_1_64000/ and scheduler logs are in D:/sim_tools/T117/annulus_b2.log and annulus_hydro.log.

### B-2.1 shell-average certification

Verified the registered 1219-L hash prefix 3e05f28baa86d50e. The shared projection restricts the stored reference shells in conserved variables with cylindrical weights and recovers primitives once per target shell. Certification and scoring both use the saved shell means. The original B-2 projection files and inconclusive record remain preserved.

Preflight passed 120 analytic checks across both signs, both grids and all six registered levels. Constant states and two-state jumps on a face, at a centre and on either side yielded maximum primitive and integrated conservation differences of 2.22e-16. An initial preflight-only comparison exposed rounding in the analytic fixture coordinates. Computing the prescribed overlaps from rational coordinates resolved it before any reference profile reprocessing. No registered criterion changed.

Advance certified at M=64000 using the six hash-verified archived profile/history pairs. M=32000 and M=64000 were the first two consecutive qualifying refinements. For the last refinement, the shell-mean changes in density, radial velocity and pressure were 2.280e-7 / 6.004e-8 / 8.292e-8 on N=500 and 2.175e-6 / 2.010e-6 / 2.153e-6 on N=1000. Window indices agreed. The retreat sequence started under Task Scheduler using the original moving-grid reference executable. The frozen hydro cases are gated on certification of both signs. The checker and advance/preflight evidence are archived in T117/B-2.1. The restart evidence and existing production full-balance gap are recorded above.

Retreat certified at M=64000. M=32000 and M=64000 supplied the two consecutive passes. The final shell-mean changes (density, radial velocity, pressure) were 2.3544e-6 / 2.3373e-6 / 2.2197e-6 at N=500 and 2.3554e-6 / 2.3374e-6 / 2.2208e-6 at N=1000. Windows agreed, and relative impulse and work changes were both 1.046e-6. The M=64000 reference PID 25572 exited 0 after 102401 steps, with maximum normalized step residual 9.192e-12, cumulative residual 3.411e-12 and far-field residual 2.037e-12. The guarded hydro batch released after both certifications, and its observation executable SHA256 is aa1a28b840828c4a7640d9163bc7c9c5fa41f3556cf17ab92774b574b663178c. Scored results and cylindrical-ledger checks are pending.

### B-2.1 annulus hydro result

All eight frozen B-1 ideal cases and all eight observation companions exited 0 at T=0.5. The observation checks verified the committed mask and axis reflection. The collector verified bitwise identity of DBLs and wall epochs, phase-1 and terminal switch records, staircase and swept geometry, positivity, Cu, counters, isolation, scalar limits, and all 12 profile inequalities. All scalar and profile decisions matched between M=64000 and its M=32000 predecessor.

| Motion / cadence | M=64000 fine/coarse: density / radial velocity / pressure | M=32000 fine/coarse |
|---|---|---|
| Advance / native | 0.740852 / 0.723522 / 0.745677 | 0.738721 / 0.721046 / 0.743213 |
| Advance / slow | 0.737223 / 0.707089 / 0.727987 | 0.735323 / 0.704726 / 0.725931 |
| Retreat / native | 0.676380 / 0.672621 / 0.665485 | 0.675447 / 0.670989 / 0.663990 |
| Retreat / slow | 0.614738 / 0.607078 / 0.591155 | 0.613890 / 0.605533 / 0.589837 |

Across all five conserved components the maximum normalized cylindrical step and cumulative residuals were 4.799e-12 and 1.905e-11 against limits of 1e-10 and 1e-9. Maximum remap residual was 3.406e-15 against 1e-12. Absolute residuals, all coarse and fine errors, sensitivity, geometry and scalar metrics are archived in T117/B-2.1/comparison.json along with the observation diff. The production hydro task's nonzero result was a NumPy boolean JSON serialization error after all 16 successful exits. A Task Scheduler collector-only pass converted those booleans to Python bool and exited 0 on the existing artifacts. No solver reruns or changes to scoring were made.

The B-2.1 annulus portion passes. The archived restart and ideal balance results stand. The production budget and source ledgers do not establish an independent full-domain balance with measured boundary and transport contributions. The production cumulative 1e-6 full-balance criterion therefore remains an evidence gap. The X trajectory remains under its separate monitor.

### 1219-M literal frame-63 G-6B shared-face closure

Production-observation preflight (PID 75288) verified 9×1, all 270 axial cells per rank, and radial ownership split between ranks 0 and 1 at 10.5 µm. A first preflight (61176) exposed an observer-only indexing error before the restart was launched. The corrected observation executable SHA256 is d8fc9e631ef6974dbfda25137ed9295d8fb07d45d2b05920ef539316ae757512. Its diff is archived.

Both layouts restarted from the same T116 H dump 25 and history, with active source and replay off. Shared 9×1 PID 48880 and local 16×1 PID 51884 exited 0 at 62.507 ns, step 26673. Frame 63 committed eight changes at step 26669, 62.501157908087841 ns. The cut passed through the actual solid pair at (10.25, 2.625)/(10.75, 2.625) µm. Both owner copies had identical flags (33/33), post-mirror primitive and conservative scratch values, flux and split pressure in both RK stages. They matched the local counterpart bitwise, as did the three adjacent face records, including active faces. The step timestep was identical at 0.0016738604587952306 ns. All ten terminal owned field arrays were bitwise identical. Epoch times and counters agreed; the maximum wall-work difference was 7.276e-12 in code units, maximum swept-volume difference 1.066e-14 and maximum transaction residual 2.939e-16. Creation, failed route, conversion, traction floor and fallback counts were zero. Evidence is in T117/1219-M.

The 16-rank G-5A synthetic matrix started under Task Scheduler after the shared-cut pass. Production Gate 1 and remaining 1219-M reporting follow. The 800 ns writer and reads remain on hold.

### 1219-M G-5A synthetic matrix at 16 ranks

All four added 1–4-solid cases exited 0 on the archived synthetic derivative (SHA256 227ab420294f0b031a36b9a20f65a066f2bc333c88c5129fdaa9c5757d6cd4fb), using 16×1 radial and 1×16 axial layouts. Radial speed 0 / 20 m/s used PIDs 59436 / 34980, axial used 63012 / 8828. Each case had 72 keys and two actual rank copies at every key. The maximum relative difference against the serial control and between owner copies was zero in all four cases, below 1e-14. The archived 2- and 15-rank controls retain their earlier scope. Gate 1 is next.

### 1219-M production Gate 1 observation runs

Built an observation-only derivative of the frozen MPI executable (SHA256 6f4751f7304f4a77dbb3382f96ede38b3a394d1d6512046d157205a41e5b2e2a, build PID 57804). The first staging attempt stopped at an include anchor before compiling. The corrected patch records owned gas inventory at operator boundaries, pre/post remap, and full-step exit. It measures the two RK hydro stages, the discrete cylindrical pressure correction, physical boundary fluxes, owner wall ledger, and accepted RKL boundary Cu and total energy transfers using the production increment recurrence. Existing source rows provide the seven signed channels. The observer and collector are archived in T117/1219-M/Gate1.

The actual table-absent it15 control started from zero under Task Scheduler at 16×1 (MPI PID 34348) with frozen common table hashes, tstop 46 ns, and a separate diagnostic write stream. All 16 replay and 16 input sidecar files appeared. The replay-off moving-control comparisons are queued under a separate Task Scheduler task using the original dump-17 checkpoints and exact parent inputs. No 800 ns writer or replay reader was launched.

The first quiescent control step had exactly zero measured radial momentum change and an observer radial input of -3.643e-17 code units after cancellation of separately summed geometric and boundary pressure terms. This is an observer cancellation issue requiring a numerically stable evaluation of the same discrete terms before applying the registered normalized gate. No tolerance or floor was substituted. The active-state balance, legacy release finding, moving-parent identity, separate transport evidence and G-4/5D reporting remain open.

### 1219-M Gate 1 miss: unfunded legacy ambient release

The actual table-absent production control with the diagnostic write path confirmed creation at step 183, 17.257624114430207 ns, earlier than the candidate at 46 ns. The previous geometry clock was 17.13050956125052 ns. Rank 0 released (2.25, 0.125) µm at volume 0.28125 per radian and simultaneously covered (2.75, 0.125) µm. The released solid storage contained 0.33860082288296173 mass and 0.071000376972807727 energy in code units per radian. Its Cu and both momentum components were zero.

Across this same legacy latch call, owned gas mass rose from 32502.979578227194 to 32503.318179050078 and energy from 6820.5895642819023 to 6820.660564658875. The changes are +0.338600822884 and +0.071000376973, matching the released storage to subtraction roundoff. Cu and both momenta were unchanged. The unchanged face/source books across the bracket and the independent cell record isolate the creation to geometry release. The mass and energy remap residuals were approximately 5.21e-6 and 5.20e-6 against 1e-12. This is also a zero-creation gate miss independent of global normalization and of the separate quiescent pressure cancellation issue. Median or cumulative dilution cannot clear it. Raw excerpts are archived in T117/1219-M/Gate1/legacy_first_release.log.

Qualification stopped at this miss. The already-launched diagnostics (legacy 34348, F16 75312, F15 74616) were left running. Full-domain production balance and reporting remain open. The 800 ns writer and all readers remain held pending reviewed disposition. Neither X run was changed.

### Amendment H zero-VOF control preflight and start

Verified the registered 1219-N SHA prefix 5943fc4b53203546. The new SV1AWAL2 control wall.bin is 181410044 bytes, SHA256 d96275e1b2529611efac6e9f2329552e9b06c50b9d0eee1c0dab186b201fd892. All three pinned paired inputs have identical header and coordinate bytes (108 × 233, 801 frames, 0 ns origin, 1 ns cadence). The control was independently read back with every added bit and both velocity planes identically zero. Continuous it15 crater and crown, common EOS/optics/source inputs and CROWN_ON were preserved. The failed table-absent path is diagnostic only.

Frozen executable 54e173b5… launched the isolated replacement writer from zero to 46 ns (MPI PID 53408). The activation log confirms the full table and clock. Independent reconstruction through the first 258 phase-1 epochs matched committed gas volumes and counts. Simultaneous covers and releases occurred at 183 (source-first), 194 and 196 (hydro-first). The provisional maximum remap residual was 2.471e-16, with zero creation, failed route, conversion and work-floor events. The matched frozen read is gated on writer exit, geometry audit and the diagnostic stream seal.

The observation-only companion compiled (PID 74120; SHA256 674e79533102f204469d6890ea70e61a98ae4240360ff1e73724f42ef052d3d4). It records owned committed mask digests, zero wall velocities and repeated epoch calls. Its hydro balance uses the actual split-pressure difference before cancellation of the cylindrical boundary and geometry terms. The companion and frozen switch/cut restarts are queued behind the diagnostic pair. Complete production balances, F overlap reconciliation and companion identity remain pending. The already-running 1219-M moving observations continue as evidence to be checked against the unchanged moving-arm parents. The 800 ns hold remains in force.

Amendment H interim audit through writer step 3472 (30.003971616 ns): all 3473 committed epochs matched the independently reconstructed gas volumes exactly at logged precision. The 18 transactions covered 22 and released 16 cells. Maximum remap residual was 3.691e-16, with zero creation, failed routes, conversion failures and traction floors. The moving observer prefixes also matched the frozen parents: F16 had 1523 identical phase-1 epochs through 44.409869448 ns and F15 had 1401 through 44.253920165 ns. Every complete owner source-ledger row read was a byte-identical prefix of its parent (at least 1522 rows per F16 rank and 1400 per F15 rank). Final identity, full balances, owned cell-mask digests, transition Cu accounting and replay evidence still await completed logs.

The two replay-off moving Gate 1 observations reached 46 ns and exited 0 (16×1 PID 75312 and shifted 15×1 PID 74616). On both layouts, the final DBL, DBL index, wall-epoch history and every owner source ledger matched the corresponding frozen parent byte-for-byte. Each completed 2286 steps and ten remaps. Across the five measured gas components, maximum normalized step and cumulative residuals were 2.013e-16 and 6.303e-16 at 16 ranks, and 1.920e-16 and 6.546e-16 at 15 ranks. The minimum required scope for this result is the moving dump-17-to-46 histories. The observed solid-face transport count was zero, and the collectors found zero failures. The complete component, remap and identity records are archived in H/balance_F_16.json and H/balance_F_15.json.

Replacement-control diagnostics and balances remain in progress. The frozen writer was live past 34.06 ns at step 5773 with 19 committed transactions, maximum remap 3.691e-16, and zero creation, failed routes, conversion failures or traction floors. The replacement-control whole-domain conservation collector is staged for the split-pressure observer; it counts the measured wall flux once.

The interim replacement trajectory reached step 8073 (37.612640412 ns) without a forbidden epoch counter. Its binary ownership-independent ring reconstruction matched all 8074 phase-1 transition counts (36 covers and 28 releases). The committed source-site row for the cell released at (4.25, 0.125) µm on hydro-first step 356 has pre-source conserved Cu density 0.0120484311871 in code units. That row is after hydro, so it verifies admission of a Cu-bearing released cell but does not by itself isolate the remapped Cu. A narrow observation-only dump-8 restart through the same actual transitions was submitted to Task Scheduler to record conservative Cu immediately before cover and immediately after release, in both parities. It leaves the active frozen diagnostic writer untouched.

The direct Cu observation passed. The dump-8 16×1 observer PID 24684 exited 0 at 21.21 ns and matched all 96 frozen phase-1 records through step 369. At step 343 (source-first), the cover transferred 1.135562154e-6 and the release received 1.616391057e-2 Cu per radian in code units. At step 356 (hydro-first), those amounts were 3.760021762e-7 and 6.403333703e-3. Step 369 also had nonzero Cu on both sides. Values come directly from the conservative transaction array before cover routing and after donor sharing. The maximum remap residual across the diagnostic remained 2.471e-16. The observer diff and rows are archived under H.

The frozen replacement writer remained live at 40.407745433 ns, step 10105, with 26 transactions and maximum remap 3.691e-16, zero creation, failed routes, conversion failures or traction floors. The matched reader, switch/cut restarts, full epoch reconciliation and replacement-control balance are pending.

The live writer prefix through 43.372821669 ns matched all 12352 reconstructed phase-1 ring volumes to recorded precision and all switch counts. All 16 replay streams had the same contiguous 12351-interval partition through source step 12350, including empty records. The audit checked 136445 packets against the reconstructed open floor at each actual write epoch and against the independently booked rank-local mass, energy and axial impulse. Maximum relative disagreement was 4.580e-16; no packet was written to a closed floor ring. This is a live-prefix result. The terminal stream seal, read-side overlap audit and remaining restart/control qualifications wait for the writer to finish.

### Amendment H frozen diagnostic writer completed

MPI PID 53408 exited 0 at exactly 46 ns (terminal record step 13994). All 13994 phase-1 epochs matched the independent ring volumes at logged precision, including 32 transactions, 58 covers and 40 releases. The maximum remap residual was 3.691e-16. Creation, failed routes, conversion failures, traction floors and fallback records were zero.

All 32 diagnostic stream and input files were sealed by size and SHA256. Every one of the 155624 writer packets was on its rank's owned open floor at the corresponding epoch. All 16 source streams shared 13994 contiguous intervals, including 203260 empty rank records, ending at 4.600000000000038e-8 s on the accumulated source clock. The largest writer packet-to-ledger disagreement was 4.580e-16 relative over mass, energy and axial impulse. The terminal geometry, seal and packet ledger are archived under H.

Matched frozen reader PID 67308 is running against that completed seal with the same zero-VOF table. A live audit reconciled 7008 rank calls (438 intervals per rank) using exact rational interval overlaps. The maximum relative disagreement across combined writer and reader checks was 4.580e-16, with zero covered contributions in the audited window. Reader timesteps began to differ from the writer at step 197, and the audit uses each actual source clock. The full reader reconciliation, cut/switch restarts, and replacement-control observer campaign remain pending. The diagnostic stream stays isolated from the held 800 ns campaign.

The matched reader live audit now covers 3765 completed source intervals per rank through step 3764 (about 30.5 ns). The independent exact-rational clock-overlap reconstruction verified 70633 packet contributions and reconciled all 60240 rank receipts. Maximum relative writer/reader disagreement was 4.580e-16. No covered contributions or straddle files were present in the audited range. The full reader, frozen cut/switch matrix, and control ledger are still pending.

The matched read overlap audit extended through step 6327 (about 34.85 ns). All 101248 completed rank receipts (6328 intervals per rank) reconciled against 118190 packet contributions, with maximum relative disagreement 5.570e-16. No covered contributions or straddle files were present. No new solver was launched.

The live matched-read audit extended through step 8581 (about 38.29 ns). All 137312 completed rank receipts (8582 intervals per rank) reconciled with 165724 overlap contributions at a maximum relative disagreement of 5.570e-16. No covered contributions or straddle logs were found. The matched read remains active and the follow-up jobs are still gated on its completion.

The matched read overlap audit extended through step 11495 (about 42.29 ns). All 183936 rank receipts (11496 intervals per rank) reconciled against 247181 overlap contributions. Maximum relative disagreement was 5.173e-14, below 1e-12. No covered contributions or straddles were observed in the audited range. The separate table-absent legacy diagnostic PID 34348 eventually exited 0; the measured legacy conservation failure stands.

### Amendment H matched read completed

The frozen matched reader PID 67308 exited 0 at 46 ns, step 13994. All 13994 committed epochs matched reconstructed ring volume and transition counts; maximum remap residual was 3.157e-16. Zero forbidden epoch events occurred. All 32 sealed writer file hashes rechecked unchanged. The full exact-rational overlap audit reconciled 223904 reader rank receipts against 311197 contributions, with maximum relative disagreement 5.173e-14 against 1e-12. There were zero covered contributions and no straddle files.

Task Scheduler released the switch/cut sequence (first solver PID 44356) and the replacement-control observer (PID 20108). The stable split-pressure control observer's first ten quiescent steps measured exactly zero momentum residual. Across its first 1666 completed steps through 27.105582540 ns, the five-component maximum normalized step residual was 2.858e-16 and the maximum cumulative residual was 1.745e-16. These are prefix results. Complete control identity, committed masks, repeated boundary calls, final balances and frozen switch/cut results remain pending.

The live control observer audit covered 69520 owned-rank masks through step 4344 (31.612556275 ns). Every digest matched the independently reconstructed committed ring and every observed wall velocity was zero. The observer recorded 352352 repeated calls to the same wall epoch through that prefix, with one committed mask record per owner and step. All 29 checked frozen-parent artifacts or prefixes matched, comprising 13 DBL fields and all 16 owner source-ledger prefixes. The live checker uses the common last fully flushed step across ranks. Through step 4318 (31.565171494 ns), the maximum normalized balance residual remained 2.858e-16 per step and was 5.954e-17 cumulative at that time.

The first frozen switch restart (PID 44356, dump 6) matched every one of 2129 common phase-1 rows through step 2295 (28.235469402 ns), and all six available DBLs through dump 11 were byte-identical to the uninterrupted writer. Its terminal checks, the after-switch case, and the changed-cut case remain pending.

### T117 X first frame-85 transition

Frozen MPI PID 70180 committed the first frame-85 post-transaction record at step 64544, 84.500003731063643 ns. Eight cells switched, comprising four covers and four releases. The counters advanced to 374 covers, 300 releases and 92 transactions, with zero creation, failed routes, conversion failures or fallback events. Maximum recorded transaction residual remained 3.110e-16.

The next phase-0 record, step 64545 at 84.500011094951120 ns, proves completion of the first full step in frame 85. The measured step length was 7.363887474e-6 ns. The per-radian wall ledger advanced from (radial impulse, axial impulse, work, swept volume) = (-433232.0380679142, -80769.838236399068, -52009.784782830109, 39.633125146991347) to (-433232.08915254427, -80769.850576511715, -52009.786647141227, 39.633129076182101). The next selected timestep was 8.100276220496705e-6 ns under an RKL cap of 0.0020282172712695963 ns in the step-64544 audit. Frame 86 and 90 ns remain pending. Raw milestone records are archived in T117/X.

All 16 owner source ledgers were present for steps 64544 and 64545, with 187 accepted source substeps each, no rejected attempts or endpoint/range counters, and exact gas/opposite sign pairing in all seven channels. The first step's observed mass and energy changes were 2.419300427e-20 kg and 1.195277393e-11 J. Its booked gas changes were 2.419300427e-20 kg and 1.195277393e-11 J at the displayed precision. The run continued to 84.689545322 ns (step 64660) during the audit.

The replacement observer's live mask and frozen-parent identity audit passed through step 6539 (35.15267977844554 ns), including 104640 owned-rank masks and 583696 repeated epoch calls. The five-component balance passed through step 6548 (35.166815357 ns), with maximum normalized step residual 2.858e-16 and cumulative residual 2.979e-16. The first frozen switch restart matched 3565 common phase-1 rows through step 3731 (30.433255556 ns); all seven available DBLs through dump 12 matched byte-for-byte. Both jobs remain live. Terminal checks and the remaining restart cases are pending.

The replacement-control observer matched 140848 owned-cell masks and all checked frozen artifact prefixes through step 8802 (38.609044484078325 ns), with 882752 repeated calls observed. Its live balance through step 8801 (38.609044484 ns) has maximum normalized step residual 2.858e-16 and cumulative residual 2.703e-16. The first frozen switch restart matched 4970 common phase-1 records through step 5136 (33.124675520 ns), with all eight available DBLs through dump 13 matching byte-for-byte. Terminal checks and the queued after-switch and changed-cut cases remain pending.

### T117 X first frame-86 transition

Frozen MPI PID 70180 committed the first frame-86 post-transaction record at step 65232, 85.500108907990338 ns. Two covers committed, advancing the counters to 376 covers, 300 releases and 93 transactions. There were zero creation, failed routes, conversion failures or fallbacks. Maximum recorded transaction residual remained 3.110e-16.

The next phase-0 record, step 65233 at 85.500391733145435 ns, verifies completion of the first full step in frame 86. Its measured timestep was 2.828251551e-4 ns. The wall ledger (radial impulse, axial impulse, work, swept volume) went from (-440338.92092964845, -80724.136739764319, -52268.673052723454, 40.166756877710341) to (-440340.96281232242, -80724.118256135756, -52268.743495041512, 40.166908823267875) per radian in code units. Step 65232 selected the next timestep of 3.111076706e-4 ns under an RKL cap of 2.666817874e-3 ns.

All 16 owner source ledgers were present at steps 65232 and 65233. They recorded 569 and 608 accepted substeps, respectively, zero rejected attempts, zero endpoint/range counts, and exact gas/opposite pairing. The first step's observed mass and energy changes were 2.558847227e-19 kg and 4.099660307e-10 J, matching the booked gas changes at the displayed precision. Raw epoch, RKL, source and budget rows are archived in T117/X. The run continued to 86.037509816 ns (step 65711) at the monitoring check. The 90 ns outcome remains pending.

The replacement-control observer matched 178736 owned masks and every checked frozen-parent artifact prefix through step 11170 (41.854000918716245 ns), with 1181168 repeated epoch calls. Its live balance through step 11181 (41.871045277 ns) retained a maximum normalized step residual of 2.858e-16 and cumulative residual of 5.063e-16. The first frozen switch restart matched 6337 phase-1 records through step 6503 (35.101764181 ns), with all nine available DBLs through dump 14 byte-identical. Both runs remain live, and the after-switch and changed-cut cases remain queued.

Control observer PID 20108 matched 216848 owned-cell mask digests and all tested frozen-parent prefixes through step 13552 (45.05997243216516 ns). The balance audit through step 13559 (45.07790212686728 ns) found maximum normalized step residual 2.858e-16 and cumulative residual 2.354e-16. The first switch restart matched 7643 phase-1 records through step 7809 (37.226354044 ns), with all nine available DBLs byte-identical. The terminal collector is queued under Task Scheduler behind successful control observer exit. It starts no solver. The remaining restart cases are still queued.

### Amendment H replacement-control terminal balance and identity

Observer PID 20108 exited 0 at 46 ns. Its terminal collector passed the five-component physical balance over all 13994 completed steps and 32 remaps. Maxima were 2.858e-16 per step and 1.420e-16 cumulative, against 1e-10 and 1e-6. Maximum committed transaction residual was 3.691e-16 against 1e-12. No forbidden counters or nonzero solid-face transport were recorded. The observer matched the uninterrupted frozen writer byte-for-byte across all 38 checked artifacts, including the full DBL history, wall epochs and 16 source ledgers. All 223904 owned mask digests matched the reconstructed ring with zero wall velocities. The audit counted 1560656 repeated boundary calls and one committed mask record per owner and epoch. The terminal balance and identity JSON files are archived under H.

The first frozen switch restart PID 44356 matched 8992 phase-1 records through step 9158 (39.101584661 ns), with all ten available DBLs through dump 15 byte-identical. It remains active; its terminal check and the after-switch and changed-cut cases remain pending. The matched writer/read, Cu probe and moving production balances retain their recorded passes. The 800 ns hold remains in force.

The before-switch frozen restart (PID 44356) matched every one of 10323 consecutive phase-1 records through step 10489 (40.924466831 ns), including all eleven available DBLs through dump 16 byte-for-byte. It remains active. The after-switch and shifted-cut cases are still queued behind its terminal result. The control balance finalizer remains complete with exit 0.

The before-switch restart PID 44356 matched 11634 consecutive phase-1 records through step 11800 (42.674621006 ns), and all twelve available DBLs through dump 17 matched the frozen parent byte-for-byte. Its terminal result and the two queued restart cases remain pending. No additional solver was launched.

The frozen before-switch restart PID 44356 matched 12931 consecutive phase-1 records through step 13097 (44.290832109 ns). All twelve completed DBLs through dump 17 matched the frozen parent. The terminal check and both queued restart cases remain pending.

### T117 X terminal 90 ns outcome

Frozen 16-rank MPI PID 70180 exited 0. The terminal wall epoch and dump 36 both record exactly 90 ns at step 69949, frame 90. Windows Task Scheduler returned 0. The terminal epoch recorded 388 covers, 309 releases and 98 transactions, with maximum remap residual 3.110e-16 and zero creation, failed routes, conversion failures or fallback events. All 16 terminal G counters recorded zero rejected states, table-edge or below-range events, and retries. The replicated cap-hit counter was 21830 per rank. The last completed step used 6.814212394e-4 ns, with 1227 accepted source substeps and zero source rejections across all owners. The terminal output, wall, budget, source and RKL evidence is archived in T117/X. This verifies the trajectory outcome; the full RKL stage-envelope join is separate.

### 1220-A addendum, initial workstation pass

- X reached 90 ns at step 69949, frame 90. The moving-face traction accumulator `Pw_floor` rose from 233070 to 317768 (+84698). This counter records nonpositive moving-face traction set to zero and is separate from the Gate 1 forbidden-state counters.
- RKL audit recorded 23,843 accepted stage records, with 58 at 66 stages and the first at step 65551. The serial and 16-rank zero-RHS extension was queued through Windows Task Scheduler. Zero-start F16/F15 frozen parents and their balance companions are queued behind this gate.
- The existing before-switch restart continued under MPI PID 44356 during this pass. One dispatcher was queued for the remaining after-switch and changed-cut cases, with joint admission for 31 ranks and distinct run directories, logs and result fragments. Reservation markers in the legacy runner's two unused directories prevent duplicate launches after it archives the before-switch result. A directory-exists exit from that runner is expected at that point.
- The sealed stream retains the 37-ULP writer tail. Writer and reader represented ends are 4.600000000000038e-8 s and 4.6000000000000134e-8 s. The uncovered 2.448454613156962e-22 s contains nonempty contributions on rings 13–19 totaling about 5.1990e-27 kg and 1.9941e-20 J, with zero axial impulse. Per-ring receipt verification remains open.
- The dedicated T114 noon +08:00 refresh is enabled and has priority. The 800 ns campaign remains on hold.

**Item 5 PASS.** Serial and 16-rank MPI both produced bitwise identity for every stage count 2–66 at Cu = 8.71891233510053, 8.7189123351005282 (one ULP below the upper bound), and −8.71891233509181e−12 (lower bound). The workstation archived both fixture hook diffs in `T117/1220-A/`.

### 1220-A restart and moving balance progress

The frozen before-switch restart (MPI PID 44356) exited 0 at exactly 46 ns, step 13994, with zero phase-1 column differences and maximum remap residual 3.691e-16. The parallel dispatcher started after-switch PID 34452 and changed-cut PID 25860 under its shared 31-rank admission (85.39 projected logical-core equivalents out of 128). The zero-start frozen F16 and F15 parents are live on PIDs 37892 and 37824, respectively. Their balance companions remain queued.

### 1220-A sampled G-4 residence

The archived `residence.csv` sums owner inventories before taking fractions at each sampled time, separately for floor, adjacent wall and bulk. The old-range condition is density below 1e-5 kg/m³ or temperature below 200 K. On X from 82.998259855 to 90 ns, only the adjacent-wall samples had nonzero below-old fractions. The maxima were 7.134e-8 mass, 1.229e-7 energy and 4.378e-10 thin emission. The sampled dump-17 F16/F15 and H diagnostic writer inventories had zero below-old fractions. These are sampled inventories. Qualification-wide heat and Cu flux fractions, rarefaction, trace-condensation energy and the thin-versus-legacy comparison remain open. The existing legacy static fixture stops at step 1 and the thin fixture reports step 1000, so their terminal fields do not provide a matched thin comparison.

The sealed reader has detailed source-cell receipts only on ranks 0 and 1 at selected sites. The all-rank source ledger sums receipts within each rank. Neither supplies committed per-ring evidence for every overlap and destination. The existing aggregate reconciliation and open 37-ULP tail disposition stand. A complete item 8 requires additional observed receipts, with frozen writer and reader files preserved.

The 11:26 +08:00 restart prefix check matched the registered exact phase-1 columns through step 1007 (26.18968409 ns, 824 rows) for after-switch PID 34452 and step 961 (26.15979576 ns, 795 rows) for changed-cut PID 25860. The maximum scaled cumulative or checkpoint-relative ledger differences were 0 and 1.332e-15, respectively. Both had maximum remap residual 2.955e-16. These are live prefixes. Frozen moving parents F16 (37892) and F15 (37824) reached 28.993 and 28.796 ns. No terminal fragments yet.

### 1220-A item 8 miss: selected ring 11 energy receipt

The sealed rank-0 stream SHA matched its manifest. At committed reader step 1480, destination (11,3), the only nonzero energy share for ring 11 came from writer record 1479. The observed pending energy density times cell volume is 4.3239851822837771e-20 J. The exact-rational intersection gives 4.323985182312128e-20 J. Absolute error is 2.8350892487595354e-31 J, or 6.556658104095426e-12 of gross, above 1e-12. The frozen difference of cumulative products reproduces the observed extensive energy bitwise. The binary64 writer endpoints, overlap endpoints and original energy are respectively 0x1.c9cbcb5846c6ap-26, 0x1.c9d3adc50e314p-26, 0x1.c9d3adc13c0bcp-26, 0x1.c9d3adc50e314p-26 and 0x1.a55bfb3012d05p-48. The destination was open in the committed mask. The selected-cell checker stops here. The separate 37-ULP terminal tail remains open.

T114 noon trigger-b exited 0 and the handoff was consumed. At this pass's check the already-launched F16/F15 parents (37892/37824) were at 33.358/32.926 ns, and the after-switch/changed-cut restarts (34452/25860) were at 28.301/28.169 ns. No job or frozen binary was altered.

**Frozen-stream item 8 disposition (12:35 decision): miss — superseded by H.1.** The ring-11 receipt and 37-ULP tail are distinct findings. The frozen stream remains uncertified and its audit is closed. The selected-receipt checker remains archived. H.1 §5.2 repeats the per-ring audit on a fresh seal. Replay-off items 7, 9 and 10 continue independently.

### 1220-A condensation source ledger

Across 381,488 X owner calls the condensation book removed 1.07650e-14 kg and 2.18465e-7 J from gas. The corresponding totals are 2.94709e-15 kg and 1.15056e-7 J for each F dump-17 layout, and 1.73813e-14 kg and 4.50531e-7 J for the H control. Condensation accounts for 3.77%, 3.19% and 4.34% of the gross sum of booked condensation, wall and radiation gas energy in those three histories, respectively. The opposite entry cancels exactly on every owner row for the reported components. See the archived `condensation_totals.json` and its collector.

These sums establish transfer magnitudes and bookkeeping closure. Attribution specifically to trace Cu outside the old density range and its sensitivity remains open because these rank ledgers integrate over all owner cells. The energy shares above are source ledger fractions. Spatial transport fractions and rarefaction remain open.

### 1220-A continuation: rarefaction screening and thin comparison

The frozen X DBLs 33–36 contain no cell below the old density or temperature cutoffs at those four output times. This does not erase the short adjacent-wall residence in the more frequent inventory samples. At the density minimum of each DBL, a finite-difference density gradient gives L = 1/|grad(log rho)| of 0.104, 0.0557, 4.93 and 0.0581 um. Those cells have Cu mass fraction above 0.999 and temperature 24–57 kK. The implied cross sections needed for a neutral hard-sphere mean free path to equal L, using the Cu atomic mass, are about 2.03e-15, 7.41e-15, 2.00e-18 and 5.84e-15 m2. These are inverse estimates from lambda = m_Cu/(sqrt(2) rho sigma), without a selected collision cross section. The hot, Cu-rich states require a collision model to infer a physical Knudsen number. This calculation does not measure transport-weighted residence in the rarefied cells.

Task Scheduler admitted a frozen 16-rank table-absent reference for E, MPI PID 7384, at 49.14 projected logical-core equivalents out of 128. It uses the same thin-static fixture ini, inputs other than the table, output cadence and step count. The comparator reports step-1000 differences on common gas cells. Removing the table also removes the synthetic internal solids, so the comparison is a diagnostic of the full table-versus-legacy case and cannot isolate an interface discretization effect. No new gate threshold applies.

The thin-versus-legacy diagnostic completed with exit 0. At step 1000 (0.01 ns) the maximum absolute difference was zero in all ten output fields on the 2,264 common gas cells. The comparison excluded 40 solid cells in the thin-table arm. The field-wise result is archived in `thin_legacy_comparison.json`.

**X archived transport subset.** The production RKL audit contains four face rows at each of 23,843 rate-winning cells from 82.498639 to 89.999319 ns. Among those faces, 40,696 nonwall rows touched an endpoint outside the old density or temperature range. Those rows contributed 67.306% of the sum of absolute area-weighted energy flux and 8.034% of the equivalent Cu flux sum. The energy column is the solver's combined thermal and transported-Cu enthalpy flux. Each recorded step contributes one sample without timestep weighting. The rate-winner selection is biased toward high-rate cells. Full-domain, stage/time-weighted flux fractions and trace-Cu condensation attribution remain open.

**Trace-Cu condensation sensitivity.** The frozen EOS probe (compiler PID 74116, probe PID 42588) evaluated the production specific thermal removal term at two F16 floor samples, dump 18 (75,3) and dump 19 (76,3). Both bulk densities are in the old range and their Cu densities are 7.538e-6 and 8.775e-6 kg/m3, below the old lookup floor. Replacing the current lookup density by the old clamp in the standalone comparison changes the specific term by 3.290e-11 and 7.837e-12 relative. The frozen executable and rates were left unchanged. This is sensitivity of the specific term at two archived states. The actual active condensation and its outside-old-range share are not established by a DBL state alone.

The 14:32 replay-off restart prefixes still matched the frozen parent in all registered exact columns through step 4950 (32.770 ns) after-switch and step 4817 (32.520 ns) changed-cut. Maximum scaled ledger differences were zero and 6.438e-15, with maximum remap residual 3.691e-16 for both. Terminal verification and the full-domain transport fraction remain pending.

**X winner-face time weighting.** The 23,843 winner records match the rank-0 source ledger step IDs and represented times. Weighting their area-scaled absolute fluxes by the corresponding physical timestep reduces the below-old-range fractions to 4.151% for combined energy and 0.1278% for Cu. Small-step winners have disproportionate weight in the per-step fractions reported above. The weighted calculation still samples the faces at the selected rate winner and does not integrate the full-domain RKL recurrence.

At 15:31 +08:00 the evolved after-switch DBLs 8–13 and changed-cut DBLs 7–13 matched the frozen parent byte for byte. The exact phase-1 columns matched through step 6144 (34.589632 ns, 5,961 rows) and step 5950 (34.310760 ns, 5,784 rows). Scaled ledger differences were 0 and 6.438e-15, with maximum remap residual 3.691e-16 in both. These are prefix checks only.

At 16:02 +08:00 the zero-start frozen F16 and F15 source ledgers each had a contiguous prefix from step zero with identical step, time and dt across all owners. F16 had 11,727 common calls through 43.1028412 ns and F15 had 11,293 through 42.5437869 ns. Every gas and opposite entry canceled exactly over these prefixes. Full-domain balance and observer identity require the terminal histories and are still pending.

### 17:01 +08:00 infrastructure stop: audit writes on exhausted D:

| Case | MPI PID | Last wall epoch (ns) | Step | First identified source audit write error |
|---|---:|---:|---:|---|
| Zero-start F16 frozen | 37892 | 44.494386797 | 12828 | rank 1 cell (11,3) |
| Zero-start F15 frozen | 37824 | 43.864707401 | 12327 | rank 1 cell (9,3) |
| After-switch | 34452 | 36.719508041 | 7535 | rank 0 cell (7,98) |
| Changed-cut | 25860 | 36.235094635 | 7289 | rank 0 cell (6,247) |

Both Scheduler wrappers exited after their first MPI exit 1. The second member in each pair also reports MPI abort code 1 in stdout and a source-audit write rejection in the rank logs. D: had about 6.4 MB free at inspection. Rank-0 terminal numerical counters show zero rejected states, table-edge events, below-range events and retries for all four. This is a shared storage failure, with no numerical acceptance result inferred. Neither F observer launched and neither restart reached 46 ns or emitted a terminal fragment. All raw data was left in place. Recovery needs storage or an approved run volume, and an audit-volume check before relaunch. The frozen stream remains uncertified under the H.1 disposition.

### 1220-E recovery: fresh replay-off dispatch

Preflight measured 2,484,479,127,552 bytes free on D:, above the required 1,270,000,000,000 bytes. The dispatcher verified the frozen MPI and observer executable SHAs and staged fresh directories beneath D:/sim_runs/T117/replay_off_1220E. One Task Scheduler task manages all six jobs, with the observers admitted after both zero-start parents exit successfully. After-switch PID 35200 and changed-cut PID 72880 launched together at 64.21/128 projected logical-core equivalents. F16 PID 34192 and F15 PID 4724 launched at 94.84/128 combined projected equivalents. The earlier aborted histories receive no credit. No remaining files from those runs were changed.

Both L13 workers were alive on the WSL check after cleanup. X PID 6980 last complete crown row began at 613 ns, and F PID 6982 at 337 ns.

### 1220-E replay-off changed-cut miss

The fresh 15-rank changed-cut restart (MPI PID 72880, dump 6) first differs from the frozen 16-rank H diagnostic writer in the registered exact phase-1 wall-epoch time column at step 7861. The changed-cut time is 37.317221965656074 ns versus 37.31722196565607 ns in the parent, a one-ULP difference. In the 8,851-row prefix inspected, the time was the only differing exact column. Fresh DBLs 7–14 match the frozen parent by SHA-256. Fresh DBL 15, at approximately 37.5 ns, differs. The 46 ns terminal check is still pending. This is an item 9 miss under the existing exact criterion.

The fresh after-switch prefix (PID 35200) matched all exact columns over 9,042 inspected phase-1 rows through step 9225, with zero scaled ledger difference, maximum remap residual 3.691e-16, and matching DBLs 8–15. The F16/F15 parent PIDs 34192/4724 were still running at 44.619/44.068 ns when checked. Items 7 and 10 remain open. No new jobs were launched or stopped. Frozen item 8 remains superseded by H.1.

### 1221-A read-only changed-cut diagnosis

The changed-cut run remains FAIL. The 15-rank PID 72880 stays on the frozen path to 46 ns for diagnosis. No solver, input, runtime setting or threshold was changed.

I joined the committed floor-cell rows at global rings 13–16, axial index 3, over steps 7682–7861 to the frozen writer's per-ring packet records. All 720 ring/step pairs were present. At step 7774 the changed-cut ring-16 packet density was 0.058333180652442564 kg/m³, versus 0.05833318065244256 when converting the writer's stored mass using the receiving volume. The archived PE calculation independently reproduces the unequal admitted masses on this step. At earlier steps, differences between a stored packet divided by volume and a native density can include the packet encoding and recovery rounding, so these comparisons do not identify the first physical state difference. The corresponding axial packet impulse at these sites is zero in both histories.

The writer has no pre/post U audit at rings 13–16 in that interval, and the same-cut dump-6 control has no cell audit. Across the 540 comparable writer and changed-cut rows at (7,3), (8,3) and (11,3), the first pre/post U mismatch is radial momentum at (11,3), step 7804, during the hydro-first operator order. Pre-source values are 27.426424052247263 (writer) and 27.426424052247253 (changed cut). The first incoming packet mismatch at the three shared sites is a mass density difference at (11,3), step 7805. The same-cut dump-6 control agrees with the writer at the sampled rank-0 and rank-1 packet-ledger entries and dt at 7682, 7774, 7804 and 7805. These observations bound the first difference on the audited sites. The pre/post state and cell flags on both sides of the affected faces were not recorded, so the causal link from the PE normalization to the step-7804 winning cell is still open.

At common DBL 14 (step 6431, printed 34.99974 ns), all ten fields are bitwise equal. At common DBL 15 (step 7978, printed 37.49988 ns), the following field differences are in native output units.

| Field | Different binary64 words | Maximum absolute difference |
|---|---:|---:|
| rho | 8368 | 8.76180e-5 |
| vx1 | 14967 | 1.24568e-3 |
| vx2 | 12385 | 1.35279e-3 |
| vx3 | 0 | 0 |
| prs | 8369 | 2.85051e-3 |
| tr1 | 24892 | 7.43156e-12 |
| tr2 | 0 | 0 |
| T | 8369 | 1.30092 |
| qlas | 7743 | 5.85066e12 |
| qrad | 8366 | 1.13997e11 |

Full terminal ledgers, counters, field differences and missing balance terms will be assessed from the original completion records. No observation replay or changed-path build was launched in this read-only pass.


### 1221-A released observation replay

Task Scheduler task PlasmaPlume-T117-obs-1221A built the logging derivative in D:/sim_tools/T117/obs_1221A/build from frozen T117 sources and MPI flags, using MinGW-W64 GCC 5.1.0. Build PID 50384 was admitted at 55.48/128 projected logical-core equivalents. The [source diff](T117/1221-A/observer/observation.diff) SHA-256 is `46796bb33f9fa7638073c2489f0e43e54ea4cb1175e825f24ddff0aa83580aee` and executable SHA-256 is `0ddef869f2bce63b05a3cd591dfa75cc3e6650a759c8cd13cecdd794ab4625b5`. The frozen executable was not modified.

The three available frozen dump-14 copies agree at SHA-256 `603d094f965193206cb117ae71dcb8cd7f610776833f3b903c2c8e3c4ade2ead`. Dispatcher PID 54140 is staging separate replay-off destinations at D:/sim_runs/T117/obs_1221A/cut_15 and cut_16. Neither MPI member had started at the staging check. Both use the original tstop and the existing -maxsteps 7870 switch. The gate compares each exact phase-1 prefix through step 7803 to its own frozen reference and requires reproduction of the changed-cut time miss at step 7861. The trace remains unqualified until those checks complete.

After input staging, the dispatcher admitted observer MPI PIDs 71688 and 44712 for the 15- and 16-rank cuts together at 85.68/128 projected logical-core equivalents. Startup and both validation gates remain pending.

The running observer prefixes match all registered exact columns bitwise through step 6701 on 15 ranks (271 rows, PID 71688) and step 6731 on 16 ranks (301 rows, PID 44712), each against its own frozen reference. These are partial checks. The 7803 prefix and step-7861 reproduction gates remain pending, and the diagnostic traces have not been interpreted.

The fresh F16 parent (PID 34192) exited 0 with both the terminal wall epoch and new DBL 19 at exactly 46 ns, step 13532. This confirms the parent only. The F15 parent and both restart members were still running, and neither F observer had started at the check.

The fresh F15 parent (PID 4724) also exited 0. Its terminal wall epoch and new DBL 19 both record exactly 46 ns at step 13532. The existing replay-off dispatcher admitted F16 observer PID 28980 and F15 observer PID 24704 at 98.03/128 projected logical-core equivalents. Both are now running. Their full-domain balances and bitwise identity remain unverified.

The 1221-A observer exact phase-1 prefixes continued matching their respective frozen references through step 7553 for the 15-rank replay (1,123 rows) and step 7625 for the 16-rank replay (1,195 rows). Neither full gate was available at the check.

The fresh F16/F15 frozen parents used byte-identical target-source tables (SHA-256 5deaf73ee85fbe21fdbd06a178853fca2a7feda6f194c551a775d19afe9c044c) and wall tables (d598f3fac2bfbdc05b853fd75acf462bc24a6290338566220f8c79e55b867973). Each rank-0 source ledger contains 13,532 calls. The first cross-layout physical dt difference is at step 7805, 1.724007061977266e-12 s (F16) versus 1.7240070619772662e-12 s (F15). The first represented time difference is at step 7945, 37.477079505496164 versus 37.477079505496157 ns. These are cross-layout diagnostics. The input equality and nearby clock divergence locate a comparison window but do not identify the PE mechanism or establish either arm's registered observer identity.

### 1221-A observation gates and trace

Both observer layouts exited 0 at step 7870 (16 ranks, PID 44712; 15 ranks, PID 71688). Each matched all exact phase-1 columns bitwise for 1,373 rows from step 6431 through 7803. The 15-rank observer reproduced the frozen step-7861 time mismatch. [Gate records](T117/1221-A/observer/gates.json).

The committed cell audit provides the following sequence at full precision. Values are listed in 16-rank then 15-rank order.

| Step | Located difference |
|---|---|
| 7690 | First unequal recorded packet at the six selected floor cells. Ring 14 energy density is 620898.98838973977 versus 620898.98838973965 J/m³. The selected cell's recorded pre/post conservative states still agree. |
| 7774 | Ring 16 has unequal mass density, 0.05833318065244255 versus 0.058333180652442564 kg/m³, with identical audited pre/post conservative states. This agrees with the decomposition-dependent PE credit isolated in 1221-A. |
| 7796 | First unequal committed post-source conservative state among the six cells. At (15,3), equal pre-source density 25.17443762209124 receives mass density 0.20177027964601457 versus 0.20177027964601463 kg/m³. Post-source density is 25.376207901737253 versus 25.376207901737256. |
| 7797 | The density difference persists into the next pre-source state at (15,3). The first unequal resolved face flux in the printed observer records is the stage-1 lower axial face there, with density flux 0x1.c00000p-47 versus 0x1.300000p-46 in code units. |
| 7804 | Both layouts identify (12,3), kind 2, as the source limiter on rank 0. Its pre-source radial momentum is 28.910241688150474 versus 28.910241688150485. At (11,3) it is 27.426424052247263 versus 27.426424052247253. The incoming mass and energy densities agree at both cells. |
| 7805 | The first unequal physical dt is 1.6793794844904295e-12 versus 1.6793794844904275e-12 s. The actual RKL stage sequence at 7803–7807 is 6, 7, 6, 7, 6 on every rank of both runs, one depth-zero trial accepted per step. |

The observer captured different PE rank partials at 7774 and 7796, consistent with the changed grouping in 1221-A. The installed formatter rendered the plain %a fields with six fractional hex digits. The reduced denominator, target numerator, normalization, admitted PE/Knight components, face states and raw reduction values are therefore rounded in the observer logs. The apparent equality of those printed fields cannot resolve the one-ULP mechanism. The comparison excludes uninitialized conservative ghost slots at MPI faces. The source audit establishes the packet-to-density change and persistence at (15,3), and the observer identifies the same eventual limiter. The intermediate full-bit flux and operator path from (15,3) to (12,3) and (11,3) remains unresolved. The exact replay gate passed, while the observer precision is insufficient for a complete causal trace. No correction or rerun was launched.

[Committed cell rows](T117/1221-A/observer/committed_sites.csv), [comparison inventory](T117/1221-A/observer/first_differences.jsonl), and [per-rank rate rows](T117/1221-A/observer/rate_7803_7807.log).

### 1221-A Step 3b raw-word observer

Task Scheduler task PlasmaPlume-T117-obs-1221A-3b built the logging-only derivative in D:/sim_tools/T117/obs_1221A_3b/build with MinGW-W64 GCC 5.1.0 and the frozen MPI flags. Build PID 36460 was admitted at 42.92/128 projected logical-core equivalents. Executable SHA-256 is `5abe5daddc25d5b74be75c6d0dec063aee5a390a6716c771ac66259578e87fef`. The [diff from frozen](T117/1221-A/observer_3b/observation.diff) SHA-256 is `038f431c0b3949642665ba0837cce855641a9d3a94772f499ae6681cba254a94`. The [diff from the Step 3 observer](T117/1221-A/observer_3b/format_and_coverage.diff) SHA-256 is `d0ec7ac920b6718c834834cc8a7918b4e176a9ca532890b0d592af1ff9b21341`.

The latter diff adds a memcpy/PRIx64 formatter and extends the logged region to absolute I=10–17, J=3–5. It retains the existing PE and rate instrumentation and adds the source commit, pre/post U, all four face fluxes, flags, and owner/halo primitive copies after boundary exchange. There are no new solver reductions or changes to its arithmetic. The dispatcher stages dump 14 in D:/sim_runs/T117/obs_1221A_3b and uses the original exact prefix and reproduction gates and the step-7870 stop. It protects the 07:00 T114 refresh window and admits the 15-rank layout first if both do not fit. The 1220-E solver jobs remain undisturbed.

Step 3b MPI PIDs 73108 (15 ranks) and 27856 (16 ranks) were admitted together at 68.46/128 projected logical-core equivalents. The respective prefixes matched every registered exact column through step 6793 (363 rows) and 6781 (351 rows). The full gate and raw-word trace interpretation remain pending.

The fresh F balance observers also matched all exact phase-1 columns against their own frozen parents through step 2416 (F15, PID 24704) and 2460 (F16, PID 28980). Each observer's latest DBL 11, printed at 27.49843 ns, matched the corresponding parent's bytes. These are partial identity checks. The terminal balances remain pending. The original changed-cut PID 72880 and the after-switch PID 35200 have no terminal outcomes yet.

### 1221-A Step 3b exact propagation

Both observers exited 0 at step 7870 (15 ranks PID 73108, 16 ranks PID 27856) from byte-identical frozen dump 14, SHA-256 `603d094f965193206cb117ae71dcb8cd7f610776833f3b903c2c8e3c4ade2ead`. Both passed all 1,373 exact phase-1 prefix rows through step 7803. The 15-rank observer reproduced the first cross-layout exact miss at step 7861. [Gate records](T117/1221-A/observer_3b/gates.json).

All 23,436 matched PE ring terms agree bitwise, and every observed local partial reproduces by binary64 addition. The first unequal reduced denominator occurs at step 7684. Rings 13–16 have words `3e22d7fdcf5d3390`, `3e355bb97a58340c`, `3e362c11d5cc7e7f`, `3e25f951a543dbdc`. The 16-rank owners compute `(13+14)+(15+16)`, with partials `3e3ec7b86206cdd4` and `3e40945d54373636`. The 15-rank owners compute `((13+14)+15)+16`, with partials `3e4a79e51be9a62a` and `3e25f951a543dbdc`. Repeating those additions produces the observed `m_gas` words `3e4ff839853a9d20` and `3e4ff839853a9d21`. The numerator and quotient still agree at 7684. At 7687, the same grouping changes the normalization word from `3ff06c654cba5489` to `3ff06c654cba548a`, and the first admitted PE difference appears at ring 13. The first total packet difference is ring 14 energy at step 7690. Ring 16 mass differs at 7774. A Knight admission difference first appears at 7797, downstream of the first changed committed state.

At step 7796 the pre-source density at (15,3) is identical. Adding the respective packet density words `3fc9d39bc8313440` and `3fc9d39bc8313442` reproduces the respective committed density words `4039604f293a7552` and `4039604f293a7553` exactly. At step 7797 RK stage 1, the owner primitive at (15,3) differs and the radial face 14|15 mass flux changes from `4042d9450ce1163c` to `4042d9450ce1161b`. The synchronized primitive halo copies agree with their own owner within each layout throughout the observed region. All 14,868 matched face flag rows agree across layouts. The radial face 13|14 differs at 7797 stage 2, 12|13 at 7798 stage 1, and 11|12 at 7803 stage 1. The first pre-source differences at (13,3), (14,3), (12,3), and (11,3) occur at 7798, 7800, 7802, and 7804, respectively. The [keyed raw-word chain](T117/1221-A/observer_3b/chain.json) preserves the exact intermediate face, halo, conservative state, and reduction words.

At step 7804 both layouts select the same source cell and kind (12,3), kind 2. The source inverse words are `4228f492539230d6` and `4228f492539230de`. Multiplying by the exact compiled time unit and dividing by CFL reproduces the global limiting inverses `40665465a7c3371b` and `40665465a7c33722`. The logged global parabolic inverse is identical. Taking the reciprocal and then multiplying by CFL reproduces the selected dt words `3f5b83d3fda95302` and `3f5b83d3fda952f9`. Those are the actual trial lengths at 7805. Both layouts accepted one depth-zero seven-stage trial at 7804 and one depth-zero six-stage trial at 7805. This establishes the observed chain from PE reduction grouping through source state, halo and face flux, and the limiter to the dt split. The recorded runs did not include any correction.

The original changed-cut PID 72880 remains diagnostic only; at the check it was at 42.989 ns. The after-switch PID 35200 was at 43.280 ns and the F15/F16 balance observers (24704/28980) were at 30.239/30.491 ns. Their terminal outcomes remain pending.

### 1221-A fresh restart terminal checks

The changed-cut PID 72880 and after-switch PID 35200 both exited 0 at 46 ns, frame 46, step 13994. The dispatcher shape assertion included a checkpoint terminal row on the parent side only (phase 2 at step 167 for the cut and step 184 for after-switch). Pairing evolved rows by step and phase preserves every row and identifies those two parent-only checkpoint rows separately.

After-switch matched all 13,868 paired exact rows, with zero normalized cumulative and checkpoint-relative ledger differences. Evolved DBLs 8–19 and the terminal SHA-256 matched the reference. The maximum remap residual was 3.691e-16, with zero forbidden epoch counters.

Changed-cut remains FAIL and diagnostic only. Its first exact epoch difference is the timestamp at step 7861, phase 1. There are 6,151 differing exact rows of 13,890 pairs. The radial and axial impulse maximum normalized differences are 7.80337e-9 and 3.90466e-9 for both cumulative and checkpoint-relative ledgers, above 1e-10. Work, swept volume, gas volume and remap volume ledger columns agree. Both terminal rows record 58 covers, 40 releases and 32 transactions, with maximum remap residual 3.691e-16 and zero forbidden epoch counters. The terminal DBLs differ. Maximum absolute terminal differences in code units include density 4.28668e-4, radial velocity 2.78275e-2, axial velocity 2.01199e-2 and pressure 1.29545e-2. The linked evidence records all ten fields over common printed dump times, retaining the step indices and terminal hashes.

[Paired epochs, ledgers and field growth](T117/1221-A/restart_terminal.json) · [Raw terminal rows](T117/1221-A/restart_terminal_rows.txt) · [Read-only comparison](T117/1221-A/restart_terminal.py). This comparison measures topology through epoch counters. Cell-level mask identity and a full independent production transport/source balance are outside this restart comparison; F15/F16 balance observers remain active.

### 1220-A item 7 fresh zero-start F balances

Both zero-start frozen parents and full-balance observers reached exactly 46 ns and exited 0. The observer collectors covered every full step 0–13531 with no failures. Each arm matched its own frozen parent byte for byte for all 20 DBLs, the dump index, the full wall epoch history and every owner source ledger.

| Layout | Parent / observer MPI PID | Max normalized step | Max normalized cumulative | Max observer remap | Forbidden solid transport |
|---|---|---:|---:|---:|---:|
| F15 | 4724 / 24704 | 2.657e-16 | 4.994e-16 | 0 | 0 |
| F16 | 34192 / 28980 | 2.858e-16 | 2.497e-16 | 8.498e-17 | 0 |

Both terminal wall ledgers have maximum remap residual 3.691e-16 with zero creation, failed routes, and conversion failures. The moving-face traction-floor counter is 6387 in each arm. It is a separate counter. The per-component source, RKL, step, cumulative, and remap quantities are in the [F15](T117/1221-A/balance_F_15_observed.json) and [F16](T117/1221-A/balance_F_16_observed.json) result fragments. Item 7 passes its per-arm balance and identity checks.

The exact selected-cell comparison matched 39,803 committed rows across layouts. At step 7804 and 37.225655333650735 ns, cell (22,3) differs by one ULP in pre-source density and retained a one-ULP difference after source. The audited packet mass, energy and axial impulse match at all selected rows. The packet and time observations are consistent with an upstream difference outside these sites. These histories did not log the PE ring-sum terms or normalization, so the Step 3b mechanism is not independently attributed on the zero-start F arms. The full new F field identity claim is within each arm only.

For item 10, both fresh F histories have 94 inventory samples per region from zero through 46 ns, with zero below-old-range mass, energy and thin-emission shares in all three regions. This extends the sampled residence result to the zero-start qualification histories. The [regional evidence](T117/1221-A/f_zero_selected_and_residence.json) does not measure full-domain heat/Cu flux or active trace-condensation fractions. Those remain reporting gaps. The thin-versus-legacy and X winner-face measurements above retain their recorded scope.
