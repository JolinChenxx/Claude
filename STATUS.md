## 2026-12-10 00:36:11 +08:00 | T077 and bfprobe active
- Monitor exit 0, EVENTS none (37 known); T077 it11 remains active at latest reported t_ns=95.49328, 16 PLUTO ranks. The 16-worker T075 it10 bfprobe is running; capacity controller also present. Known solver+probe allocation is 32/64 slots; no new ready T07 card or handoff.
- Leave both jobs running. Frames-first figure, scorecard and requested metrics await bfprobe completion; no additional work started this pass.
## 2026-12-10 00:35:49 +08:00 | T077 it11 heartbeat
- Active stage: T077 it11 solver (16 PLUTO ranks), T075 it10 bfprobe (16 image workers), plus capacity controller; 32/64 configured worker slots, measured Windows system-wide CPU sample not taken (no reliable instantaneous core-equivalent counter used).
- Latest T077 budget t_ns=95.49328 at 00:35:03 +08:00; monitor exit 0, EVENTS none, 37 known alerts; no fresh handoff or ready active T07 card. Alert queued to main thread for scheduled heartbeat.
## 2026-12-10 00:07:44 +08:00 | Started lower-priority bfprobe
- Previous T075/T072 forward-fix imaging and both P1 diag chains finished rc=0, freeing slots. Started 16-worker read-only T075_it10_bfprobe to esults/T075/it10_bfprobe; background PID=13868, no output files at initial 17 s check.
- T077 it11 remains active on 16 PLUTO ranks, latest t_ns=66.99863; a 3-s sample showed about 12.9 logical-core equivalents across PLUTO ranks, so the earlier STALL? was a quiet-output alert, not evidence of zero compute. Configured allocated load now 32/64 (16 solver + 16 probe); capacity controller also present, no protected jobs touched.
- After probe exits, generate frames first, then scorecard and requested L/L300 and n_sat values at 50/80/150/180 ns. No next T077 iteration started.
- 2026-12-10 00:05:07 +08:00 — T077 active; 16 PLUTO ranks + capacity worker, CPU sampled 61–63% (~39–41/64 core-equivalent); latest active t=64.50 ns (T077 it11). Monitor exit 10: new finishes and T077 stall warning reported to main thread; no unacknowledged handoff/ready card.
## 2026-12-09 23:35:54 +08:00 | T077 it11 frames-first convergence
- Active stage: T077 it11 solver (16 PLUTO ranks), T075/T072 forward-fix imaging (8 workers each); monitor exit 0, latest T077 t_ns=3.599968e+001 ns.
- Observed PLUTO rank use 16/64; additional diagnostics are running. No new actionable event/handoff/ready card; no alert sent. ws and artifacts untouched.
## 2026-12-09 23:28:02 +08:00 | T075 it10 bfprobe deferred; T077 and priority work active
- The requested 16-worker bfprobe is not started: no spare configured slots. Current allocation is T077 it11 16 ranks (t_ns=29.49968), T075/T072 forward-fix imaging 8 workers each, and two diagnostics at 16 threads each = 64/64. Higher-priority work left untouched.
- T075 it10 and T072 PE it8 re-imaging remain active; T060/T075 diagnostic chains remain active. No probe image, frame figure or scorecard yet; start the requested probe when 16 slots are free, then produce the frames-first handoff. No other card advanced.
## 2026-12-09 23:26:36 +08:00 | T077 it11 progress / monitor events reviewed
- Monitor exit 10: T075_picard finished rc=0 at its authorized it11/800 ns endpoint; T077 final pytest event remains the known 92-pass, one legacy optics table-roundtrip mismatch. T077 GO build was separately rebuilt and verified before launch. T077 it11 remains active via driver, 16 ranks, latest t_ns=28.49927; no exitcode. T075 was not touched.
- Configured load remains 16 T077 solver + 16 forward-fix imaging + 32 diagnostic thread slots = 64/64; T075 it10 re-image remains active. No next T077 iteration started; frames-first follows natural completion. No other ready card advanced.
## 2026-12-09 23:25:07 +08:00 | T077 it11 running / frames-first pending
- Verified current v1x7 executable and preflight; 2 C tests and 14 targeted regression tests passed. Full pytest result remains 92 passed / 1 legacy optics table-roundtrip mismatch; no fixture or physics edits. T077 it11 is active via convergence driver (16 PLUTO ranks); latest budget t_ns=26.99871, return code pending. T075 it11 was not touched.
- Configured allocations: 16 T077 solver + 2×8 forward-fix imaging + 2×16 diagnostic chains = 64/64 slots; no next T077 iteration started. Wait for it11 completion, then quick-look/frames first before considering it12. Inbox empty; no other ready card started because this pass is continuing the active T077 iteration.
## 2026-12-09 23:05:42 +08:00 | T077 pre-MPI tests; T075/T072 re-imaging
- T077 GO present (2d0f5ce1), final pytest running; 0 live PLUTO ranks, no T077 budget, no active benchmark. T074 benchmark done; T075 it11 converged; T076 Stage 1 done.
- Two imaging pools (8 workers each), two configured 16-thread diagnostic chains and 8 test slots: 56/64 configured; measured host CPU 61% (~39/64 utilization-equivalent, not physical core occupancy). Latest t_ns: T075 it10/it11 and T072 PE it8 = 800; T076 C/R100, PE/R100, PE/R50 = 800.
- Monitor exit 10; one alert queued for T077 GO and failed build/link retries. No ready T07* cards; no jobs changed.
## 2026-12-09 22:45 +08:00 | T077 build repair + imaging fix audit
- T075 it11 reached 800 ns and exited rc=0 naturally; convergence driver ended, no it12 launched. T077-go.md absent; no T077 solver launched. Initial fresh build attempts exposed toolchain incompatibilities (legacy MinGW cannot read MS-MPI .lib; GCC 14 promotes upstream pointer warning to error). Current link/tests chain uses v1x6 flags, legacy GCC 5.1 compiled objects, Scade GCC 14 link; awaiting result.
- Re-imaging T075 it10 and T072 PE it8 with forward-fix, 8 workers each; P1 diagnostics still running, 16 threads each. Allocated slots 32 diagnostics + 16 imaging + 8 build/tests = 56/64; no active solver ranks.
## 2026-12-09 22:35:23 +08:00 | T075/T077 monitor
- T075 Picard finished successfully at it11, t_ns=800; T077 v1x7 build/tests finished exit 1. No PLUTO ranks observed; two emission-layer Python workers (T075 it10, T060 it2) plus one capacity monitor; exact worker core allocation not measured (0 solver ranks / 64).
- Latest active budget t_ns: T075 it11=800; T076 C/R100=800, PE/R100=800, PE/R50=800. monitor.py exit 10; new events queued once to main thread. No ready T07* card; T077 already running. Untracked artifacts left untouched.
## 2026-12-09 22:23 +08:00 | T077 build + T075 diagnostics
- T077 v1x7 build/C-kernel/full-pytest chain started in background; GO note not present, so no T077 MPI launched. T075 it11 active at t_ns=744.469 ns and untouched; T075 it10 frames/scorecard pushed (ws 595e5048).
- T060 it2 and T075 it10 diagnostic chains still running (16 threads each). Allocated slots: 16 solver + 32 diagnostics + 8 build = 56/64. Eight available; Stage 2 not started.
## 2026-12-09 22:04:03 +08:00 | T075 it11 + P1 diagnostics
- T075 Picard it11 active: 16 live PLUTO ranks (16/64 allocated); latest available budget is it10 t_ns=800. No it11 budget.csv exposed yet.
- P1 diagnostic chains active on T075 it10 and T060 it2, each 16 threads; allocated total 48/64. Aggregate CPU sample ~79% (not a core-count measure).
- Monitor attempt failed (exit 9009: bare python unavailable); not retried. No handoff and no ready T074/T075/T076 card, so none started.
## 2026-12-09 21:54 +08:00 | T075 it10 / P1 diagnostics

