# T114 trigger (a) complete

Published refresh of items 2–4 from the 2026-12-19 15:18:15 +08:00 workstation pass. T114 remains open.

- Snapshot cutoff on the solver clock was 461 ns for X_L13_mC and 263 ns for F_L13_mC. Both original workers were verified live; see [snapshot evidence](snapshot.txt).
- F_L13_mC replaces the F_L11_mC fallback for this refresh. The available experiment-clock panels are 150/210/330 ns for X and 150/210 ns for F. The remaining requested facets and pieces were outside the snapshot coverage.
- The six-run height ladder, coverage-gated metrics and sample-weighted ledger use the first T114 delivery's settings. The earlier T114 and T104 files are preserved.
- Task Scheduler job exited 0. Wrapper PID 36016, height ladder PID 11748, X renderer PID 43984, and F renderer PID 39584. Projected admission load was 66.89 of 128 logical CPUs (52.3%) with sequential single-threaded rendering.
- T112's crossing was previously recorded in docs/DECISIONS.md at 84.998 ns. This refresh left that worker alone.
