# T094 corrected-source refresh (2026-12-15)

- `ws` was pulled; HEAD `468fff19` includes `eaafe4c3` and its follow-up.
- Verified `spatter/crown.c` and the copy compiled for T092 both have SHA-256 `6b654bf424a5bcd609ff69bb59cc87bd1ba531ee99a93a65bfa4c390f3a9e392`.
- The current-source T092 binary is `D:\sim_runs\T092\smoke_dc08\crown.exe` (SHA-256 `b9bd1db7e57b8f91dcfb65a2e953614d587de1dbdf93a8978a1087ccbb9764bcd`). T092 smoke gates a/b/c passed; see `results/T092/T092-smoke-rerun.md`.
- The initially running T094 jobs use a different binary at `D:\sim_runs\T092\crown_eaafe4c3.exe` (SHA-256 `29ed96443ddba2c2852bc2c877f1f727111bba0542062c4bc2817dd5efba6906`). The earlier progress entry identified its source commit as `8fee0e7c`; I did not stop or alter those runs. To ensure the requested matrix uses the verified source, I launched a separate corrected-source matrix at `D:\sim_runs\T094\corrected_eaafe4c3\<run>` using the gate-tested `smoke_dc08\crown.exe`. All eight jobs use OMP_NUM_THREADS=1 per the prior explicit Claude direction; latest logs are in `results/T094/progress.md`.
- The original X_L10 run ended at 608 ns with exit 139; its data is preserved. The corrected-source X_L10 is a separate fresh run.
- Engineering launch note: first launcher call had Git absent from PATH and the seven not-yet-started run scripts had not yet been created; those attempts exited 127 before invoking the solver. Git PATH and run scripts were corrected, and all seven were successfully relaunched. The initial corrected X_L11 job remained alive throughout. No simulation data was deleted.
