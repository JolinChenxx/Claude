# E1 workstation build and smoke

Checked 2026-12-24 05:00 UTC+8. No E1 60 ns or 800 ns member was started.

## Build identity

- Deploy source: `98099384d3031f1ad5b525ea1b2692c9318e3ee8`, clean source at `D:\sim_tools\E1_src`.
- Compiler: TDM GCC 5.1.0, executable SHA-256 `9f2de2efbadbea1f2a17e140e7c5c1dd8c97438b72c8042e62ee2c2592a85d24`.
- MS-MPI import library SHA-256 `35c2fcca5ae7eba2351517532738543445206f70f381ddde5c7100c477442153`.
- Build output: `D:\sim_tools\E1_build\mpi`. Production build return code 0, test hooks disabled, `lip_T_from_prim` classified as double. `objdump` shows the `ParabolicRHS` result consumed from `xmm0`.
- Executable SHA-256 `051e2c752c9eaae1f7f68c733d338c038af66f1e6881dd1d1a44e092d01fe263`.
- `parabolic_update.o` SHA-256 `70540eb9fc5425bd97d39a96af26e4085ae8bb049de1940acf69621650a5e6f6`.
- Build provenance SHA-256 `21005b3d7259af345b4877b2c261324579c3ff2cd50b86a891d99f3821742cec`.

## Tests and smoke

- Branch tests excluding the longer E1-off test: 211 passed, 24 skipped, one failed. `tests/test_e1_server.py::test_refusals[R1 client]` received Windows `WinError 10054` for a malformed/refused client. This failure is recorded as observed.
- E1-off tests, rerun with MinGit on `PATH` and temporary files redirected to D:, passed 3 tests in 376.49 seconds.
- The 16-rank E1a smoke at `D:\sim_runs\E1\smoke_23` completed at 23 ns with 460/460 intervals, solver exit 0, server exit 0, all ranks finished, orderly valid-client close, and identical complete request/reply journals. The independent scorer reports the expected registered-end-time failure for this 23 ns smoke. Other gated smoke checks passed.
- There is no same-input serial 23 ns E1 run in the E1 output directory, so a direct serial-versus-16-rank smoke comparison is not established here. Rank-equivalence test coverage is included in the branch test suite.

## Current control and capacity

- The E1-off 60 ns control was already launched once as Task Scheduler task `SYNC_S1` at 2026-12-24 04:56:42 UTC+8 in `D:\sim_runs\E1\off_60`. Its manifest identifies the E1 executable and archived inputs. At 05:00:27 it had reached 24.49978 ns. It remains running and will be compared against the corrected G3 60 ns budget after completion.
- At the same 05:00:27 check, S4 was running at 54.99949 ns. C1W_lo and C1W_hi had both reached 800 ns and their tasks were Ready. Whole-machine CPU utilization sampled through the Windows performance counter was 32%. The 23 ns E1 smoke was already complete, so no additional smoke launch was needed.

## e1-records preflight

Checked 2026-12-24 06:47 UTC+8. Fetched and inspected commit `457c75cc3b592ef09e9be0382cbf2ba2a992fe70`, based on deploy `98099384d3031f1ad5b525ea1b2692c9318e3ee8`. The changed paths are the E1 docs, retained-energy script, target/server Python modules and their tests. `git diff 98099384..457c75cc -- pluto/` is empty. The existing production executable remains SHA-256 `051e2c752c9eaae1f7f68c733d338c038af66f1e6881dd1d1a44e092d01fe263`.

With `D:\sim_tools\envs\lipsim` and its `Library\bin` on `PATH`, the new Windows target/server suite completed **105 passed, 1 skipped** in 814.95 s. An initial attempt without the environment DLL directories terminated in NumPy's `solve`; no source or test files were changed for that attempt.

The E1-off control's 60 ns budget matches `G3_050_TDM51`'s 60 ns budget byte for byte (122 rows including the header). This is the requested corrected-G3 check.

The existing serial and 16-rank 23 ns smokes are not byte-identical. Both have 49 budget rows and matching headers. Only `E_wall_unplaced` and `E_rad_limited` differ numerically. Their maximum absolute differences are `1.1772e-26 J` and `1.5541e-96 J`, respectively. `e1_target.csv` has 460 rows in each. Only `residual_over_L` and `C_kg` differ, by at most `3.8342e-17` and `1.0001e-32 kg`. The binary `e1_receipts.bin`, `e1_served.bin`, `e1_journal.bin`, `e1_rows.bin` and `e1_states.bin` have matching byte counts but differing hashes across one-rank and 16-rank runs. This comparison is recorded as roundoff-level numerical agreement with non-bitwise receipts.

A new-target 16-rank E1a 23 ns smoke was launched from the clean 457c75cc worktree under Task Scheduler as `E1_smoke_23_records` to `D:\sim_runs\E1\smoke_23_records`. It uses the unchanged production executable and archived input hashes. The smoke is still running at this checkpoint. No E1a/b/c 60 ns member has started.


## Updated preflight outcome, 2026-12-24 07:08 UTC+8

The 457c75cc Windows target/server tests completed with **105 passed, 1 skipped**. The 23 ns 16-rank smoke under `E1_smoke_23_records` is complete. Its `run/budget.csv` is byte-identical to `smoke_23/run/budget.csv` with SHA-256 `0caf7dae3840f65bdfff3954283fdcb07e05d2ba7b42050ba3c75d697084962c`. The pre-existing E1-off control also matches the corrected G3 60 ns budget byte for byte. No E1 60 ns member has started.

The serial and 16-rank 23 ns budget comparison has 49 rows including matching headers. It has two differing quantities. `E_wall_unplaced` differs in 10 cells, maximum absolute difference `1.17715561805e-26 J`, maximum relative difference `1.10930232558`. `E_rad_limited` differs in 7 cells, maximum absolute difference `1.5540595e-96 J`, maximum relative difference `1.91409670580e-4`. The relative comparison uses `abs(a-b)/max(abs(a),abs(b),1e-300)`. These numbers are preserved as the raw result of an **ad hoc** comparison. The `1e-9` threshold was not registered, and the relative ratios are dominated by terms that are zero up to roundoff. Per the 2026-12-24 decision in `docs/DECISIONS.md`, the rank comparison is accepted. The E1 60 ns members are released.

### Rank-comparison decision and scale-aware reading

The raw serial/16-rank output remains unchanged. Every other budget column is identical. `E_wall_unplaced` differs by at most `1.17715561805e-26 J` (about `1.2e-26 J`) against wall heat of about `1e-5 J`; `E_rad_limited` differs by at most `1.5540595e-96 J` (about `1.6e-96 J`). The target-side columns differ by at most `3.8342e-17` in `residual_over_L` and `1.0001e-32 kg` in `C_kg`. The prior `1e-9` comparison was ad hoc, not a registered gate. The accepted decision is recorded in `docs/DECISIONS.md`.

That 07:08 snapshot is superseded by the 08:27 queue checkpoint below. E1b, E1c and E1a have since started under the load-aware Task Scheduler queue.

## 2026-12-24 08:27 UTC+8 queue checkpoint

The ad hoc serial/16-rank ratio check is withdrawn as a gate, and the scale-aware interpretation above follows `docs/DECISIONS.md`. The Task Scheduler queue started E1b at `D:\sim_runs\E1\E1b_60`, E1c at `D:\sim_runs\E1\E1c_60`, and E1a at `D:\sim_runs\E1\E1a_60`, using the already verified `457c75cc` target code and executable SHA-256 `051e2c752c9eaae1f7f68c733d338c038af66f1e6881dd1d1a44e092d01fe263`. Solver progress at the check was 45.000, 43.499, and 44.000 ns, respectively. No NaN/Inf token was present in any current budget file.

`D:\sim_tools\E1_queue_1224.ps1` validates source, executable and build provenance before each admission and measures the whole-machine processor counter. It was tested once in `-TestOnly` mode. The first live queue attempt started E1b, then exited 1 because it treated that already-launched member as a collision while moving to E1c. The script was corrected to validate each existing run manifest and skip previously launched queue entries. The corrected script passed a second no-duplicate test, then started E1c and E1a. Both the raw queue log and first attempt are preserved at `D:\sim_runs\E1\queue_1224.log`.

The pre-existing S4 0.00625 ns member remains live at 501.488 ns. S3 has ended at 800 ns with PLUTO and server return code 0. The E1 queue is complete. A separate Task Scheduler queue is waiting for S4 to finish so it can compare the finished source-feedback arrays, run the registered W-off prefix check, then start S4W-lo, S4W-hi and S1r in priority order as CPU allows. Current total CPU samples were about 29%.
