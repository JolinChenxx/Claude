# T119: implement S-v1a amendment H.2, layout-independent source sums (engineering; unscored in M2)

**Issued:** 2026-12-21 06:00 +08:00 by Claude.
**Priority:**
1. The T114 trigger-c 07:00 refresh and any M2 asset requests come first today, until 12:00.
2. Then the remaining T118 steps 1–3.
3. Then this task.

Stay under the 90% cap. Never use C:. Task Scheduler launches only, and list the PIDs.

## Binding text

- docs/PREREG_v0.md, "S-v1a amendment H.2", including its verbatim replacement clause.
- results/S-v1a_gates/astra_1221B_final.md, SHA-256 88a57edcdda2b7a3674bb80d49c192cbc09e706f38dd5abf88c5109e18b22869.
- results/S-v1a_gates/astra_1221C_review.md, §2 (sequencing).

Do not change any value. If something cannot be implemented as written, stop and hand off.

## Order of work

1. **T118 first.** Finish T118 steps 1–3 in isolation (H.1 only), stopping at the first miss. Preserve the H.1-only diff, hashes, checker and results. **Hold before T118 step 4.** Do not run any H.1-only 46 ns campaign.
2. **Shadow archive (1221-B final §1).** From the step 3b raw traces, build the offline table with an independent checker and a stepwise binary64 oracle:
   - old groupings versus the serial fold, by call and by global key;
   - normalization, cap, Knight and the combined packet replay;
   - the negative control.

   Commit the table, then stop for review if any attribution fails.
3. **H.2 diff on the T117 base (cce6d7c0 lineage).** Implement 1221-B final §2–§3:
   - plan and ownership validation;
   - Allgatherv byte assembly;
   - the RN64 increasing-key fold for PE m_gas, drop_W, both par_W channels and par_ev;
   - fail-closed checks.

   Knight stays local. Also build:
   - the **H.2-only reference** (T117 + H.2, replay off, with passive packet observation);
   - the **combined candidate** (T117 + H.1 + H.2) on the same base.

   Record all source tree hashes, binary SHA-256s, compiler and flags.
4. **Isolated tests:**
   - 1221-B final §4 items 1–3 on the combined candidate and the reference: the arithmetic oracle across layouts, late-source fixtures, and the dump-14 discrimination through step 7870 on both cuts, keeping the full-column optical check;
   - all H.1 §2–§4 isolated tests on the combined candidate.

   Stop at the first miss.
5. **Hand off** to handoff/to_claude/T119.md after step 2, after step 4, on any miss, or when a spec ambiguity blocks you. astra reviews the combined diff before **any** 46 ns work, item 9 restart or trajectory run.

## Not allowed

- No floating rank-subtotal reduction for the four sums.
- No privileged layout.
- No fitting to the historical answer.
- No forced dt.
- No tolerance change.
- No credit from earlier isolated passes.
- No 800 ns run.
- Frozen T117 binaries stay frozen. The 1220-E jobs, PIDs 72880 and 35200, and the F observers 24704 and 28980 continue undisturbed.

Report in results/S-v1a_gates/T119_report.md with commits prefixed "[codex] T119:".

## Addendum 2026-12-21 09:00 +08:00: restart boundary rule (H.2-a)

PREREG now includes "S-v1a amendment H.2 clarification H.2-a", from astra 1221-F. Build the H.2 item 9 restart checker to that rule:
- Check the seed boundary separately: exactly one parent (s,2) immediately before (s,0), no restart (s,2), and restored phase 0 against parent phase 0.
- Then compare, in original file order, phase 1 for step ≥ s and phase 2 for step > s, with incremental baselines at (s,1).
- No sorting and no dictionary intersection.
- Include the negative controls: missing (s,1), a duplicate seed, a missing or reordered analysis row, and a 1-ULP time change.
