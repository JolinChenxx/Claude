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

## Addendum 2026-12-20 10:45 +08:00 (after astra 1220-A, results/S-v1a_gates/astra_1220A_review.md)

The 800 ns campaign stays held for a separate clearance. Restart success does not release it automatically. T114's Dec 20 noon refresh has priority over all of the following. No threshold changes, and no changes to the frozen writer or reader in this addendum.

5. **RKL coverage to 66.** Extend the serial and 16-rank bitwise zero-RHS test through stage 66, at both Cu bounds and at one ULP below the upper bound. Keep the existing conservation and admissibility checks (1220-A §1). No X rerun.
6. **Report the traction floor.** The `Pw_floor` count goes from 233070 to 317768. List it in T117_report.md as a moving-face traction floor, and do not describe it as zero.
7. **Zero-start moving balances (PREREG H line 1668 scope).** Run continuous zero-start F16 (16×1) and shifted F15 (15×1) observation runs to 46 ns, with the five-component balance and frozen-parent identity. Use the existing observation-only derivative and replay off. Keep the dump-17 passes as restart evidence (1220-A §2).
8. **Per-ring receipt audit** on the existing sealed 46 ns stream. Match each independently reconstructed packet to the committed receipt by ring, overlap, destination and component, including exact zeros. Keep writer openness, both clocks and the F straddle checks. Report the 37-ULP writer tail measured in 1220-A §3.1 as an open item. Do not fix it: the endpoint convention goes to a separate amendment, which Claude will register after an astra spec.
9. **After-switch and changed-cut restarts in parallel** under the 90% cap, per 1220-A §4:
   - one dispatcher, with separate directories, logs and result fragments, then one merge;
   - no duplicate launches, and no changes to running jobs;
   - enforce every registered column and terminal check, including the impulse, work and swept-volume restart limits.
10. **Reporting (1220-A §4):**
    - G-4/G-5D and E reporting: old-range residence by time and region;
    - heat and Cu flux fractions;
    - rarefaction and trace-condensation assessment;
    - the thin-versus-legacy comparison.

Hand off on the first miss, or when items 5–10 are complete.
