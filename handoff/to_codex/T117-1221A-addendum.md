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
