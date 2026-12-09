- 2026-12-09 19:06:01 +08:00 — T076 Stage 1: 800 ns complete for all three members. First filter-b image complete (29/29 high frames); exact pixel SA<=thin check fails at 202/197316 finite pairs (max absolute excess 6.64e-6), flagged for review. Other two 16-worker images active (~15/154 and 16/154 snapshots). T075 it11 remains active and untouched. Load allocation: 16 T075 ranks + 32 image workers = 48/64 slots.
## 2026-12-09 19:05:25 +08:00 | PlasmaPlume read-only heartbeat
- Active stage: T075 Picard it11 stalled at ~72.5 ns; T076 C/R100 + PE/R100 imaging active; T074 benchmark complete. Monitor exit 10 had only known/reported events; no new event, handoff, or ready T07 card.
- Measured core use: approximately 54/64 (48 PLUTO ranks + 2 imaging pools 脳 16 workers, process-parent counting). Latest active t_ns: T075 it11 72.9994 ns; T076 C/R100 800 ns, PE/R100 800 ns. Imaging inputs are complete at 800 ns.
- No alert queued; ws untouched and untracked artifacts left untouched.

## 2026-12-09 18:35:11 +08:00 | PlasmaPlume read-only heartbeat
- Active stage: T075 Picard (STALL? previously reported); T076 image retry running; T076 stage1 STALL?; no new actionable events (monitor exit 0).
- Measured: 48 PLUTO ranks/processes; 17 imaging/worker python processes; total CPU 85% 鈮?54/64 cores. Latest active t_ns: T076 C_it5/R100 735.49 ns, T076 PE_it8/R100 711.47 ns, T075 it11 65.00 ns, T076 PE_it8/R50 800.00 ns.
- No new handoff or ready T07* card detected. Untracked artifacts left untouched.

- 2026-12-09 18:11:16 +08:00 鈥?T076 Stage 1 Step 4 started: first completed member at 800 ns, filter-b imaging active (~7/154 snapshots); 16 workers + 48 PLUTO ranks = 64 slots. T076 remaining budgets: PE/R100 616.5 ns, C/R100 624.5 ns; T075 it11 61.0 ns, running and untouched. Sampled relevant processes ~56.8 CPU equivalents. T075 convergence note committed/pushed; no solver actions.
Heartbeat 2026-12-09 18:05:11 +08:00 閳?active Plasma: T075 picard, T076 stage1. Live PLUTO ranks 48; mpiexec 3; python workers 3; sampled host CPU 74.4% (logical processors 64; exact core use unavailable). T075 latest t_ns=59.5 (it11); T076 C it5=594.99, PE it8 R100=592.48, PE it8 R50=800.00. Monitor exit 0, no new events. No handoff or ready card.

## 2026-12-09 17:35:21 +08:00 | T075/T076 read-only heartbeat
- T074 benchmark complete; T075 Picard it11 53.50 ns. T076 Stage 1 latest: C/R100 445.99 ns, PE/R100 490.49 ns, PE/R50 645.98 ns.
- 64 live PLUTO ranks; measured 47.1/64 core-equivalents. One benchmark-related process matched command filter. monitor.py exit 0; no new actionable event, handoff, or ready T07 card; no alert sent.

## 2026-12-09 17:10:24 +08:00 | T075/T076 read-only heartbeat
- T074 benchmark complete; T075 Picard it11 47.50 ns; T076 Stage 1 C/R100 332.48 ns, PE/R100 407.99 ns, PE/R50 468.97 ns. All active budgets advanced.
- 64 live PLUTO ranks, sampled solver CPU 51.0/64 core-equivalents; no imaging/benchmark workers. Monitor exit 10: only NO PROGRESS on completed T075 it10 (800 ns); no new handoff or ready card, no alert.

## 2026-12-09 16:34:53 +08:00 | T075/T076 read-only heartbeat
- T075 Picard it11 active (37 ns in budget.csv); T076 Stage 1 monitor says STALL?; budget latest: C/R100 224.49 ns, PE/R100 293.49 ns, PE/R50 291.49 ns.
- Measured 64 PLUTO ranks; sampled process CPU ~56.9/64 physical-core equivalents. No imaging/benchmark workers identified. Monitor exit 0, EVENTS none; inbox empty; no actionable ready T07 card; no message sent.

## 2026-12-09 16:05:07 +08:00 | T075/T076 routine heartbeat
- Active: T075 Picard Step 1 running (16 ranks, it10 at 800 ns; it11 launched); T076 Stage 1 running (48 ranks, ~48/64 allocated cores); measured total CPU 70.1% (not equivalent to core count). Latest active t_ns: T076 C it5 162.49, PE R100 it8 171.99, PE R50 it8 172.99 ns. T075 solver ranks not visible in current process snapshot; task supervisor active.
- Monitor exit 0, EVENTS: none; no handoff or ready T07 card. No alert sent.
- 2026-12-09 15:35:30 +08:00 | T074 benchmark complete; T075 Picard it10 611.49 ns; T076 Stage 1 hydro C/R100 and PE/R100 112.00 ns, PE/R50 112.50 ns. 64 live PLUTO ranks; no imaging/benchmark workers found. Host CPU 97% (~62.1/64 normalized physical-core capacity). Monitor exit 0; no new actionable event, handoff, or ready T07x card.
- 2026-12-09 15:05:00 +08:00 | T075 Picard it10 active at 412.48 ns; T076 Stage 1 active (C/R100 94.00 ns, PE/R100 and PE/R50 94.00 ns); T074 benchmark done. 64 live PLUTO ranks (4閼?6); imaging/benchmark workers not identified; measured active process core use unavailable in this sample. monitor.py exit 0; EVENTS none, 37 known only; no handoff or ready T07x card.
- 2026-12-09 14:33:01 +08:00 | T074 benchmark complete. T075 Picard it10 238.98 ns. T076 Stage 1 hydro C/R100 83.50 ns, PE/R100 and PE/R50 84.00 ns. 64 PLUTO ranks (16 T075, 48 T076), zero imaging or benchmark workers. Host CPU 88% (~56.3/64 physical-core capacity). Monitor exit 0. No new actionable event, handoff, or ready T07x card.
- 2026-12-09 14:04:42 +08:00 | T074 complete; T075 it10 ~137.50 ns; T076 Stage 1 C/R100 ~75.00 ns, PE/R100/R50 ~75.50 ns. 64 PLUTO ranks (16 T075 + 48 T076); no imaging/benchmark worker. CPU sample ~64/64 physical-core-equivalents. Monitor exit 0; no new actionable event, handoff, or ready T07x card.
- 2026-12-09 13:33:30 +08:00 | T074 benchmark complete. T075 Picard it10 97.00 ns. T076 Stage 1 hydro C/R100 66.50 ns, PE/R100 and PE/R50 67.50 ns. 64 live PLUTO ranks (16 T075, 48 T076), zero imaging or benchmark workers. Host CPU 85.0% (~54.4/64 normalized physical-core capacity). Monitor exit 0. No new actionable event, handoff or ready T07x card.
- 2026-12-09 13:03:29 +08:00 | T074 benchmark complete. T075 Picard it10 87.00 ns. T076 Stage 1 hydro C/R100, PE/R100 and PE/R50 each 61.00 ns. 64 live PLUTO ranks (16 T075, 48 T076). No imaging or benchmark workers. Total host CPU 83% (~53.1/64 normalized physical-core capacity). Monitor exit 0, no new actionable event, handoff or ready T07x card.
- 2026-12-09 12:32:44 +08:00 闂?none; read-only heartbeat: T075 Picard stage running/stall? monitored, T076 stage1 running/stall? monitored; 39 monitor events known, no new actionable events/handoffs/cards. Measured CPU 83% (about 53/64 cores); active latest t_ns: T075 it10 78.50 ns (it9 800 ns), T076 C_it5 55.50 ns and PE it8 R100/R50 55.00 ns.
- 2026-12-09 12:07:35 +08:00 闂?card: T076 Stage 1 (heartbeat); batch already running, no duplicate launch. T075 it10=70.50 ns; T076 PE/R100=49.00 ns, PE/R50=49.00 ns, C/R100=49.00 ns. 64 PLUTO ranks total (48 T076 + 16 T075); CPU counter sample invalid, so no CPU-equivalent measurement. Handoff was consumed upstream; no job changes.
- 2026-12-09 12:06:43 +08:00 闂?card: none (heartbeat); T075 active at ~70.0 ns (it10), T076 active at ~48.5 ns (C/PE it8); measured CPU ~86% (~55/64 physical-core equivalent). New T076 handoff detected and reported to main thread; no card claimed or jobs changed.
