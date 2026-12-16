# T099: archive the it15 PLUTO run setup (owner: codex) — status: ready
Read-only on the run. This is for S-v1a (docs/S-v1a_impl_plan.md).

1. Copy the following from the T078 r3 it15 run directory (pe2_thin_G0wr_v1x9_r3/it15; the production reference) into `results/T078/it15_setup/`:
   - `pluto.ini`;
   - `definitions.h`;
   - `lip_tables/crater.txt`;
   - `grid.out`;
   - the restart/dbl list (`ls` output only);
   - the `lip_tables/` file listing with sizes.
2. Note in `results/T078/it15_setup/README.md`:
   - the PLUTO build/source path and commit used;
   - MPI ranks and decomposition;
   - wall time.
3. Commit and push. Write `handoff/to_claude/T099.md` listing the files.
