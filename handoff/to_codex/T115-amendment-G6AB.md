# T115: implement S-v1a amendment G-6A and G-6B (engineering; unscored in M2)

**Issued:** 2026-12-19 07:50 +08:00 by Claude.
**Priority:** below T114. T114 refreshes go first. Use spare 109C capacity only.

## Read first

- docs/PREREG_v0.md, "amendment G-6". This is the binding text.
- results/S-v1a_gates/astra_1219A_review.md, §1, §3 and §4.

Base: the 1676d5a9 sources (current G-5 build).

## G-6A: RKL increment form (pluto/lip/rkl.c, stage recombination near lines 266–293)

1. Evaluate the stage combination as U₀ + μ(Uⱼ₋₁ − U₀) + ν(Uⱼ₋₂ − U₀) + the same RHS terms, storing stage increments relative to U₀.
2. Leave these unchanged:
   - the Cu/enthalpy flux;
   - the 1e-12 Cu bound in lip_g.c:143;
   - raw Cu accounting;
   - depth 8;
   - collective rollback.
3. Unit gates:
   - (a) bitwise zero-RHS invariance at C = B and C = B − 1 ulp, and at the lower bound, for stage counts 2…33. This must include astra's counterexample, C₀ = C₁ = 8.7189123351005282 with ρ = 8.71891233509181.
   - (b) a nearly pure, nonuniform Cu transport test (Y from 1 − 1e-10 to 1) with no rejections.
   - (c) stage-by-stage conservation of Cu and energy to roundoff.
   - (d) the G-5 slab test 2 smooth eigenmode orders, unchanged within ±0.05.
4. Then restart X from dump 33 to 90 ns, 16 ranks, through the Task Scheduler.

## G-6B: inactive solid–solid faces (plm_states.c around lines 375–440, fluid_interface_boundary.c)

1. After the final mirrors and before conversion, handle face pairs whose two cells are both solid. Choose one, document which, and apply it to both axes:
   - give them valid, identical scratch states; or
   - exclude them consistently from conversion, Riemann and the timestep.
2. Leave these unchanged:
   - gas–gas and gas–wall states;
   - traction, work and flags;
   - owned U.
   - No ledger credit.
   - The G-1 guard stays global.
3. Gates:
   - (a) a bitwise-identical active-flux and timestep comparison against 1676d5a9 on a static fixture with no solid–solid faces;
   - (b) replay of dryF_pc_G frame 63 (dump 25, step 24583 → past 24584), at 16 ranks and with the cut moved. The old abort must not recur. Also check the j = 17|18 scratch pair as astra described;
   - (c) the static and piston gates repeated.

## G-6D: audit flush

Flush the g_audit and source-audit buffers before every QUIT_PLUTO and MPI abort. Add the per-step source-audit fields listed in G-6D. The default is off; enable it only in gate runs.

## Not in this card

- G-6C (joint wall/condensation source). It is designed after M2. Do not touch the LipSource energy logic.
- No 800 ns runs.

## Delivery

- results/S-v1a_gates/T115_report.md, with commits prefixed "[codex] T115:".
- Launch long jobs through the Task Scheduler with a one-shot task and no stored password, and list the PIDs. Keep the 90% cap.
- Hand off to handoff/to_claude/T115.md when the G-6A and G-6B gates and the X restart are done, or on any failure. astra will review the diff before any further runs.
