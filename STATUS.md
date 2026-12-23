## 2026-12-24 01:07 +08 | SYNC_1223
- Third G3 diagnostic finished at 60 ns and passed the FINAL check. Pressure difference 0.11089 against 0.0125 ns, observed order 0.822. Report pushed.
- S1/S2 and W-lo/W-hi 60 ns checkpoints pushed. S0 is running at about 46 ns. All five 800 ns members continue in Task Scheduler.
- Pending S0 at 60 ns, then 200/400 ns checkpoints and paper exports at completion. Routine cards deferred to the user-directed work.

## 2026-12-24 00:17 +08 | SYNC_1223
- W-off passed. W-lo and W-hi are both running beyond 40 ns. S1/S2 are above 45 ns, S0 above 25 ns, and the 0.0125 ns diagnostic above 45 ns.
- C1 paper frames, selected fields and the byte-exact it15 budget were pushed. The recent host CPU samples after S0 launch peaked at 63.05%.
- User-directed SYNC_1223 runs take precedence over routine cards.

## 2026-12-23 23:43 +08 | SYNC_1223
- 1223-O accepts the G3 mode aliases. S1/S2 are running, W-off is above 54 ns, and the 0.0125 ns diagnostic is above 32 ns.
- S0 is registered. W-pair admission is first and awaits the W-off terminal byte comparison.
- Routine cards are deferred for the user-directed runs.

## 2026-12-23 23:21 +08 | SYNC_1223
- Four TDM gates pass with the registered ending adjudication. G3 endings pass, but the frozen scorer fails both manifest modes. S1, S2 and S0 held.
- W-off matched C1 through 39.99998 ns. W lo/hi still held pending terminal comparison.
- User-directed SYNC_1223 work takes precedence over routine cards.

## 2026-12-23 21:37 +08 | SYNC_1223
- C1 complete at 800 ns. Plume montages, scorecard, temperature, energy and feedback evidence pushed to ws. X/F L13 surface exports pushed.
- Four TDM 60 ns controls active near 30 ns with all available budget rows byte-identical. Two G3 runs active at risk and unopened. No 800 ns starts.
- User-directed SYNC_1223 scoring and monitoring takes precedence over routine cards.

## 2026-12-23  UTC+8
- card: SYNC_1223 gates
- G2 8341 valid2 is running at solver 4.349984e+01 ns. C1 is running at solver 8.699999e+01 ns. 32 PLUTO ranks are active.
- First G2 attempt failed before solver launch because Git was absent from scheduled-task PATH and is excluded. No G1/G3 or 800 ns members started.

## 2026-12-23 16:57 +08 | P2_AUDIT

Read-only inventory pushed to ws as 53879819. No Windows PlasmaPlume solver present. WSL F_L13_mC PID 6982 at 701 ns, ~5.70 ns/h, ETA ~2026-12-24 10:08 +08. WSL X_L13_mC reached 800 ns; F_L13 mode A PID 1202 ended at 648 ns with events.h assertion. T123 A1b/A2b completed 800 ns. Cu MD PID 67632 untouched.
No task card started because the explicit P2_AUDIT request occupied this pass; ready-card queue was not reassessed.

## 2026-12-22 19:32 +08 | T119 / T123

T119 Step 4 closure package on ws at b56a0cd1 for astra review. T123 dump-18 observer complete, pushed at 3915ca30. 46 ns and 800 ns campaign gates held.
A1b diagnostic MPI 21368 through complete dump 28 (69.99905 ns). Cu MD MPI 67632 undisturbed.

[2026-12-22 17:34:55 +08:00] T123 A1b MPI 21368 on 16 x 1, A2b provisional MPI 3208 on 32 x 1. A2b passed 328 ns; the 278 and 328 exports are on ws. T119 integrated folds and combined H.1 fixtures archived. Dump 14 combined cuts and reference 16-rank exact phase checks passed. Reference 15 MPI 72116 and combined observer 15 MPI 39260 active. 46 ns and 800 ns two-way gates held.

[2026-12-22 17:03:20 +08:00] T123 A1 MPI 12284 and A2 provisional MPI 34220 active. A2 complete through 222.49 ns. Its 178 ns export passed the T100 schema check. T119 combined legal straddle, no-receiver, fifth-cover and short native split checks passed. Late-source smoke is active. No 46 ns or 800 ns two-way gates launched.

[2026-12-22 07:10:30 +08:00] T121 1222-B at 9d30e630. Checked captions and descriptive Fig. 4d1 overlay. T120 continuation paused, T119 active pair passed per latest report. Assigned review only, no jobs changed.

[2026-12-22 07:07:42 +08:00] T114 trigger-c refresh archived. T117 Step 3b gates verified, observer and replay-off tasks idle. Frozen T117 closed. T119 isolated checks resumed.

[2026-12-22 07:07:13 +08:00] T120 L-1 continuation paused. T119 resumed: all five build hashes verified, combined active pair passed (MPI 46660 and 65368), native split queued. 46 ns and 800 ns held.

[2026-12-22 07:04:57 +08:00] T095 crown F_L13/F_L13_mC active at 639/453 ns in crown.log. Neither run has budget.csv. T120 hydro terminal at 800 ns, scheduler idle. T119 heavy work deferred.
Host CPU 22.7% (14.5/64 normalized core equivalents, three samples). 0 live PLUTO ranks, 2 crown jobs, 0 PlasmaPlume imaging or benchmark workers observed.
Monitor exit 0. No new actionable event, unacknowledged handoff, or ready T07x card.

[2026-12-22 07:02:44 +08:00] T120 it0 terminal at 800 ns with full archive and Mode C results. T120 scheduler idle. T119 heavy work deferred.

[2026-12-22 07:02:08 +08:00] T117 X terminal verified: MPI 70180 exit 0, 90 ns at step 69949. Frames 85/86 and terminal handoff already archived.

[2026-12-22 06:58:06 +08:00] T120 it2 quarter-step accepted. Observables and all Mode C terminals archived and handed off. T120 scheduler idle; 11:00 summary pending. T119 heavy work deferred.

[2026-12-22 06:47:50 +08:00] T120 it0 terminal at 800 ns with full archive and Mode C results. T120 scheduler idle. T119 heavy work deferred.

[2026-12-22 06:43:08 +08:00] T120 it2 quarter-step accepted. Observables and all Mode C terminals archived and handed off. T120 scheduler idle; 11:00 summary pending. T119 heavy work deferred.

[2026-12-22 06:38:27 +08:00] T120 1222-A at fe8f5808. All four hydro evaluations and twelve mode C runs reached 800 ns. Verified trial selections, metrics and both delivery figures. Assigned review only, no jobs changed.

[2026-12-22 06:37:31 +08:00] T114 trigger-c refresh archived. T117 Step 3b gates verified, observer and replay-off tasks idle. Frozen T117 closed. T119 heavy work deferred.

[2026-12-22 06:35:03 +08:00] T095 crown F_L13/F_L13_mC active at 637/451 ns in crown.log (no budget.csv in either run directory). T120 scheduler idle; hydro budgets at 800 ns. T119 heavy work deferred.
Host CPU 12.8% (8.2/64 normalized core equivalents, three samples). 0 live PLUTO ranks, 2 crown jobs, 0 PlasmaPlume imaging or benchmark workers observed.
Monitor exit 0. No new actionable event, unacknowledged handoff, or ready T07x card.

[2026-12-22 06:32:41 +08:00] T120 it0 terminal at 800 ns with full archive and Mode C results. T120 scheduler idle. T119 heavy work deferred.

[2026-12-22 06:32:04 +08:00] T117 X terminal verified: MPI 70180 exit 0, 90 ns at step 69949. Frames 85/86 and terminal handoff already archived.

[2026-12-22 06:28:30 +08:00] T120 it2 F/X L12 exited 0 at 800 ns, Linux PIDs 39511/39532. All observables and Mode C terminals handed off. T120 scheduler idle. T119 heavy work deferred.

[2026-12-22 06:17:44 +08:00] T120 it0 terminal at 800 ns with full archive and Mode C results. it2 observables handed off. T119 heavy work deferred.

[2026-12-22 06:13:03 +08:00] T120 it2 Mode C F L12 PID 39511 at 683 ns and X L12 PID 39532 at 584 ns. L11 and observables handed off. T119 heavy work deferred.

[2026-12-22 06:07:28 +08:00] T114 trigger-c refresh archived. T117 Step 3b gates verified, observer and replay-off tasks idle. Frozen T117 closed. T119 heavy work deferred.

[2026-12-22 06:04:51 +08:00] T120 it2_a025 hydro budget t_ns=800; Mode C F_L12/X_L12 at 544/434 ns in crown.log. T095 F_L13/F_L13_mC at 635/448 ns in crown.log. T119 heavy work deferred.
Host CPU 44.5% (28.5/64 normalized core equivalents, two samples). 0 live PLUTO ranks, 4 crown jobs, 0 PlasmaPlume imaging or benchmark workers observed.
Monitor exit 10 (unchanged terminal budget and new metrics files). No new actionable event or handoff. No ready T07x card.

[2026-12-22 06:02:39 +08:00] T120 it0 terminal at 800 ns with full archive and Mode C results. it2 observables handed off, Mode C dispatcher active. T119 heavy work deferred.

[2026-12-22 06:02:03 +08:00] T117 X terminal verified: MPI 70180 exit 0, 90 ns at step 69949. Frames 85/86 and terminal handoff already archived.

[2026-12-22 05:58:40 +08:00] T120 it2 observables and four-row PNG handed off. F L11 PID 39550 exit 0 at 800 ns, handed off. F L12 PID 39511 and X L12 PID 39532 running. T119 heavy work deferred.

[2026-12-22 05:47:42 +08:00] T120 it0 terminal at 800 ns with full archive and Mode C results. it2 collector and Mode C dispatcher active. T119 heavy work deferred.

[2026-12-22 05:43:46 +08:00] T120 it2 X L11 PID 39578 exit 0 at 800 ns, handed off. F L11/L12 39550/39511 and X L12 39532 running; imaging 71/121 (25384). T119 heavy work deferred.

[2026-12-22 05:37:26 +08:00] T114 trigger-c refresh archived. T117 Step 3b gates verified, observer and replay-off tasks idle. Frozen T117 closed. T119 heavy work deferred.

[2026-12-22 05:35:01 +08:00] T120 it2 quarter-step hydro complete (budget.csv t_ns=800). Imaging active with 4 workers. Mode C F_L11/F_L12/X_L11/X_L12 at 367/151/401/141 ns. T095 F_L13/F_L13_mC at 633/446 ns (crown.log).
Host CPU 71.1% (45.5/64 normalized core equivalents, two samples). 0 live PLUTO ranks, 6 crown jobs, 0 benchmark workers observed.
Monitor exit 0. No new actionable event or unacknowledged handoff. No ready T07x card.

[2026-12-22 05:32:36 +08:00] T120 it0 terminal at 800 ns with full archive and Mode C results. it2 collector and Mode C dispatcher active. T119 heavy work deferred.

