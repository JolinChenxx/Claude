## 2026-12-13 23:14:46 +08:00 — routine workstation heartbeat
- Active runs: 295; latest budget rows: D:\sim_runs\T009\benchmark\default_n01: 100,2125,1465.15050269994,90.000000000000469,6536664082.1157475,5428672105.4031343,0.101325; D:\sim_runs\T009\benchmark\default_n08: 100,2125,1465.1505026999405,90.000000000000483,6536664082.1159477,5428672105.4031506,0.101325; D:\sim_runs\T009\benchmark\default_n16: 100,2125,1465.15050269994,90.000000000000483,6536664082.1159477,5428672105.4031525,0.101325; D:\sim_runs\T009\benchmark\default_n32: 100,2125,1465.1505026999382,90.000000000000142,6536664082.1158905,5428672105.4031639,0.101325; D:\sim_runs\T009\benchmark\default_n64: 100,2125,1465.150502699938,90.000000000000213,6536664082.1159477,5428672105.4031658,0.101325
- Measured PLUTO workers: 56 / 64; monitor.py reported actionable events (see task thread); no task/job/files changed.

## 2026-12-13 22:45:11 +08:00 | PlasmaPlume T074/T075/T076+ read-only heartbeat
- Active stage: T080_stage0 helper waiting; T071 capacity helper remains. No PLUTO/MPI ranks, imaging, or benchmark workers; measured host CPU averaged 0.4% (~0.3/64 core-equivalent; workers idle).
- Latest relevant completed budget t_ns=800 (T080 replay, T089 np8/np32); no active solver budget progress. Monitor exit 10 but only a new stale psTi T002 no-progress item; T089 failures are known. No new handoff or ready owner:codex T07* card; ws unchanged, untracked artifacts preserved.


## 2026-12-13 22:14:59 +08:00 | PlasmaPlume T074/T075/T076+ read-only heartbeat
- Active stage: T080_stage0 waiting for original x9; T071 capacity helper remains. PLUTO/MPI ranks 0/64; imaging/benchmark workers 0. Host CPU counters were uneven (2% and 100%), so core use is not attributable.
- T075 it9-it11 and T076 audited budgets are complete at t_ns=800 ns; no active solver progress. Monitor exit 10 surfaced only stale historical psTi T002 no-progress lines; no fresh PlasmaPlume FINISHED/CRASH/NaN. Existing handoffs are repeated; no unacknowledged ready owner:codex T07* card. Untracked artifacts preserved; ws untouched.



## 2026-12-13 21:44:13 +0800 | PlasmaPlume T074/T075/T076+ read-only heartbeat
- No PLUTO ranks, imaging or benchmark workers observed; measured host load 50% CPU average (~32/64 core-equivalent; per-CPU 0%/100%).
- Monitor exit 0 (47 known events only); no unacknowledged handoff or ready T07* card. Latest active-scope budget progress: none; completed budgets at 800 ns. ws untouched; untracked artifacts preserved.



## 2026-12-13 21:24:22 +0800 | PlasmaPlume-psTi T002 active / resource incident
- Tables SHA256SUMS verified; PLUTO build passed. M1?M6 reruns active with required `-dec 8 1`; M1 S1 budget currently t_ns=2.498 ns (M2 3.995, M4 4.495). M1c/images/remaining members not launched yet.
- Read-only process ancestry identified 3 concurrent M7 launches into the same output directory (one registered, two orphaned from my dispatcher race); 9 psTi mpiexec launchers total. Dispatcher helper stopped, simulations left untouched; handoff pushed on ws for exact-PID stop decision. No ns project files/run data/jobs touched.

- 2026-12-13 21:13:15 +08:00 | none | Routine heartbeat: monitor exit 0; no unacknowledged T07 ready card or handoff; T074+ PLUTO ranks 0, imaging/benchmark workers 0; CPU 39% (~25/64 cores); no active T074+ budget.csv found. Historical psTi workers remain outside PlasmaPlume scope.
- Monitor exit 0 (no new actionable events; known events only); latest fetched origin/ws is 2 commits ahead of local ws. No new unacknowledged handoff or ready T07* card detected; ws was not changed and untracked artifacts remain untouched.
- Active stage: T080_stage0 helper waiting for original x9 exit; legacy T071 capacity helper remains. No active PLUTO/MPI ranks, imaging or benchmark workers observed. Process CPU sample was unavailable. Latest relevant budget t_ns=800 (completed runs); T083 it16 remains at 29.49882 ns.
- Monitor exit 0 (no new actionable events; known events only); latest fetched origin/ws is 2 commits ahead of local ws. No new unacknowledged handoff or ready T07* card detected; ws was not changed and untracked artifacts remain untouched.
- Active stage: T080_stage0 helper waiting for original x9 exit; legacy T071 capacity helper remains. No active PLUTO/MPI ranks, imaging or benchmark workers observed. Process CPU sample was not successfully captured, so measured cores are unavailable. Latest relevant budget t_ns=800 (completed runs); T083 it16 remains at 29.49882 ns.
- T002 lock and blocked report pushed to ws (`ec36a6b`). PLUTO MPI/PVTE/TC build succeeded; table generation failed twice at 48 workers and once in a 2-worker diagnostic with BrokenProcessPool. No M1?M6/M1c simulation or imaging jobs launched; no budget/snapshot exists.
- T089 was not queried, changed, or stopped; retained the user's stated np8 allocation. No T002-ready work can proceed until table-worker failure is resolved.
- Active stage: T080_stage0 helper waiting for original x9 exit; T071 capacity helper parked. No PLUTO/MPI/imaging/benchmark workers; measured load snapshot ~1.3/64 core-equivalent.
- Latest relevant budget t_ns=800 (T089 np8/np32 and completed T075/T076 runs); no active solver budget progress. Monitor exit 0 (known historical DEAD/STALL events only); no handoff files or ready T07 cards. Untracked artifacts preserved; ws untouched.
- Active stage: T080_stage0 helper waiting for original x9 exit; T071 capacity helper parked. No PLUTO/MPI, imaging, or benchmark workers; measured host load 51% on one of 2 CPUs (~32.6/64 core-equivalent), tracked workers are idle helpers.
- Latest completed active-run budget t_ns=800 (T080 replay, T089 np8/np32); T080 stage0 helper has no active budget. Monitor exit 0 (no new events; 47 known); origin/ws fetched read-only, no new actionable handoff/ready card. Untracked artifacts preserved; ws untouched.## 2026-12-13 18:43:02 +08:00 | PlasmaPlume T074/T075/T076+ read-only heartbeat
- Active stage: T080_stage0 helper waiting; T071 capacity helper parked. No PLUTO/MPI, imaging, or benchmark ranks; measured host load 50.5% (~32.3/64 core-equivalent; no solver workers). Latest relevant completed budget t_ns=800 (T080 replay / T089); no active solver budget progress.
- Monitor exit 0 (no new events; 50 known). Fetched origin/ws read-only: no new handoff or ready T07 codex card. Preserved untracked artifacts; ws untouched.
- Active stage: T080_stage0 helper alive/waiting; no PLUTO ranks, imaging or benchmark workers. Measured host load 50% (~32/64 core-equivalent); only T080 helper PID 52820 is active among tracked workers.
- Monitor exit 0 (EVENTS none; 80 known); no new handoff/ready card detected on fetched origin/ws. Latest relevant completed budget t_ns=800; no active solver budget progress. Preserved untracked artifacts; ws untouched.
- Active stage: T080_stage0 helper waiting for original x9 exit; T071 capacity helper alive/parked. No PLUTO/MPI/image/benchmark workers; measured host CPU 0%, estimated core use 0/64.
- Latest completed run budget t_ns=800 (T089 np8/np32, T083); T080 stage0 has no active budget.csv. Monitor exit 0 (no events; 80 known); no unacknowledged handoff/new ready codex card. Existing untracked artifacts preserved; ws untouched.## 2026-12-13 16:44:25 +08:00 | T074+ PlasmaPlume read-only heartbeat
- T080 stage0 remains running but waiting for the original x9 exit; latest T080 replay budget is 800 ns (unchanged). No PLUTO/MPI/imaging/benchmark workers; measured CPU 0% (0/64 cores).
- Monitor exit 0; no fresh events (80 known). No new unacknowledged handoff/ready T07 card; no new actionable event. Legacy T071 capacity watcher remains alive/stale; left untouched.
- T080 stage0 remains running but waiting for the original x9 exit; latest T080 replay budget is 800 ns (unchanged). No PLUTO/MPI/imaging/benchmark workers; measured CPU 0% (0/64 cores).
- Monitor exit 0; no fresh events (80 known). No new unacknowledged handoff/ready T07 card; no new actionable event. Legacy T071 capacity watcher remains alive/stale; left untouched.
- Monitor exit 0 (EVENTS none; 81 known); origin/ws fetched read-only, 2 commits ahead of local; no unacknowledged handoff or ready codex T07* card. Existing untracked outputs preserved; ws untouched.
- Active stage: T080_stage0 helper waiting for original x9; T071 capacity helper alive/parked. No PLUTO/MPI, imaging, or benchmark workers. Measured CPU sample mean 0.6% (~0.4/64 core-equivalent). Latest relevant completed budget t_ns=800; no active solver budget progress.
- Monitor exit 0 (EVENTS none; 81 known); no new FINISHED/CRASH/NaN. Existing untracked artifacts preserved; ws not modified. No ready T07* card found in current tasks tree; 11 existing handoffs remain and are not new.
- Active stage: T080_stage0 helper waiting for original x9; P1 capacity.py helper alive/parked. No PLUTO/MPI ranks, imaging, or benchmark workers. Measured host CPU averaged 0.9% (~0.6/64 core-equivalent). Latest completed relevant budget t_ns=800; no active solver budget progress.
- Monitor exit 0; no new FINISHED/CRASH/NaN; inbox empty. Read-only origin/ws fetch; no ready actionable codex card. Existing untracked artifacts preserved.
- Active stage: T080_stage0 helper waiting on x9; no PLUTO/MPI ranks or imaging/benchmark workers. Measured simulation use 0/64 cores. Latest available relevant budget t_ns=800 (completed); T080 has no active budget.
- Monitor exit 0; no new FINISHED/CRASH/NaN. Handoffs T077闁炽儲褰?89 visible on origin/ws; queued one concise notice to the main thread. No ready owner:codex T07* card in origin task tree; ws untouched and untracked artifacts preserved.
- Active stage: T080_stage0.py waiting for original x9 and T071 capacity.py; no PLUTO ranks or imaging/benchmark workers. Measured host load 0% (~0/64 cores). No active T08* budget.csv; latest completed T089 np8/np32 and T087 restart checks at 800 ns / 60 ns.
- Monitor exit 0 (EVENTS none; 81 known); fetched origin/ws read-only. No new actionable monitor event, handoff, or ready owner:codex T07* card; one concise status notice queued to main for visibility. Local ws is 2 commits behind; untracked results preserved.
- Active stage: T080 stage0 waiting and T071 capacity helper. No PLUTO MPI ranks or imaging/benchmark workers; host CPU average 50.5%, estimated ~32/64 cores busy (system-wide, not attributable). Latest active-relevant observed budget t_ns: 800 ns (completed T080 replay/T089 np32 and np8); helpers have no active budget.csv progress.

