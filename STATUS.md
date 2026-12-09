- 2026-12-09 12:07:35 +08:00 — card: T076 Stage 1 (heartbeat); batch already running, no duplicate launch. T075 it10=70.50 ns; T076 PE/R100=49.00 ns, PE/R50=49.00 ns, C/R100=49.00 ns. 64 PLUTO ranks total (48 T076 + 16 T075); CPU counter sample invalid, so no CPU-equivalent measurement. Handoff was consumed upstream; no job changes.
- 2026-12-09 12:06:43 +08:00 — card: none (heartbeat); T075 active at ~70.0 ns (it10), T076 active at ~48.5 ns (C/PE it8); measured CPU ~86% (~55/64 physical-core equivalent). New T076 handoff detected and reported to main thread; no card claimed or jobs changed.
## 2026-12-09 11:39:24 +08:00 | T075/T076 read-only heartbeat
- T075 Picard it10: 64.00 ns; T076 Stage 1 hydro: C/R100 41.50 ns, PE/R100 41.00 ns, PE/R50 41.00 ns.
- 64 live PLUTO ranks; no imaging/benchmark workers. Sampled CPU use: 75.8 CPU equivalents / 64 physical cores (128 logical CPUs). Monitor exit 0; no new actionable event or ready card; T076 handoff already acknowledged.

## 2026-12-09 11:03:36 +08:00 | T075/T076 read-only heartbeat
- Live PLUTO ranks=64; matching Python workers=3; sampled total processor load=86% (not core equivalents).
- Latest budgets: it8: 2.649881e+001,1.7135549957e-003,1.2133953039e-007,4.4606598105e-015,8.1695727005e-009,4.7241778618e-005,7.5424717323e-007,2.1473414586e-006,4.4340189986e-005,6.9436676736e-009,1.1195499919e-092,4.4606640763e-015,6.9324400385e-009,1.3464578813e-007,5.0471421570e-015,0.0000000000e+000,0.0000000000e+000,0.0000000000e+000,0.0000000000e+000,0.0000000000e+000,3.8271724135e-016,2.1360842714e-015,5.3956353154e-015; it8: 2.649985e+001,1.7135543246e-003,1.2127769048e-007,4.4629810112e-015,8.1695727028e-009,4.7245305715e-005,7.5442789157e-007,2.1476388627e-006,4.4343238960e-005,7.9106473403e-009,1.1200290961e-092,4.4629852770e-015,6.9483336370e-009,1.3460837445e-007,5.0499062811e-015,0.0000000000e+000,0.0000000000e+000,0.0000000000e+000,0.0000000000e+000,0.0000000000e+000,3.8254796287e-016,2.1376103083e-015,5.4009338662e-015; it5: 2.799873e+001,1.7138274582e-003,1.4866808504e-007,9.0127579402e-015,8.1695772512e-009,5.2503754935e-005,1.0198185991e-006,2.5985300828e-006,4.8885406253e-005,9.2482535757e-009,1.1027979663e-083,9.0166200837e-015,1.0491183325e-008,1.0161809509e-007,4.1828591990e-015,5.7308013024e-011,5.7315352078e-011,0.0000000000e+000,0.0000000000e+000,0.0000000000e+000,3.9909488256e-016,0.0000000000e+000,0.0000000000e+000. Monitor ran with exit captured in prior invocation (10; historical/known events); T076 handoff previously acknowledged; no new card claim or ws changes.

## 2026-12-09 10:32:31 +08:00 | T075/T076 read-only heartbeat
- T075 it10 active: 16 PLUTO ranks; newest budget row begins t=50.49976 ns (budget.csv header identifies t_ns). Sampled process-list core-use count is 17/64 (16 PLUTO + capacity.py; CPU-equivalent usage not measured). No live imaging/benchmark worker identified.
- T076 launch handoff is present; forwarded to main thread for review. Monitor exit 10; reported terminal historical alerts. No ws writes or job changes.

## 2026-12-09 10:04:14 +08:00 | T075/T076 read-only heartbeat
- T075 Picard it10: 16 live PLUTO ranks, t_ns=41.99947, ~11.8 CPU-core equivalents. T076 Stage 1 table build: 48 Python workers; no hydro budget yet. Sampled Python + PLUTO + MPI use ~60.6 / 64 physical-core equivalents. No live imaging or benchmark workers.
- T074 benchmark complete; no ready T07x card. T076 launch note already acknowledged; no new actionable event confirmed. Monitor ran and updated state; exit line lost to output truncation. No ws writes or job changes.

## 2026-12-09 09:36:23 +08:00 | T075/T076 read-only heartbeat
- T075 Picard it10 running: 16 PLUTO ranks, 12.9 sampled CPU-core equivalents / 64 physical cores; latest t_ns=30.00. it9 reached 800.00 ns. No live imaging or benchmark workers.
- T074 benchmark done; T076 Stage 1 launch handoff at origin/ws 411477c8 already acknowledged in main thread; no T076 workers observed, no ready T07x card, and no job changes by this pass.
- Monitor exit 0; no new events or duplicate alert.

## 2026-12-09 09:02:31 +08:00 | T075 read-only heartbeat
- Monitor exit 0 (EVENTS none); no new actionable handoff/ready card. Origin/ws fetched read-only at 9698436c; T074/T075 workers inspected.
- T075 it9 active: 16 PLUTO ranks; measured aggregate ~14.6 physical-core equivalents / 64 over 2 s. Latest budget t_ns=678.4711. No ws writes or job changes.
- Monitor exit 0 (EVENTS none); T075 stalled-looking live job has 16 PLUTO ranks, sampled 114533.3 logical-core equivalents / 64 physical cores. No new handoff/ready card found.

- T074 damping tests 2/2 passed; six snapshots benchmarked. Outputs/report/handoff pushed to ws c3cf0471; Doppler conservation residual is not serialized.

- Fetched origin/ws; T069/T070 cards are not present in this checkout's tasks directory; incoming T074 benchmark note found and escalated to main thread. T074 benchmark finished exit 0; P1 diagnostic retry jobs terminal, no running P1 compute.
- monitor.py exit 10 for fresh T074 completion event; known alerts suppressed. No jobs or ws files changed.
