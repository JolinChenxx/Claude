# 1221-A · T117 item 9 changed-cut restart

**FAIL.** The fresh 15-rank cut restart fails item 9 at step 7861. No retrospective amendment, tolerance, later agreement or terminal pass can give this run credit. **Allow PID 72880 to finish at 46 ns for diagnosis only** under the existing resource and safety conditions. Continue the independent work below. Keep 800 ns held.

The first observed clock difference is downstream of a source difference. I reproduced a decomposition-dependent phase-explosion (PE) mass credit from the archived inputs *before* the timestep split. Its causal contribution to the eventual field divergence needs a controlled test.

## 1. Governing rule

[H](../../docs/PREREG_v0.md#L1660) requires cut and switch restarts. [1220-A §4](astra_1220A_review.md#L51) and [the addendum](../../handoff/to_codex/T117-G6-requalification.md) require exact designated columns and terminal field bytes. The [checker](T117/1220-A/amendment_h_restarts_parallel.py#L50) includes zero-based column 1, time, in the exact phase-1/terminal comparison. Its separate 1e−10 scaled ledger tests cannot excuse a time mismatch. H itself lists the test, while the exact column list is specified by the accepted protocol. The disk-full prefix ended before this event. It provided no pass beyond step 7289.

## 2. Read-only findings

All code references use the frozen T117 sources at `cce6d7c0`. Raw roots under `D:/sim_runs/T117/` were `amendment_h/diagnostic_writer_46` (16 ranks, write), `replay_off_1220E/cut_before_parallel` (15 ranks, dump 6) and the two replay-off 16-rank controls. The [extracted trace](astra_1221A_trace.csv) covers 7682–7861, including 7855–7861. Times are ns, masses kg. Record order below is writer then changed cut.

| First evidence | Observation |
|---|---|
| Before 7804 | At step **7774** the reconstructed PE normalization and actual ring-16 mass already differ at equal time and dt. This is a demonstrated example, not a claim of first state divergence. |
| 7804 | First unequal `source`, `combined` and `selected` on comparing the common `pluto.0.log` rate rows from step 167. Hydro = 0.004835424181013375 and cap = 0.17802373943853231 agree. Source = 0.018659772049893657 / 0.018659772049893636. Selected next dt = 0.0016793794844904291 / 0.0016793794844904271. |
| 7805 / 7807 | First unequal physical `dt_s` in `source_ledger_0.csv` at 7805. First different logged hydro and parabolic cap at 7807. The dump-6 same-cut restart's 13,827 ledger times and dts match through 13993. The dump-7 same-cut prefix matches through 9444. |
| 7861 | First unequal phase-1 time, 37.317221965656067 / 37.317221965656074. Both enter 7860 at 37.315421369008384. Adding dt **selected at 7859**, 0.0018005966476870518 / 0.0018005966476870644, reproduces the two times exactly. I verified the addition for every trace row. |
| DBL 15, step 7978 | I compared the raw 64-bit words. Dumps 7–14 are identical. **93,459 of 507,600 words** differ in dump 15, including 8,368 density cells. Maximum absolute Δρ ≈ 8.76e−5 kg/m³, ΔT ≈ 1.30 K. This is a field difference. Dump 15 is intermediate, so keep the separate terminal check. |

**Where to look first.** The PE normalization in frozen `pluto/lip/lip_glue.c:949–970,1214–1233` sums open-ring contributions locally then uses MPI_SUM for `m_gas`. The numerator uses a common target loop. At step 7774 only rings 13–16 contribute to this denominator. The first cut moves from before ring 15 to before ring 16. Binary64 therefore evaluates `(a13+a14)+(a15+a16)` versus `((a13+a14)+a15)+a16`. This changes the result even with a perfectly consistent MPI reduction of the two nonzero partials.

| Step 7774, 37.16435461468224 ns | 16 ranks | 15 ranks |
|---|---:|---:|
| Reconstructed denominator, kg/s | 9.424503565146373e−7 | 9.424503565146372e−7 |
| Reconstructed PE multiplier | 1.0264637944394814 | 1.0264637944394817 |
| Predicted and recorded mass, ring 16 | 3.092497174095295e−19 | 3.0924971740952955e−19 |

I used the frozen `lip_tables/target_source.bin`, interpolation in `lip_physics.c:109–129`, the grid and unit conversions, and the build's `pluto.h:309` value `CONST_PI = 3.14159265358979`. Compare the writer's `replay_1.bin` ring 16 with the cut's `source_ledger_1.csv`. For 7773–7804 the changed-cut rank-1 cell audit shows a single nonzero mass destination per call, (16,3). Its density increment times volume confirms the receipt. The PE-only prediction reproduces **both unequal masses bitwise** at 7774, 7776, 7786, 7789, 7796 and 7804. The trace includes earlier rows for diagnosis. A total can include Knight admission as well, so do not interpret every earlier total as PE alone. The PE calculations stop at 7804, before the physical dt splits.

**Why the clock is late.** Frozen `main.c:268,289–294,444–449,511–517,566–570,601–606,644` advances by the current dt and selects the next one from global maxima of inverse rates and the applicable limits. `wall_move.c:544–550,614–623` prints the driver's time directly. The ledger sums do not set it. At 7804 hydro runs first. At the common site (11,3) the audited pre-source radial momentum already differs, 27.426424052247263 / 27.426424052247253 in code units, while the incoming packet mass density still agrees. Thus the PE credit at 7804 itself cannot explain the entire difference.

The changed-cut rank-0 `source_audit_0.csv` at 7804 gives the logged source timescale at **(12,3), (4.75,0.125) µm**, kind 2. Reconstruct it with 0.2 times pre-source internal energy divided by the absolute net laser-minus-radiation rate. The writer has sparse site coverage there. Confirm its winner directly before asserting identical winning cells. The audit prints the raw source timescale. Folding its inverse divided by CFL into `invDt_hyp` and multiplying the reciprocal by CFL gives 0.3² times that source timescale on this hydro-first step. On source-first steps also account for the later dimensional division in `update_stage.c:413–419` and the 1.1 growth limit. See `lip_glue.c:830–832,1380–1388,1542–1544` and `parabolic_update.c:277–289`. The droplet launch at 84.67847 ns is still in the future.

The trace's stage count is an **inference** for a full unsplit RKL2 interval using the logged cap divided by 1000 and `rkl.c:185–218`. It agrees between layouts throughout the trace, including seven at 7804. Check actual retries and subinterval counts independently. `split_source.c:68–75` calls LipSource before RKL.

## 3. Decisive diagnostic and disposition

1. Preserve the raw histories, hashes, exit records and first mismatches. Compare by global cell and operator order. Extract committed packet, pre/post U, wall masks and flags around rings 13–16 starting at 7682, including the new PE support near 37 ns. Compare the 16-rank dump-6 replay-off control as well as the writer to isolate layout from mode. Preserve the terminal rows even if the exact-column assertion short-circuits the checker.
2. If required, use an isolated, observation-only replay from the identical dump-14 state on both cuts. First reproduce the frozen prefix and miss. Capture hexadecimal ring terms, local partials, reduced denominator, target numerator, unclamped and admitted PE/Knight components, and both sides of the affected hydro faces. At 7803–7807 log each rank's winning physical cell and kind, raw hydro/source/parabolic inverses, reduction inputs and outputs, actual RKL trials and stages, previous dt, growth limit and selected dt. Confirm the propagation from an earlier packet to the winning pre-source state. Do not infer causality from similar residuals alone.
3. A prospective correction should make the same physical ring integral independent of MPI grouping. A minimal candidate is to assemble the uniquely owned per-ring terms without floating addition across owners and fold once in fixed increasing global-ring order on every layout. Preserve masks, quadrature, caps and admission. Compare a shadow sum first. **Register and review a dated amendment before any changed-path rerun.** Require equal terms, normalization, packets, first affected state and exact restart checks through 46 ns, with the original thresholds. If divergence persists, follow the first distinct state or face. A common source arithmetic change requires full requalification under [H.1 §5.4](astra_1220B_replay_clock_spec.md#L57), including a fresh writer and seal.
4. **PID 72880 may continue only as diagnostic evidence**, unchanged, in its isolated directory to the original 46 ns stop. Maintain the 90% cap, disk headroom, T114 priority and normal fatal guards. No automatic retry, downstream promotion or campaign launch. Record first and terminal differences, per-field growth at common times, epoch and topology counters, remap, impulse, work, swept volume and cumulative/checkpoint-relative ledger differences. Report any missing balance terms. A later recovery cannot erase the failed row.
5. Items 7 and 10 may continue independently. Compare F16/F15 for this same mechanism and assess each against its own registered tests. Do not transfer identity credit. T118 implementation and isolated §4 tests can continue. H.1 cannot repair an upstream live-admission difference. Keep the pre-46 ns review hold and resolve the build and repeat scope before qualification proceeds. M2 remains tier 2, S-v1a unscored.

**Suggested replacement for [M2 §5](../M2_1221/DELIVERABLE_M2.md#L145)**

“同一进程划分下，切换前断点续算已通过，切换后续算仍待终检。改用 15 个进程从第 6 个断点续算时，第 7861 步的壁面时刻首次相差一个浮点间隔，第 15 号输出的物理场也出现差异。换划分续算未通过严格一致性检验。初查发现相爆喷射源的归一化受分区求和顺序影响，仍需验证它与后续偏差的因果关系。该项独立于 H.1 回放修正，800 ns 成对算例未放行。” Update the same-cut status only on terminal evidence.

Review only. No solver, job, code or registration changes.
