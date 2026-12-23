# 109C workstation inventory

Audit started 2026-12-23 (Asia/Shanghai). Repository branch `ws`. This is a read-only runtime and artifact inventory. Solver launches/stops/deletions were not performed.

## 1. Solver runtime status — first-publish section

Process snapshot and Task Scheduler state were checked on 2026-12-23. No `pluto.exe`, `mpiexec.exe` for PlasmaPlume, or process command line containing the PlasmaPlume solver was present. The explicitly requested historical PIDs 1202, 6982 and 21368 were absent. No other running PlasmaPlume solver was found. PID 67632 is an LAMMPS/Cu MD process (`D:\sim_work_md\...\lmp.exe`), not a PlasmaPlume solver, and was left untouched.

| Run / identity | PID at last report | Current state | Solver time, rate, ETA | Evidence and limits |
|---|---:|---|---|---|
| F_L13, mode A | 1202 | Not running in current process snapshot. Terminal outcome unverified. | No current rate or ETA. | PID absent. No matching job metadata/exit record found by the PID scan under `D:\sim_runs`. |
| F_L13_mC | 6982 | Not running in current process snapshot. Terminal outcome unverified. | No current rate or ETA. | PID absent. No matching job metadata/exit record found by the PID scan under `D:\sim_runs`. |
| T123 A1b reference diagnostic | 21368 | Finished. Rank logs end with `Done`; solver log timestamp 2026-12-22 23:52:23. | Export watcher records complete solver frame 788 ns. No current ETA. Approximate whole-run mean from reported start 2026-12-22 17:17 to logged completion is about 117 solver ns/hour, using the 27.5 ns restart point and 800 ns target. | `D:\sim_runs\T123\A1b_reference\pluto.0.log` through `pluto.15.log`; `D:\sim_tools\T123\export_watch.log`. The final solver time is inferred from completion logs plus the requested 788 ns export and 800 ns target, as a separate final budget row was not confirmed. |
| T123 A2b provisional | 3208 | Finished. Rank-0 log ends with `Done` at 2026-12-22 18:22:20. | Completed target 800 ns per prior run record and export set. No current ETA. | `D:\sim_runs\T123\A2b_provisional\pluto.0.log`; five-frame export records in `D:\sim_tools\T123\export_watch.log`. Current process absent. |
| T120 it0, it1 a050, it2 a025/a050 | Run PIDs not retained in the inspected summary | Finished in monitor inventory, each at solver time 800 ns. | Terminal. | `scripts/win/monitor.py` reported each corresponding `D:\sim_runs\T120\...` budget at 800 ns on this audit pass. |
| Other PlasmaPlume processes | — | None found in the process snapshot. | — | CIM process query matched `pluto.exe`, MPI launchers and PlasmaPlume command lines. |

Task Scheduler entries `PlasmaPlume-T123-A1b` and `PlasmaPlume-T123-A2b` were `Ready` at inspection, with last task result 0 and last run time 2026-12-22 17:17:17. These task wrapper results were not used alone to determine solver completion. A1b completion is supported by rank logs, while A2b completion is supported by its solver log and completed exports.

Sections 2–5 remain to be added in a later update to this same inventory.
