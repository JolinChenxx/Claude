## 2026-12-10 17:12 +08:00 | T077/T078 heartbeat + imaging handoff review
- Verified 4 live MPI parents / 64 PLUTO ranks: T077 it13 primary, it13b hedge, it12c r36; T078 r3. T077 it12c budget mtime advanced at 17:07 to 52.0 ns; T077 primary 176.50, hedge 97.50, T078 r3 60.50 ns. r1/r2 budgets are stale and no corresponding live processes were found.
- New `T077-imaging-checks.md` asks for ≤6-worker imaging/checks only after solver needs; deferred compute while all 64 ranks are active. Note remains in inbox. No process/job changes.
- No ready card observed in this check; origin/ws currently at 601d2dd5.
- 2026-12-10 17:05:46 +08:00 — T077/T078 monitoring; monitor exit 10, one new actionable STALL? T077_it12c (74 min, known script output; no new FINISHED/CRASH/NaN). No new handoff or ready T07 card (only existing T077 note/ready continuation state). Active stage: T077 it13 primary/hedge, it12c and r25/r36 branches; T078 it12 r1–r3; 64 PLUTO ranks / 64, 5 worker scripts, CPU 87.4% ≈56/64 core-equivalents. Latest t_ns: T077 it13 174.5, r25 it13 97.0, r36 it12 52.0; T078 r3 60.5 (r1 41.0, r2 37.5).
- 2026-12-10 16:38:01 +08:00 — T077/T078 monitoring; monitor exit 0, no new FINISHED/CRASH/NaN events and no new handoff/ready T07 card. Active stage: T077 it13 primary/hedges + T078 it12 r3; 64 PLUTO ranks (4×16), 5 worker scripts observed, CPU 73.5% ≈47/64 core-equivalents. Latest t_ns: T077 it13 128.0, r25 it13 85.5, r36 it12 43.0; T078 r3 50.5.


