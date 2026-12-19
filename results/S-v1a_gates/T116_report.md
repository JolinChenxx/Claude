# T116: conservative floor-source integration

**Implementation checkpoint, not an acceptance result.** The frozen spec SHA-256 is `2a3e7acf1d3df42cb82faf42502578c7c55b00e68cef3bd6f9def9cee5c5ffb0`.

- Added the local SI Heun kernel and PVTE/material adapter. The existing G-1 conversion checks have a side-effect-free status entry point; accounting for existing conversion callers is unchanged.
- The local kernel stages trial and transfer vectors, rejects without publishing, uses the frozen controller/work bounds, and exposes trial/terminal records to the caller. It is not yet connected to `LipSource`.
- Task Scheduler MPI/PVTE **syntax check only** exited 0 (compiler PID 70452; wrapper 30968; projected 54.40/128 logical CPUs). No T116 solver launched.
- Remaining before §5: wire the outer transaction, staged packet/admission, replay/restart and parcel bookkeeping, cross-rank commit, extended audit and ledger output. §5 items 1–4 have not run; no astra handoff or trajectory is authorized yet.
- T115 X was still running under MPI PID 58132, last checked at 84.149713 ns (step 47740). T114 retains priority. No change to hydro CFL, the RKL cap, G-6A/B, or registered thresholds.

## §5 item 1 — dump-17 local fixture

The paired thin/local NEC floor path is wired into `LipSource`. The changes stage gas, diagnostics, parcel histories and budget values; defer publication behind an owner-wide success check; and add replay coverage checks, a common-input fingerprint, same-position checkpoint sidecars, and source transfer/audit output. No trajectory, paired replay or checkpoint exercise has been run. NEC 2/3 column integration is outside the requested pair and explicitly rejects rather than substituting local NEC.

| Gate | 16- and 15-rank audit inputs, evaluated in separate serial fixtures |
|---|---|
| Reconstructed historical internal energy | −46.50272035093 J/m³; target −46.50272035 ± 1e−5 |
| Recomputed historical thin radiation | 0.238697924356738 J/m³; target 0.23869792435673709 |
| New final / minimum internal energy | 650.141427 / 645.952256 J/m³ (positive) |
| New final / minimum temperature | 1521.107394 / 1511.376114 K |
| Integrated condensation / largest stage fraction | 4.037388e−6 kg/m³ / 5.960658e−6 |
| Coverage and trials | Full 1.2484685305492883e−12 s; 615 accepted, zero rejected |
| Midpoint comparison | Settled by N=16384; max scaled difference 7.319574e−5 < 1e−3 |
| Closure and layout | Raw vectors and transfer records identical; maximum energy residual 1.75e−10 J/m³, other residuals in the linked log |

[Fixture transcript](T116_dump17_local.txt). Task Scheduler build PID 34464, fixture PIDs 49260 and 60300, all exited 0. Earlier reconstruction-only fixture PIDs 28776 and 71768 also exited 0. Items 2–4 and the astra handoff are pending.

## §5 case list — stopped at first accuracy failure

**Blocked:** the condensation sign-crossing case exceeds the frozen maximum scaled error of 1e−3. The independent midpoint reference itself converged. No retry with altered parameters or thresholds.

| Case | Accepted/rejected | Maximum scaled error | Result |
|---|---:|---:|---|
| Mixed wall heating | 42/0 | 2.521053e−5 | Within limit |
| Mixed wall cooling | 22/0 | 9.529163e−4 | Within limit |
| Nearly pure Cu, positive removal | 1/0 | 8.016267e−7 | Within limit |
| Hot/high kinetic | 3/0 | 3.005619e−5 | Within limit |
| Cold gas, radiation limiting | 1/0 | 0 | Within limit; zero debit, two stage limits |
| Warm unbounded radiation | 1/0 | 1.005048e−10 | Within limit |
| Evaporation veto | 1/0 | 5.645902e−16 | Within limit; exact zero removal |
| Condensation sign crossing | 60/0 | **1.142399349e−3** | **FAIL** |

At the failing point (ρ = 0.00064997309404 kg/m³, Y = 0.5, T₀ = 900 K, Ts = 1800 K, H = 2.960427142e−13 s), the raw removal rate switches from zero to positive. The last two midpoint max changes were 5.704147e−6 and 4.989631e−7 (N=512/1024). Heun thermal/total condensation energy is 0.0003649621431 J/m³ versus 0.0003645456864 J/m³; kinetic removal is exactly zero. Mass removal is within the limit (9.880246e−4 scaled); energy is not. No stage was rejected.

[Rate-case transcript](T116_rate_cases.txt). Task Scheduler build PID 72460, fixture PID 72720 (exit 1). The supported >half-Cu case, refinement/order, closure/failure injection, pair exercise and all trajectories were not run. T115 X was left running. No scoring, threshold changes or G-6C trajectory launch.

## G-6C.1 signed-rate crossing quadrature

The 42 analytic switch configurations met the 1e-12 transfer tolerance. Ordinary-pair bitwise invariance and bracketed candidate-rejection rollback passed for both axial velocity signs. Rollback exercised the local source result. The outer packet, replay and parcel closure suite remains open.

Both dump-17 layout inputs produced identical fixture output with maximum scaled error 7.319573e-5. All eight original rate cases and both additional cases passed the initial 1e-3 gate. The mixed >half-Cu fixture removed 0.22498563 of the initial 0.25 kg/m^3 (89.994%). The rate suite used a 2 ns interval for this added fixture, with rho=1 kg/m^3, Y=0.25, T=4000 K, Ts=900 K, and wall disabled.

| Local PVTE fixture | Initial maximum scaled error | h/2 | h/4 |
|---|---:|---:|---:|
| Dump 17, both layouts | 7.319573e-5 | 1.859962e-5 | 4.564392e-6 |
| Mixed wall heating | 2.521053e-5 | 6.118678e-6 | 1.373466e-6 |
| Mixed wall cooling | 9.529163e-4 | 2.297966e-4 | **5.591441e-5 (FAIL)** |
| Nearly pure Cu, positive removal | 8.016267e-7 | | |
| Hot/high kinetic | 3.005618e-5 | | |
| Cold radiation limited | 0 | | |
| Warm radiation unlimited | 1.005048e-10 | | |
| Evaporation veto | 5.645902e-16 | | |
| Forward crossing | 5.680229e-4 | | |
| More than half of initial Cu | 3.815694e-5 | | |
| Reverse crossing | 1.024261e-4 | | |

| Crossing | Signed bracket g0 to gA [kg/(m^3 s)] | Stage temperatures [K] | Active fraction | Estimated elapsed switch [s] | Accepted endpoint g |
|---|---|---|---:|---:|---:|
| Forward | -251.4400 to +714.9270 | 1346.8870 to 1358.8708 | 0.739809 | 1.7444244443e-13 | +704.2653 |
| Reverse | +144.8960 to -292.6860 | 2253.0610 to 2244.0295 | 0.331129 | 3.7600504824e-13 | -287.6144 |

The forward bracket straddles the fixed-C 1350 K onset. The reverse bracket uses the evolving Cu. On the saved stage pairs, replacing the old triangle reduced crossing-step mass and thermal/total transfer by 5.8880528e-13 kg/m^3 and 2.0940485e-7 J/m^3 forward, and by 3.7050731e-13 kg/m^3 and 2.2068549e-7 J/m^3 reverse. On the same stages, the quadrature change on every other step is zero. Whole-interval new-minus-midpoint mass and energy residuals were +3.4345680e-13 kg/m^3 and +2.0707030e-7 J/m^3 forward, and -3.8312816e-13 kg/m^3 and -2.1878335e-7 J/m^3 reverse. Independent midpoint attribution by crossing-step window was added to the refinement harness. The run stopped before reaching either crossing case, so the windowed reference attribution is unavailable.

**First miss:** wall-cooling radiation integrated to 0.002421528224844231 J/m^3 at h/4 versus midpoint 0.002421392834098087 J/m^3. The error decreased at both refinements and exceeded the frozen 5e-5 limit at h/4. The case has condensation disabled. Later refinements, smooth order, closure/failure injection, pair tests and trajectories were held.

Task Scheduler initial build PID 53560. Dump fixture PIDs 62076 and 59800 and rate fixture PID 29356 exited 0. Refinement build PID 44400. Dump PIDs 14972 and 23404 exited 0. Rate PID 54228 exited 1 at mixed wall cooling. Maximum projected use for these launches was 54.24/128 logical CPUs. [Initial rate and stage trace](T116_G6C1_rates.txt). [Refinement and failure trace](T116_G6C1_refine_rates.txt).

## G-6C.2 — registered refinement rerun

Both dump-17 inputs and all ten rate cases in the registered G-6C.1 inventory (eight original plus over-half-Cu and reverse crossing) passed the new four-level rule. The earlier mixed wall-cooling h/4 **FAIL under G-6C.1 stands**; only the registered G-6C.2 endpoint is judged at h/8.

| Fixture | E₁ | E₂ | E₄ | E₈ |
|---|---:|---:|---:|---:|
| Dump 17 (16-rank input) | 7.31957338e-5 | 1.85996199e-5 | 4.56439168e-6 | 1.04350056e-6 |
| Dump 17 (15-rank input) | 7.31957338e-5 | 1.85996199e-5 | 4.56439168e-6 | 1.04350056e-6 |
| mixed_wall_heating | 2.52105262e-5 | 6.11867826e-6 | 1.37346561e-6 | 1.76856887e-7 |
| mixed_wall_cooling | 9.52916300e-4 | 2.29796614e-4 | 5.59144077e-5 | 1.37953232e-5 |
| nearly_pure_positive_removal | 8.01626691e-7 | 2.00425384e-7 | 5.00916776e-8 | 1.25041151e-8 |
| hot_high_kinetic | 3.00561838e-5 | 7.47669922e-6 | 1.86197438e-6 | 4.62060688e-7 |
| cold_radiation_limit | 0 | 0 | 0 | 0 |
| warm_radiation_unlimited | 1.00504801e-10 | 2.51211299e-11 | 6.27603304e-12 | 1.56726985e-12 |
| evaporation_veto | 5.64590151e-16 | 3.27462288e-15 | 1.58085242e-15 | 1.24209833e-15 |
| condensation_crossing | 5.68022918e-4 | 1.39851110e-4 | 3.49775800e-5 | 9.00690758e-6 |
| more_than_half_cu | 3.81569379e-5 | 9.13258813e-6 | 1.91547769e-6 | 1.13010177e-7 |
| reverse_crossing | 1.02426090e-4 | 2.51687295e-5 | 6.07466941e-6 | 1.97100092e-6 |

Claude confirmed the registered inventory is both dump-17 inputs and the ten rate cases; the earlier count of eleven included dump 17. G-6C.2 passed the complete inventory. No h/16, solver changes or trajectories.

Task Scheduler first build PID 17228 failed to link because the staged upstream object lacked the newer rate-audit symbol; staging the current `parabolic_update.c` resolved it without changing the solver or test settings. Retry build PID 39488; dump-17 fixture PIDs 28192/54228 and rate fixture PID 54460 exited 0. Raw logs: `D:\sim_runs\T116\floor_g6c2_refine_{16,15,rates}\stdout.log`. T115 X remained live (PID 58132), frame 84 at 84.307283 ns; neither milestone fired.

## Isolated smooth wall relaxation

Constant conductivity and heat capacity, no other sources, `H = τw = 1`, T₀ = 1000 and Ts = 1100. The test bypasses the selector with uniform substeps and compares to T(H) = 1063.2120558828558. Every partition was accepted without rejection.

| Substeps | Final absolute temperature error | Previous/current |
|---|---:|---:|
| 16 | 0.02510975451 | — |
| 32 | 0.006130220243 | 4.096060748 |
| 64 | 0.001514587942 | 4.047450844 |

**Pass** (both ratios ≥ 3.5). Task Scheduler compiler PID 53824; fixture PID 14136 exited 0.

## §5 item 4 — local transaction checks

One direct serial `LipSource` call with a nonzero replay packet, seeded parcel history and no hydro advancement. Test-only hooks select the target-cell partition and failure; production solver code and thresholds are unchanged.

| Check | Result |
|---|---|
| Closure and opposite ledger | Maximum residual / gross = 8.30e−28 for clean and retry; every opposite process entry equals the negative gas transfer. |
| Coverage | All 188 floor cells covered H = 1e−12 s; compensated relative discrepancy exactly zero. The target took four accepted quarters. |
| Forced second-stage rejection | After one accepted quarter, rejected the second Euler candidate of the next half-step once. Final gas, ledgers, replay packet and cursor/cover/clock, and parcel history matched the clean partition bitwise. |
| Forced non-progress | Exit 1, `source time cannot advance`, after one scratch quarter. |
| Exhausted retries | Exit 1, `source retries exhausted`, after one scratch quarter and eight halvings of the next proposal. |
| Invalid PVTE | Exit 1, `inadmissible source entry primitive`. |
| Missing replay coverage | Exit 1, `incomplete replay interval`; only half of H supplied. |

All four fatal cases left parseable terminal rows after exit, no committed source-ledger row, and unchanged fixture gas, budget, clocks, replay cursor/cover count and parcel inventory. [Parsed terminal evidence](T116_transaction_terminal.txt). The fixture injects a record into the real fetch path; on-disk pairing, cross-rank runs and split restart remain outside this result.

Task Scheduler build PID 4092. Clean/retry PIDs 74320/47684 exited 0. Fatal fixture PIDs 12720/74104/69184/51296 exited 1 as expected. Raw runs: `D:\sim_runs\T116\g6c2_transaction`; staging and verification: `D:\sim_tools\T116\transaction.py`. Item 5 held for astra; no trajectory launched.

## 1219-F follow-up — first writer miss

**Stopped at step 1.** The booking patch shares one represented-endpoint overlap calculation between fetch and straddle logging. Full overlap returns the stored vector directly; partial contributions subtract rounded cumulative amounts, with the last contribution computed from the stored total minus the prior cumulative amount. This is not yet qualified.

The fixture linked successfully (Task Scheduler build PID 34400). Its first real writer case (PID 34596) exited 1 before creating either `replay_0.inputs` or `replay_0.bin`. Stdout reached solver initialization and printed the local processor dimensions, but did not print the replay writer announcement or an error reason. The case directory was new; the exact failing call is not established. Inspect the early `replay_init` path, in particular the exclusive-create mode on this Windows build, before retrying.

Raw case: `D:\sim_runs\T116\g6c2_overlap_first_write`; runner: `D:\sim_tools\T116\replay_overlap.py`. Neither clock's independent fetch comparison nor the shifted partition completed. Audit and cold-wall changes, item 5, and F trajectories were not started. X was left running in frame 84 (84.333500 ns, step 51256).

### 1219-F steps 1–2 — writer recovery, booking and rejection audits

The same fixture and working-directory layout succeeded against the archived T115 writer (`wb`; PIDs 70584 and 72568). The independent same-CRT probe (PID 13612) identified `fopen("./probe.inputs","wbx")` as unsupported, returning NULL with errno 22 (Invalid argument). This is the first metadata create in G-6C replay initialization—the runner and overlap arithmetic are not involved in that failure.

On Windows, fresh metadata, stream and native checkpoint files now use CRT descriptor open with binary, create and exclusive flags, then attach a binary stream. The descriptor is not opened with truncation. Elsewhere the existing exclusive mode remains; resume mode and binary layout are unchanged. Initialization failures report the path, errno and strerror, and flush a terminal audit before quitting. Both collision probes returned errno 17 with existing files byte-identical.

| Clock (s) | Aligned max relative error | Shifted max relative error |
|---|---:|---:|
| 5e−8 + 1e−12 | 0 | 2.282063e−16 |
| 1e−7 + 1e−13 | 0 | 2.486642e−16 |

The independent verifier decoded real binary writer records, then reconciled fetch and straddle rows with rational overlap arithmetic. Empty intervals were exact zero. Task Scheduler build PID 49976; writer/aligned/shifted/collision PIDs 46860/71820/9412/17796 and 18100/72460/40264/66184. Raw cases: `D:\sim_runs\T116\g6c2_overlap_fixed_*`.

The forced second-stage rejection produced exactly one identical owner discard/retry row with detailed tracing off and on (PIDs 34240 and 38452), and 191 accepted substeps per owner call. Physical and ledger outputs matched bitwise. The compact record includes trial stage, attempted U, global indices, elapsed and h; the owner ledger separates accepted/rejected and their endpoint/range counts. The detailed outer cell rows join stage records by step/time/RK/global cell and are accompanied by a separate commit marker. Raw audit fixtures: `D:\sim_runs\T116\g6c2_retry_audit`. No trajectory was launched.

### 1219-F step 3 — cold-wall companion

**Pass.** At the cold PVTE entry (ρ=1 kg/m³, Y=0.1, T≈200 K), Ts=T_FLOOR=293.15 K, with condensation and laser off, H=0.01τw=1.24499306224e−11 s. The local integrator and actual outer call both returned **200.92864527037941 K**; wall heat into gas was +615.95790091 J/m³, opposite target debit −1.20943051026e−16 J, and signed gas/target closure residual 1.06250e−29 J. At the target cell radiation was limited to zero; laser and material transfers were zero. No top-up to Ts occurred.

| Partition | E₁ | E₂ | E₄ | E₈ |
|---|---:|---:|---:|---:|
| Cold-wall companion | 1.42568846e−5 | 3.55073197e−6 | 8.85924553e−7 | 2.21184483e−7 |

Task Scheduler build PID 66416; fixture PID 56164 exited 0. Raw: `D:\sim_runs\T116\g6c2_cold_wall`.

### 1219-F item 5 — partial pair evidence

- Native serial empty-stream smoke used an uninstrumented PLUTO main and actual writer, reader and checkpoint paths. Four empty records were contiguous. Matched read/write DBLs and native split/continuous DBLs matched bitwise at step 4. Final checkpoint sidecars were byte-identical within each read/write mode; the split writer's stream retained its prefix and matched the continuous stream. A preliminary output-cadence setup selected dump 0 and correctly failed on the already-advanced stream position; the corrected fixture saves checkpoints each step.
- The active serial writer emitted 52 packets over four records. The analysis CSV had only the initial sample; the final native sidecar and per-call process ledger independently showed launched mass 1.052825656e−14 kg and evaporated gas credit 1.752224710e−22 kg, with exact agreement between the parcel debit and credited mass. Incident beam 2.593747383e−10 J closed to 2.58494e−25 J.
- Matched and shifted active reads, with live back pressure toggled relative to the writer, matched independent ring/overlap packet mass, energy and axial impulse to relative 0 and 3.498e−16, respectively.
- Task Scheduler PIDs: corrected native build 47428; continuous 37132/10944; split write 48492/17692; split read 28800/68224; active writer 40228; matched/shifted reads 71820/50424. Two-rank geometry/negative-case checks are scheduled; active forced retry and active checkpoint equivalence remain open. No F trajectory clearance.

### 1219-F item 5 — MPI checks completed

- Real two-rank control PID 57444 and straddle PID 49580: ring 9 (r=3.25 µm) was open in the control. The read mask began covering at 42.4997675 ns, within one overlapping control step of the redirected records. Three record fractions credited the first open cell of the same column and independently reconciled mass, energy and axial impulse within 1e−12 gross.
- Fifth cover (PID 75284), no receiver (75272), and short stream (67568) all exited 1 with the intended terminal reason. Fifth cover and no receiver failed on one owner; the peer did not publish the failing source call. Fifth-cover ledgers ended at step 4; neither owner wrote a committed row for the no-receiver or short-stream failures at step 0.
- The first geometry setup accidentally retained the dynamic crater, excluding the chosen VOF floor cell. The corrected isolated geometry fixture omits that table. A preliminary no-receiver fixture with `-maxsteps 0` performed no source call; it was replaced with an advancing fixture. Neither setup issue was counted as a gate result.
- Live-laser and parcel comparison on two ranks: clean PID 35196 vs forced-retry PID 3240. Exactly one documented second-Euler rejection, same clocks, packet mass (1.4670912347682137e−19 kg), parcel launch and beam totals. Gas evaporation credits were 1.7522247096723334e−22 and 1.752224709672372e−22 kg, each closing against the replicated reservoir counted once and its own beam/source/target/radiation ledgers. Maximum relative field difference was 3.09e−13 (qrad); maximum pressure difference was 2.10e−13 relative.
- Active native split write (PIDs 24836/7940) and split read (51748/70752) matched their continuous controls' final fields and owner sidecars bitwise. Writer streams matched byte-for-byte. The forced validator existed only in the separate retry build.

Item 5 passed the staged checks. F uses a clean production build, with site-restricted source/outer rows and RK-stage audit output for the three requested coordinates. No numerical settings or limits changed. F stays unscored.

### F launch — 2026-12-19 11:45 +08:00

Task Scheduler `PlasmaPlume-T116-F-trajectories`: clean production MPI build PID 60284; dump-17 replay-off 16×1 PID 51076 targeting 64 ns, admitted at 96.45/128 logical CPUs. It passed the old 42.51152 ns abort point and reached 42.542604 ns (step 13445) at this check. Shifted 15×1 to 50 ns has staged inputs and is waiting for its own 90% admission check; its old checkpoint epoch is not progress.

Both keep NEC_LIMIT=0, BD_ON=0 and the T113 dump-17 inputs. Audit sites: (9.75,0.125), (31.25,0.625) and (12.75,4.625) µm, with owner source and both RK stages traced. Raw runs: `D:\sim_runs\T116\f_1219f`. Neither trajectory is yet qualified. No 800 ns runs; T115 X remains running in frame 84.

The shifted 15×1 run was subsequently admitted at 114.63/128 projected (89.56%): MPI PID 72140. At the next check, 15×1 reached 42.512766 ns (step 13421) and 16×1 reached 42.579669 ns (step 13473). Both passed the old abort point and remained live.

Added the opt-in `LIP_RKL_RATE_AUDIT=1` instrumentation for the first RKL RHS and step selection. It records the global winning receiving cell, the face terms and fluxes, wall and limiter states, neighbours, and the proposed and selected steps. MPI/PVTE syntax check passed (compiler PID 32096). Runtime MPI checking and independent stencil reconstruction remain open pending an authorized run. The existing T115 X executable and run were left intact.

### 1219-F trajectory outcome on 109C

**Blocked.** Both production MPI jobs exited 1 at step 13682, frame 43, after the last wall epoch at 42.84279431374754 ns (post phase). Both rank-1 logs report `G-6C source transaction rejected: source interval coverage` during the stage-2 source call (audit dt = 1.2874927488970705e-12 s). Rank-local abort cells below are as printed.

| Run | MPI PID | Observed ranks | Required time | Exit / local abort cell |
|---|---:|---:|---:|---|
| F_16_64ns | 51076 | 16 (0–15) | >=64 ns | 1 at 11:51:15 +08:00 / (11,3) |
| F_15_50ns | 72140 | 15 (0–14) | >=50 ns | 1 at 11:52:15 +08:00 / (10,3) |

| Requested evidence | Observed in both runs |
|---|---|
| (9.75, 0.125) through 42.51152 ns | Global cell (22,3), rank 1 in both. Committed site rows span 42.499747696545725–42.841623865793999 ns, past the requested epoch. |
| (31.25, 0.625) through 45.13 ns | Global cell (63,5), rank 5 in the 16-rank run and rank 4 in the 15-rank run. Committed site rows span the same interval. Coverage through 45.13 ns is missing. |
| (12.75, 4.625), frame 63/64, both RK stages | Global cell (28,21), rank 2 in the 16-rank run and rank 1 in the 15-rank run. Partial site rows end in frame 43. Frame 63/64 and its two-stage evidence are missing. |
| Shared-time fields | Each directory contains only `data.0017.dbl` at the input checkpoint (42.49975 ns, step 13410). SHA-256 matches (4B45874148EFD9B289D591AAFF6E40D0FD0EBEF58F7703643CF8A5195E40AA44). The inherited `dbl.out` lists dump 18, but its binary is absent in both runs. No evolved shared-time field pair exists. |

Each site has 272 cell rows per run. Each row matched a commit marker by step/time/stage and its owner's source ledger by step/time. The relevant owner ledgers end at step 13681. Stage-2 `source_audit` rows exist at step 13682, but these do not establish a committed source call.

Evidence: `D:/sim_tools/T116/f_trajectories.log` and `D:/sim_runs/T116/f_1219f/{F_16_64ns,F_15_50ns}/` (`launch.json`, `outcome.json`, `stdout.log`, `pluto.1.log`, `wall_epochs.log`, audit/ledger CSVs and DBL inventory). T115 X PID 58132 was observed live. T114 retains priority.

### 1219-G compensated source clock

The source-floor remainder now uses the compensated accepted prefix. A proposal, including any halved retry and the zero-RHS tail, must advance the tentative compensated clock without overshooting. Acceptance publishes the sum and compensation once. The final acceptance sets elapsed to H, with coverage audited independently against the unchanged 8εH bound. Rates, controller, and limits are unchanged. Terminal floor rows include H, covered, compensation, signed residual, counts, last accepted s/h, rates, LH, and scratch/trial transfers regardless of site selection. The relaunch runner adds (10.25, 0.125) µm to the existing audit sites.

| Check | Corrected-build result |
|---|---|
| 536-term counterexample | 0 ulps residual |
| Archived (22,3) partitions, steps 13410–13682 | 273/273 for 16×1 and 273/273 for 15×1, all at 0 ulps after replacing the last remainder |
| Near-end rejected stage and zero-RHS tail | Retry matched the clean accepted partition, clock and physical result. Tail reached H with exact identity and closure. |
| G-6C.2 local refinement | Both dump-17 inputs and all 10 registered rate cases passed. |
| Smooth wall relaxation | Ratios 4.09606 and 4.04745 for 16→32→64. |
| Transaction and forced faults | Physical state and ledger bitwise identical after the second-stage rejection. Diagnostic rejection count 0→1 as intended. Maximum gross closure residual 8.297e-28. Non-progress, exhausted retries, invalid PVTE and missing replay coverage flushed the expected terminal reason and met all five zero-effect checks. |

The archived-partition test holds the prefix lengths fixed. The old transaction runner compared the full CSV and stopped on the expected rejection-count difference. The resumed check verified that count independently, compared all other ledger fields byte-for-byte, and ran the remaining fault cases with the same binary. Logs are in D:/sim_tools/T116/coverage_gate.log and coverage_local.log.

Independent Python math.fsum reconstruction also yielded 0 ulps and positive lengths for the 536-term case and all 546 archived partitions. Cold-wall heating passed: 200.00000000000003 K → 200.92864527037941 K, below Ts = 293.15 K, with the same final T in the actual outer call. Signed closure residual was 1.0625e-29 J and E4 was 8.85925e-7.

### 1219-G first miss — valid MPI straddle

**Blocked.** Native serial matched and split write/read passed. The two-rank control writer (MPI PID 35624) exited 0. Its valid same-column straddle reader (MPI PID 7288) exited 1 on step 0, RK stage 2, at 42.49975 ns, rank 0 global cell (29,3), with “source time cannot advance.” Neither rank wrote a committed source ledger. There was no Euler rejection.

| Terminal clock quantity | Value |
|---|---:|
| H (s) | 2.0000000000000006e-14 |
| covered (s) | 1.4815082839586393e-14 |
| compensation (s) | -1.5777218104420236e-30 |
| covered − H (s) | -5.1849171604136135e-15 |
| attempted / accepted / rejected | 2 / 2 / 0 |
| Last accepted s, h (s) | 7.3906528760732726e-15, 7.4244299635131217e-15 |
| Failing h (s) | 5.1849171604136135e-15 |
| LH (J/m³) | 1.4156613835021112e-5 |
| W, Q (W/m³), D (kg/m³/s) | -2.1569484586656456e16, 2.3731999131657538e9, 1.6082442861177636e7 |

Reconstructing from the flushed row, the failing h equals binary64 H − covered. The tentative compensated update, covered + (h − compensation), rounds to 2.0000000000000009e-14 s, one ulp above H. The prospective no-overshoot guard rejects it before a third Euler attempt. This is a failure of the corrected coverage path on a previously valid replay fixture. No thresholds or settings were changed in response.

Raw evidence: D:/sim_runs/T116/coverage_pair_geometry/straddle/ (floor_audit_0.csv, g_audit_0.csv, owner logs and outcome.json) and D:/sim_tools/T116/coverage_pairs.log. The gate-dependent F launcher recorded “coverage-pairs failed; F not launched.” Remaining pair cases were withheld. T115 X MPI PID 58132 was live at 84.37333231 ns (frame 84). T112 control MPI PID 69836 remained live beyond 84.10 ns. T114 F L13 PID 6982 was live at 257 ns, below its refresh trigger.

### 1219-H final remainder at a rounding tie

The integrator computes the binary64 remainder once per accepted prefix and reclassifies every retry using exact equality to that remainder. It rejects invalid lengths and requires strict compensated progress below H for shorter proposals. A full remainder uses the existing inclusive symmetric 8εH test, also retained before publication. On acceptance the raw head and compensation survive, including in a zero-RHS tail. Only logical elapsed becomes H. Terminal clock failures retain the computed tentative pair when available. Physics, tolerances and limits were unchanged.

| Arithmetic gate | Corrected result |
|---|---|
| Positive and negative tie, active laser and zero-RHS tail | Three acceptances each. Heads +1/−1 ulp, compensation +½/−½ ulp, exact length sums +½/−½ ulp. Active laser reconciled its final share and the zero-RHS tails transferred zero. |
| Positive remainder with stationary head | Active and zero-RHS runs accepted the last ulp once. Head H − 1 ulp and compensation −½ ulp, exact residual −½ ulp. |
| True violations | Rejected both nextafter proposals, both inconsistent last flags, NaN, zero and nonfinal stagnation. The coverage predicate accepted H ± 11 ulps and rejected H ± 12. |
| 536-term and archived partitions | 536 lengths gave head residual zero, exact −153/512 ulp. The old ordinary-prefix version gave −38 ulps. All 273 partitions per layout gave zero head residual. Exact archive signs were 264 above, 280 below, two equal, from −253/512 to +249/512 ulp. |
| Near-end retry and zero-RHS regression | Accepted partition, clock and committed physics matched the clean retry control. Zero-RHS identity and closure passed. |

Exact sums used Python Fraction on raw binary64 words from the scheduler fixture (PID 47692). The first test build hit MinGW's legacy printf format support, and the ANSI hex formatter also printed tiny nonzero values as zero. Raw binary64 output resolved the fixture reporting issue. Production arithmetic was the same in the passing rerun. Logs: D:/sim_tools/T116/clock_h.log and D:/sim_runs/T116/clock_1219h/lengths.log.

The expanded arithmetic rerun flushed five invalid full-integrator trials before a third Euler attempt and preserved the caller's result buffer. The injected rejection of the positive tie remainder matched the clean half-step partition, both raw clock words and physical outputs.

| 1219-H native gate | Evidence |
|---|---|
| Serial matching and split checkpoints | Writer/read fields and clocks matched bitwise. Split write and split read matched their continuous controls. |
| Two-rank control and valid straddle | MPI PIDs 48724 and 48716 exited 0. Global (29,3) accepted the third length, 5.1849171604136135e-15 s, with exact residual +½ ulp. Both rank ledgers committed. The three (9,4) ring contributions independently matched writer payloads within 1e-12, including exactly zero impulse. |
| Expected failures | Fifth cover PID 61964, no receiver PID 70596 and short stream PID 21960 each exited 1 with the intended reason. The fifth-cover ledgers ended at step 4 before failure at step 5. The other two failures committed no source rows. |
| Affected refinement and smooth order | Both dump-17 layouts and all ten registered rates passed G-6C.2. Smooth wall relaxation ratios were 4.09606 and 4.04745. |

Raw native results: D:/sim_runs/T116/h_pair_native and h_pair_geometry. Scheduler logs: D:/sim_tools/T116/h_chain.log.

The affected transaction rerun preserved bitwise physical state and ledger fields across the injected second-stage rejection. The diagnostic count was 0 versus 1 and maximum gross closure residual was 8.297e-28. All four fault cases flushed the expected reason and met all five zero-effect checks. Cold wall heating reached 200.92864527037941 K in the isolated and actual outer calls, below 293.15 K, with signed closure residual 1.0625e-29 J.

Active two-rank clean and forced-retry runs (49188 and 68176) booked one retry in the forced run, with the same clock, replay packet total, parcel launch and beam totals. Gross gas and beam closure passed, with evaporation balanced against the replicated reservoir counted once. The maximum field difference relative to the field peak was 3.0843e-13 (qrad). Active native split write (15632/24864) and read (67096/41660) matched continuous fields and owner sidecars bitwise, including the write stream.

### 1219-H F relaunch

All corrected checks passed. Windows Task Scheduler `PlasmaPlume-T116-verify-H` built clean production MPI (build PID 35172). New outputs are in `D:/sim_runs/T116/f_1219h`. Both layouts use the T113 dump-17 dry inputs with NEC_LIMIT=0, BD_ON=0 and replay off. Source audit sites are (9.75,0.125), (10.25,0.125), (31.25,0.625) and (12.75,4.625) µm.

- 16×1 to ≥64 ns: MPI PID 32116, admitted at 99.75/128 logical CPUs.
- Shifted 15 ranks to at least 50 ns: MPI PID 44104, admitted at 115.1744/128 logical CPUs (89.98%) at 13:12:50 UTC+8.

Both F runs were live at 2026-12-19 13:19:27 +08:00. The last recorded wall epochs were MPI PID 32116 at 43.888973199947714 ns (step 14512) and MPI PID 44104 at 42.834252220234987 ns (step 13675).

Trajectory qualification is pending. Compare fields only using DBL binaries written by the new histories. No 800 ns run launched.

### 2026-12-19 14:04 +08:00 status

Latest post-phase wall epochs for the live 1219-H histories: F 16×1 (MPI PID 32116) at 48.945657401217566 ns, step 17320, frame 49. Shifted F 15×1 (MPI PID 44104) at 45.899140980504299 ns, step 15652, frame 46.

### 2026-12-19 15:04 +08:00 status

Shifted F 15×1 (MPI PID 44104) exited 0 at its terminal wall epoch of exactly 50 ns, step 18004, frame 50. The new history wrote DBLs 18–20, including dump 20 at the terminal epoch. F 16×1 (MPI PID 32116) remained live at a post-phase wall epoch of 56.603717951423519 ns, step 22784, frame 57. Paired qualification remains open.

### 2026-12-19 final 1219-H verification

Both Windows tasks returned 0, and the verify chain recorded `PASS f`. Both F members reached their target wall epochs and exited 0. Qualification remains open because the frame 63 site and two-stage evidence is missing.

| Member | MPI PID | Exit | Last wall epoch | Step / frame |
|---|---:|---:|---:|---|
| F_16_64ns | 32116 | 0 | 64 ns, terminal phase | 27481 / 64 |
| F_15_50ns | 44104 | 0 | 50 ns, terminal phase | 18004 / 50 |

| Site (µm) | Source and owner evidence |
|---|---|
| (9.75, 0.125), global (22,3) | Rank 1 in both layouts. Committed rows span 42.499747696545725 to 44.525971464289299 ns. Times 42.511518557566504 and 42.512766172305085 ns bracket 42.51152 ns. |
| (10.25, 0.125), global (23,3) | Rank 1 in both layouts. Both committed the stage-2 call at the former abort epoch, 42.84279431374754 ns, step 13682. |
| (31.25, 0.625), global (63,5) | Rank 5 (16 ranks) and rank 4 (15 ranks). Committed rows at 45.129317292933848 and 45.131469315855483 ns bracket 45.13 ns in both. |
| (12.75, 4.625), global (28,21) | Rank 2 in the 16-rank run. Frame 64 has 260 committed source rows through 63.999997358194513 ns, with corresponding owner rows. The separate hydro `g_audit_2.csv` has 260 thin-wall PLM events per RK stage (1 and 2) at local (4,21) in frame 64. Frame 63 has no site source rows or local RK audit events. The shifted run ends in frame 50. |

Every sampled site row matched its source commit marker by step, time and stage, and its owner ledger by step and time. The 16- and 15-rank owner ledgers record 41,602,849 and 19,807,662 accepted source substeps respectively, with zero rejected attempts and zero endpoint/range events. These counters and the passing clock gate establish committed execution and no recorded clock violation. The production ledgers do not expose the compensated words for an independent replay of every accepted interval.

All booked gas/opposite pairs canceled exactly. For the 16- then 15-rank histories, aggregate observed-minus-booked residuals for mass, Cu, radial momentum, axial momentum and energy were (6.05e-29, 7.43e-31, 4.20e-25, 1.83e-24, 3.15e-19) and (2.21e-31, 8.46e-30, -1.28e-25, 1.19e-25, 3.98e-20) in ledger SI units. The largest aggregate absolute residual divided by gross absolute gas transfer was 9.78e-14 (16 ranks, axial momentum). This is an aggregate ledger comparison; sampled site state is not full-domain state for a per-transaction normalization.

Only new binary dump 18 matched both full wall time and step (44.998807861899735 ns, step 15244). All ten fields were finite and bitwise identical. Dump 19 shares step 16388 and the printed DBL time, but full wall epochs differ (47.499297837467587 vs 47.499297837488662 ns), so it was excluded. Dump 20 differs in time and step. Inherited entries and dump 17 were excluded.

Evidence lives in `D:/sim_tools/T116/{clock_h,h_chain}.log` and `D:/sim_runs/T116/f_1219h/{F_16_64ns,F_15_50ns}`. The shifted launch and its completion were already handed off in `5ec43f55` and `bdb2528f`.
