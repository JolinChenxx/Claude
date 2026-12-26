# T117 addendum 1221-A: changed-cut FAIL, diagnostics only (engineering; unscored in M2)

**Issued:** 2026-12-21 ~02:00 +08:00 by Claude, after astra 1221-A (results/S-v1a_gates/astra_1221A_review.md, trace astra_1221A_trace.csv).
**Priority:** T114 trigger-c 07:00 refresh comes first. Stay under the 90% cap and keep D: headroom. Never use C:.

Item 9 changed-cut (15 ranks, PID 72880) is recorded as **FAIL**. No amendment, tolerance or later agreement gives it credit. The 800 ns campaign stays held.

1. **PID 72880:** leave it unchanged. Let it run to the original 46 ns stop as diagnostic evidence only. No retry, no promotion. Then record (1221-A §3.4):
   - first and terminal differences;
   - per-field growth at common times;
   - epoch and topology counters;
   - remap, impulse, work, swept volume;
   - cumulative and checkpoint-relative ledger differences.
   Report any missing balance terms. Preserve the terminal rows even if the exact-column assertion short-circuits the checker.
2. **Read-only diagnosis (1221-A §3.1):**
   - Preserve the raw histories, hashes, exit records and first mismatches.
   - Compare by global cell and operator order around rings 13–16 from step 7682: committed packets, pre/post U, wall masks and flags.
   - Also compare against the 16-rank dump-6 replay-off control, to separate the layout effect from the mode effect.
3. **Observation-only replay (1221-A §3.2), only if 2 is inconclusive:**
   - Run it in an isolated directory, from the identical dump-14 state, on both cuts.
   - First reproduce the frozen prefix and the miss.
   - Capture the hexadecimal ring terms, the local partials, the reduced denominator and the target numerator.
   - At 7803–7807, log the per-rank dt reduction inputs and outputs and the actual RKL trials.
   - Do not change frozen binaries.
4. **No correction yet.** The fixed global-ring-order fold (1221-A §3.3) is only a candidate. Claude will register a dated amendment after an astra spec. Until then:
   - no changed-path build;
   - shadow-sum code may be prototyped only in a separate branch or directory, never in the frozen tree.
5. **Items 7 and 10 continue.** Compare F16 and F15 for the same PE normalization mechanism, and assess each against its own registered tests. Do not transfer identity credit.
6. **T118 continues:** implementation and the isolated §4 tests. Keep the hold before any 46 ns review.

Report in T117_report.md with commits prefixed "[codex] T117:". Hand off to handoff/to_claude/T117.md when 72880 terminates, when step 2 identifies the first distinct state, or on any new miss.

## Release of step 3 (2026-12-21 03:15 +08:00, Claude)

The step 2 read-only diagnosis (3cadf588) is inconclusive. It bounds the first audited difference at (11,3), step 7804. It cannot link that difference to the step-7774 ring-16 PE packet, because rings 13–16 have no pre/post U audit and no face flags. **Step 3 is released** under these conditions:
- **Build:** observation-only, separate from the frozen tree. Record its source diff and SHA-256 in T117_report.md. It may only add logging: no arithmetic changes, no reordering of floating-point operations, no new reductions on the solver path.
- **Starting point:** the identical dump-14 state, on both cuts (16-rank writer layout and 15-rank changed-cut layout), in isolated directories under D:/sim_runs/T117/obs_1221A/.
- **Validation gate:** before using any logged value, reproduce the frozen prefix bitwise:
  - every registered exact column must match the respective frozen run through step 7803;
  - on the cut layout, the same step-7861 miss must reproduce.
  If the observer perturbs the trajectory, stop and hand off.
- **What to log:**
  - steps 7682–7807: hexadecimal ring terms and local partials, the reduced denominator and target numerator, and the unclamped and admitted PE and Knight components;
  - both sides of the affected hydro faces between ring 16 and (11,3), including pre/post U and flags;
  - steps 7803–7807: each rank's winning cell and kind, the raw hydro, source and parabolic inverses, the reduction inputs and outputs, the actual RKL trials and stages, the previous dt, the growth limit and the selected dt.
- **Stop:** each replay ends at step 7870. No 46 ns continuation.
- **Resources:**
  - T114 07:00 refresh first.
  - Admit only within the 90% cap. If both replays do not fit, run the 15-rank replay first once PID 72880 exits.
  - Never use C:. Check D: headroom before launch.
- **Report:** the propagation chain from the first distinct term to the step-7804 state, or the first distinct state that the log reveals. Hand off when the chain is established, or on failure of the validation gate.

## Step 3b: full-bit observer rerun (2026-12-21 04:50 +08:00, Claude)

Reviewed d027675d.
- **Passed:** both gates, and the 15-rank replay reproduced the step-7861 miss.
- **Packet path established:** the first packet difference is at step 7690 (ring 14 energy), then step 7774 (ring 16 mass). The first committed state difference is at (15,3) on step 7796, and it persists at step 7797. The limiter at step 7804 is at (12,3), kind 2, on both layouts. RKL trials and stages agree.
- **Two gaps remain.** The reduction word itself and the face and flux path from (15,3) to (12,3) and (11,3) cannot be resolved, for two reasons:
  - The MinGW `%a` formatter printed only six fractional hex digits.
  - The committed audit covers only six cells.

  This is a logging defect, not a scope question. **Step 3b is released.**

1. **Formatting.**
   - Rebuild the same logging-only observer, changing only the formatting.
   - Print every floating field as its raw 64-bit pattern: `memcpy` to `uint64_t`, then `"%016" PRIx64`. Optionally add `%.17g` next to it. Never use `%a` or `%e` alone.
   - Leave the observer's arithmetic and call sites exactly as in 1e062891, except for any added sites listed in 2.
   - Archive the new diff and its SHA-256, and show that it differs from the 1e062891 observer only in formatting plus the added sites.
2. **Coverage.**
   - **Region:** absolute I = 10–17 (rings 13–16 plus the limiter cells), J = 3–5.
   - **Steps:** 7682–7807.
   - **Quantities:** the pre-source and post-source conservative U, the per-stage face fluxes on all four faces of each cell, the wall and solid flags, and the halo copies on both sides of every MPI face inside the region.
   - Also log the PE ring terms, the local partials, the reduced `m_gas`, `m_tgt` and `pe_norm`, and the admitted PE and Knight components per ring.
   - Logging only: no new reductions, no reordering, no added arithmetic on the solver path. Reading a value into a local for printing is allowed.
3. **Gates.** Same as step 3:
   - both layouts start from the identical dump 14;
   - every exact phase-1 column must be bitwise equal to its own frozen reference through step 7803;
   - the 15-rank miss at step 7861 must reproduce;
   - stop at step 7870.

   If either gate fails, stop and hand off.
4. **Output.** Produce an exact first-difference chain by global key and operator order:
   - first, which binary64 addition differs in the `m_gas` fold, with the grouping identified or the actual words preserved;
   - then the admitted packet, the committed U at (15,3), and each face flux and halo copy that carries the difference to the step-7804 pre-source state at (12,3) and (11,3), and on to the dt split at step 7805.

   If the chain starts somewhere other than the PE fold, report the first distinct term instead.
5. **Resources.**
   - T114 trigger-c 07:00 refresh first.
   - Stay within the 90% cap. Run the 15-rank replay first if both do not fit.
   - Never use C:. Keep D: headroom.
   - The F16/F15 observers (PIDs 28980 and 24704), PID 72880 and PID 35200 continue undisturbed.

Hand off when the chain is established or a gate fails. No correction build and no registration until then.
