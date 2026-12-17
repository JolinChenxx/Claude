# T108: S-v1a source-replay verification, plus MPI static/restart checks (owner: codex) — status: runninstarted: 2026-12-17 22:06:32 +08:00
g
Build from ws HEAD (the commit with "source replay"), using the T106/T107 recipe: Windows MPI PVTE+TC/RKL, wall_move.o in --extra-obj. **Do not touch** T103 or the T107 dry runs, and run alongside them. Engineering verification, not scored.

1. **Replay verification on it15**, no wall.bin, 16 ranks, `-dec 16 1`, archived it15 setup, tstop 40 ns, dbl at 40 ns.
   - **ctrlW:** env `LIP_REPLAY=write`. It writes replay_<rank>.bin in its run dir.
   - **rplR:** env `LIP_REPLAY=read`, `LIP_REPLAY_DIR=<ctrlW run dir>`. Start it after ctrlW has finished.
   - **base:** no env, the reference.

   Report:
   - (a) base against ctrlW at 40 ns: bitwise? (writing must not change the solution);
   - (b) rplR against ctrlW: max |Δ|/max|field| per variable, and the final budget.csv rows (mass_src, energy_src) of both;
   - (c) sizes of the replay files, and wall times.
2. **Piston MPI static and restart checks** (pluto/tests/piston; ideal gas; MPI build; PLUTO writes no .tab under MPI, so compare dbl as in T107). Use **32 radial cells**: edit the X1-grid line of pluto.ini.in from NR to 32, and pass `--nr 32` to make_table.py.
   - **Static thick wall:** env `STATIC_WALL=1 STATIC_VZ=-0.2`, tstop 0.01. Tables:
     - (i) no wall.bin (legacy);
     - (ii) wall.bin from the static mask. Write it by adapting make_table.py: constant mask z < 0, or 0.30 ≤ z < 0.3075 with r < 0.02; w = 0.

     Run (i) and (ii) serial, at 2 × 1 and at 16 × 1. Report max normalised gas-cell differences: (ii) against (i) at each decomposition, and (ii) across decompositions.
   - **Moving piston:** advance w = +0.2, nz 500, serial against 16 × 1. Report max normalised differences, and the last wall_epochs.log row of each.
   - **Restart at 16 × 1:** dbl every 0.004 and tstop 0.1. Restart from dbl #1 to #6 (copy the uninterrupted wall_epochs.log back in before each restart), and compare each restarted run's last wall_epochs.log row and final dbl with the uninterrupted run.
3. **Report.** Push results/S-v1a_gates/T108_report.md and small logs to results/S-v1a_gates/T108/. Write handoff/to_claude/T108.md.
