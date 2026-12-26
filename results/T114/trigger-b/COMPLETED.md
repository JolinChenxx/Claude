# T114 trigger (b) complete

Refreshed items 2–4 from the 2026-12-20 12:00:41 UTC+8 snapshot on 109C. T114 remains open.

- The verified X/F mode C workers (WSL PIDs 6980/6982) were live at 568/314 ns on the solver clock. The F panel uses F_L13_mC because 314 ns exceeds 262 ns. [Snapshot evidence](snapshot.txt)
- Experiment-clock panels are 150/210/330/500 ns for X and 150/210 ns for F. For F at 330, 500 and 760 ns, use the labelled [F_L11_mC fallback](../fig/F_L11_mC/composite_4e2.png). The X 760 ns panel lacks an observed facet/piece pair. The X 500 ns emission frame has no axis pixels at the B80 threshold, so its B80 is unavailable. [X composite](fig/X_L13_mC/composite_4e2.png) · [F composite](fig/F_L13_mC/composite_4e2.png)
- The refresh reused the trigger-(a) scripts and T104 settings. The six-run ladder, window-gated metrics and time-weighted ledger end at observed data. [Height ladder](fig/height_vs_4e1_L11L12L13.png) · [Metrics](metrics.md) · [Ledger](ledger.md)
- Task Scheduler exited 0. Shell PID 72832, Python driver 58140, height ladder 39188, X renderer 53824, F renderer 39052. Projected host CPU at admission was 32.8% (41.94/128 logical CPUs).
- T112 crossing and exit were already recorded in docs/DECISIONS.md (84.998 ns, exit 1 at 98.499 ns). This pass performed no solver actions.
