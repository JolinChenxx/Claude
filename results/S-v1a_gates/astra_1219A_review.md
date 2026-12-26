# S-v1a independent diagnosis 1219-A • T113 step 3

**Keep the 800 ns launch on hold. Prepare M2 tier 2 and report S-v1a as unscored engineering work.** Full acceptance is unrealistic even by 12-21 12:00 UTC+8. The registered decision remains 12-20 12:00.

| Failure | Finding | Disposition |
|---|---|---|
| X, 84.066073 ns | RKL arithmetic near pure Cu. All 69 saved rejections exceed the allowed upper bound by just one or two floating-point increments. | Test an algebraically equivalent stage recurrence. Keep the bound and depth 8. |
| F, 42.511521 ns, 16 and 15 ranks | Negative internal energy after the source update. Wall cooling and recondensation each use the initial hot state. | Register and qualify a consistent source integration rule. |
| T110 F, 62.500440 ns | The reported location is inside a six-cell solid column. An unused solid-side PLM state can fail conversion. | Isolate inactive states without relaxing gas checks. |

I inspected the [T113 disposition](T113_report.md), [T112 progress](T112_progress.md), [old F abort](T112/dryF_pc_G_abort.md), rank logs, audits, DBLs and binary tables. No solver launches, stops or code edits. Paths below use `D:\sim_runs\T113` for X = `g5_mirror_restart_X` and F = `g5_mirror_F_parallel` / `g5_mirror_F_shift_parallel`. Old X/F are `D:\sim_runs\T112\dryX_mC_G` / `dryF_pc_G`. Code references use `pluto/lip` at `1676d5a9`, or the archived T110 build under `D:\sim_tools\T110\build_mpi`. Array indices are zero-based. Code density, velocity, pressure and time units are kg/m³, km/s, MPa and ns.

## 1. X — retrying a roundoff-sensitive Cu bound

**Observed.** X/`pluto.0.log:200–228` reports 70 rejected conversions, 70 retries, depth 8, zero below-table events and 613 cap hits. Only rank 0 reports rejected conversions. X/`g_audit_0.csv:1196–1337` contains 69 complete rejects, all Cu at local (6,7), physical (1.75,1.125) µm. Counts by step are 47201/4, 47203/5, 47206/1, 47207/2, 47213/49 and 47216/8. The CSV ends mid-restore. The last trial's raw U is missing. The rank summary and fatal interval are authoritative for the total. On step 47216 the saved stages are 33, 33 and six 3s. The final interval is 8.5437776265e−7 ns at depth 8, with start time 84.066073266151236. The parent epoch starts at 84.066018585974419.

[The check](../../pluto/lip/lip_g.c#L143) rejects C = ρY above B = fl(ρ × (1 + 1e−12)) before EOS inversion. Across all saved events, (C−B)/spacing(ρ) is 1 in 59 and 2 in 10. Every saved final-step reject has ρ = 8.71891233509181, C = 8.718912335100532 and C/ρ−1 ≈ 1.000311e−12. Energy changes on retry while the offending C repeats. This is hot, nearly pure Cu in open gas. Dump 33 there has T ≈ 71,602 K and Y = 0.9999999999999417. It is remote from the old corner pocket. There was no mask change at failure.

**Mechanism.** [RKL](../../pluto/lip/rkl.c#L238) evolves C and energy with density fixed. Lines 266–293 recombine order-ρ stage values even when the physical increment is tiny. A binary64 check using those coefficients and **zero RHS** reproduces the saved C exactly. Set C₀ = C₁ = 8.7189123351005282, one representable value below B. Stage 2 gives 8.7189123351005300 = B, stage 3 gives 8.7189123351005318 > B. This is a counterexample to exact preservation of a constant. The initial offset in the actual failing trial was not saved. The example explains the final crossing, not the entire accumulated 1e−12 excess. Hydro, repeated primitive conversions and earlier stages can contribute. Halving τ cannot remove an error in the homogeneous recurrence. The global restore and depth stop at `rkl.c:330–374` operated as specified.

The receiving rate and kinetic flux limit (`tc_flux.c:167–200`) do not imply a maximum principle for every RKL internal stage. The evidence favours arithmetic drift over a large physical diffusion overshoot. Kind 2 is a local, next-step diagnostic. At step 47000 its rank-0 value was 0.02933 ns versus actual dt 0.00033361 ns. The parabolic cap count rose by 100 from 47000 to 47100 (`main.c:591–597`).

**Did G-5 introduce it?** Old X crossed at **step 37015, 84.0661878914 ns** (`wall_epochs.log`), then reached 84.448 ns. Its 83.99967 ns budget print was stale. This establishes different outcomes. It does not isolate a regression. Old X started fresh. The two dump-33 histories already differ at steps 35879 versus 46106 and ρ = 8.21839 versus 7.28950 at the site, despite matching EOS, optics and wall hashes. The same-dump T110 restart was cancelled before launch (`T112/restaged_cancelled.txt`). Both T113 X variants, before and after the mirror patch, have identical rank-0 audit bytes and identical stops.

There is a specific G-5 sensitivity. T110 `lip_glue.c:166–169,559,797` reinitializes Cu from clipped Y at each source call. G-5B line 583 preserves raw Cu. This removes a silent reset of positive roundoff drift. G-5C also changed the cap. Retain raw accounting. A matched dump-33 comparison separating the cap, source conversion and stage arithmetic would distinguish these effects.

## 2. F — wall and mass sinks spend the same energy

Both F/`pluto.1.log:191` records give identical U. The epoch is 42.5115214218 ns, step 13420, frame 43, zero changes. The first gas cell at (9.75,0.125) µm is just outside the control rim. At even steps hydro precedes the source and RKL follows it (`main.c:435–441`, `split_source.c:66–76`). Stage 2 is the inherited hydro stage. This rejection occurs **before RKL**.

| Quantity from the two logs | Value |
|---|---:|
| ρ, Y | 0.00217051906875 kg/m³, 0.99999815113549 |
| Total E | 55,198.5983 J/m³ |
| K = (mr² + mz²)/(2ρ) | 55,245.1009 J/m³ |
| E − K | **−46.50264 J/m³**, or −21,424.66 J/kg |

This is a real deficit in the trial, far beyond cancellation uncertainty. A colder EOS cannot fix it. G-5B correctly exposes the invalid update (`lip_glue.c:784–795`, `lip_g.c:149–190`). T110 lines 761 and 786 ignored the inversion status, so surviving this time on T110 is weak evidence.

**Why the wall source is implicated.** Radiation is limited against the initial internal energy plus laser heating (`lip_glue.c:570–584`). The implicit wall solve separately cools from the initial T, with its own floor check against the initial ρe (593–613). The condensation branch (705–723) then removes Cu at the **original hot T**, including its effusive internal energy and kinetic energy. It caps removed mass but never checks the remaining thermal budget. Removing momentum in proportion to mass leaves the velocity unchanged, so the condensation debit to internal energy is exactly Δm × [e_Cu + p_Cu/(2ρ_Cu)]. The kind-2 limit (769–778,848–855) only sees laser minus radiation for the **next** step. Rank-local (3,3) is not the failing rank-1 cell (10,3) or (9,3).

**Table check.** F's `target_source.bin` at that time and radius gives Ts = 1137.01 K, zero PE flux and a nominal Knight flux of only 1.90e−6 kg/m²/s before back pressure. Droplets start at 84.678 ns and BD is disabled. The last epoch spacing is 0.00113497139 ns, so CFL_max_var = 1.1 limits this step to ≈1.24847 ps (`main.c:635`). Without recondensation, the pre-source density would be essentially the logged density. Over its bracketing log-density nodes −2.7 and −2.6, Y = 0.99 and 1 and **all** temperatures, max 4π nec_thin × dt is 1.19 J/m³. The 293.15 K wall floor alone leaves ≈124.88 J/m³. Radiation cannot account for this failure by itself.

As an inverse consistency check I used the saved EOS and optics with the interpolation in `lip_tables.c:70–86`. Assuming the growth-limited dt, negligible laser deposition and active condensation, solve the Hertz–Knudsen loss backwards for pre-source Cu at fixed air mass. Then solve the wall equation and match the measured final E−K. One consistent starting point is T ≈ 40,251 K and ρ ≈ 0.00218049. The wall solve gives Tn ≈ 3104 K. In J/m³ the balance is approximately

    299435.15 − 298006.46 (wall) − 0.24 (radiation) − 1474.95 (condensation) = −46.50.

Only 0.46% of the mass leaves. At that candidate state even unattenuated double-pass laser heating is ≤0.61 J/m³ (`lip_glue.c:254–260`, `lip_physics.c:9–30`). These are **inferred**, not saved, subterms. At the preceding dt a different candidate near 44,080 K yields the same deficit. Confirm by recording actual dt, pre-source U, T, Ts, intermediate wall and radiative debits, Δm, effusive energy, momentum and final U in both layouts. Dump 17's 6087 K is ten steps earlier.

## 3. Old F — an inactive solid face

Old F/`pluto.2.log:535` fails in T110 `mappers.c:59–64` at step 24584, stage 1. `wall_epochs.log` shows the frame 62→63 transition at 62.500439583 ns, five covers and three uncovers. The cell (25,18) is solid in **both** frames. At r = 12.75 µm the axial solid run expands from j = 16–18 to 15–20. The site lies above the 1.97 µm crater depth, so the VOF mask applies (`wall_move.c:204–210,510–529`). Dump 25 at step 24583 holds ambient ρ = 1.2039140369171972, p = 0.101325 and Y = 0 there. The abort has exactly that density but p = 0.0052354775643. At Y = 0 the extended table minimum is 0.00662793 MPa.

**Likely path.** `init.c:236–240` sets solids to ambient. In the axial sweep, T110 `fluid_interface_boundary.c:50–82` mirrors j = 12 into 17, j = 23 into 18 and j = 22 into 19. At the time of that fill j = 23 is itself solid. Pressure at 18 now lies between a low and a high pressure. Density is a local maximum and Cu a minimum. PLM can slope p alone. T110 `plm_states.c:368,397–417` skips G-3 for solids, overwrites gas–solid interfaces, then converts **both** faces of every cell, including solid–solid ones. The corrected build retains that sequence at lines 375–440.

Substituting dump-25 p₁₂ = 0.004737726, ambient p₁₈ and p₂₂ = 19.085025 into the uniform axial Van Leer formula gives p⁻ ≈ **0.00522667**, within 0.17% of the abort. The dump precedes another update and remap. The log omits face side, direction and Y, so this is a strong reconstruction, not an exact replay. Check the j = 17 | 18 scratch pair on frame 63, including flags and source indices. This is not evidence for colder physical gas or a failure of the 1676d5a9 lower-halo fix.

## 4. Minimal disposition and tests

1. **Within G-1/G-2 as an arithmetic correction.** Evaluate the existing RKL combination as U₀ + μ(Uⱼ₋₁−U₀) + ν(Uⱼ₋₂−U₀) plus the same RHS terms, preferably storing stage increments relative to U₀. Preserve the common Cu and enthalpy flux, tolerance, raw Cu, depth and collective rollback. Require bitwise zero-RHS invariance at both bounds across stage counts, a nearly pure nonuniform transport test, stage-by-stage conservation and X to 90 ns. If this fails, trace the accepted drift before changing the algorithm. Widening tolerance, clipping or raising depth is outside the rules.
2. **Within G-1/G-3 as an inactive-state correction.** After final mirrors and before conversion, give unused solid–solid face pairs valid identical scratch states or exclude just those pairs consistently from conversion, Riemann and timestep calculations. Preserve gas–gas and gas–wall states, traction, work, flags and all owned conserved data. No ledger credit. Verify frame 63 on and off a cut, identical active fluxes and timestep bounds, then repeat static and moving gates. Never suppress the guard globally.
3. **New numerical amendment needed for F.** Preserve the [v1s flux and energy law](../../docs/PREREG_v0.md#L179). Register a joint wall/condensation solve or conservative local substeps that recompute rates on the evolving gas, enforce gas admissibility and integrate the specified rates over the full interval. Keep one committed LipSource call, geometry and replay interval. Charge actual mass, Cu, both momentum components and energy once to the matching ledgers, with equal opposite target transfers. Do not duplicate laser, parcel or replay credits on retry. Require convergence against refined source integration, no accepted repair, both F restarts to 50 ns and an extended run through frame 63. A new energy floor or arbitrary mass cap would change the model.

No new material physics is indicated. Record even equivalent implementation fixes before running, then requalify the common build and regenerate the paired control and streams. Flush rejection records before MPI abort. X's last record and F's source audit are incomplete.

## 5. Schedule decision

At about 07:12 on 12-19 there were about 29 h to the [registered fallback](../../docs/PREREG_v0.md#L1563) and 53 h to the requested outer date. Old X started 12-18 20:09 and took about 11 h for 84.45 ns, ≈7.6 ns/h. Steps 40000–48000 advanced only 0.143 ns as dt fell from 3.81e−5 to 9.69e−6 ns (old X/`pluto.0.log:816–931`). Corrected X's launch and outcome timestamps span 62 minutes for 1.57 ns. Even an immediate four-way parallel start needs ≈15.2 ns/h **per arm** to reach 800 by 12-21, before fixes, requalification, stream validation or scoring. Rates vary, so this is a feasibility assessment, not a forecast of later flow. The step-3 failures alone preclude launch. Keep the formal fallback date and proceed with tier 2.
