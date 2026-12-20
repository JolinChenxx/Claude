# Astra 1220-A | Preliminary T117 release review

2026-12-20 UTC+8 · ws `0405a299` · read-only examination of the frozen build and saved histories

**Hold the 800 ns campaign for separate clearance.** X passes the 90 ns trajectory. The H control passes geometry, direct Cu transfer and the 0–46 ns full-domain balance. Three successful restarts would still leave an uncovered RKL stage count, a nonempty replay tail, a per-ring receipt evidence gap, the moving F time window and reporting. **The two remaining restart cases may run concurrently** under the conditions in §4. No threshold changes. S-v1a remains unscored for M2.

## 1. X passes the trajectory, reaches 66 stages

I checked the [terminal record](T117/X/terminal_verification.json), [rank summaries](T117/X/terminal_g_counters.log), [wall history](T117/X/terminal_wall_epochs.log) and raw `D:/sim_runs/T117/X_restart_90/`. PID 70180 used the frozen MPI hash in [T117](T117_report.md#L3) and exited 0. Dump 36 is finite and its SHA-256 matches. Phase 1 is continuous for steps 46106–69948. The [frame 85](T117_report.md#L270) and [frame 86](T117_report.md#L282) changes occurred at steps 64544 and 65232. Terminal step 69949 is exactly 90 ns. All 16 source clocks agree, with 14,307,521 accepted local substeps and zero source rejections, endpoint or range counts. Terminal G rejection, retry, edge and below-range counts are zero.

The 98 transactions are cumulative, including 90 at restart entry. Maximum remap residual was 3.110e−16. Creation, failed routing, conversion and fallback counts were zero. **Keep the traction count visible.** The separate `Pw_floor` accumulator went from 233070 to 317768. [wall_move.c:65–83](../../pluto/lip/wall_move.c#L65) sets nonpositive moving-face traction to zero. This is distinct from a gas-state repair and from the Gate 1 zero list. Do not report every counter as zero.

**Full stage audit.** I joined the winning `RKL rate audit step` rows across all rank logs, the rank-0 timestep log and actual `source_ledger_0.csv` intervals by step and time. There are 23,843 unique matches, no omitted intervals and no retries. With dt in code time and λ the larger winning thermal/Cu rate, [rkl.c:194–218](../../pluto/lip/rkl.c#L194) gives

    q = (dt_s / 1e−9) / (0.4 / λ)
    s = max(2, 1 + floor(4(1 + 2q) / (1 + sqrt(9 + 16q))))

* 363 steps used 64 stages, 11 used 65 and **58 used 66**, first at 65551. The maximum q = 1098.174843247 at step 65647, t = 85.9449989934 ns, dt = 0.001615861987 ns, λ = 271848.673236355. Closest distance to an integer before flooring anywhere was 2.49e−5 or greater.
* Every logged next-step cap reproduced 1000 × (0.4 / λ). No selected step exceeded its cap. The hit count is 21830 once globally. The [cap](../../pluto/lip/main.c#L600) selects the **next** dt. Applying it retrospectively would undercount stages. The terminal step is shortened to the stop time. The H writer and reader each had 13,994 matches, maximum 8 stages and no cap hits.

[1219-I §4](astra_1219I_review.md#L48) and [1219-M](astra_1219M_review.md#L14) require the observed maximum. [T117:40](T117_report.md#L40) stops at 65. Extend the same serial and 16-rank bitwise zero-RHS test through 66 at both Cu bounds and one ULP below the upper bound. Retain the existing conservation and admissibility checks. No X rerun follows solely from this coverage gap.

## 2. H evidence accepted and its limits

[Amendment H](../../docs/PREREG_v0.md#L1650) supersedes the failed table-absent writer. That failure remains recorded. I rechecked both wall hashes against [preflight](T117/H/preflight.json), all 32 [sealed files](T117/H/sealed_diagnostic.json) by size and SHA-256 and all 38 [observer identity files](T117/H/observer_mask_identity.json) against the writer. The latter comprise 20 DBLs, the index, epochs and 16 ledgers. The [mask checker](T117/H/amendment_h_check_masks.py) reports 223,904 matched owner epochs and 1,560,656 repeated calls. Both arms have 32 transactions, 58 covers and 40 releases. [Direct Cu rows](T117/H/cu_remap.json) at 343 and 356 establish nonzero cover and release in opposite operator orders. This closes the specific [1219-N](astra_1219N_review.md#L38) mechanism checks.

| Five-component evidence | Actual scope | Max step | Max cumulative | Disposition |
|---|---|---:|---:|---|
| [H writer](T117/H/balance_diagnostic_writer_46.json) | 0–46 ns, 13,994 steps | 2.858e−16 | 1.420e−16 | Pass |
| [Moving F16](T117/H/balance_F_16.json) | Dump 17–46 ns, 2,286 steps | 2.013e−16 | 6.303e−16 | Pass for this interval |
| [Moving F15](T117/H/balance_F_15.json) | Dump 17–46 ns, 2,286 steps | 1.920e−16 | 6.546e−16 | Pass for this interval |

The [H pressure calculation](T117/H/amendment_h_hydro.inc) evaluates the discrete pressure difference before cancellation. The [collector](T117/H/amendment_h_balances.py#L8) avoids adding the wall contribution twice. The writer's committed remap maximum is 3.691e−16. All three collectors report zero solid-face transport and no failures. The moving [identity list](T117/1219-M/Gate1/gate1_collect.py#L138) names dump 18. I independently matched dump **19**, the terminal fields, against both frozen parents as well.

**Scope discrepancy.** The moving observations are the dump-17 tests specified in [1219-M](astra_1219M_review.md#L27) and [1219-N](astra_1219N_review.md#L51). [H line 1668](../../docs/PREREG_v0.md#L1668) expressly says 0–46 ns for the replacement and both F layouts. [The moving runner](T117/1219-M/Gate1/gate1_moving.py) starts at 42.4997476965 ns, step 13410. Neither H's zero-VOF control nor its matched reader supplies the missing moving histories. Obtain continuous zero-start F16/F15 balances through 46 ns with frozen-parent identity. Any narrower interpretation needs a dated resolution of the conflicting scope before release. Keep both existing passes as restart evidence.

## 3. The overlap result is real but incomplete

The [diagnostic comparison](T117/H/diagnostic_overlap.json) passes on the intersections checked, with 311,197 contributions, 223,904 reader rank calls, maximum 5.173e−14 and zero covered contributions. There are no straddle files. Two checks remain.

1. **Nonempty writer tail.** I accumulated `dt_s` in binary64 in step order, separately on every rank, as [the solver does](../../pluto/lip/lip_glue.c#L1545). Writer and reader both stop at hydro time 46 ns. Their represented source clocks end at **4.600000000000038e−8** and **4.6000000000000134e−8 s** respectively. The gap is 2.448454613156962e−22 s, 37 ULPs. In the last writer interval starting at 4.599846370108822e−8 s, rank 0 has global rings 13–14 and rank 1 has 15–19. The unconsumed fraction (writer end − reader end)/(writer end − last start) is **1.5937358243e−10 per final packet**. The total omitted amounts are about 5.1990e−27 kg, 1.9941e−20 J and zero axial impulse. This is small in absolute terms but exceeds 1e−12 of each affected nonzero record. [The checker](T117/H/amendment_h_match.py#L53) accepts end ≤ writer end without checking the remaining tail. [replay_fetch](../../pluto/lip/lip_glue.c#L562) verifies coverage of each requested interval only. In the opposite direction the reader could abort. [1219-M §3.5](astra_1219M_review.md#L44) explicitly requires disposition of the tail.
2. **Receipt granularity.** [Lines 47–82](T117/H/amendment_h_match.py#L47) sum all rings before comparing the three rank totals. A swap within one rank could pass. Match independently reconstructed packets to actual committed receipts by ring, overlap, destination and component, including exact zeros. Preserve writer openness, both clocks and the [F straddle checks](../../docs/PREREG_v0.md#L1461). Selected site traces alone cannot prove this for all rings.

Resolve the endpoint convention before rerunning. A prospective common replay clock can use shared represented hydro-step boundaries with the same exact physical terminal bound on both arms. Check every interval for continuity, strict progress, full packet partition and full consumption, including shifted partitions in both directions and an active final record. Keep physical source dt and the admission law intact. No silent clipping, extra interval, tolerance increase or post hoc credit. A change to the frozen writer/reader needs dated review, affected requalification and a fresh sealed diagnostic stream. This is a replay issue separate from the 8ε local integrator clock.

## 4. Restarts and release

**Concurrent after-switch and cut tests are scientifically independent.** [The runner](T117/H/amendment_h_restarts.py#L14) uses the same immutable writer parent. The before-switch case is 16×1 dump 6 step 167, the after case 16×1 dump 7 step 184, and the shifted case 15×1 dump 6. I matched 13,407 consecutive phase-1 rows through step 13573, 45.10700393 ns, and DBLs 6–18 for the before case. This is a prefix only. The copied seed is not an evolved comparison.

* Respect T114 priority and Task Scheduler admission. Reserve the combined 31 ranks against existing load once under the 90% limit. The current loop is serial, creates fixed directories and overwrites a common JSON. Use one dispatcher, separate directories, logs and result fragments, then one merge. Avoid duplicate queued launches. No change to a running job is authorized by this review.
* Require each exit 0 at 46 ns, exact registered phase-1 columns and terminal field bytes, counter and remap checks, and compare impulse, work, swept volume and other ledger differences to the applicable restart limits. [Lines 40–50](T117/H/amendment_h_restarts.py#L40) record full column maxima without enforcing all of them. Check terminal records too. These are replay-off geometry restarts. Retain the separate native stream checkpoint tests.
* Close the [G-4/G-5D and E reporting](astra_1219M_review.md#L18), including old-range residence by time and region, heat and Cu flux fractions, rarefaction and trace-condensation assessment, sensitivity if material, and the thin-versus-legacy comparison. These are reporting obligations with no new pass threshold. The earlier frame-63, 16-rank synthetic, static, piston, annulus and other accepted fixtures retain their demonstrated scope.

**No automatic release on restart success.** Reconcile the above evidence and any changed-build repeat scope in a separate clearance. Freeze the final manifests, preflight all masks and enable the [step-zero audits](astra_1219M_review.md#L39) with H's committed writer masks. A fresh 800 ns zero-VOF control writes first. Validate and seal every rank stream and input sidecar before launching X_mC, X_pc and F_pc reads. The reads may then share the immutable seal. Keep full-history balances and F verification through terminal consumption before scoring. The 46 ns streams cannot be promoted.

No solver or job changes, code edits or registration changes were made.
