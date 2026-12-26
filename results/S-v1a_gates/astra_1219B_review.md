# S-v1a independent code review 1219-B • T115

**Keep the G-6A recurrence and the G-6B scratch fill. Do not claim unconditional timestep independence or full G-6 qualification.** The registered no-solid-pair identity test passes. When solid pairs exist, their wave speeds still enter the CFL reduction. The source audit can test the proposed F mechanism, but the available replay covers a different failure.

| Item | Disposition |
|---|---|
| G-6A | Equivalent in exact arithmetic. No change to coefficients, stage clocks, bounds, Cu accounting, depth or collective retry. X to 90 ns was still open. |
| G-6B | Correct direct face isolation. The 15/16-rank frame-63 runs pass. The particular axial pair never straddles an MPI cut. |
| G-6D | Completed local rows are flushed before returning. Write errors and interrupted peer writes are not covered. The opt-in fields suffice for the failed F trial under its actual switches. |
| G-6C | Explicitly outside T115. The source integration is unchanged. |

Reviewed `1676d5a9..3e35f178` against [PREREG lines 1565–1594](../../docs/PREREG_v0.md#L1565), the [T115 card](../../handoff/to_codex/T115-amendment-G6AB.md) and [interim report](T115_report.md). I checked the four changed solver files against the staged production sources, plus `definitions.h` and `update_stage.c`. All matched line for line. References below use `pluto/lip/`, upstream Src = `D:\sim_tools\T110\_pluto_src\PLUTO\Src`, Raw = `D:\sim_runs\T115` and Tools = `D:\sim_tools\T115`. This review used existing artifacts only.

## A. RKL2 arithmetic

Write Dⱼ = Uⱼ − U₀ and let L be the production parabolic RHS. [rkl.c:233–258](../../pluto/lip/rkl.c#L233) initializes D₀ = 0 in `Y_jm2`, D₁ = (w₁/3) τ L(U₀) in `increment`, and materializes U₁ for validation. For j ≥ 2, lines 271–308 evaluate

    Dⱼ = μⱼ Dⱼ₋₁ + νⱼ Dⱼ₋₂ + τ μ̃ⱼ L(Uⱼ₋₁) + τ γⱼ L(U₀)
    Uⱼ = U₀ + Dⱼ.

Expanding the two differences gives the former (1−μⱼ−νⱼ)U₀ coefficient exactly. The temporaries rotate only after both inputs have been read. U₀ stays in `d->Uc` until the successful copy at line 332. Unevolved variables remain copied from U₀. Each half-interval initializes its own increments, so reuse of static workspace cannot carry a failed stage into the next trial. RKL1 retains its old update. A nonzero increment can outlive rounding of U₀+Dⱼ. That is intentional and can change the numerical trajectory.

* **Clock.** Lines 182–185, 237–241, 258–264, 289–291 and 318–334 retain w₁ = 4/(s²+s−2), c₁ = w₁/3 and cⱼ = (j²+j−2)w₁/4 for j ≥ 2. The RHS samples the prior stage time, c₂ = w₁ and cₛ = 1, including s = 2. The stage-1 conversion is still checked before the clock advances. A stage-1 rejection timestamp is the interval start. The algebra holds for every supported count. Inherited integer products at lines 237, 286 and 321 can overflow for s ≥ 46341 with 32-bit int. The finite-count guard at 216 does not protect those products. Use floating-point products or reject unsupported counts if that range matters.
* **Safeguards.** `tc_flux.c` and `parabolic_update.c` are unchanged. `lip_g.c:145–167` still checks −1e−12ρ ≤ C ≤ ρ(1+1e−12). `lip_glue.c:613,835` keeps raw Cu. `rkl.c:83–94,339–404` retains collective validation, restoration of U/flags/time, primitive regeneration, both half intervals, depth 8 and no-progress exits. No new clip, credit or tolerance.
* **Evidence.** [rkl_increment.c:20–48,72–102](../../pluto/tests/amendment_g/rkl_increment.c#L20) and the staged hooks in Tools/`rkl_mpi/rkl.c` check each stage before conversion. Raw/`increment_mpi/pluto.0.log` confirms all three Cu cases for 2–33, nonzero transport and zero printed volume-weighted residuals at each of six stages. These totals are reduced as doubles. Zero printed does not imply exact real-number conservation. The smooth N=4→8 ratios are 3.9162274, 4.0050367 and 3.8342374, within the order criterion.
* **Coverage.** The card specifies 2–33. PREREG says all counts. With zero RHS, both increments stay zero by induction for finite coefficients and the nonzero bounds remain bitwise unchanged. Extend the executable regression to 47 (seen in T113), the nominal cap region around 64 and the maximum encountered in X. The repository test file depends on generated hooks in Tools/`gates.py`. Archive the hook diff with the results for reproducibility.

## B. Solid pairs and the timestep

**What is isolated.** [plm_states.c:130–137,420–453](../../pluto/lip/plm_states.c#L420) maps `vp[i]` and `vm[i+1]` to the left and right slots of face i. The bitwise AND requires the internal-boundary bit on both cells. The two writes therefore cannot alias either half of an active neighbouring face. The scratch vector is valid ambient gas from production `init.c:6–32`. Conversion still uses the global guard. The extra outer indices beg−1 and end populate only the in-range converted slot of an unused exterior pair. Every Riemann face from nbeg−1 through nend gets both slots if solid–solid (`update_stage.c:180–185,224–243`).

The committed mask covers halos and is frozen over a step (`wall_move.c:517–529,609–630`). `init.c:213–251` sets and clears flags from that mask, and `rk_step.c:125–134` applies boundaries before reconstruction. The new loop reads flags only. At a partition, both copies apply the same test to the current flags. `wall_move.c:53–84` skips equal masks and books gas–wall impulse and work only on the gas owner. Solid RHS is zeroed by Src/`MHD/rhs.c:416–418` and `int_bound_reset.c:33–39`. At fixed inputs and dt there is no direct change to active states, traction, work, flags, owned U or ledgers.

**The timestep exception matters.** Src/`HD/hllc.c:61–73` computes cmax from both states even on inactive faces. Src/`pluto.h:435–437` defaults INTERNAL_BOUNDARY_CFL to YES. I verified in Tools/`production/int_bound_reset.o` that only the seven RHS entries are zeroed. The cmax stores at Src/`int_bound_reset.c:36–38` are compiled out. [update_stage.c:305–317,397–401](../../pluto/lip/update_stage.c#L305) includes every owned solid cell in the directional average and maximum. `main.c:501–508,550–561` reduces that maximum across ranks. Thus changing inactive states can change the winning bound and subsequent time history. No observed global dt change is established here.

The first registered option permits valid scratch states. The explicit G-5 identity requirement applies where no solid–solid face exists. **The narrow test passes. The stronger claim in the question remains unsupported.** If strict independence is required, exclude only solid–solid cmax contributions after the solve and before accumulation, preserving gas–wall speeds. A blanket INTERNAL_BOUNDARY_CFL=NO also zeros adjacent active wall speeds. Document and requalify any changed timestep rule. Compare two valid inactive fills on a multi-cell wall, recording each limiting cell, local and global bounds, active fluxes and selected dt on and off a cut.

**Independent gate checks.** I compared the full-bit records in Raw/`exact_base` and `exact_fixed`. All 9,408 face records plus one inverse hydro timestep matched. This was a one-rank, one-step isolated-wall fixture. Tools/`qualify.log` reports zero static and radial field differences at the compared layouts and the piston restart file reports zero field maxima. These are separate checks from the live X restart.

At step 24584 the frame-63 transition changed eight cells. In both Raw/`F_frame63_16/pluto.2.log` and `F_frame63_15/pluto.1.log`, the axial j = 17 | 18 pair has flags 32/32. Stage-1 right pressure before replacement is `0x1.571cbdp-8` ≈ 0.005235478, reproducing [1219-A §3](astra_1219A_review.md). Both stages report identical post-fill states at ambient pressure. Both final DBLs at step 24591, 62.51 ns, have SHA-256 beginning `a75d3b401a1bf125`.

The 15-rank column ends at r = 13 µm, immediately beside cell 25. At 16 ranks cell 25 is interior. Both use full z columns. The tested **axial** face is local in both. I checked the frame-63 union against rank extents and found no radial solid–solid pair crossing a cut in either layout. This fulfills the card's moved radial partition exercise. For a literal shared-pair test, add a source-free fixture partitioned through the axial run or a translated solid run straddling a radial cut and compare both copies after an epoch change.

## C. Audit and the F balance

**Completed records.** [lip_g.c:17–32](../../pluto/lip/lip_g.c#L17) and [lip_glue.c:61–84](../../pluto/lip/lip_glue.c#L61) flush the respective streams after every complete row. That includes PLM, conversion rejection and RKL restore rows. Source check 1 is written before validation at lines 847–851. Check 2 precedes the second validation at 874–881. A failed source conversion writes and flushes the rejection at `lip_g.c:178–190` before quitting. With successful I/O, any subsequent local abort therefore finds no buffered completed rows in either stream. Opt-in logging matches the card.

**Limits.** Src/`macros.h:179–185` flushes the PLUTO log and calls MPI_Abort. It has no common audit hook. Both row writers ignore output errors, and another rank can be interrupted mid-row. A flush does not create missing events. For example, `mappers.c:59–66` audits a rejected primitive but lines 73–75 only log nonfinite converted energy. Nonfinite transport at `tc_flux.c:190–193` also exits directly. Check stream errors and flush status, report failures on an independent stream, and exercise a forced one-rank source rejection and depth exhaustion with final-row parsing. No barrier should be added to an arbitrary one-rank fatal path.

**Enough for F with BD off.** The row records the U reconstructed from the input primitive and EOS, then the candidate U supplied to validation. It is not an independent dump of incoming `d->Uc` or a post-commit sample. For the original F case, use check 1 at rank 1, local (10,3) for 16 or (9,3) for 15, step 13420 if the history still matches. At this site there was no active parcel, breakdown or replay source. Verify negligible injection from the mass and Cu residuals. With SI source columns and code-unit U, test

    Δρ = ΔC = −cond_dm
    1000 Δ(mr,mz) = −(cond_pr,cond_pz)
    10⁶ ΔE = laser_credit − rad_debit − wall_debit − cond_energy
    I(U) = 10⁶ [E − |m|²/(2ρ)].

`cond_energy` includes kinetic energy (`lip_glue.c:752–761`). Subtract (cond_pr² + cond_pz²)/(2 cond_dm) for positive cond_dm to obtain the purely thermal debit. Compare I before and after each debit and test the inferred −46.50 J/m³. Logged T and Ts allow independent recomputation of wall and effusion terms. Additional deposition terms would need their own columns for a general source ledger. With BD on, check 2 still precedes the updated tracer-2 assignment at line 884. Mark trial versus accepted state explicitly if this audit is extended to G-6C.

I parsed **405,658 rows per layout**, including 480 positive-condensation rows each, in Raw/`F_frame63_{15,16}/source_audit_*.csv`. The maximum absolute balance residuals in those 480 rows were 6.92e−15 kg/m³ for mass and Cu, 8.59e−12 kg/(m² s) for either momentum component and 3.62e−7 J/m³ for energy (rounded upward). Non-wall Ts is written as Windows `1.#QNAN`. Read it as missing, with CSV comment parsing disabled. The replay starts at 62.49938 ns. It validates the accounting fields. The inferred 42.51152 ns balance remains unconfirmed. A short audited dump-17 replay is the direct test. Compare the raw candidate to T113 before attributing the historical event to a changed trajectory.

## Disposition

Keep qualification running. At review time X was at about 82.88 ns, before the old failure. Require the actual 90 ns outcome and trace accepted drift first if it fails. The remaining evidence gaps are the genuinely shared inactive pair, fatal-path audit verification and the earlier F source record. No change to material physics or to the G-1 guard is indicated.
