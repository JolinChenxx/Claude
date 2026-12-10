- 2026-12-10 16:08:49 +08:00 — T078/T077 monitoring; monitor exit 10, new no-progress events T078 r1/r2; active stages: T077 it13 and T078 r3. Measured PLUTO ranks: 64/64 cores; host CPU load avg 86.5%. Latest t_ns: T077 it13 95.50, r25 it13 78.50, r36 it12 32.50; T078 r1 41.00, r2 37.50, r3 40.00. No actionable ready T07 card or handoff note.
## 2026-12-10 15:52 +08:00 | T077 it12c launch
- Followed and consumed the it12c handoff; launched v1x7 single-iteration batch from it11 into clean `pe2_thin_G0wr_r36/it12`, relax 0.36, 16 ranks (`-dec 16 1`), no it13 chained. Job `T077_it12c` is running; budget reached 11.85 ns.
- T077 it13 primary/hedge at 87.50/75.50 ns; T078 r3 at 33.50 ns. Active PLUTO ranks: 64/64 (4×16); no imaging observed.
- Handoff consumption pushed on ws as `dd4fa09a`. No existing solver was stopped or modified.
## 2026-12-10 15:42 +08:00 | T078 v1x9 gate / clean r3 relaunch
- Per user ruling, full `pytest -q` rerun with OPENBLAS/MKL threads=1 still terminates in NumPy `0xc06d007f` during collection; standalone image tests passed 16/16 and direct Legendre check passed.
- Launched T078 Picard r3 in clean `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it12`, 16 ranks, seeded from it11; budget had advanced to 28.5 ns at latest check. T077 it13 primary/hedge remain active, 32 ranks. No real assertion failure; r1/r2 retained.
- ws report/handoff pushed as 5301a1e2; no other jobs touched.
## 2026-12-10 15:36:49 +08:00 | T077/T078 heartbeat
- Active stage: T077 it13 primary/hedge and T078 it12 r3; 48 live PLUTO ranks (3 mpiexec workers). Imaging/benchmark workers: 0 observed. Measured total CPU: 80% (~51/64 core-equivalents).
- Latest budget.csv t_ns: T078 r3 24.50 ns; T078 r2 37.50 ns (finished FAIL); T077 r1/r25 latest 80.50/72.00 ns. monitor.py exit 10; new FINISHED T078_picard_r2 queued to main thread. No new handoff or ready T07 card.
- No ws/card/job changes; untracked artifacts untouched.
 
## 2026-12-10 15:08:25 +08:00 | T077/T078 heartbeat
- Active stage: T077 primary/hedge it13 plus T078 v1x9 it12 r1/r2; 64 live PLUTO ranks total. Imaging/benchmark workers observed: 0. Measured total core use: 48.7/64 core-equivalents.
- Latest budget.csv t_ns: T078 r1 40.00, r2 37.50; T077 primary 64.50, hedge 60.50. monitor.py exit 0; EVENTS none (40 known). New unacknowledged T078 handoff queued to main thread; no ready T07 card in origin/ws.
- No jobs/cards/ws changed; untracked artifacts untouched.
 
## 2026-12-10 14:55:30 +08:00 | T077/T078 status
- T077 it12/it12b frame pairs were pushed at 681ba377; recreated hedge convergence JSON + handoff pushed at 10c3dd12. Hedge reached 800 ns with rc 0 but fails the gate (absorption −46.86%, source mass −28.80%, pwall L2 0.743, tau L2 0.108).
- v1x9 build exists from approved source. T078 has two concurrent fresh it12 directories (r1/r2, ~33.5/30.5 ns), alongside T077 it13 primary/hedge (~60.5/57 ns): 64 PLUTO ranks total. No image workers; no run stopped because no stop instruction authorizes it.
- T078 handoff remains for completion of testing and run review; no further solver launched. Untracked raw/output artifacts left untouched.
 
## 2026-12-10 14:35:27 +08:00 | T077/T078 heartbeat
- Monitor exit 10: fresh FINISHED failures T078_picard/r1 and v1x9_tests/r1/r2; unacknowledged T078 handoff requests confirmation after imagery frees cores. Alert queued to main thread.
- T077 it13 primary/hedge active at 78/81 ns; T078 r2 active at 25.50 ns. 16+16+16 PLUTO ranks; measured CPU 72.4% (~46/64 cores).
- No ws edits or job changes; untracked artifacts untouched.
 
## 2026-12-10 14:05:32 +08:00 | T077 it13 heartbeat
- Monitor exit 10; repeated historic/known events only, no new FINISHED/CRASH/NaN. New unacknowledged handoff T078 requests v1x9 confirmation; it12/it12b imagery has freed cores.
