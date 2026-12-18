[2026-12-18 08:56:05 +08:00] PlasmaPlume heartbeat. T109 dryF_pc2 exited 1 at t_ns 44.99939. Live budget t_ns: ctrlW800 38.49920, dryX_mC2 52.99940, dryX_pc2 51.49901. T095 and T103 L13 crown.log X/F t_ns: 397/321 and 315/203.
48 Windows PLUTO ranks and four WSL crown workers. No imaging or benchmark workers identified. Windows CPU counter averaged 18.7% over the last three samples (11.9/64 normalized core equivalents).
Monitor exit 0. Queued one alert for the dryF_pc2 failure confirmed by queue stdout. Fetched inbox unchanged and no ready T07 card.

[2026-12-18 08:25:15 +08:00] PlasmaPlume heartbeat. T109 budget t_ns: dryF_pc2 44.49940, dryX_mC2 47.49934, dryX_pc2 45.49956. ctrlW800 held by CPU cap. T095 and T103 L13 crown.log X/F t_ns: 395/320 and 313/202.
48 PLUTO ranks and four WSL crown workers. No imaging or benchmark workers identified. Host CPU sample 91% (58.2/64 normalized core equivalents).
Monitor exit 10 flagged unchanged progress for the previously reported T109 rplR2 abort. Fetched inbox unchanged and no ready T07 card. No alert queued.

[2026-12-18 07:55:58 +08:00] PlasmaPlume heartbeat. T109 reruns, budget t_ns: dryF_pc2 39.99925, dryX_mC2 41.99978, dryX_pc2 38.49962, ctrlW800 awaiting first budget row. T095 and T103 L13 crown.log X/F t_ns: 393/319 and 311/201.
48 PLUTO ranks and four WSL crown workers. No imaging or benchmark workers identified. Earlier host CPU sample 94% (60.2/64 normalized core equivalents).
Monitor exit 10 flagged unchanged progress for the previously reported T107 dryX_mC abort. Fetched inbox unchanged and no ready T07 card. No alert queued.

[2026-12-18 07:25:45 +08:00] PlasmaPlume heartbeat. T109 rplR2 exited 1 at budget t_ns 28.99933 and one alert was queued. T109 dryF_pc2 28.99889, dryX_mC2 28.99889 and dryX_pc2 18.43418 ns are live. ctrlW800 waits on the CPU cap.
48 PLUTO ranks and four WSL crown workers. No imaging or benchmark workers found. Host load was 49.6/64 normalized core equivalents (99.2/128 from queue telemetry). Latest crown.log X/F t_ns for T095 392/318 and T103 309/200.
Fetched origin/ws. T109 handoff is already in execution and no ready card was found.

[2026-12-18 07:22:04 +08:00] T094/T098 scheduled snapshot pushed in 60f106d8. All 18 T094 final rows, timestamps and exit states matched the previous snapshot.
T095 X_L13 reached 391 ns (1303 warnings, Rsl PID 1201) and F_L13 reached 318 ns (545 warnings, Rsl PID 1202). All four L12 runs reached 800 ns with no matching processes and warning counts of 104, 0, 0 and 2 in report order.
This pass was scoped to scheduled read-only monitoring, so no task cards were started.

[2026-12-18 07:17:15 +08:00] T109 built from be0846f7, verified v2b hashes, and launched rplR2, dryF_pc2 and dryX_mC2. dryX_pc2 and ctrlW800 are queued behind the 90% CPU cap (fourth launch projected 116.8/128). Check job.ps1 status -Id T109-queue. Interim push after rplR2 and dryF_pc2 are terminal. Local report draft and collector are under D:\sim_tools\T109. T103 left alone.

[2026-12-18 07:07:44 +08:00] T103 partial snapshot pushed in 668d3341. Latest copied t(ns): X/F 390/317, mode C X/F 307.9091/198.9474. T107 terminal: X_pc 800 ns, X_mC rejection at 487.521242 ns, F_pc abort after 58.99947 ns budget. T108 base/write identical at 40 ns, read aborted at 29.0591 ns. Host sampled about 66 idle logical CPU equivalents out of 128. No new launches per request.

[2026-12-18 06:55:33 +08:00] PlasmaPlume heartbeat. T107 dryX_mC aborted (exit 1, last budget.csv t_ns 487.4965). T108 replay awaits review.
Four WSL crown workers live. Latest crown.log X/F t_ns 390/317 for T095 and 307/199 for T103. PLUTO ranks, imaging and benchmark workers 0. Host CPU 90.3% (57.8/64 normalized physical-core equivalents).
Monitor exited 0. Process and exit-file inspection confirmed the new abort and one alert was sent. Inbox unchanged and no ready card.

[2026-12-18 06:24:53 +08:00] PlasmaPlume heartbeat. T107 dryX_mC is running on 16 PLUTO ranks at budget.csv t_ns 375.9962. Four WSL L13 crown workers are live. Crown log X/F t_ns is 388/317 for T095 and 305/198 for T103.
Host CPU averaged 41.2% over three samples (26.4/64 normalized physical-core equivalents). No imaging or benchmark workers identified. T108 replay awaits review.
Monitor exit 0. Fetched inbox unchanged and no ready card. No alert queued.

[2026-12-18 05:54:51 +08:00] PlasmaPlume heartbeat. T107 dryX_mC is running on 16 PLUTO ranks at budget.csv t_ns 252.9991. Four WSL L13 crown workers are live. Crown log X/F t_ns is 387/315 for T095 and 303/196 for T103.
Host CPU averaged 21.0% across three samples (13.4/64 normalized physical-core equivalents). No imaging or benchmark workers identified. T108 replay awaits review.
Monitor exit 0. Fetched inbox unchanged, no ready card, and no alert queued.

[2026-12-18 05:25:12 +08:00] PlasmaPlume heartbeat. T107 dryX_mC is running on 16 PLUTO ranks with budget.csv t_ns 168.9835. Four WSL L13 crown workers are live, with crown.log X/F t_ns 384/315 for T095 and 301/195 for T103.
Imaging and benchmark workers 0. Two-second host CPU sample 54.8% (35.1/64 normalized physical-core equivalents). T108 replay awaits review.
Monitor exit 0. Inbox unchanged and no ready card on fetched ws. No alert queued.

[2026-12-18 05:22:11 +08:00] T094/T098 scheduled snapshot pushed in 17eb6627. All 18 T094 final rows, timestamps and exit states were unchanged.
T095 X_L13 reached 384 ns (1287 warnings, Rsl PID 1201) and F_L13 reached 314 ns (520 warnings, Rsl PID 1202). All four L12 runs reached 800 ns with no matching processes and warning counts of 104, 0, 0 and 2 in report order.
This pass was scoped to scheduled read-only monitoring, so no task cards were started.

[2026-12-18 04:54:50 +08:00] PlasmaPlume heartbeat. T107 dryX_mC is running on 16 PLUTO ranks at budget.csv t_ns 109.4945. Four T095/T103 L13 crown workers are live, with crown.log X/F t_ns at 382/313 and 299/194 respectively.
Imaging and benchmark workers 0. Three host CPU samples averaged 23.8% (15.2/64 normalized physical-core equivalents). T108 replay awaits review.
Monitor exit 0. Inbox unchanged and no ready card on fetched ws. No alert queued.

[2026-12-18 04:25:02 +08:00] PlasmaPlume heartbeat. T107 dryX_mC is running on 16 PLUTO ranks at budget.csv t_ns 91.49802. T095/T103 have four live L13 crown workers, with crown.log X/F t_ns of 380/312 and 297/192 respectively.
Imaging and benchmark workers 0. Three host CPU samples averaged 55.3% (35.4/64 normalized physical-core equivalents). T108 replay awaits review.
Monitor exit 10 for unchanged t_ns on the previously reported T107 dryX_pc completion at 800 ns. Inbox unchanged, no ready card on fetched ws, and no alert queued.

[2026-12-18 03:55:15 +08:00] PlasmaPlume heartbeat. T107 dryX_pc finished at 03:34:30 +08:00 at 800 ns. T107 dryX_mC is running with 16 PLUTO ranks (budget.csv t_ns 87.49889). Four T095/T103 L13 crown workers are live (crown.log X/F t_ns 377/310 and 294/190).
Imaging and benchmark workers 0. Host CPU sample 58% (37.1/64 normalized physical-core equivalents). T108 replay remains pending review.
Monitor exit 0. Queued one alert after confirming T107 completion in stdout. Inbox unchanged and no ready card on fetched ws.

[2026-12-18 03:24:48 +08:00] PlasmaPlume heartbeat. T107 dry runs have 32 live PLUTO ranks. T095/T103 L13 have four WSL crown workers. Imaging and benchmark workers 0. Three-sample host CPU mean 62.5% (40.0/64 normalized physical-core equivalents).
T107 budget.csv t_ns was 86.99987 for dryX_mC and 743.4904 for dryX_pc. Crown.log X/F t_ns was 375/309 for T095 and 291/189 for T103. T108 awaits review after the previously reported replay abort.
Monitor exit 0. Inbox unchanged and no ready card on fetched ws. No alert queued.

[2026-12-18 03:21:34 +08:00] T094/T098 scheduled snapshot pushed in 09ca70b3. All 18 T094 final rows, timestamps and exit states match the previous snapshot.
T095 X_L13 reached 375 ns (1265 warnings, Rsl PID 1201) and F_L13 reached 309 ns (516 warnings, Rsl PID 1202). All four L12 runs are at 800 ns with no matching processes and warning counts of 104, 0, 0 and 2 in report order.
This scheduled pass was scoped to read-only simulation monitoring.

[2026-12-18 02:55:07 +08:00] PlasmaPlume heartbeat. T107 dry runs have 32 PLUTO ranks. T095/T103 L13 have four WSL crown workers. Imaging and benchmark workers 0. Two-second host CPU sample 89.3% (57.2/64 normalized physical-core equivalents).
Latest budget.csv t_ns for T107 dryX_mC and dryX_pc were 86.99987 and 570.4977. Crown.log X/F t_ns were 373/308 for T095 and 289/187 for T103. T108 awaits review after the previously reported replay abort.
Monitor exit 0. Inbox unchanged and no ready card on fetched ws. No alert queued.

[2026-12-18 02:24:53 +08:00] PlasmaPlume heartbeat. T107 dry runs have 32 live PLUTO ranks. T095/T103 L13 have four WSL crown workers. No imaging or benchmark workers identified. Host CPU sample 31.3% (20.0/64 normalized physical-core equivalents).
Latest budget.csv t_ns for T107 dryX_mC and dryX_pc were 86.49977 and 423.9864. Crown.log X/F t_ns were 371/306 for T095 and 288/186 for T103. T108 replay awaits review after the previously reported rplR abort.
Monitor exit 0. Inbox unchanged and no ready card on origin/ws. No alert queued.

[2026-12-18 01:54:46 +08:00] PlasmaPlume heartbeat. T107 dry runs have 32 live PLUTO ranks. T095/T103 L13 have four WSL crown workers. Imaging and benchmark workers 0. Three-sample host CPU mean 33.1% (21.2/64 normalized physical-core equivalents).
Latest budget.csv t_ns for T107 dryX_mC and dryX_pc were 85.99969 and 286.99760. Latest crown.log X/F t_ns were 370/305 for T095 and 286/185 for T103. T108 replay awaits review after the previously reported rplR abort.
Monitor exit 0. Inbox unchanged and no ready card on origin/ws. No alert queued.

[2026-12-18 01:24:24 +08:00] PlasmaPlume heartbeat. T107 dry runs have 32 live PLUTO ranks. T095/T103 L13 have four WSL crown workers. Imaging and benchmark workers 0. Sampled host CPU 53% (33.9/64 physical-core equivalents).
Latest t_ns from budget.csv for T107 dryX_mC and dryX_pc were 85.49912 and 186.49520. Crown.log X/F t_ns for T095 and T103 were 368/305 and 284/184. T108 replay awaits review after the previously reported rplR abort.
Monitor exit 0. Inbox unchanged and no ready card on origin/ws. No alert queued.

[2026-12-18 01:22:02 +08:00] T094/T098 scheduled snapshot pushed in f179fa15. All 18 T094 final rows, timestamps and exit states match the previous snapshot.
T095 X_L13 reached 368 ns (1249 warnings, Rsl PID 1201) and F_L13 reached 305 ns (508 warnings, Rsl PID 1202). The four L12 runs are at 800 ns with no matching processes and warning counts of 104, 0, 0 and 2 in report order.
This scheduled pass was scoped to read-only simulation monitoring.

[2026-12-18 00:54:36 +08:00] PlasmaPlume heartbeat. T107 dryX_mC and dryX_pc have 32 live PLUTO ranks. T095/T103 L13 have four WSL crown workers. Imaging and benchmark workers 0. Sampled host CPU 64% (41.0/64 normalized physical-core equivalents).
Latest budget.csv t_ns. T107 dryX_mC 83.99884 (unchanged since the prior heartbeat), dryX_pc 110.49700. T095/T103 crown.log X/F 367/304 and 282/183. T108 replay awaits review after the previously reported rplR abort.
Monitor exit 0. Inbox unchanged and no ready card on origin/ws. No alert queued.

[2026-12-18 00:24:32 +08:00] PlasmaPlume heartbeat. T107 dryX_mC and dryX_pc running with 32 PLUTO ranks. T095/T103 L13 have four WSL crown workers. No imaging or benchmark workers observed. Sampled host CPU 36.0% (23.0/64 normalized physical-core equivalents).
Latest t_ns. T107 dryX_mC 83.99884, dryX_pc 85.49900. T095/T103 crown.log X/F 365/303 and 279/181. T108 replay awaits review after the previously reported rplR abort (base and ctrlW 40.00000, rplR 28.99933).
Monitor exit 0, no new events. Inbox unchanged and no ready card found. No alert queued.

[2026-12-17 23:54:46 +08:00] PlasmaPlume heartbeat. T107 dryX_mC and dryX_pc running with 32 PLUTO ranks. T095/T103 L13 have four WSL crown workers. No imaging or benchmark workers observed. Sampled host CPU 39% (25.0/64 normalized physical-core equivalents).
Latest budget.csv t_ns. T107 dryX_mC 79.49952, dryX_pc 75.99915. T108 replay awaits review after the previously reported rplR MPI abort (base and ctrlW 40.00000, rplR 28.99933). Crown.log t_ns (X/F). T095 364/302, T103 278/180.
Monitor exit 10 for unchanged budgets of previously completed or aborted runs. Inbox unchanged and no ready workstation card. No alert queued.

[2026-12-17 23:24:35 +08:00] PlasmaPlume heartbeat. T107 moving-wall dry runs have 32 live PLUTO ranks. T095/T103 L13 have four WSL crown workers. Imaging and benchmark workers 0. Sampled host CPU 61% (39.0/64 normalized physical-core equivalents).
Latest budget.csv t_ns. T107 dryX_mC 72.99877, dryX_pc 69.49960. T108 base and ctrlW 40.00000, rplR 28.99933. Crown.log X/F t_ns. T095 362/302, T103 275/179.
Monitor exit 10. T108 replay wrapper exited 0, but rplR aborted in MPI on rank 1 with code 1. Sent one queue-mode alert. Inbox unchanged and no ready workstation card found.

[2026-12-17 23:22:16 +08:00] T094/T098 scheduled progress pushed in 1a966523. All 18 T094 final rows, timestamps and exit states match the previous snapshot.
T095 X_L13 reached 362 ns (1222 warnings, Rsl PID 1201) and F_L13 reached 302 ns (471 warnings, Rsl PID 1202). The four L12 runs remain at 800 ns, with no matching processes and warning counts of 104, 0, 0 and 2 in report order.
This scheduled pass was scoped to read-only simulation monitoring.

[2026-12-17 22:55:18 +08:00] PlasmaPlume heartbeat. T107 has two active moving-wall dry runs and dryF_pc aborted with exit 1. T108 replay is active. Sampled 64 live PLUTO ranks and four T095/T103 WSL crown workers, with zero imaging or benchmark workers. Host CPU 97.2% (62.2/64 normalized physical-core equivalents).
Latest budget.csv t_ns. T107 dryX_mC 64.99949, dryX_pc 63.99926, dryF_pc 58.99947. T108 base 40.00000, ctrlW 40.00000, rplR 20.99560. Latest sampled crown.log X/F t_ns. T095 361/301, T103 273/177.
Monitor exit 0. The nested T107 dryF_pc exit marker and stdout confirmed the abort at 22:53:32 +08:00. Sent one queue-mode alert. Inbox unchanged and no ready workstation card found.

[2026-12-17 22:24:50 +08:00] PlasmaPlume heartbeat. T107 moving-wall dry runs and T108 replay base/control running, with 80 live PLUTO ranks total. T095/T103 L13 have four WSL crown workers. Imaging and benchmark workers 0. Host CPU averaged 96.9% (62.0/64 normalized physical-core equivalents).
Latest t_ns from budget.csv. T107 dryX_mC 59.49914, dryX_pc 60.99899, dryF_pc 57.49971. T108 base 30.49822, ctrlW 30.99836, rplR queued. Latest L13 crown.log t_ns (X/F). T095 359/301, T103 272/176.
Monitor exit 10 for T108 piston completion, already published in 4502abdb. Inbox has no new unacknowledged handoff. No ready T07 card and no alert queued.

[2026-12-17 22:15:36 +08:00] T108 piston checks and six restarts published in 4502abdb. Replay job continues: base 2.699928e+001 ns, ctrlW 2.699928e+001 ns, rplR queued. Check job.ps1 status -Id T108-replay on the next pass, then finish the report and handoff. Pass assigned to T108. Existing T103/T107 jobs left alone.

[2026-12-17 21:54:40 +08:00] PlasmaPlume heartbeat. T107 moving-wall dry runs have 48 live PLUTO ranks and T095/T103 L13 have four live WSL crown workers. Imaging and benchmark workers 0. Host CPU averaged 71.8%, or 45.9/64 normalized physical-core equivalents.
Latest t_ns from T107 budget.csv: dryX_mC 55.99909, dryX_pc 56.49965, dryF_pc 54.49896. L13 crown.log X/F: T095 358/300, T103 271/175.
No new actionable event identified. Inbox unchanged and no ready T07 card. No alert queued. Monitor ran, but its exit-code line was lost in output truncation.
