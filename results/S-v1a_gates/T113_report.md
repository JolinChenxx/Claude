# T113 amendment G-5 interim report

The production PVTE serial and MPI executables compiled successfully through Task Scheduler. The serial high-kinetic-energy endpoint fixture passed. Qualification is still open. The 16-rank endpoint fixture passed after diagnostic capacity was released. T112 remains unscored.

| Item | State |
|---|---|
| 5A global thin-wall test | Implemented global indexing for the table/control union and used it on both owned and reconstructed halo cells. Saved DBL 18 moving stencil passed at r = 6 um, row j = 6. The synthetic orientation, wall-thickness and zero-speed cases remain pending. |
| 5B source and endpoint guard | Shared conserved-state validation checks both source inversions, with raw Cu and a cancellation-scaled energy tolerance. The serial conversion fixture passes at both endpoints, just inside and just outside with kinetic energy 10^6 times endpoint internal energy. All trial conserved inputs remain byte-identical. All 11 assertions passed on every one of the 16 ranks. Direct source-path trials remain pending. |
| 5C RKL convention | Main cap uses CFL_par divided by the receiving-cell rate for PVTE RKL, with cap hits counted. The stage-1 RKL2 clock uses w1/3. Fixed-stage and adaptive cosine convergence, stiff slab refinement and forced rollback tests remain pending. |
| 5D audit | Added per-rank reject/flatten and interval-restore records, unique owned PLM site counts per step/direction, pre-close summaries, per-output cold inventories by wall region, and full-precision replay overlaps. Audit coverage, cumulative cold residence, replay stream validation and complete ledger closure remain unverified. |
| 5E normalized Van Leer | Normalized differences before products and recorded underflow-risk candidates. A legacy arithmetic build and comparison of actual subnormal-triggered activations remain pending. |
| Additional requalification | Cold expansion, PVTE static B/E and piston/restart gates, and same-build disabled identity remain pending. |
| Short production checks | Pending unit and regression qualification. |

Build SHA-256 (MPI) c264fbb4336b72911608139fa2797a0d793f15297789233ceaea3e6e4b360edb.

Build SHA-256 (serial) aa34e2ded4619ed4f78629ae40f7cf82f5050942a8d47ad0fba27ecfd6cfde7e.

[Serial endpoint evidence](T113/endpoint_serial.log). The [MPI endpoint fixture](T113/endpoint_mpi.log) exited 0 under Task Scheduler (launcher PID 35380). The one-rank DBL 18 reference exited 0, and its paired 15- and 16-rank flux probes precede the stiff-slab refinement sequence. No 800 ns G-5 runs have been launched.

The [saved-stencil flux evidence](T113/saved_stencil_flux.log) covers steps 15724 through 15726 and both RK stages. The 15-rank face and both 16-rank copies agree exactly with the one-rank values for mass, Cu, radial and axial momentum, and energy. All three probes exited 0.

## 23:05 status and stiff-slab result

There are no T113 launch or outcome records after 21:45. Both prior stiff-slab runs completed before 21:10. The serial run reproduced the original N=16 reference errors (Linf 0.3459469 and 0.2192507, ratio 1.578). With N=512 as the reference they are 0.3552995 and 0.2286032, ratio 1.554. The registered 3.5 criterion is missed. Successive L1 and Linf orders are both about 0.63 at the final refinement, so this sequence has not established stable second-order convergence. The fixture exited 0 on execution; that exit does not qualify the convergence gate. Smooth eigenmode and forced rollback evidence are needed before classifying the miss.

[Serial stiff-slab log](T113/slab_refine_serial.log) and [MPI stiff-slab log](T113/slab_refine_mpi.log).

## 23:05 continuation

- **5A synthetic flux gate failed.** Both cut copies differ on the synthetic 1–4-solid suite. Maximum relative duplicate differences are 1.0884e-2 radial and 4.9607e-3 axial, above 1e-14. The axial fixture initially reached LipSource's full-column guard (exit 1); rerunning the source-free fixture with the source call omitted on all layouts allowed both axes to be evaluated. The saved production stencil passed separately.
- **Static PVTE:** thick wall passed with zero normalized Linf and volume-weighted L1 across all compared layouts. Thin wall missed the 1e-10 gate (maximum normalized Linf 9.300e-7). The stationary gas-volume residual was zero in every table case.
- **5B source helper:** high-kinetic-energy exact endpoint and inward trials passed on both boundaries and preserved U byte-for-byte. Both outward trials exited 1 with explicit source G-1 rejections. This fixture calls the production source validation helper on constructed inputs.
- **Slab tests 2–3:** the stability-limited smooth runs passed in serial and MPI with final fixed-2, fixed-6 and adaptive ratios around 3.92, 4.01 and 3.83. The initial fixed-2 run was outside its stability interval. Serial/MPI forced stage-2 and nested rejection matched prescribed halves and nested halves exactly in owned U, V, flags and the restored clock. Depth exhaustion failed closed as intended. These are test-only RHS and forced-rejection hooks. The stiff-slab miss remains recorded above.
- **Cold expansion:** both PVTE runs exited 0 at 0.01 ns. Minimum rho, pressure and saved temperature agreed exactly between one and 16 ranks (0.96282444, 0.02746047 and 99.34123 K).
- **5E legacy trace value:** at the reviewed subnormal-risk triplet, the legacy limiter reconstructed -6.74336e-112 while normalized Van Leer gave +6.98846e-111. The fixture counted one risk candidate per evaluation.

[Flux, static and cold checks](T113/synthetic_static_cold.txt) and [source, smooth, rollback and limiter logs](T113/targeted_checks.log).

## Mirror-loop correction and retest

The original synthetic failure is confined to the four-solid run on the low side of the cut at transverse indices 36–37, for both RK stages. On the receiving rank, the solid-to-gas interface falls immediately before the first reconstructed halo. The mirror loop started at that halo and skipped the interface, leaving the adjacent solid primitive unmirrored. The fix starts the loop one index earlier and applies allocation bounds to both reflected-source directions.

With the correction in the isolated fixture, every recorded synthetic 16-rank cut copy agreed exactly with the one-rank reference in both directions, for zero and moving walls, across 72 duplicated face/stage records per case. PVTE thin-wall pairs at 1, 2 and 16 ranks now have zero L1 and Linf. The [retest log](T113/mirror_retest.txt) records the comparisons. The corrected shifted-layout and thick-wall confirmation are still pending.

Same-build disabled identity passed bitwise across both saved DBLs at one and 16 ranks. This fixture compares the inactive wall flux call with a runtime bypass of that call while keeping the other common solver code identical.

### 2026-12-18T23:19:07+08:00 scheduled results

- piston_adv_500_native: exit 0; final stored t=5.000000e-001 ns, step 1165.
- piston_adv_500_slow: exit 0; final stored t=5.000000e-001 ns, step 1170.

The corrected shifted 15-rank synthetic cases also agree exactly with the one-rank reference and with their duplicate cut copy. Corrected thick PVTE table-on and legacy fields agree exactly at 1, 2 and 16 ranks. The original failing logs remain in the report as regression evidence.

The corrected production builds exited 0. MPI SHA-256 7989cdfb469283d6e3c8675692a6ca33a9dcd172d6ec45bfea0e4f6ba18b6469. Serial SHA-256 828471b06c6e1c194f7e9f3b3c7cf5c4cdf27b1ffeca79db0dd9f7cd2a19e560. The first short X check is running on the pre-mirror-correction G-5 build and remains a diagnostic. The corrected short suite and native restart pair have separate Task Scheduler queues and directories.

### 2026-12-18T23:23:28+08:00 scheduled results

- g5_mirror_native_pilot: exit 0; final stored t=1.515767e+000 ns, step 101.
  [Per-rank counters and warnings](T113/g5_mirror_native_pilot.log).

### 2026-12-18T23:24:56+08:00 scheduled results

- piston_adv_1000_native: exit 0; final stored t=5.000000e-001 ns, step 1627.

### 2026-12-18T23:30:38+08:00 scheduled results

- g5_mirror_native_uninterrupted: exit 0; final stored t=2.027369e+001 ns, step 294.
  [Per-rank counters and warnings](T113/g5_mirror_native_uninterrupted.log).

### 2026-12-18T23:36:11+08:00 scheduled results

- piston_adv_1000_slow: exit 0; final stored t=5.000000e-001 ns, step 1639.

## Astra 1218-I confirmation queue

The confirmation fixtures and remaining verification use the 1676d5a9 solver sources. The radial fixture retains the production LipSource call and the original source settings. Its probe covers both 23|24 and 29|30. The 2-rank layout leaves 29|30 inside a rank, while the 16-rank layout supplies both copies at rows 17–18. The earlier source-free confirmation remains a separate result.

The corrected native uninterrupted run reached 20.26187 ns at step 293 and exited 0. [Initial audit coverage](T113/audit_coverage.txt) reconciles 799 radial and 394 axial unique owned PLM events exactly to the rank summaries, from 2,121 raw activation rows. This short run had zero recorded sub-old-range mass, energy and emission in the sampled intervals. The split native run, corrected F checks, corrected piston and ledger cases, disabled identity, and legacy arithmetic retest are scheduled. They remain subject to the measured host cap.

### 2026-12-18T23:43:24+08:00 scheduled results

- piston_ledger_1: exit 0; final stored t=5.000000e-001 ns, step 1165.

At 23:44 +08, corrected X (MPI PID 60780) reached 83.46305 ns, step 46535, with wall transaction failure and C2P counts at zero. The 16-rank and moved-cut F checkpoints have separate cap-gated slots, so they can launch before X finishes when the host has capacity. The queued pre-fix F inputs were archived before launch. The original X diagnostic remains running.

The earlier one-rank advance piston ledger (before the bounded mirror correction) closed over 1,166 states to 7.66e-15 maximum normalized per-step residual and 1.36e-14 cumulative. The maximum volume residual divided by area was 0.00164905, within its 0.0025 cell width. This is baseline evidence. The corrected one- and 16-rank ledger runs remain queued, together with the corrected piston/restart, Astra confirmations, disabled comparison, legacy arithmetic and synthetic replay audit.

## G-5 slab decision

The insulated cosine fixture used the production RKL recurrence with a test-only constant-coefficient discrete Laplacian. The comparison was against exact discrete decay exp(-lambda_h t) at a fixed end time for each halving sequence. Serial and 16-rank results agreed.

| Stage selection | N=4 to N=8 Linf error ratio | Observed order log2(ratio) |
|---|---:|---:|
| Fixed 2, within its stability interval | 3.916416 | 1.969534 |
| Fixed 6 | 4.005073 | 2.001829 |
| Adaptive | 3.834237 | 1.938940 |

A forced stage-2 rejection matched two prescribed half-steps exactly in owned U, V, flags, and restored time. Nested rejection matched the prescribed nested split exactly and reached depth 2. Forced rejection through depth 8 exited 1 with the G-2 interval rejection on both decompositions, as required. See [raw check excerpts](T113/targeted_checks.log).

The smooth test supports second-order time integration. Under PREREG G-5, the stiff-slab ratio of 1.554 against the N=512 reference is classified as a regime property. The 3.5 stiff-slab criterion was missed and remains recorded. Steps 2 and 3 continue.

## Operator hold on further step-3 launches

The corrected F pair and native split were still queued. Their Task Scheduler launchers were disabled before any of those three solvers started, and their staged inputs were retained. Both X diagnostics had already launched and remain active. The corrected piston/restart, disabled identity, audit and ledger, and legacy activation checks remain scheduled under the existing cap. No additional 5A code change was made.

## Hold lifted: 1676d5a9 disposition (2026-12-19)

**Step 3 fails. Do not launch the 800 ns runs.** Existing successful step-2 fixtures were collected rather than rerun.

| Check | Result |
|---|---|
| Astra production-source radial and thick legacy/table confirmations | Exact agreement on compared flux copies and fields, including the 29\|30 off-cut comparison; static geometric change and sweep are zero. [Radial](T113/astra_i_radial_confirmation.txt), [static](T113/astra_i_static_confirmation.txt). |
| Corrected disabled identity / replay audit / Van Leer fixtures | Disabled identity bitwise for both frames at 1 and 16 ranks; replay audit and serial/legacy Van Leer fixtures exited 0. |
| Corrected piston, restart, and ledgers | Scheduled fixtures exited 0. Six piston restart fields agree exactly; maximum epoch difference 1.36e-19. [Piston](T113/mirror_piston_qualification.csv), [restart](T113/mirror_piston_restart_comparison.txt), [ledger](T113/mirror_piston_ledger_closure.txt). |
| X from dump 33 to 90 ns | Exit 1 at 84.066073266151236 ns, step 47216: G-2 parabolic interval rejected at depth 8, with prior RKL Cu conserved-bound rejections. |
| F from dump 17 to 50 ns (16 ranks and moved cut at 15) | Both exit 1 at step 13420, stage 2: G-5B rejects identical post-source U for invalid internal energy at (r,z)=(9.75,0.125). Rank 1 local cell (10,3) at 16 ranks and (9,3) at 15 ranks. |
| Native 200-step split versus uninterrupted | Exit 0; checkpoint 25 at step 94, both finish step 294 at 20.27369 ns, final DBL bitwise identical. |

The three resumed runs used the existing cap-gated Task Scheduler launchers. The native launcher reused its successful pilot and reference and checked the staged restart DBL against the reference checkpoint; no solver inputs or parameters were tuned. MPI launch PIDs: F 16 = 72320, F 15 = 19952, native split = 45704. Projected loads were 58.70, 57.88, and 59.45 of 128 logical processors, respectively.

Raw outcomes and rank logs: `D:\sim_runs\T113\g5_mirror_restart_X`, `g5_mirror_F_parallel`, `g5_mirror_F_shift_parallel`, and `g5_mirror_native_split` under the same root.
