# 109C workstation inventory

Audit started 2026-12-23 (Asia/Shanghai). Repository branch `ws`. This is a read-only runtime and artifact inventory. Solver launches/stops/deletions were not performed.

## 1. Solver runtime status — first-publish section

Windows process snapshot and Task Scheduler state were checked on 2026-12-23. Those queries found no Windows-hosted PlasmaPlume solver. The Linux-side WSL check was made separately in the already-running `Ubuntu-24.04` distribution. It reported boot time `2026-12-15 19:38:50 +08:00`, so this distribution has not restarted since that time. PID 67632 is an LAMMPS/Cu MD process (`D:\sim_work_md\...\lmp.exe`), not a PlasmaPlume solver, and was left untouched.

| Run / identity | PID at last report | Current state | Solver time, rate, ETA | Evidence and limits |
|---|---:|---|---|---|
| F_L13, mode A, WSL `~/runs/T095/F_L13` | 1202 (WSL) | Exited by 2026-12-22 08:47 +08:00. Last `crown.log` row is solver time 648 ns, written 08:43:22. `run.err` ends with Poisson non-convergence warnings and `/home/linuxuser/basilisk/src/grid/events.h:279: Assertion 'n < INT_MAX' failed`. The exact exit code was not found. | No current rate or ETA. Whole-run average is not reported because no wall-start/terminal record pair was retained. | `run.err` last-write time is 08:47 from the WSL directory inventory. WSL boot time predates the run and is unchanged since 2026-12-15, so distro restart does not explain its termination. |
| F_L13_mC, WSL `~/runs/T095/F_L13_mC` | 6982 (WSL) | Running at inspection. | Last complete `crown.log` row 699 ns at 2026-12-23 16:27:01 +08:00. From the T114 snapshot at 372 ns on 2026-12-21 07:00:12, the observed average is about 5.69 solver ns/hour. Linear ETA to 800 ns is about 17 h 45 min, near 2026-12-24 10:12 +08:00. | `ps` shows state `Rl`, elapsed 563,423 s and 795% CPU. ETA assumes the observed average persists. |
| X_L13_mC, WSL `~/runs/T095/X_L13_mC` | 6980 (WSL, previously reported) | PID absent. Last complete `crown.log` row is 800 ns at 2026-12-22 03:26:54 +08:00, consistent with reaching its configured endpoint. Exit code or an explicit completion marker was not found. | Terminal endpoint reached, so no ETA. | WSL boot time was 2026-12-15 19:38:50 +08:00. The full current log copy is in this directory and hash-matches the WSL source at copy time. |
| T123 A1b reference diagnostic | 21368 (Windows MPI) | Finished. Rank logs end with `Done`; solver log timestamp 2026-12-22 23:52:23. | Export watcher records complete solver frame 788 ns. Approximate whole-run mean from reported start 2026-12-22 17:17 to logged completion is about 117 solver ns/hour, using the 27.5 ns restart point and 800 ns target. | `D:\sim_runs\T123\A1b_reference\pluto.0.log` through `pluto.15.log`; `D:\sim_tools\T123\export_watch.log`. |
| T123 A2b provisional | 3208 (Windows MPI) | Finished. Rank-0 log ends with `Done` at 2026-12-22 18:22:20. | Completed target 800 ns per prior run record and export set. | `D:\sim_runs\T123\A2b_provisional\pluto.0.log`; five-frame export records in `D:\sim_tools\T123\export_watch.log`. |
| T120 it0, it1 a050, it2 a025/a050 | Run PIDs not retained in the inspected summary | Finished in monitor inventory, each at solver time 800 ns. | Terminal. | `scripts/win/monitor.py` reported each corresponding `D:\sim_runs\T120\...` budget at 800 ns on this audit pass. |
| Other PlasmaPlume processes | — | None found in the process snapshot. | — | CIM process query matched `pluto.exe`, MPI launchers and PlasmaPlume command lines. |

Task Scheduler entries `PlasmaPlume-T123-A1b` and `PlasmaPlume-T123-A2b` were `Ready` at inspection, with last task result 0 and last run time 2026-12-22 17:17:17. These task wrapper results were not used alone to determine solver completion. A1b completion is supported by rank logs, while A2b completion is supported by its solver log and completed exports.

The current full WSL `crown.log` files were copied byte-for-byte to [`X_L13_mC_crown.log`](X_L13_mC_crown.log) and [`F_L13_mC_crown.log`](F_L13_mC_crown.log). SHA-256 values match the WSL originals at copy time: X `d6710cb15db563d029cf6ebbdecb766b8d7a20588dccd1397790cc5d70adfb14`, F `89358b6cfdfbb0797e68a83ccd635ceaab877d8637100462610a88a502ceb0f9`. F was live during copying, and source/copy hashes matched.

Sections 2–5 remain to be added in a later update to this same inventory.
