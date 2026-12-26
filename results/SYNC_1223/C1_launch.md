# C1 launch check

Checked 2026-12-23 17:39:34 +08. The launch uses the FIX executable built from frozen source `91561f303b63a2399aac9665ebacfe71a0d03278` with the sole project-source edit `#include "lip_glue.h"` in `parabolic_update.c`.

- FIX executable SHA-256 `60969d99d1e7a25a09a363e1c4bee0716f7d885bd1839a15b722ec81219fab48`.
- OLD executable SHA-256 `658b1c0e4a693621f1eb0d71d57a9a223cd4dcf35175416f2606bbab2ab48a33`.
- Object disassembly in FIX loads the double return through `xmm0` and stores it with `movsd`; the old `cvtsi2sd %eax,%xmm0` sequence is absent at this call site. `diff` shows exactly the single requested include line.
- Build warning scan with `-Wimplicit-function-declaration -Wincompatible-pointer-types -Wint-conversion` found two warnings in the OLD all-source build: frozen `parabolic_update.c:319` had implicit `lip_T_from_prim`, and upstream `Src/HD/mappers_loc.c:203` passed `double *` to `Show(double **, int)`. FIX removes the first. The upstream Show warning remains. The original v1x9 build log is absent, so original compiler warnings are unavailable.
- The archived it15 `pluto.ini`, complete `lip_tables` directory (crater, crown, eos, optical and target source binaries), and `source` directory were byte-copied. All 10 input files match their archived SHA-256 values in `D:\sim_runs\SYNC_1223\C1\run_16x1\input_sha256.csv`. `pluto.ini` retains `tstop 800` and the `dbl 2.5 -1 single_file` cadence.
- Task Scheduler task `SYNC_1223_C1` launched Microsoft MPI with `-n 16` and PLUTO `-dec 16 1`. Run directory is `D:\sim_runs\SYNC_1223\C1\run_16x1`.
- At 17:39:34 the latest budget row was `t_ns=25.99879`. The PLUTO ranks had started at 17:37:49. The short-window rate is about 891 solver ns/hour, projecting about 52 minutes remaining to 800 ns, near 18:31:30 if sustained.
- The budget row and rank logs checked contain no NaN/Inf markers. At the requested early check the solver had already advanced past 3 ns. No archived run was modified.

The first attempted scheduled launch in the parent C1 directory omitted `-dec 16 1` and aborted at step 0 with the expected full-z-column decomposition guard. That failed attempt is preserved. The active `run_16x1` member is the corrected launch.

MPI launcher PID 73828. Solver rank PIDs at this check: 10968, 13704, 17616, 19460, 22136, 23024, 31532, 63380, 65456, 69588, 72676, 72976, 75288, 77596, 78128, 79092.

C1 finished at 800 ns at 19:58:34 UTC+8, averaging 341 solver ns/h. Its executable embeds GCC: (Rev7, Built by MSYS2 project) 16.2.0 and imports api-ms-win-crt-* (UCRT). The archived it15 build records TDM GCC 5.1.0 in .rdata$zzz and imports msvcrt.dll. C1 against it15 therefore includes the compiler and C runtime difference alongside the conduction include.
