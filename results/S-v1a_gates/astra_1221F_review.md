# 1221-F · Frozen H restart disposition

**After-switch PID 35200 — PASS with recorded checker defect under the original T117 protocol.** Preserve the failed raw-shape assertion. Before-switch remains PASS. Changed-cut remains **FAIL**, so item 9 overall fails and 800 ns stays held. No frozen result transfers to H.2.

## Why the boundary matters

[1220-A §4](astra_1220A_review.md#L48) requires the phase-1 sequence, terminal checks, field bytes and ledgers. [T117 item 9](../../handoff/to_codex/T117-G6-requalification.md#L31) adopts that protocol. The explicit “all ordered phase-1 and phase-2 rows from the restored step, identical shape” wording appears in [1221-B final §4.4](astra_1221B_final.md#L61) for the combined build. The [parallel dispatcher](T117/1220-A/amendment_h_restarts_parallel.py#L50) literally selects both phases at step ≥ s. That assertion **fails**. Waiving an unmatched evolved row or claiming that assertion passed would be a post-hoc change.

The frozen driver explains the distinction independently of the result. At `cce6d7c0`, `pluto/lip/main.c:146–164,206–212,798–811` runs scheduled analysis before advancement and skips it on the first restarted step. `init.c:59–60` calls `lip_wall_terminal` at **every** analysis. `wall_move.c:562–605,618–630` restores the last earlier mask and phase-0 ledger at the checkpoint, truncates history at that time and emits phases 0 then 1. The parent’s order at either seed is **2 → 0 → 1**. Its phase 2 is a pre-advance observation of the seed. The restart begins **0 → 1**. Accounting for the seed separately preserves every evolved observation required by 1220-A.

## Independent ordered check

I read the writer, `amendment_h/switch_before` and both `replay_off_1220E` logs under `D:/sim_runs/T117` in file order. At both seeds the parent phase 2 equals its phase 0 in all 24 non-phase columns, and restart phase 0 equals parent phase 0. Both same-layout logs then match the parent in **all 25 parsed columns**, including every later phase 2, with no duplicate keys.

| Seed | Raw parent / restart phase 1+2 | Matched phase 1 + later phase 2 | Byte-identical evolved DBLs |
|---|---:|---:|---|
| Before, dump 6, step 167 | 13,891 / 13,890 | 13,827 + 63 | 7–19 |
| After, dump 7, step 184 | 13,869 / 13,868 | 13,810 + 58 | 8–19 |

Both terminate at step 13994, phase 2, 46 ns, maximum remap 3.691e−16, zero forbidden counters and zero cumulative and relative ledger differences. The [original before-switch checker](T117/H/amendment_h_restarts.py#L37) compared phase 1 and checked the endpoint separately. It never tested the combined raw shape. The same seed asymmetry was present. The checkers differed.

The [terminal comparison](T117/1221-A/restart_terminal.py#L10) uses a sorted dictionary intersection, which can hide duplicates, omissions or reordering. The independent sequence check avoids that risk. The cut still has 6,151 differing exact rows starting at (7861,1), excessive impulse errors and unequal terminal bytes ([evidence](T117_report.md#L474)).

## Prospective H.2 boundary clause

Record this as a dated clarification to 1221-B final §4.4 **before checker acceptance or rerun**. Preserve the original specification and its hash.

1. Freeze the parent, dump, switch bracket, restored step s, exact epoch time and analysis schedule before comparison. Verify seed bytes and check restored phase 0 separately against parent phase 0 using the existing exact columns and cumulative limits. For the registered cadence require exactly one parent (s,2) immediately before (s,0), identical except for phase, and no restart (s,2). Require both (s,0) then (s,1). Archive the seed observation. Fail on any different boundary pattern.
2. Compare in original file order exactly **phase 1 for step ≥ s plus phase 2 for step > s**. Start both incremental ledger baselines at (s,1). Demand identical shapes and ordered keys, every expected step and scheduled analysis, no duplicates, gaps, extras or malformed rows. No sorting, intersection or blanket deletion of the restored step.
3. Apply every existing §4.4 column, zero-counter, remap, cumulative and incremental limit, exit, exact 46 ns terminal phase-2 and terminal byte check. Negative controls must reject a missing (s,1), a duplicate seed, a missing or reordered later analysis and a one-ULP time change. No solver change or tolerance change.
