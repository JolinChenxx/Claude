## 2026-12-12 05:26:20 +08:00 | T081 A7 scoring and image launch
- Pulled A7. Rescored the five records, ran decide (no dispatch), computed the it15/it16 pressure-defect split, and pushed these outputs at ws 445ce2e2. Reconstructed three run-local convergence records from driver records/source metadata; details and initial exceptions are documented in results/T081/rescore_a7.md.
- Started strict v3 band-b +28 ns imaging/shock jobs for a050_r2 it16 (16 workers; 16/154), a0125_r2 it16 (16 workers; 19/154), and it17 (16 workers; 19/154). No solver ranks active; no hydro trial started. Figures/scorecards/handoff pending natural image completion.

## 2026-12-12 05:11:27 +08:00 | PlasmaPlume read-only heartbeat
- monitor.py exit 0; new event lines: 0. Handoff inbox: 7; ready T07 cards: 0. No workstation actions taken.
- Active stage: T080/T081 orchestration and replay verification; 0 PLUTO ranks, 0 imaging/benchmark workers; measured aggregate workload CPU approximately 0.1/64 physical cores.
- Latest budget t_ns by recent active outputs: 
replay=800; it16=800; it17=800; it16=800; it16=800; it16=60.49834; it16=50.49971; smoke_on_20ns=20; smoke_off_20ns=20; T079_replay_x9=642.4932; it16=480.4829; test_moving_wall_restart_requi0=0.0003
.

- T080 stage0 active; T081 a0125/a050 runs active. Monitor exit 0, EVENTS: none; inbox empty and no T07 ready cards available on origin/ws.
- Measured PLUTO MPI ranks: 0 observed; Python worker processes: 2. T080 replay latest t_ns=800; T081 active branches t_ns=50.5 and 60.5; replay branches=800.
- Routine event-trigger check: monitor.py exit 0; EVENTS none (no fresh alerts). No handoff/to_codex files; no T07* ready card. No message queued to the main thread.
- Active stage: T080 Stage 0 replay finished at 800 ns; T080 supervisor and capacity worker processes remain. PLUTO ranks 0; imaging/benchmark workers 0. Measured workload CPU 0/64 physical cores in a 2-second sample (PowerShell alone ~0.55 core).
- Latest relevant budgets: T080 replay 800.0 ns; T081 a050_r2 800.0 ns; T081 a0125_r2 800.0 ns; T078 it17 800.0 ns. ws unchanged; pre-existing untracked files left untouched.

- Monitor exit 0 (EVENTS none); no jobs or files changed. Pending handoffs remain in the repository; no new ready-card action was taken on a clean monitor pass.
- Monitor snapshot: 16 PLUTO ranks active; T080 replay at 732.5 ns. T078 it17 and both T081 r2 trials show terminal budget rows at 800 ns; deferred follow-up awaits a monitor event/escalation.

- 2026-12-12 03:40:03 +08:00 — PlasmaPlume T080/T081 stage: monitor exit 0, no new events; 16 PLUTO ranks + T080 workers; CPU load avg 50.5% (not core count); T080/replay t_ns=732.5. No new ready T07 card or handoff.
- T080 stage 0 replay active: 16 PLUTO ranks; T080 supervisors and P1 capacity worker present; no imaging/benchmark worker identified. CPU sample ~0.1/64 core-equivalents (2 s counter delta; likely idle). T080 replay latest t_ns=732.00 (unchanged); T075/T076 latest runs inspected are complete at 800 ns.
- Monitor exit 10; output includes historical DEAD/FAIL/STALL records. No new unacknowledged task handoff or ready T07 card found; no main-thread message sent. ws is unchanged from fetched origin/ws; no jobs or ws files modified.
- T080 stage 0 replay: 16 live PLUTO ranks, ~11.5/64 task CPU core-equivalents (2 s sample), no imaging/benchmark worker identified. Replay t_ns=732.00 (unchanged); T081 stage 1 r2 trials at 800.00 ns each, originals stopped at 50.50 and 60.50 ns.
- Monitor exit 0 (85 known); handoffs already reported, no T07 ready card. No jobs or ws files changed.
- Monitor exit 10 with historical/known failure records and pending T079–T082 handoffs; no ready card with satisfied dependencies was started. No solver or worker changed.
- Live snapshot from heartbeat: one 16-rank PLUTO job plus workers; CPU sample ~12.4/64. Latest budgets: T080 replay 732.0 ns; T081 a050 60.5 ns; a0125 50.5 ns. Remote state was available on this pass.
- 2026-12-12 02:10:41 +08:00 — T080/T081 active: stage 0 replay and P2SR sensitivity runs monitored; monitor.py exit 10 (actionable events/handoffs queued to main thread). PLUTO: 16 ranks; worker/capacity Python processes present; measured task CPU sum 1243% (~12.4/64 cores). Latest budget t_ns: T080 replay 731.9999; T081 a0125 50.49971; T081 a050 60.49834.
- 2026-12-12 01:40:13 +08:00 (UTC+8): T074/T075/T076+ read-only heartbeat; monitor exit 10, no new events (NO PROGRESS T080 replay and T081 a0125_r2 known); handoff inbox empty; no actionable T07 ready card on origin/ws. Active: T080 replay stage0, T081 solves; 16 PLUTO ranks, measured process CPU not interval-comparable (~20 process count; 16 ranks); latest t_ns T080 replay=731.5, T081 a0125_r2=800, a050=60.5, a050_r2=800, a0125=50.5.
- 2026-12-12 01:10:23 +08:00 (UTC+8): none; read-only heartbeat, monitor exit 10 with only known events (83); no unacknowledged T07 handoff/ready card. Active T080 replay stage0 (supervisor+16 PLUTO ranks), T071 capacity and T080 overlap supervisors show stale STALL?; live solver CPU sample ~9.9/64 core-equivalents (PLUTO ranks 16, Python supervisors 3); imaging/benchmark workers none identified. Latest active budget: T080 replay t_ns=731.5; T078 it17=800.
- 2026-12-12 00:41:08 +08:00 (UTC+8): none; heartbeat checked monitor (exit 10, only previously-known events), no new handoff/ready T07* card; PLUTO 16, Python 3; CPU sample unavailable.
- 2026-12-12 00:40:47 +08:00 (UTC+8): none; heartbeat checked monitor (exit 10, only previously-known events), no new handoff/ready T07* card; PLUTO 16, Python 3, total CPU ~0% (~0/64 physical cores).
- 2026-12-12 00:08:56 +08:00 — T077/T079/T080–T082 monitoring only; monitor surfaced historical DEAD/FAIL/DONE entries, no new-event classification confirmed. Active solver ranks: 48 pluto.exe (3 MPI launches); CPU-core equivalent sampled approximately unavailable due counter call issue; latest active budget rows include T081 it16=60.498 ns, T077 r25 it16=480.483 ns, T079 replay=642.493 ns. No ready codex card in visible T07* metadata; handoff notes present and reviewed.
- monitor.py exit 0; EVENTS none (83 known-only); no new actionable handoff/ready card, so no main-thread message sent.
- Active stage: T078 it17, T080 replay/stage0, T081 a050/a0125 restart trials, T082 restore verification; 64/64 PLUTO ranks (4 MPI launchers), system core use not sampled this pass.
- Latest observed budgets: T078 it17 530.48 ns; T080 replay 730.50 ns; T081 a050 r2 762.49 ns; T081 a0125 r2 414.48 ns.
- monitor.py exit 0; EVENTS none (known-only alerts), no new actionable handoff or ready codex card; no main-thread message sent.
- Active supervisors: T078/T080/T081/T082; 68 PLUTO/MPI processes observed. Total processor sample 41.8% = 26.7/64 core-equivalents.
- Latest budget t_ns observed: T078 it17 329.99; T080 replay 725.99; T081 a050 r2 553.99; T081 a0125 r2 253.98. No ws files or jobs changed.
- All four retroactive dispatch checks and both scores passed with A6 at b1c1ad88; 8 targeted tests passed. Published on ws at 6b1d9f82.
- 64/64 PLUTO ranks: T078 it17 278.0 ns, T081 a050 r2 490.0 ns, T081 a0125 r2 212.0 ns, T080 replay 695.5 ns. The three overnight trials have not finished; no new trial authorized or started.
