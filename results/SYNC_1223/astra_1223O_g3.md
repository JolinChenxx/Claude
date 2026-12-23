**GO. G3 establishes ledger readiness at both intervals. No repeat. S1/S2 on 83b49f23 and S0 on 661e6a21 may start under 1223-F with the qualified TDM51 binaries and registered inputs.** S0 is attribution only. Keep both raw FAILs, manifests and all numerical limits. This is a post-result adjudication of the mode predicate only. It grants no 800 ns convergence credit.

# 1223-O | G3 review

## A. Why the aliases qualify

**Launcher.** In 83b49f23, `scripts/win/start_sync.ps1` offers S1/S2 with a stop override and does not offer literal live. `scripts/win/run_sync.py:92–103,127–145,156–175,190–193` checks the fixed build, rejects conflicting overrides, saves the name for the manifest and expands both names to live with settlement enabled before any input or command is formed. At 60 ns these are precisely the two `docs/SYNC_COUPLING.md:54` commands with `--knight-settle`. S1 uses the high case default 0.05 ns (`sync_server.py:267`), S2 adds `--dt-ns 0.025`. The alias constrains the invocation but conveys no additional numerical choice once these inputs are verified.

**Actual runs.** I checked both `D:/sim_runs/SYNC_1223/G3_{050,025}_TDM51` manifests, commands, executable, sync.txt, source metadata, journal endpoints and rank logs. Same clean 83b49f23 tree and `fix83/pluto.exe` SHA-256 `4d1f83268951398d3507cda2a4cf63033ea3461f98720b847f2249c3cb864227`, MPI -n 16 -dec 16 1, live v1rsxgpe2_pr_high to 60 ns, no replay. Ports 60720/60729, 1201/2401 rows, 5×10⁻¹¹/2.5×10⁻¹¹ s. Both HELLO flags 2, knight_settle 1, wall_heat and crater_table 0. Both 24-byte FINAL replies have status zero at 1200/2400, all 16 ranks done, MPI/server rc 0, complete and final true. The registered 1223-N ending ruling applies separately.

**Scorer.** Of 164 items in `G3_raw.json`, only mode and ending fail twice. In 2126881a `scripts/score_sync.py:648–661`, g3 supplies 60 ns and both expected intervals directly, runs both ledgers and same-setup checks despite mode failure, and reports paired diagnostics without gating. Line 369 uses dt or 0.05. Line 451 requires 800 ns to gate DROP. Lines 630–636 reject the spelling and **add** a passing registered-interval check for each alias. Lines 643–644 belong only to member. No applicable check was lost, weakened or numerically altered. Accept S1 only in the 0.05 slot and S2 only in the 0.025 slot with these verified live settings. The same label ruling would hold for failing physical results, which would still fail their gates.

## B. Pressure warning and decision order

**Substantial risk at 800 ns.** The dominant difference is sustained pressure on a few inner rings. A shift of burst times alone cannot explain it. Complete the full pair and replay. Prepare rollback now.

I reproduced 0.182663 from the two `run/gasbins.bin` files using the scorer's linear map onto all 24 target rings and all 120 common 0.5 ns bins (`2126881a:scripts/score_sync.py:137–142,547–600`). Let a/b denote 0.05/0.025 ns and E = Σ(a−b)². The successive 0–30, 30–40, 40–50 and 50–60 ns windows contribute **1.69%, 11.71%, 38.04%, 48.56%** of E. The largest bin, 48.5–49 ns, contributes only 3.75%.

| Ring (zero based) | r (µm) | Share of E, 0–60 ns | Mean MPa, 40–60 ns a/b | PE bursts, 40–60 ns a/b |
|---|---:|---:|---:|---:|
| 0 | 0 | 45.67% | 569.7 / 413.7 | 58 / 0 |
| 1 | 1.196 | 11.44% | 541.7 / 484.5 | 58 / 78 |
| 2 | 2.391 | 7.57% | 419.0 / 469.7 | 0 / 84 |
| 3 | 3.587 | 25.70% | 514.3 / 401.3 | 58 / 29 |
| 4 | 4.783 | 6.91% | 454.5 / 440.1 | 29 / 80 |
| 5 | 5.978 | 2.55% | 448.9 / 425.5 | 70 / 93 |

Bursts count contiguous positive **target offers** in [40,60) from `source/target_source.npz` (`mdot_pe[n]` starts at t[n−1]). Both first emit on axis at 23.35 ns and on ring 3 at 27.60 ns. On axis after 40 ns both are over cap every interval, but `source/sync_rings.npz` shows 342/400 versus 800/800 vetoes. Target PE mass offered there is 1.198 versus 0 g/m² and final retained energy 342 versus 645 J/m². Ring 2 reverses the pattern. Pressure and veto feed back on each other. These records establish redistribution without isolating which changed first. Area weighting reduces the influence of the axis. The overall ring impulse difference is 0.06351.

**Timing bound.** In 40–60 ns, 40 Σᵣ [meanₜ(a−b)]² accounts for 79.3% of that window's squared difference. The remainder includes shape and amplitude fluctuations as well as timing. Over all 60 ns the reverse triangle inequality gives √[Σᵣ(‖aᵣ‖₂−‖bᵣ‖₂)²]/‖b‖₂ = **0.1380** as a lower bound even under arbitrary within-ring time permutations. No realignment was applied. If the production prefix repeats exactly, even identical tails must exceed a threshold of (0.182663/0.10)²−1 ≈ 2.337 times the prefix's fine pressure sum of squares (about 70.86 MPa RMS across remaining bins and rings) to pass. The final 10 ns RMS is still 235 MPa. The outcome remains open.

**Order.** Two levels give no measured order. Smooth explicit lag suggests first order. Switching can give sublinear or erratic contraction. When the 60 ns diagnostic c at 0.0125 ns finishes, report log₂(‖a−b‖₂/‖b−c‖₂) and the actual b/c score with c as reference. With comparable denominators, orders 1 and ½ imply about 0.091 and 0.129 respectively. Getting below 0.10 would require order >0.869 under that assumption. This diagnostic grants no production credit.

**Registered sequence** (`docs/PREREG_v0.md:1775–1783,1791–1800,1878`, 1223-F line 39, scorer lines 664–688).

1. Score the complete 800 ns S1/S2 pair, independent ledgers, S1 uncoupled exact-knot replay and DROP checks. Preserve the one declared matched rerun rule if either DROP change reaches 5%. S0 remains attribution only.
2. On an otherwise passing pair, any refinement metric ≥ its limit/1.5 requires a matched full 0.0125 ns member and a passing S2/finer comparison before convergence. A failed pair stands even if a finer comparison passes.
3. For chatter failure after checking clocks and coverage, iterate within each interval. Restore both solvers including the enclosing gas step, masks, parcels, accumulators and output state on each retry. Commit once. If it two-cycles, use the registered 8 ns waveform windows. Register stopping rules and requalify the changed advance before production. Keep every original gate.
4. Prioritize pair and replay, time the fallback before scheduling it and reserve capacity for a triggered third member. Under `docs/PLAN_1228.md`, no new starts after Monday 28 December 10:00 UTC+8, all compute ends at 14:00. Report failed or pending convergence if the required sequence cannot finish.
