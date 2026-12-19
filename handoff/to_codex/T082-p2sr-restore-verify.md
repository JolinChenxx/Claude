# T082 — restore the it15 archive and verify the trial inputs (owner: codex) — status: ready, URGENT

astra 1211-L blocker: the first `p2sr_merit.py` run (seed scoring) rewrote `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15\surface_transmission.npz` with rounded coordinates. Trials built afterwards may have used the altered archive. The script is now read-only (ws).

1. **Preserve.** Copy the current it15 `surface_transmission.npz` to `surface_transmission.after_merit_1211.npz`. Do not delete it.
2. **Regenerate** it15 `surface_transmission.npz` from the raw `surftrans_*.txt` with the **v1x9 (91561f30) merger** (`lipsim.batch.merge_surftrans` from that checkout), exactly as the T078 driver does. Report the SHA256 of all three files: the original if any backup exists, the after-merit copy, and the regenerated file.
3. **Blend check** every trial input against the regenerated archive, using ws HEAD:
   ```
   python scripts/p2sr_blend_check.py <it15 dir> <trial>/source/target_source.npz <alpha> --archive <it15>/surface_transmission.npz
   ```
   - α = 0.25: T078 r3 it16;
   - α = 0.5: T081_a050;
   - α = 0.125: T081_a0125, if it has been built.

   - **PASS** → keep running.
   - **FAIL** → stop that trial, keep its data, rebuild its source from the regenerated archive with the same command, verify PASS, and relaunch in a fresh directory (e.g. `T081_a050_r2`).
4. **Re-score the seed** with ws HEAD:
   ```
   python scripts/p2sr_merit.py <it15 dir> --json results/T081/seed_it15.json
   ```
   It now needs `pluto.ini`, `budget.csv` and convergence_check.json in the run dir. If `check_run` fails because the budget.csv first column is not time in ns or similar, report the header; do not work around it.
5. Push `results/T081/blend_check.md`, the seed JSON, and a handoff.

T075 untouched.
