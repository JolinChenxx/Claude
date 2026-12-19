# T116 independent diagnosis 1219-G | F source interval coverage

2026-12-19 UTC+8 · ws 26835bea · Read-only inspection and offline arithmetic on existing evidence. No build, solver or fixture launch, job change or code edit.

**Both layouts failed the final compensated coverage check.** An ordinary running sum sets the last step and a separate compensated sum checks it. Roundoff in the first sum survives in the second. The wall cooling is stiff, but the transaction reached its endpoint with zero rejected trials. I infer 536 accepted steps at the failed ring. The logged 552 belong to the adjacent ring. Use the compensated prefix to choose the remainder under the existing registration. Keep T116 blocked pending verification. Dump 18 is an inherited index entry for a time neither run reached.

## 1. What the records prove

I checked both directories under `D:/sim_runs/T116/f_1219f/`, the launcher and exit log under `D:/sim_tools/T116/`, and the [trajectory report](T116_report.md#1219-f-trajectory-outcome-on-109c). The staged production copies of the integrator, glue, PVTE rates, tables reader and main driver match the reviewed files.

| Evidence in both runs | Finding at step 13682, frame 43, 42.84279431374754 ns |
|---|---|
| `pluto.1.log`, `g_audit_1.csv`, `floor_audit_1.csv` | RK stage 2, rank 1, local (11,3) on 16×1 and (10,3) on 15×1. Same global (23,3), **(10.25,0.125) µm**, same entry and terminal states. Both jobs exited 1. |
| Last floor row | `terminal,source interval coverage,1.2874927488970705e-012,0,0` followed by scratch U and `0,terminal`. Thus s = H, h = 0 and weight = 0 in the diagnostic. The final zero is a diagnostic stage index. None describes a failed zero-length trial. |
| All rank-1 floor rows for this step | (23,3) has one terminal row and **zero rejected rows**. (22,3) has 552 stage-0 and 552 stage-1 accepted rows. Each pair counts once. |
| `source_audit_1.csv`, `source_cell_audit_1.csv`, `source_ledger_1.csv` | The adjacent ring supplies the same outer H. The last commit and ledger are at 13681. The stage rows and wall epoch at 13682 do not certify a committed source update. |

The [only return with this reason](../../pluto/lip/lip_floor_integrator.h#L332) follows the loop, before publishing the result. It passes literal h = 0 and null rates and transfers. The [work limit](../../pluto/lip/lip_floor_integrator.h#L225), [non-progress or overshoot](../../pluto/lip/lip_floor_integrator.h#L243) and [exhausted halvings](../../pluto/lip/lip_floor_integrator.h#L295) have distinct returns. At H = 1.2874927488970705e−12 s, 8εH = 2.28704655e−27 s = 11.325 ulps of H. The compensated sum missed by **at least 12 ulps** (2.42338e−27 s). Its exact value and sign were never written.

`f_trajectories.py:32–35` selected (9.75,0.125), (31.25,0.625) and (12.75,4.625) µm. [Detailed logging](../../pluto/lip/lip_glue.c#L1230) excludes 10.25. [All rejections and terminals still flush](../../pluto/lip/lip_glue.c#L134) even there. Thus zero rejections is observed, while the accepted count, final positive h and rate history at 10.25 require inference. The global Amendment G retry summary is unnecessary for this conclusion.

## 2. Reconstructing the failed ring

The [entry saved in failure_u](../../pluto/lip/lip_glue.c#L1128) survives the [jump on integration failure](../../pluto/lip/lip_glue.c#L1243) to the [terminal G audit](../../pluto/lip/lip_glue.c#L1445). The floor row holds the local candidate after integration. I converted the former to SI, reordered its components and used I = E − (pᵣ² + p_z²)/(2ρ). Last bits of the momentum conversion can differ with multiplication order.

| Quantity | Entry from G audit | Uncommitted endpoint from floor audit |
|---|---:|---:|
| ρ, C (kg/m³) | 0.002927955339060296, 0.002927939464480096 | 0.002922201647563184, 0.002922185772982985 |
| pᵣ, p_z (kg/m²/s) | 16.71099434944, −15.20760148701 | 16.67815576587, −15.17771720353 |
| E, I (J/m³) | 320814.689498, 233632.950705 | 88124.297584, 1113.878628 |
| Y, T (K), reconstructed | 0.9999945783, 29200.59 | 0.9999945676, 1933.01 |
| κ (W/m/K), W (W/m³) | 2.48108, −2.24028e18 | 0.0679101, −2.06343e15 |
| Thin radiation loss (W/m³), Cu removal (kg/m³/s) | 1.10446e12, 9.13274e6 | 842.73, 2.34513e6 |
| Thermal effusion (J/kg), τw (s) | 8.60568e7, 1.04035e−13 | 5.07630e5, 2.66460e−13 |

I interpolated Ts = **983.485 K** from `target_source.bin` at the recorded time and radius using [the source lookup](../../pluto/lip/lip_physics.c#L120), inverted `eos.bin` at I/ρ and Y [along log T](../../pluto/lip/lip_tables.c#L107), and used `opt.bin` and the [registered rates](../../pluto/lip/lip_floor_pvte.h#L63) with Δz = 0.25 µm. W = 2κ(Ts−T)/Δz² and τw = ρ|e(Ts)−e(T)|/|W| at fixed ρ,Y. Initially H/τw ≈ 12.38. The gross thermal limit gives h₀ ≈ 1.04251e−15 s, well below 0.4τw. Strong cooling explains the long sum. Neither endpoint indicates loss of PVTE admissibility.

**Independent estimate of the missing partition.** I evaluated the two-stage increments offline from those tables and the saved entry, with condensation active, using the [proposal rule](../../pluto/lip/lip_floor_integrator.h#L234). The decrease in C and ρ is the same, about 5.75369e−6 kg/m³. The unknown constant laser allocation LH was inferred from terminal E alone. LH = 0 and 1 J/m³ bracket E with errors −0.108735 and +0.045435 J/m³. Both give 536 steps. Interpolating and correcting gives LH ≈ 0.705277 J/m³, **536 accepted**, s before the last step ≈ 1.28505951e−12 s and h_last ≈ 2.43323e−15 s. This also reproduces terminal ρ and C within 1e−17 kg/m³ and momenta within 1e−12 kg/m²/s. The tail is about 0.00189 H. Nearby laser values can reproduce printed E while changing the sum by several ulps. This reconstruction cannot establish the actual signed coverage error.

As a cross-check, using the **recorded** LH = 0.80370211365 J/m³ at 9.75 µm gives Ts = 1151.259 K, initial T = 30660.474 K, 552 accepted, s_last = 1.2857019579082063e−12 s, h_last = 1.7907909888642382e−15 s and final E = 47785.030337 J/m³, agreeing with the stage and source rows. That ring's compensated sum is H − 4 ulps and passes.

## 3. Cause, minimal correction and proof test

[The compensated adder](../../pluto/lip/lip_floor_integrator.h#L72) has the correct compensation sign. The defect is the use of two clocks. [Line 217](../../pluto/lip/lip_floor_integrator.h#L216) computes H − elapsed. [Lines 325–328](../../pluto/lip/lip_floor_integrator.h#L325) add h to covered with compensation but advance elapsed by ordinary addition until the last acceptance. If the true prefix is S and the ordinary prefix is ŝ, the audited total is approximately S + (H − ŝ) = H + (S − ŝ). Assigning elapsed = H on last acceptance is required and cannot undo that error. A tiny positive unintegrated remainder would have taken a different branch.

* **Observed partitions.** On each layout I grouped the 273 calls at (22,3), steps 13410–13682, by step and summed h once per stage-0 row against that call's H. Of these, 241 have a nonzero compensated residual. The largest scaled miss is +10 ulps (7.323 εH) at 13507. Holding every prefix h fixed and changing only the last h to H minus the compensated prefix gives **zero residual on all 273** in both layouts. This is an arithmetic check, with no claim of a new trajectory.
* **Deterministic counterexample.** At this H take 535 identical binary64 values H/536, then H minus their ordinary sequential sum. Compensated coverage misses by −38 ulps. Using H minus their compensated sum gives 0 ulps. This example needs no material rates and is independent of the missing stage trace.

**Correction within [G-6C](../../docs/PREREG_v0.md#L1595) and [§3](astra_1219C_G6C_spec.md#L57).** Use the compensated covered value as s after each accepted nonfinal step. Compute remaining = H − s and retain the same bounds and last-share laser subtraction. Check representable forward motion and no overshoot on a tentative copy of that compensated update, including after halving. Publish the time sum and compensation once on acceptance only. Apply the same rule to the zero-RHS tail. Assign elapsed = H only after accepting the last remainder. Keep covered as the sum of actual accepted lengths and apply the unchanged 8εH check before publishing. Never force covered to H. No new amendment is needed for this arithmetic repair. Relaxing coverage, skipping a tail, changing the controller or work/retry limits, or altering rates would require prior dated review and registration.

**Verification before clearance.** Add the 536-term case, archived partitions, a near-end retry and a zero-RHS tail to [item 4](astra_1219C_G6C_spec.md#L94). Independently sum accepted lengths, verify the unchanged tolerance, progress, laser allocation, closure, rollback and zero failed commits. Close the [terminal evidence gap](astra_1219C_G6C_spec.md#L59) even outside selected sites by saving H, covered, compensation, signed residual, counts, last actual s and h, rates, LH and transfers. Include 10.25 alongside 9.75 in the next detailed audit. Repeat affected local and pair checks on the corrected build, then both dump-17 layouts through 50 ns and the 16-rank continuation through frame 63 to ≥64 ns with the [existing field, ledger and stage requirements](astra_1219C_G6C_spec.md#L101). The failed histories provide no evolved field comparison.

## 4. Dump 18 was never due

`D:/sim_tools/T116/f_trajectories.py:37–47,58–59` copied exactly one binary, `data.0017.dbl`, with the full `dbl.out` and `restart.out` from T113 `g5_mirror_F_parallel` and `g5_mirror_F_shift_parallel`, then used each destination as cwd with `-restart 17`. Both rank-0 logs confirm restart 17. Both destination indices match their respective sources byte for byte (SHA-256 prefixes `a32c82d471c05b47` for dbl.out and `3b913dbbc42bd047` for restart.out). Neither T113 directory contains binary 18 either.

`dbl.out:18–19` lists 17 at 42.49975 ns, step 13410, and 18 at **44.99939 ns, step 15569** of the inherited history. With `dbl 2.5 -1 single_file`, [main.c:714–719,748–773](../../pluto/lip/main.c#L714) tests for a cadence crossing and writes the DBL before the source sidecar. Even t + H was only 42.844082 ns. Replay was unset, so [the sidecar routine returns immediately](../../pluto/lip/lip_glue.c#L471). The abort preceded the 45 ns crossing. There is no evidence of a failed write or path error. For comparisons require a binary created by the new history and its matching time and step. An inherited index line alone cannot establish an output.
