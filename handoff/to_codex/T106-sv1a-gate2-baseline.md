# T106: S-v1a gate 2.1 disabled-path regression, plus a 109C load snapshot (owner: codex) — status: runninstarted: 2026-12-17 19:18 +08:00
g
The user wants 109C fully used (bvrop8c is being retired). The rules are in docs/PREREG_v0.md "S-v1a amendment B" (gate 2) and astra 1217-D in docs/astra_reviews.md. **Do not touch** X_L13, F_L13, X_L13_mC or F_L13_mC (T103).

1. **Load snapshot first.** Record in results/S-v1a_gates/T106_report.md the current CPU use on Windows and in WSL (cores busy out of 76, and out of 64 in WSL), with the running jobs.
2. **Two PLUTO builds** of the it15 configuration (results/T078/it15_setup: definitions.h, pluto.ini, lip_tables), built the same way as the T078 r3 it15 production build (PVTE + TC/RKL, MPI). Use scripts/build_pluto.py and the production --extra-obj list, adding `wall_move.o` to --extra-obj for build B.
   - **A (baseline):** pluto/lip at commit 9b136354, before any S-v1a code.
   - **B (current):** pluto/lip at ws HEAD (892bf3a9 or later), which includes wall_move.c and the update_stage.c override.

   Record both executable sha256 values and the build_provenance.json files.
3. **Runs.** Run both builds from t = 0 with the identical it15 setup. There is **no lip_tables/wall.bin**, so B takes the disabled path. Use 16 ranks, `-dec 16 1`, and the same pluto.ini, except tstop = 20 ns and a dbl output at 20 ns. Run A and B at the same time in separate directories.
4. **Compare** the two 20 ns dbl files and the final step number / dt sequence (from pluto.log). The gate requires them to be **bitwise identical**; report "identical" or the first differing variable, index and value.
   - If they are identical, repeat once with `-dec 8 1` (A against B at the same decomposition).
5. **Report.** Push results/S-v1a_gates/T106_report.md (load snapshot, builds, hashes, comparisons, wall times) and write handoff/to_claude/T106.md.
