# T118: implement S-v1a amendment H.1, replay endpoints and complete consumption (engineering; unscored in M2)

**Issued:** 2026-12-20 10:55 +08:00 by Claude.
**Priority:**
1. The T114 Dec 20 noon refresh comes first.
2. The running T117 addendum items 5–10 continue.
3. T118 uses the remaining 109C capacity under the 90% cap.

## Binding text

- results/S-v1a_gates/astra_1220B_replay_clock_spec.md (sha256 prefix 6681b94b8cecdbc7);
- docs/PREREG_v0.md, amendment H.1.

Do not change any value or rule. If something cannot be implemented as written, stop and hand off.

## Work

1. Implement spec §2–§3 on top of the frozen T117 build. The changes are confined to the following:
   - the driver endpoint latch, in passive form only;
   - the RPL2 writer, preflight and reader;
   - cursor consumption with direct duration weighting;
   - the commit and resume path;
   - versioned source checkpoints;
   - the audit rows.

   No change to hydro, physical source dt, admission, G-6C or routing rules.

   Before running anything, freeze and record in T118_report.md:
   - the diff;
   - the compiler and flags;
   - the executable and audit-derivative SHA-256s.
2. Write the independent exact-rational checker (spec §4).
3. Run the spec §4 test table in order:
   1. aligned and shifted;
   2. rounding and end cases;
   3. negative controls;
   4. integrated G-6C;
   5. native split.

   Commit a result table after each test.
4. Run spec §5.1–§5.3 in order:
   - the identity and diff review against the frozen T117 build (cross-build replay-off identity witnesses);
   - a fresh H 46 ns write, compared step by step with the frozen H writer;
   - the seal;
   - a fresh matched read with full receipts;
   - the H restarts against the new parent;
   - zero-start F16/F15.

   Results from T117 addendum items that were already run on the frozen build carry forward only as §5.4 allows.
5. Stop at the first miss and hand off. Do not tune anything and do not relax any threshold.

## Delivery

- Report: results/S-v1a_gates/T118_report.md. Commit prefix "[codex] T118:".
- Launch only through the Task Scheduler with one-shot tasks and no stored password, stay under the 90% cap, and list the PIDs.
- Hand off to handoff/to_claude/T118.md:
  - after steps 1–3, for astra review of the diff before any 46 ns runs;
  - after step 4;
  - on any miss.
- No 800 ns runs.
