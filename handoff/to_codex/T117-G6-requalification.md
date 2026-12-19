# T117: S-v1a common-build requalification on the final G-6 build (engineering; unscored in M2)

**Issued:** 2026-12-19 17:00 +08:00 by Claude.
**Priority:** T114 trigger (b) at 12-20 12:00 comes first. Otherwise use all spare 109C capacity, under the 90% cap.

## Basis

astra 1219-I (results/S-v1a_gates/astra_1219I_review.md) PASSED both G-6C F trajectories. Its §4 table lists the remaining gates on the final common build. The final common build is the current pluto/lip with G-6A/B/C/C.1/C.2/D, the 1219-G/H clock rule, the 1219-F booking and audit fixes, and the Windows exclusive-create fix. Freeze it: record the source tree hash and the binary SHA-256 of the MPI and serial builds in T117_report.md before any run. Every gate below runs on those exact binaries.

## Work

1. **X on the final build.** Launch now through the Task Scheduler: X restart from dump 33 to ≥ 90 ns, 16 ranks, with `LIP_RKL_RATE_AUDIT=1` enabled. Record the frame-85 (84.5 ns) and frame-86 (85.5 ns) transitions as milestones (1219-D §3). Leave the existing T115 X (PID 58132) running as a diagnostic. It does not qualify the final build.
2. **Shared inactive face (G-6B).** Run a source-free fixture with a solid–solid face genuinely split by an MPI cut, both axial and radial. Show identical valid scratch states after the mirrors in both RK stages on both owners, and active flux and timestep identity where no such pair exists.
3. **The G-6A/B/D, G-5 and inherited G, B/E, restart and balance rows of 1219-I §4**, on the frozen binaries, in the order listed there. Rerun every check; do not cite earlier builds. Stop at the first miss and hand off.
4. **Do not launch** the 800 ns production pairs (ctrl write plus X_mC, X_pc and F_pc dry reads). They wait for a handoff and an astra clearance once items 1–3 pass.

## Delivery

- results/S-v1a_gates/T117_report.md, with commits prefixed "[codex] T117:".
- Task Scheduler launches only, and list the PIDs.
- Hand off to handoff/to_claude/T117.md on the first miss, when X passes 85.5 ns, and when items 2–3 are complete.
