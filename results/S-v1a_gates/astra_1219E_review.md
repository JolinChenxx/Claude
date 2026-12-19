# 1219-E | T116 refinement ruling

2026-12-19 UTC+8 · ws 09a47207 · Review of saved results only.

**A governs the frozen run. Keep the mixed wall-cooling refinement marked FAIL and T116 on hold.** The original wording left the endpoint ambiguous. The measured convergence is consistent with second-order Heun. I recommend a dated, reviewed G-6C.2 amendment requiring one additional fixed refinement for every PVTE fixture before judging the same 5e−5 endpoint. No rerun is authorised by this review.

## Intent and the existing record

When I wrote [1219-C §5 item 3](astra_1219C_G6C_spec.md#L93), I intended “until” to qualify the demand for strict decrease, as in B. Once an error was small enough, further strict improvement against a finite reference was unnecessary. I separated production accuracy (1e−3), the refinement check and the analytic smooth-order test for that reason. The 5e−5 band is a stopping tolerance. It is five times the midpoint reference's 1e−5 successive-change tolerance, which itself gives no rigorous error bound.

I did **not** explicitly settle the case where both refinements decrease but neither reaches the band. I cannot claim that B's automatic pass in that case was clearly authorised in advance. The [original addendum](../../docs/PREREG_v0.md#L1595) names only two subdivisions, the [implementation card](../../handoff/to_codex/T116-G6C-implement.md#L9) says “refinement to ≤ 5e-5”, and [1219-D](astra_1219D_review.md#L38) retained the wording. These all predate this result. Under the requested conservative rule, the endpoint is binding at the last named level, h/4. [The harness](../../pluto/tests/amendment_g/floor_dump17.c#L197) checks decrease at line 210 and the endpoint separately at 211. Codex correctly stopped there. Neither the initial accuracy passes nor the prior switch tests are rescinded.

## Numerical diagnosis

The [fixture](../../pluto/tests/amendment_g/floor_dump17.c#L225) has wall cooling enabled and condensation disabled. The [trace](T116_G6C1_refine_rates.txt#L530) shows 22 base steps with no rejection or radiation limiting. The harness [subdivides each saved interval](../../pluto/tests/amendment_g/floor_dump17.c#L27) at fixed final time. Integrated radiation, component 14, sets the maximum at all three levels. Its common N = 1024 midpoint reference is 0.002421392834098087 J/m³.

| Partition | Radiation (J/m³) | Maximum scaled error | Previous error / error | Observed order |
|---|---:|---:|---:|---:|
| [Base](T116_G6C1_refine_rates.txt#L572) | 0.002423700218798 | 9.5291630e−4 | — | — |
| [h/2](T116_G6C1_refine_rates.txt#L632) | 0.002421949261972 | 2.2979661e−4 | 4.14678 | 2.0520 |
| [h/4](T116_G6C1_refine_rates.txt#L736) | 0.002421528224844 | 5.5914408e−5 | 4.10979 | 2.0391 |

For a smooth second-order method, each local leading error scales as h³. Replacing each accepted interval by two halves gives twice one eighth of that contribution, hence approximately one quarter of the accumulated error at fixed final time. The transfer quadrature shares the Heun weights. Independently of the midpoint reference, the ratio of successive radiation differences, (R₁ − R₂)/(R₂ − R₄), is 4.15868, giving order 2.0561. These values support second-order behaviour here. They give no indication of a switch-quadrature defect and do not replace the still-required isolated smooth-order test. At h/4 the wall transfer error is 4.86e−6 and the internal-energy error is 1.13e−6. The miss is in radiation accuracy alone.

## Proposed G-6C.2 for registration before further tests

**Independent rationale.** The frozen limits themselves require a factor of 20 from the largest permitted base error to the refinement target. Exact second-order reduction over two halvings gives only 16. Even an ideal sequence starting at 1e−3 would reach 6.25e−5 at h/4. Three halvings give a factor of 64 and 1.5625e−5. Three is the smallest whole number that spans the specified range under second-order scaling. This argument needs no measured error, switch location or fitted rate. The change moves the qualification endpoint one level later. It neither reduces production error nor demonstrates a pass.

**Proposed binding rule.** For every local PVTE fixture, including both dump-17 inputs, evaluate the same maximum scaled error Eₖ against the same independently settled midpoint reference for k = 1, 2, 4, 8. Recompute all rates and brackets on k equal subdivisions of each original accepted interval, starting each sequence from the same entry state. Require all four levels, subject to the existing stop-on-failure rule.

1. Require E₁ ≤ 1e−3. For k = 2, 4, 8, if the preceding error E(k/2) exceeds 5e−5, require Eₖ strictly smaller than that preceding error. Otherwise require Eₖ ≤ 5e−5. This allows a plateau within the band and forbids leaving it.
2. Require E₈ ≤ 5e−5 in every case. Retain and publish E₄ and its original disposition. No extrapolated pass, selective extra level, h/16 extension or substitution of refined results for production accuracy.
3. Keep the reference stopping rule, component scales, inactive-channel checks, admissibility, closure, coverage, work limits, fixed-partition checks, controller, physical rates and separate smooth ratio ≥ 3.5 unchanged. Apply the registered suite and review holds in order. Stop on any miss.

Only the verification protocol would change. Preserve [the original failure](T116_report.md#L47) in the history. Until a dated amendment is adopted and reviewed, h/8 has no standing to overturn it. No solver, test, PREREG or job changes were made.
