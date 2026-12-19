# T116 independent ruling 1219-H | Final substep at a rounding tie

2026-12-19 UTC+8 · ws 89edf0c8 · Reviewed 54aa40ec, the saved MPI failure and the archived lengths. Offline arithmetic only. No build, solver, fixture launch or code change.

**Accept the exact scheduled remainder on either side of H within the existing symmetric coverage test, subject to all physical checks.** No overshoot governs the proposed interval and its logical endpoint. The compensated sum audits the lengths actually used. Its rounded head can finish one ulp above or below H. Keep that signed result and the compensation. Only the logical endpoint becomes H. This is an arithmetic correction within G-6C. T116 remains blocked until the corrected checks and valid native reader pass.

## Why the straddle failed

The [first miss](T116_report.md#L228) is confirmed by `D:/sim_runs/T116/coverage_pair_geometry/straddle/{floor_audit_0.csv,pluto.0.log,outcome.json}`. PID 7288 exited 1 on rank 0 at (29,3), step 0, RK stage 2. It had two attempts, two acceptances and zero rejections. The [clock guard](../../pluto/lip/lip_floor_integrator.h#L208) failed before the third Euler attempt. The source cell is distinct from the straddle receiver (9,4). This failure gives no verdict on packet fractions.

Let S = covered, c = compensation, and u = ulp(H) = 3.1554436208840472e−30 s here. [The adder](../../pluto/lip/lip_floor_integrator.h#L74) uses h − c. Its two-word estimate is S **minus** c. It is generally an approximation to the exact sum of the input lengths.

* H = 2.0000000000000006e−14 s, S = 1.4815082839586393e−14 s, c = −u/2. The terminal last_s and last_h recover both prior lengths because there was exactly one earlier step starting at zero.
* R = H − S = 5.1849171604136135e−15 s is exactly representable here. It is the active bound. The recorded gross thermal limit is about 7.45838e−15 s. The candidate fully consumes R.
* The **exact** sum of the three binary64 lengths is H + u/2. H has an odd low bit. Round-to-nearest-even gives the tentative head T = H + u and new compensation d = +u/2. Testing T ≤ H fails. Testing T − d ≤ H in exact arithmetic also fails. The two-word comparison alone cannot repair this case. The registered bound is 8εH ≈ 11.259u.

My [1219-G instruction](astra_1219G_review.md#L49) left the final guard underspecified. The successful prefix tests did not expose this tie. In an independent integer sum of the binary64 lengths from `D:/sim_runs/T116/coverage_1219g/partitions.txt`, retaining each prefix and replacing only its final length by H − S, all 546 compensated heads and correctly rounded sums equal H. **264 exact sums are above H, 280 below and two equal.** The exact errors span −253/512 to +249/512 ulp(H). Demanding an exact one-sided length sum would change the meaning of the [symmetric coverage gate](astra_1219C_G6C_spec.md#L94) even for previously passing partitions.

## Exact rule to implement

Use binary64 round-to-nearest, ties-to-even. The [registered controller and acceptance rule](astra_1219C_G6C_spec.md#L49) govern the physical interval. [PREREG lines 1595–1601](../../docs/PREREG_v0.md#L1595) keep the work, retry and coverage limits fixed.

1. Before an attempt require finite H, s, S and c, with 0 ≤ s = S < H. Form R = fl(H − s) once. Require finite R > 0. Propose the existing minimum including R. Require finite 0 < h ≤ R **without slack**. Determine last by binary64 equality h == R on every trial, including after halving. A caller-supplied last flag must agree. Never promote a short step merely because its endpoint is close.
2. Tentatively apply the existing adder to a copy of (S,c) using **the actual h**, giving (T,d). Require both finite. For h < R keep the strict guard S < T < H. This is representable progress to the next controller start. No tolerance on that guard. A nonfinal proposal rounding to H must fail closed.
3. For h == R the proposed logical endpoint is H by construction. Require H > s. The remaining clock test is **abs(T − H) ≤ 8 DBL_EPSILON H**, inclusive and symmetric. Keep the [same post-loop check](../../pluto/lip/lip_floor_integrator.h#L365) before publishing. An out-of-band final sum is a coverage failure. Do not require T ≤ H, T == H or a one-sided sign for (T − H) − d. Progress on this last step is measured by H > s. Even T == S is possible at a tie when the full last ulp has been integrated. In that case d < c, so the two-word estimate advances too. There is no further proposal from T.
4. Only a valid time proposal may proceed to the unchanged Heun, wall, PVTE, removal, closure and ledger checks. Keep the final share LH minus prior accepted laser shares for both stages. On physical rejection discard the tentative clock and all trial effects. Halve h under the same retry bound and reclassify against the unchanged R. Any shorter retry loses final status and its final laser share.
5. On acceptance store (covered, compensation) = (T,d) verbatim, last_start = s and last_h = h. Set elapsed = H for the accepted remainder and elapsed = T otherwise. Use the same guard and update on the [zero-RHS tail](../../pluto/lip/lip_floor_integrator.h#L243). Never set covered to H, zero d, nudge h with nextafter, add a corrective microstep, or discard a positive remainder. Retain the raw tentative values on a terminal clock failure alongside the accepted prefix.

This changes the final branch of [lines 208–215](../../pluto/lip/lip_floor_integrator.h#L208) and its failure attribution. Keep [the selector and final share](../../pluto/lip/lip_floor_integrator.h#L261) and [accepted-only publication](../../pluto/lip/lip_floor_integrator.h#L352). The compensation already participates in the adder. Do not separately add it to R in this rule. In the negative tie below that would enlarge h beyond the registered H − s and disagree with the [fixed refinement boundary](../../pluto/tests/amendment_g/floor_dump17.c#L27).

## Tests to close the issue

Use the actual production helper and integrator. Record h once per acceptance, including the identity tail. Independently sum the exact binary64 lengths with integer ratios or exact rationals and require |Σh − H| ≤ 8εH. Check the raw compensated head separately. A rounded sum alone cannot certify the sign at half an ulp. The [existing partition helper](../../pluto/tests/amendment_g/floor_clock.c#L4) hard-codes covered == H. Keep that expectation for the old zero-ulp regressions and assert the **specific nonzero heads and compensations** for the new cases.

For both tie cases use H = `0x1.6849b86a12b9dp-46`, h₁ = `0x1.0a46bdb6d8d83p-47` and the indicated h₂. Both give S = `0x1.0ae282a9205bep-46` and R = `0x1.759cd703c977cp-48`. These vectors and outputs were checked by exact dyadic arithmetic.

| Case | h₂ | c/u | (T−H)/u | d/u | Exact (Σh−H)/u |
|---|---|---:|---:|---:|---:|
| Saved straddle | `0x1.0b7e479b67dfap-47` | −½ | +1 | +½ | +½ |
| Opposite tie | `0x1.0b7e479b67df8p-47` | +½ | −1 | −½ | −½ |

* **Both signs.** With benign active rates and the supplied partition require three accepted steps, zero rejections, elapsed == H, the tabulated raw results, one final laser reconciliation and no fourth step. Separately test the same clock inputs through the zero-RHS tail with zero laser and zero local transfers. Also take h₁ = 1.0000000000000002e−14 and h₂ = 1.0e−14 at the same H. Then S = H − u, R = u and T = S with d = −u/2. Verify the positive last h was actually processed once.
* **Reject true violations.** At the saved prefix, nextafter(R,+∞) must fail before Euler even though the head is only H + u. nextafter(R,0) gives T = H and must fail as nonfinal. Reject false last flags, NaN, zero and nonfinal stagnation. Unit-test the coverage predicate directly at H ± 11u (inside) and H ± 12u (outside) for this H. Never inject such a head as a substitute for a valid remainder. Terminal paths must flush and commit nothing.
* **Regression.** With H = 1.2874927488970705e−12 s use 535 copies of fl(H/536), then R. Require 536 accepted lengths, head residual zero and exact residual −153/512 ulp(H). The old ordinary prefix gives −38 ulps in the head. Repeat both 273-partition archives with zero head residual, the near-end stage-B retry versus its clean partition, zero-RHS, terminal and local G-6C.2 checks. Verify rollback of both clock words, physical state, counters by disposition, laser, packet and ledger effects.
* **Native evidence.** Repeat matched and split serial checkpoints, then the two-rank writer and valid reader. Require exit 0, the third attempt at (29,3) to pass the time guard, complete committed ledgers on both ranks and all three (9,4) overlap shares checked independently against writer bytes at 1e−12 relative to gross, exact zero when empty. Complete the fifth-cover, no-receiver and short-stream failures with their specific reasons and zero failed effects. Retain all [item 5 and trajectory requirements](astra_1219C_G6C_spec.md#L95). The [F launch was withheld](T116_report.md#L228), so no new F trajectory credit follows from this ruling.

**Disposition.** No amendment is needed for this clarification. It changes neither the chosen lengths nor any frozen tolerance or limit. Permitting h > R, accepting a merely near-final proposal as final, relaxing nonfinal progress or widening the coverage band would require prior dated review and registration.
