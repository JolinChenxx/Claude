## 2026-12-10 20:08:04 +08:00 | PlasmaPlume read-only heartbeat
- monitor.py exit 0 (EVENTS: none); fetched origin/ws read-only at 5c98cb1a. No ready T07 card. Existing T077-imaging-ab.md is already acknowledged by the 19:55 capacity watcher; no new handoff event, so no main-thread alert.
- Active: T077 it13 primary 777.498 ns, hedge 727.985 ns, r36 it12 138.987 ns; T078 it12 r3 219.499 ns. T078 r1/r2 budgets are stale and have no matching live rank groups. 64 PLUTO ranks / 64 across 4 MPI groups; 5 related Python workers; sampled CPU 94% ≈60.2/64 core-equivalents. No jobs/cards changed.

## 2026-12-10 19:55 +08:00 | T077 imaging A/B queued on capacity release
- Pulled ws `5c98cb1a`; verified restored imaging source decodes as UTF-8 with expected mojibake markers absent. Incoming A/B note specifies 3 members × 3 variants, max 16 workers, launch at first solver completion.
- Current load remains 64 PLUTO ranks / 4 MPI groups. Started background watcher `T077_imaging_ab_watch` (one controller process); it waits for one tracked solver job to exit and rank count ≤48 stably, then runs the nine 16-worker imaging variants sequentially, writing report/handoff and pushing on completion. No solver or imaging process changed/launched yet.
- Watcher and runner are under `D:\sim_tools`; output raw files go to `D:\sim_runs\T077_imaging_ab`. Existing handoff remains until work completes.


## 2026-12-10 19:50 +08:00 | T077 imaging checks (partial)
- Consumed imaging-checks handoff: added optional subpix 1/4 ray sampling, default 1 path remains exact; focused tests 2 passed. Read-only Stark catalog enumeration for band b found 14 wavelength matches (6 Cu I, 6 Cu II, 2 Cu III), differing from review note's stated 3+11; reported discrepancy without changing Stark logic.
- Existing one-ray baseline ratios/n_sat recorded in results/T077/imaging_checks.md. Four-ray rerender deferred: 64 PLUTO ranks remained active at check; handoff required <=6 workers after solver needs. No jobs stopped/changed.
- ws commit ff40805e pushed; handoff moved to to_claude pending capacity and catalog-count reconciliation.



## 2026-12-10 19:36:53 +08:00 — T077 imaging check
- Monitor exit 0; no new actionable monitor event. T077 imaging-check handoff is present; no T07 ready cards.
- Active stage: T077 it12 convergence / imaging-check handoff; latest reported solver progress budget t_ns=800.000 ns.
- CPU core use: 64 physical cores available; process sampling omitted in this pass.



## 2026-12-10 19:07:26 +08:00 | PlasmaPlume heartbeat
- Read-only monitor exit 0; 64 PLUTO ranks / 64 cores, 4 MPI jobs; sampled total CPU 51% (~33/64 core-equivalents). Stage: T077 it13 primary/r25 hedge, it12 r36; T078 it12 r3. 
- Latest recent budget t_ns: it13:4.844836e+002, it13:4.359993e+002, it12:7.999862e+001, it12:1.609822e+002. Existing T077-imaging-checks handoff remains; no ready T07 card or new handoff; no jobs changed.




## 2026-12-10 18:40:55 +08:00 | heartbeat
- Read-only monitor exit 0 (EVENTS: none; known alerts not escalated). Active PLUTO: 64 ranks / 64 cores across T077 it13 primary+hedge+it12c and T078 r3; Python imaging/capacity workers present. Latest t_ns: T077 it13 358.0, hedge 318.0, it12c 73.5; T078 r3 117.0 (r1/r2 stale).
- Existing T077-imaging-checks handoff remains pending; no new actionable handoff or ready T07 card; no jobs/cards changed.




## 2026-12-10 18:10 +08:00 | T077/T078 live-state verification
- Verified 4 live MPI parents / 64 PLUTO ranks: T077 it13 primary, it13b hedge, it12c, and T078 r3. Latest budgets/mtime at 18:07: it13 281.99 ns, hedge 189.99 ns, it12c 66.50 ns, T078 r3 79.99 ns. T078 r1/r2 budgets remain stale from 15:07/15:06 and have no matching MPI processes; not active.
- it12c is progressing, despite monitor STALL? event. Pending `T077-imaging-checks.md` still deferred until solver capacity frees; no processes changed.




## 2026-12-10 17:12 +08:00 | T077/T078 heartbeat + imaging handoff review
- 2026-12-10 18:07:49 +08:00 — T077/T078 read-only heartbeat; monitor exit 10, actionable T077_it12c STALL? and queued one main-thread alert. Active: T077 it13 primary/hedge + it12c, T078 r1–r3; 64/64 PLUTO ranks. Latest budget t_ns: T077 it13 280.5, r25 it13 188.5, r36 it12 66.5; T078 r1 41.0, r2 37.5, r3 80.0. Existing T077 imaging handoff retained; no jobs changed.
- Verified 4 live MPI parents / 64 PLUTO ranks: T077 it13 primary, it13b hedge, it12c r36; T078 r3. T077 it12c budget mtime advanced at 17:07 to 52.0 ns; T077 primary 176.50, hedge 97.50, T078 r3 60.50 ns. r1/r2 budgets are stale and no corresponding live processes were found.
- New `T077-imaging-checks.md` asks for ≤6-worker imaging/checks only after solver needs; deferred compute while all 64 ranks are active. Note remains in inbox. No process/job changes.
- No ready card observed in this check; origin/ws currently at 601d2dd5.
- 2026-12-10 17:05:46 +08:00 — T077/T078 monitoring; monitor exit 10, one new actionable STALL? T077_it12c (74 min, known script output; no new FINISHED/CRASH/NaN). No new handoff or ready T07 card (only existing T077 note/ready continuation state). Active stage: T077 it13 primary/hedge, it12c and r25/r36 branches; T078 it12 r1–r3; 64 PLUTO ranks / 64, 5 worker scripts, CPU 87.4% ≈56/64 core-equivalents. Latest t_ns: T077 it13 174.5, r25 it13 97.0, r36 it12 52.0; T078 r3 60.5 (r1 41.0, r2 37.5).
- 2026-12-10 16:38:01 +08:00 — T077/T078 monitoring; monitor exit 0, no new FINISHED/CRASH/NaN events and no new handoff/ready T07 card. Active stage: T077 it13 primary/hedges + T078 it12 r3; 64 PLUTO ranks (4×16), 5 worker scripts observed, CPU 73.5% ≈47/64 core-equivalents. Latest t_ns: T077 it13 128.0, r25 it13 85.5, r36 it12 43.0; T078 r3 50.5.
