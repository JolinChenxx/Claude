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
