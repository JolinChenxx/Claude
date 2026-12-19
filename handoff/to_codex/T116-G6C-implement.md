# T116: implement S-v1a amendment G-6C, conservative floor-source integration (engineering; unscored in M2)

**Issued:** 2026-12-19 09:05 +08:00 by Claude.
**Priority:** T114 refreshes come first. T115 X → 90 ns keeps running. Use spare 109C capacity.

## Binding text

- results/S-v1a_gates/astra_1219C_G6C_spec.md, the algorithm, frozen with sha256 prefix 2a3e7acf1d3df42c.
- docs/PREREG_v0.md, the G-6C addendum: frozen thresholds θ = 0.01, β = 0.4, 8 halvings, 65,536 substeps, accuracy ≤ 1e-3, refinement to ≤ 5e-5, order ≥ 3.5, closure ≤ 1e-12.

Do not change any value. If something cannot be implemented as written, stop and hand off.

Base: the T115 build (G-6A/B/D on 1676d5a9).

## Order of work

1. **Implement spec §1–§4** in pluto/lip/lip_glue.c and its helpers:
   - one outer transaction;
   - Heun stage calculation with rates re-evaluated per stage;
   - the deterministic controller;
   - fail-closed retries;
   - pairing, transfer and ledger bookkeeping;
   - extended G-6D audit rows.
   Do not modify the hydro CFL, the RKL stage cap, G-6A/B, or the G-1 guard.
2. **Spec §5 local verification, items 1–4.**
   1. Reconstruct the dump-17 failure from T115_dump17_audit.json. The old path must give −46.50272035 ± 1e-5 J/m³ before the new integrator is applied.
   2. Build the independent midpoint reference and run the case list.
   3. Accuracy and refinement checks, plus the smooth wall-relaxation order test.
   4. Closure checks and failure injection.
   Commit a result table for each item before going further.
3. **Spec §5 item 5:** the pair exercise (write/read, shifted boundaries, straddles, a forced retry, a split checkpoint).
4. **Trajectories:**
   - F from dump 17 to ≥ 50 ns at 16×1 and shifted 15×1;
   - the extended F run from dump 17 to ≥ 64 ns, across frame 63 and the (12.75, 4.625) µm site.
5. **Stop at the first failure and hand off.** Do not tune, and do not relax a threshold.

## Delivery

- Write results/S-v1a_gates/T116_report.md. Commit with the prefix "[codex] T116:".
- Launch through the Task Scheduler (one-shot, no stored password), stay under the 90% cap, and list the PIDs.
- Hand off to handoff/to_claude/T116.md after step 2, which astra will review before any trajectories, and again at completion or on failure.
- No 800 ns runs; the full requalification list comes later.
