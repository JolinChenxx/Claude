---
id: T073
title: Performance critical-path audit and semantics-preserving acceleration
owner: codex
status: running
started: 2026-12-08T10:34:22+08:00
depends: [T072 it7 quick-look available]
milestone: D2
est_time: 1-3 h for profiling and safe engineering optimizations; solver speedup not assumed
priority: high (user authorized rapid delivery and workstation utilization on 2026-12-08)
---

## Goal
Reduce time-to-result without changing the registered physical model, numerical parameters, or output semantics. The user requests a 100x speedup; treat this as a target, not a promise. Keep scientific and provenance checks that catch plausible errors. Remove a test only if measured redundant, non-scientific, and replaced by cheaper equivalent coverage.

## Evidence at start
- No active PLUTO or MPI solver; only the long-lived capacity supervisor process.
- T071 and T072 jobs are mostly terminal; the T072 it7 G0wr quick-look outputs exist, while the task remains running and its full final v3 imaging and scorecard are pending.
- A fresh pytest run crashed in numpy.linalg.lstsq from lipsim.pipeline.metrics.decay_time with Windows fatal exception code 0xc06d007f; the isolated test also crashes with BLAS thread counts set to 1.
- The suite previously took about 56 s for 75 tests; suite-test removal alone cannot materially speed multi-hour solver or image jobs.

## Steps
1. Replace the two-variable least-squares call in decay_time with the algebraically equivalent centered-sum slope and intercept formula; preserve standard-error definition and return semantics. Add or retain tests for exact exponential, noisy fit, insufficient samples, and degenerate times as appropriate.
2. Run targeted test and the complete suite; capture durations and verify metric output against an independent scalar reference. Do not suppress the crashing test.
3. Profile the image hot path and the T072 it7 quick-look path without changing physics or imaging settings. Identify the largest measured CPU and wall-time hotspot and implement only semantics-preserving optimization with frame-wise numeric equivalence checks.
4. If profiler evidence shows process or worker starvation, tune only worker scheduling to the workstation's available physical cores and preserve the card's safety cap. Do not oversubscribe PLUTO or MPI or touch running jobs.
5. Report measured before and after timings, any remaining bottleneck, available CPU usage, and whether 100x is achieved. Preserve image and metric outputs and checksums for the baseline.

## Acceptance
- decay_time works on Windows without calling numpy.linalg.lstsq; expected results agree with the independent reference to relative error <= 1e-10 for well-conditioned fixtures.
- Full test suite passes; no tests are deleted unless individually justified and replaced.
- Any performance optimization includes before and after timing and frame or metric equivalence evidence; no change to physics, solver parameters, or preregistered quantities.
- Outputs and report are committed, and report is handed off for review.



## Execution log (2026-12-08 10:58 +08:00)
- Completed semantics-preserving `_formal` and OLS changes; full suite 69 passed, 11 skipped, 40.13 s. Synthetic transfer benchmark 1.075x with max relative difference 1.18e-13. No tests deleted.
- T072 G0wr it8 pair started and passed pre-MPI configuration checks; latest budgets are approximately 24 ns. It7 did not meet the mass-change criterion.
- First G0wrr retry was rejected by a helper whitelist before MPI, so no solver ran. Corrected wrapper/config started at 32 ranks under separate root `D:/sim_runs/T072_retry2`; target generation still starting. Intended aggregate allocation is 64 ranks.
- See `tasks/T073.report.md` and `results/T073/performance_bench.json`.
