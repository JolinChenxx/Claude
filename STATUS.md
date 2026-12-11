## 2026-12-11 10:11:16 +08:00 | PlasmaPlume workstation heartbeat
- T078 r3 it14 frames, shock scorecard, corrected convergence and handoff pushed to ws (b67bfc33).
- 48/64 solver ranks live; t_ns it14c / it15 / T078 r3 it15 = 8.199887e+001 / 1.394907e+002 / 5.949974e+001. 1210-H diagnostics launched (PID 43896, up to four CPU workers).
- Keep spare slots for next solver-completion imaging; no stops, T075 untouched.

## 2026-12-11 09:38:20 +08:00 | PlasmaPlume workstation heartbeat
- Solving: T077 it14c 69.00 ns, T077 it15 90.50 ns, T078 r3 it15 44.00 ns. T078 it14 strict band-b imaging finished (exit 0); six metrics CSVs observed.
- 48/64 PLUTO rank slots; sampled host CPU 33%. Monitor exit 10; active budgets advanced despite stale wrapper markers.
- No ready T07 card; existing handoffs unchanged. No jobs or ws changed.

## 2026-12-11 09:09:50 +08:00 | PlasmaPlume workstation heartbeat
- it13c frames, shock scorecard, corrected convergence, and handoff pushed to ws (776b0c60).
- T078 r3 it14 finished at 800 ns with MPI rc 0; strict band-b imaging launched on 16 workers (wrapper PID 48192). T078 it15 already running (2.849930e+001 ns); T077 it14c 6.049954e+001 ns, it15 8.149934e+001 ns.
- 48 live PLUTO ranks + 16 imaging workers configured. 1210-H diagnostics deferred while imaging uses spare slots. No jobs stopped; T075 untouched.

## 2026-12-11 09:08:16 +08:00 | PlasmaPlume workstation heartbeat
- Solving: T077 it14c 59.49928 ns, T077 it15 80.99926 ns, T078 r3 it15 26.99966 ns. T078 r3 it14 finished at 800 ns (rc 0); notified main thread.
- 48/64 solver slots (48 PLUTO ranks, no imaging or active benchmark workers); sampled CPU 51.5% (~33/64 core equivalents).
- No new handoff or ready T07 card. Monitor exit 10 flagged a stale T077 it14c marker, but its ranks were live and its budget advanced. No jobs or ws changed.

## 2026-12-11 08:37:17 +08:00 | PlasmaPlume workstation heartbeat
- Solving: T077 it14c 44.99925 ns, T077 it15 71.99994 ns, T078 r3 it14 647.4784 ns. T077 it13c strict v3 band-b imaging finished at 08:20:47 (exit 0); notified main thread.
- 48 live PLUTO ranks + 0 imaging + 0 benchmark workers = 48/64 slots; sampled host CPU 50% (~32/64 core equivalents).
- No ready T07 card or new handoff; no jobs or ws changed.

## 2026-12-11 08:07:56 +08:00 | PlasmaPlume workstation heartbeat
- Solving: T077 it14c 26.49993 ns, T077 it15 58.4994 ns, T078 r3 it14 423.4819 ns; T077 it13c retry1 finished at 800 ns (already reported), band-b imaging active.
- 48 live PLUTO ranks + 16 imaging workers + 0 benchmark workers = 64/64 slots; sampled host CPU ~43% (~27.5/64 core equivalents).
- No new actionable completion, crash, or NaN identified; existing T077 handoffs already acknowledged, no ready T07 card.

## 2026-12-11 08:01:48 +08:00 | PlasmaPlume workstation heartbeat
- it13c retry1 finished at 800 ns, rc 0; strict v3 band-b imaging started (PID 21288, 16 workers), shock track rc 0. Frames, scorecard and handoff pending image completion.
- it14c continuation wrapper PID 12100, v1x7, relax 0.25, 16 ranks configured; latest budget: source preparation. it15: 5.649920e+001 ns; T078 r3 it14: 3.849970e+002 ns.
- Observed 32 live PLUTO ranks; 64/64 slots reserved including it14c and imaging. No jobs stopped and T075 untouched.

## 2026-12-11 07:37:47 +08:00 | PlasmaPlume workstation heartbeat
- Solving: T077 it13c retry1 717.9973 ns; T077 it15 44.99891 ns; T078 r3 it14 218.4907 ns.
- 48/64 PLUTO slots; 0 imaging or benchmark workers. Host CPU: 33%.
- Monitor exit 0: no new event; existing T077 handoffs acknowledged, no ready T07 card.

## 2026-12-11 07:07:57 +08:00 | PlasmaPlume workstation heartbeat
- Solving: T077 it13c retry1 462.9836 ns; T077 it15 24.99826 ns; T078 r3 it14 105.4965 ns.
- 48/64 PLUTO slots in use; no imaging or benchmark workers. Sampled CPU 51% (~33/64 core equivalents).
- Monitor exit 10: matched T060 imaging finished (exit 0), published and reviewed; main thread notified. No new handoff or ready T07 card.

## 2026-12-11 07:03:22 +08:00 | PlasmaPlume workstation heartbeat
- T077 it14b frames, shock scorecard, and matched T060 scorecard published on ws at ede7ab11.
- Started T077_it15 (wrapper PID 42836) from completed it14b, v1x7, 16 ranks, relaxation 0.25; t_ns: preparing source. T077 it13c: 4.494973e+002 ns; T078 r3 it14: 9.949548e+001 ns.
- Observed 32 live PLUTO ranks; 48/64 solver slots allocated including it15. No jobs stopped; T075 untouched.

## 2026-12-11 06:37:40 +08:00 | PlasmaPlume workstation heartbeat
- T077 it13c retry1: 2.719957e+002 ns; T078 r3 it14: 8.449952e+001 ns; matched T060 imaging active.
- 32 PLUTO ranks + 15 imaging workers + 0 benchmark workers = 47/64 slots; sampled CPU 35% (~22.4/64 core equivalents).
- Monitor exit 0: no new event. Existing T077 handoffs acknowledged; no ready T07 cards.

## 2026-12-11 06:07:41 +08:00 | PlasmaPlume workstation heartbeat
- T077 it13c retry1: 125.48 ns; T078 r3 it14: 74.50 ns; matched T060 imaging active.
- 32 PLUTO ranks + 15 imaging workers = 47/64 slots; no benchmark workers. Sampled CPU load 35% (~22/64 core equivalents).
- Monitor exit 0: no new event. Existing T077 handoffs acknowledged; no ready T07 cards.

## 2026-12-11 05:37:00 +08:00 | PlasmaPlume workstation heartbeat
- T077 it14b strict v3 imaging and shock tracking finished; 1210-H tests finished (all exit 0). Matched T060 imaging still active.
- T077 it13c retry1: 88.50 ns; T078 r3 it14: 63.50 ns. Live: 32 PLUTO ranks + 15 imaging workers (47/64 slots); no benchmark workers found; sampled CPU load 50%.
- Monitor exit 10. No ready T07 cards; existing handoffs already reflected in recent work. Main-thread notification not yet delivered.

## 2026-12-11 05:20:46 +08:00 | PlasmaPlume workstation heartbeat
- T077 it14b reached 800 ns, rc 0; strict v3 band-b imaging active (16 workers); shock track done. Frames and scorecard pending image completion.
- T077 it13c retry 83.50 ns; T078 r3 it14 58.00 ns. 32 solver ranks + 16 imaging workers = 48/64 sustained allocation; short diagnostics use spare capacity.
- Imaging A/B pushed (fb1ecd28); convergence JSON corrections pushed (1a3ae529). 1210-H focused tests: 25 passed; remaining diagnostics pending. No additional solver launched.

## 2026-12-11 05:07:45 +08:00 | PlasmaPlume workstation heartbeat
- Active: T077 it13c retry1 t_ns=78.00; T078 r3 it14 t_ns=52.00. Live: 32/64 PLUTO rank slots; no imaging/benchmark workers found; OS CPU 26% (~17/64 physical-core equivalents).
- Monitor exit 10: only a completed prior iteration was flagged for no progress; active it14 advanced 14 ns. No new actionable event, unacknowledged handoff, or ready T07 card.

## 2026-12-11 04:36:55 +08:00 | PlasmaPlume workstation heartbeat
- T077 imaging A/B and it14b_r1 finished; it14b reached the Picard cap at t_ns=800. Completion alert queued to main. No new handoff or ready T07 card.
- Active: T077 it13c_retry1 t_ns=67.50; T078 r3 it14 t_ns=38.00. Live 32/64 rank slots, no imaging/benchmark workers; OS CPU sample 22% (~14/64 physical-core equivalents).

##

2026-12-11 03:39:06 +08:00 | PlasmaPlume T077/T078 heartbeat
- T077 active stage: it14b_r1, it13c_retry1 and 16-worker imaging; T078 r3 active. Configured load 64/64 workers (3×16 MPI + imaging 16); measured total CPU 43%.
- Latest active solver progress: T077 it14b 395.49 ns; T078 r3 it13 531.48 ns (T078 r1/r2 ~41/37.5 ns). Monitor exit 10; NEW imaging metrics sent once to main thread. No ready codex T07* card on origin/ws; three T077 handoffs present and summarized; no jobs or ws files changed.

-

2026-12-11 03:06 +08:00 | T077 follow-up: it12c image verified (29 SA frames), scorecard/21-point shock check and frames-first PNGs generated; convergence gate FAIL (+15.062% energy mismatch, ?59.794% mass change, pwall L2 0.742943). Published ws commits 8a038d3b and 296480b5. T077 it13c first attempt failed pre-MPI with 0xc06d007f; fixed missing env Library/bin DLL path and launched clean retry T077_it13c_retry1 on 16 v1x7 ranks, t_ns=24.4995. Concurrent T077 it14b r1=202.4924 ns and T078 r3 it13=368.499 ns; imaging A/B: it12b legacy/subpix1 complete, strict/subpix1 running (16 workers). Allocation 48 solver ranks + 16 image workers = 64/64; no spare cores, so 1210-H diagnostics deferred. Monitor exit 10: recorded retry-predecessor failure and new A/B metrics. No T075 changes; no ready task card found.
﻿-

2026-12-11 03:09:07 +08:00 — active: T077/T078 solver + imaging; monitor exit 0, no new FINISHED/CRASH/NaN events; 48 Pluto ranks plus imaging workers (64/64 allocation); latest t_ns: T077 it14b 204.99, T078 it13 373.98, T077 r36 retry1 25.50. New handoffs T077-1210H-checks, T077-imaging-ab, T077-it14b queued to main; no ready T07* card.-

2026-12-11 02:37:58 +08:00 | T077/T078 solver and imaging stages active; monitor.py exit 10, actionable event queued to main thread. 32 PLUTO ranks active (16 each T077/T078); imaging/benchmark workers active; measured CPU/core-equivalent unavailable in this pass. Latest active budget t_ns: T077 it14b r1=~?; T078 r1=41.0, r2=37.5; imaging active. Existing T077 handoffs; no ws/card/job changes.

-

2026-12-11 02:08:08 +08:00 | Routine pass: monitor.py exit 0, EVENTS none (43 known). T077 it14b latest 83.50 ns; T078 r3 it13 98.50 ns; T077 imaging A/B still active. 32 PLUTO ranks and imaging/benchmark activity; allocation last measured ~48/64. Existing handoffs remain pending; no new ready card/event. No jobs or ws changes.

-

2026-12-11 02:07:46 +08:00 | T077/T078: it14b active, 32 PLUTO ranks + imaging/benchmark Python workers; measured rank/work allocation 48/64 (Python process count 21, not equivalent to cores); latest solver t_ns: T077 it14b=83.50, T078 r3 it13=98.00. monitor.py exit 10: new T077 imaging A/B T075 it10 metrics; alert queued to main thread. Four T077 handoffs present. No ws/job changes.

-

2026-12-11 01:38:10 +08:00 | T077: it14b running (it14); 32/64 Pluto ranks + 16 imaging workers = ~48/64 requested cores; latest solver t_ns=71.49969; no ready T07 Codex card detected. Monitor exit code 10; events are known historical/specific handoffs, no new eligible alert.

[2026-12-11 01:08:44 +08:00] Routine heartbeat: monitor exit 0, EVENTS none (43 known). T077 it14b r1=61 ns; T078 r3 it13=71 ns; T077 imaging A/B runner remains active. 32 solver ranks + 16 imaging workers observed. No new ready card/handoff; no jobs or ws files changed.

-

2026-12-11 01:08:02 +08:00 鈥?PlasmaPlume heartbeat: T077 it14b_r1 and T078 r3 solver stages active (16 MPI ranks each); T077 imaging A/B runner active. Measured solver allocation 32/64 cores (rank count); latest active t_ns: T077 it14b_r1=60.00, T078 r3=800.00 (latest run advanced to it13=70.50). monitor.py exit 0, no new events; 43 previously reported alerts only. No actionable handoff/ready card detected.

[2026-12-11 00:46:52 +08:00] T077 handoff follow-up: monitor EVENTS none (43 known). T077 it14b r1 budget 50.0 ns; T078 r3 it13 62.0 ns; T060 C strict/subpix4 A/B image is 22/40 snapshots; 32 PLUTO ranks + 16 imaging workers observed. Targeted pytest blocked at collection/runtime by NumPy LAPACK delay-load 0xc06d007f; isolated image test and leggauss(8) reproduce. Re-ran five-member scorecard; metrics matched prior rows. EOS/IP diagnostics pending; no jobs stopped/started, T075 untouched.

-

2026-12-11 00:37:28 +08:00 | PlasmaPlume T077/T078 active: T077_it14b_r1 stalled alert; T078 Picard r3 active. Measured CPU 83.9% (~54/64 cores); latest active budget t_ns=49.5 (T077 it14b_r1).

[2026-12-11 00:09:39 +08:00] Routine heartbeat: monitor exit 0, EVENTS none (42 known). T077 it14b r1=41.5 ns; T078 r3 it13=54.5 ns; T077 imaging-ab running; T077 it12c image done. No ready card started; existing it14b handoff is already running. No ws/job changes.

[2026-12-11 00:08:48 +08:00] Routine T077/T078 heartbeat: monitor exit 0, no new events (42 previously known); no actionable new handoff/card (T077 notes already acknowledged; no T07 ready card). Active allocation measured ~52/64 physical cores (16 ranks T077 it14b r1 + 16 ranks T078 r3 + imaging/benchmark workers). Latest active t_ns: T077 it14b r1=41.00; T078 r3 it13=54.50 (T078 r1/r2 it12=41.00/37.50). No ws edits or job changes.

[2026-12-10 23:40:14 +08:00] Routine heartbeat: monitor exit 0, EVENTS none (41 known); no new task action. Active: T077 it14b r1 ~30.5 ns, T078 it13 r3 48.0 ns, T077 it12c imaging; other active members at 800 ns. No ready card started: existing T077 it14b handoff already has a running r1; no files/jobs changed.

[2026-12-10 23:36:26 +08:00] T077/T078 heartbeat; monitor exit 10, known-only events. it14b r1 active (~30 ns); T078 it13 ~47.5 ns. Alert queued to main on newly observed it14b handoff; no ws/card/job changes. Measured PLUTO ranks and ancillary worker inventory recorded via process scan.

[2026-12-10 23:33 +08:00] T077 it13b frame-first quick look completed (29 metric rows); early/late figures, metrics, summary, convergence JSON, manifest, scorecard and handoff pushed on ws 930f1ecf. Convergence gate failed: energy +13.28%, source mass -58.31%, pwall_rel_l2 0.533; it13b shock score pending. Initial it14b launch failed before MPI on missing seeded NPZ; matched source was verified/copied and clean retry is active at 28.00 ns. T077 it12c finished; v3 image 34/154. T078 it13=46.50 ns. Active load: 32 PLUTO ranks + 32 imaging workers (A/B C variant + it12c image) = 64/64; no spare cores, so 1210H checks wait. No T075 processes touched.

[2026-12-10 23:08:24 +08:00] card: T077 A/B + it13b imaging; monitor exit 10 with new FINISHED T077_it13b_v3_image (0) and six new metrics CSVs; known-only events not repeated. Handoffs T077-1210H-checks, T077-imaging-ab, T077-it14b pending; no ready T07 cards confirmed in ws checkout. Live: 32 PLUTO ranks (16 r36 it12, 16 T078 r3), 16 imaging Python workers + benchmark/probe workers; PerfProc measured 106 core-equivalents (busy-counter sum can exceed 64); measured runnable allocation 64/64. Latest active t_ns: T077 r36 it12=712.48; T078 r3 it13=37.50. No jobs altered.

[2026-12-10 22:42 +08:00] card: T077 imaging A/B + it13b imaging; monitor exit 0, EVENTS none. A/B runner still active (T060 A and B complete; C running); it13b v3 image 62/154. Active allocation 32 PLUTO ranks (T077 r36 it12 595.49 ns; T078 r3 it13 26.00 ns) + 32 imaging workers = 64/64; no spare cores. T077-it14b handoff is pulled but not launched because allocation is full; no jobs stopped or changed; T075 untouched.

[2026-12-10 22:37:51 +08:00] card: T077/T078 active; no claim/start/stop. Monitor exit 10: new FINISHED T060_it2_shock (0), T077_it13_shock (1), retry1 (0), and T077 imaging A/B strict-subpix1 metrics. Active core allocation measured: 64/64 (32 PLUTO + 32 imaging/benchmark Python workers; 2 mpiexec supervisors). Latest active budgets: T078 r3 it13 t_ns=23.995; T077 r36 it12 t_ns=581.485. Alert queued to main thread; pending handoff reviewed.

[2026-12-10 22:09 +08:00] card: T077-it13-frames + T077-imaging-ab. Completed/pushed T077 it13 frames, 29-row v3 metrics, shock track, convergence JSON and scorecard (ws 78806c44; handoff T077-it13). it13 gate is FAIL: energy mismatch -50.9%, mass change +238.6%, pwall_rel_l2=0.753; shock RMSE 0.157. Started it13b v3 imaging (16 workers). A/B sequential run completed T060 legacy/subpix1, now T060 strict/subpix1. Active: 32 PLUTO ranks (r36 it12 220.997 ns; T078 r3 439.978 ns) + 16 A/B + 16 it13b = 64/64. No it14; T075 untouched. A/B handoff remains pending.
