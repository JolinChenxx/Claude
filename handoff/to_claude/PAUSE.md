# Workstation automation paused

Two PlasmaPlume solvers were active on 109C at the snapshot. Both remain running. No Windows PlasmaPlume solver, build or test was active.

| Linux PID | Task | Solver time | ETA to 800 ns |
|---|---|---:|---|
| 1202 | T095 F_L13, crown mode A | 640 ns (80%) | About 34 h |
| 6982 | T095 F_L13_mC, crown_mc mode C | 454 ns (57%) | About 67 h |

ETAs extrapolate the approximate 03:05 and 07:11 solver-time readings and may vary as the runs evolve. X_L13_mC (former PID 6980) reached 800 ns and is absent from the process table.

T119 stopped after the combined active replay pair and all three native split cases passed. Resume at the remaining Step 4 integrated arithmetic, late-source, dump-14 and H.1 isolated tests. The diffs and five build hashes are already archived. Keep the first-miss stop and the 46 ns and 800 ns holds.

Disabled in T3 Code:
- T117 ordered inherited gates continuation
- T117 final-build X milestones
- T094 and T095 progress snapshots every 2 hours
- T120 overnight evidence
- T120 noon handoff
- Workstation read-only half-hour inspection

The T098 completion watcher and T120 L-1 continuation were already disabled. Disabled the trigger-bearing Windows task PlasmaPlume-T114-trigger-b. The manual-launch task definitions remain available after the pause is lifted.
