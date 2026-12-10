[2026-12-10 20:49 +08:00] card: T077-imaging-ab. Investigated the prior watcher failure: wrong module entry caused a no-op first attempt, then an image-worker NameError (`subpix` undefined); preserved both failed-attempt logs, fixed configured subpix propagation in `src/lipsim/image/run.py` (commit d45a2b89; UTF-8), py_compile passed; pytest collection still crashes in NumPy leggauss with Windows 0xc06d007f even with BLAS threads=1. Relaunched corrected A/B driver in background; T060 variant A now imaging with 16 workers. Active load: 32 PLUTO ranks (T077 r36 it12 186.99 ns; T078 r3 it12 327.98 ns) + 16 imaging workers = 48/64; T075 untouched. No other ready card started.

[2026-12-10 20:41:20 +08:00] card: none (heartbeat). monitor exit 10: new FINISHED T077_imaging_ab_watch exit 1 and T077 it13 completions; handoff T077-imaging-ab pending. Active PLUTO workers; total CPU sample ~75.9% (core count unavailable); latest t_ns: T077 it12b=800, it13=800, r25 it13=800, r36 it12=179.5. No ready codex card started; no card claim/job changes.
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


