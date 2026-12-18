2026-12-18 12:55:57 +08:00] T109 diagnostics. Active budget t_ns ctrlW800 120.9884, dryX_pc2 160.4938. WSL crown X/F 416/330 ns and mode C 332/211 ns.
32 PLUTO ranks, four WSL crown workers, zero imaging or benchmark workers observed. Host CPU averaged 43.5% over three samples (27.8/64 normalized core equivalents).
Monitor exit 10. Both probe wrappers and the rplR3 retry wrapper disappeared without terminal records. Sent one alert. No new handoff or ready T07 card.

[2026-12-18 13:24:01 +08:00] T094/T098 scheduled snapshot pushed in f9939fb8. All 18 T094 final rows, timestamps and exit states match the previous snapshot.
T095 X_L13 reached 417 ns (1352 warnings, Rsl PID 1201) and F_L13 reached 331 ns (581 warnings, Rsl PID 1202). All four L12 runs reached 800 ns with no matching processes and warning counts of 104, 0, 0 and 2 in report order.
This scheduled pass covered read-only monitoring of T094 and T095, so no task cards were started.

[2026-12-18 12:26:00 +08:00] T109 diagnostics active. Latest budget t_ns ctrlW800 9.449688e+001, dryX_pc2 1.079987e+002, rplR3 26.49969 (retry queued). The two NaN probes have no budget rows yet. WSL crown X/F t_ns 413/329 and mode C 330/210.
64 PLUTO ranks and four WSL crown workers. No imaging or benchmark workers observed. Host CPU averaged 31.5% across three samples (20.2/64 normalized core equivalents).
Monitor exit 10 flagged the known dryX_mC2 lack of progress. No new actionable alert, unacknowledged handoff or ready T07 card.

[2026-12-18 12:25:13 +08:00] T109 diagnostic-only build SHA 8fe20ae1978d7d69d574bb0df750998c81b9759bb7533ab672f5a0e42556569d. Probe restart wrappers T109-probe_dryX_mC2 (dump 33) and T109-probe_dryF_pc2 (dump 17) active. Earlier direct rplR3 and X restart disappeared without terminal records. T109-rplR3-retry queued under 90% cap and preserves earlier artifacts. Collectors in D:\sim_tools\T109; mask and existing-DBL comparisons prepared locally. Other simulations left alone.

[2026-12-18 12:19:02 +08:00] T109 original NaN diagnostics handed off in 9a62bc7c. Direct 16-rank launches: rplR3 PID 74684 at 24.999 ns budget, nan_dryX_mC2 PID 65084 at 82.784 ns solver log. nan_dryF_pc2 reproduced rank 4/5 NaNs at 45.132729 ns, MPI abort code 1; its three NPZs and excerpts are staged on disk for final publication after the other two jobs end. Collectors in D:\sim_tools\T109. Other simulations left alone.

[2026-12-18 12:14:29 +08:00] T109: handed off two dry-run aborts. dryX_pc2 at 96.3532 ns (wall epoch), ctrlW800 at 90.99906 ns (budget). rplR3 queue wrapper died before launch; rplR3 has next launch priority and this was a status-only pass. T103 X/F 412/328 ns, mode C 328.9000/209.9474 ns. Host about 58.5/128 busy logical CPUs.

[2026-12-18 11:55:45 +08:00] T109 runs ctrlW800 and dryX_pc2 advancing at budget t_ns 84.99978 and 85.49835. dryX_mC2 aborted near 84.10 ns (exit 1, last budget 83.99891). WSL crown.log X/F t_ns T095 411/328 and T103 327/209.
32 PLUTO ranks and four WSL crown workers. No imaging or benchmark workers observed. Host CPU sample 67% (42.9/64 normalized core equivalents).
Monitor exit 0. Sent one crash alert to the main thread. No new handoff or ready card.

[2026-12-18 11:25:34 +08:00] PlasmaPlume heartbeat. T109 running. Latest budget.csv t_ns ctrlW800 78.99964, dryX_mC2 83.49841, dryX_pc2 76.99942. WSL L13 crown.log X/F t_ns T095 408/326, T103 325/208.
48 PLUTO ranks and four WSL crown workers. No imaging or benchmark workers identified. Host CPU sample 78% (49.9/64 normalized core equivalents).
Monitor exit 0. No new actionable event or unacknowledged handoff. No ready T07 card.

[2026-12-18 11:22:38 +08:00] T094/T098 scheduled snapshot pushed in 43be8b0c. All 18 T094 final rows, timestamps and exit states match the previous snapshot.
T095 X_L13 reached 408 ns (1338 warnings, Rsl PID 1201) and F_L13 reached 326 ns (567 warnings, Rsl PID 1202). The four L12 runs were at 800 ns with no matching processes and warning counts of 104, 0, 0 and 2 in report order.
This scheduled pass covered read-only monitoring of T094 and T095, so no task cards were started.

[2026-12-18 10:55:39 +08:00] PlasmaPlume heartbeat. T109 running, budget.csv t_ns ctrlW800 72.99913, dryX_mC2 77.99968, dryX_pc2 71.99956. WSL L13 crown.log X/F t_ns T095 406/325, T103 322/207.
48 PLUTO ranks and four WSL crown workers. No identifiable imaging or benchmark workers. Host CPU averaged 82.2% over three samples (52.6/64 normalized core equivalents).
Monitor exit 0. No new actionable events or unacknowledged handoffs. No ready T07 card.

[2026-12-18 10:25:27 +08:00] PlasmaPlume heartbeat. T109 running, budget.csv t_ns ctrlW800 64.49900, dryX_mC2 72.99937, dryX_pc2 66.49917. WSL L13 crown.log X/F t_ns T095 403/324, T103 320/206.
48 PLUTO ranks and four WSL crown workers. No identifiable imaging or benchmark workers. Host CPU averaged 60.2% over three samples (38.5/64 normalized core equivalents).
Monitor exit 0. No new actionable events or unacknowledged handoffs. No ready T07 card.

[2026-12-18 09:55:35 +08:00] PlasmaPlume heartbeat. T109 running, budget.csv t_ns ctrlW800 56.99909, dryX_mC2 63.99919, dryX_pc2 61.99953. WSL L13 crown.log X/F t_ns T095 401/323, T103 318/205.
48 PLUTO ranks and four WSL crown workers. No identifiable imaging or benchmark workers. Host CPU averaged 74.0% over three samples (47.3/64 normalized core equivalents).
Monitor exit 0. No new actionable events or unacknowledged handoffs. No ready T07 card.

[2026-12-18 09:25:32 +08:00] PlasmaPlume heartbeat. T109 runs active; budget.csv t_ns: ctrlW800 48.49927, dryX_mC2 57.49929, dryX_pc2 56.99939. WSL crown.log X/F t_ns: T095 399/322, T103 316/204.
48 PLUTO ranks and four WSL crown workers. No imaging or benchmark workers found. Host CPU 61% (39.0/64 normalized core equivalents).
Monitor exit 10. Sent one alert for the rplR3 wrapper disappearing before launch. T109 handoff already in execution. No ready T07 card.

[2026-12-18 09:22:38 +08:00] T094/T098 scheduled snapshot pushed in 60f96eb7. All 18 T094 final rows, timestamps and exit states match the previous snapshot.
T095 X_L13 reached 399 ns (1323 warnings, Rsl PID 1201) and F_L13 reached 322 ns (555 warnings, Rsl PID 1202). All four L12 runs reached 800 ns with no matching processes and warning counts of 104, 0, 0 and 2 in report order.
This pass covered scheduled read-only monitoring. No task cards were started.

[2026-12-18 09:08:30 +08:00] T109 addendum: rplR3-only build 58d23a71 SHA-256 c144c5802abd3aed2643979f33d9a39142792494060918413bab879d61d1aa5c. Wrapper T109-rplR3 waits for CPU headroom, then runs 16 ranks to 40 ns using T108 ctrlW replay. Existing T109 jobs continue. Finalize replay comparison and handoff once wrapper is terminal.

[2026-12-18 09:05:18 +08:00] T109 replay interim pushed in d2a15579. rplR2 aborted at 29.0591 ns. Running latest budget t: ctrlW800 41.99910 ns, dryX_mC2 54.49990 ns, dryX_pc2 53.99938 ns. No jobs remain queued. Pass assigned to T109.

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
