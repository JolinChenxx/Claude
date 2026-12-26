# 1224-C threshold review

**Verdict: NO-GO for claiming time-converged coupling or launching an 800 ns continuation under the current binary-veto registration if S3/S4 fails its pressure limit.** A parameter-free set-valued completion is mathematically appropriate for the existing discontinuous switch, but adopting it in production requires a prospective amendment and focused verification. Keep every S3/S4 failure and all existing limits.

## 1. Threshold law and what it means

The correction is right. The complementarity statement `J >= 0`, `p <= p_block`, `J(p_block-p)=0` is not the registered law because it suppresses the full offer below the blocking threshold. The registered switch offers `J_cap` below threshold and zero above it. Its Filippov graph is

`J = J_cap` if `p < p_block`; `0 <= J <= J_cap` if `p = p_block`; `J = 0` if `p > p_block`.

Here `J` and `J_cap` are the interval-integrated PE mass per stated overlap (or rates throughout, consistently), with the same spatial measure on both sides. `J_cap` is the existing PE offer after the registered available-energy and sonic bounds. It is not an adjustable multiplier. At equality the coupled interval chooses the unique intermediate release, if one exists, that makes its pressure response self-consistent. This is the standard set-valued/Filippov solution of the registered switched law and a plausible averaged limit of fast binary chatter. It adds no constitutive coefficient, but it is still a new numerical closure at the discontinuity, so register it before production and do not relabel existing binary-gate results as passing.

Use the donor-cell pressure on each gas/target overlap, because the gas applies the veto locally. Do not use a ring-mean pressure to decide whether a particular donor overlap is blocked. The threshold is `p_block = p_sat(T_lim)` from the registered ring `T_lim` for that interval. Keep the registered ring surface state and ring PE energy budget. Allocate the ring's total available-energy bound among its overlaps by the existing conservative area/offer rule, and enforce the sonic cap per donor overlap. Sum overlap fluxes back to the ring once. Mass and the matching registered enthalpy/momentum/kinetic terms must be booked identically in gas and target ledgers, with retained excess and rejected offer recorded separately. No overlap may draw the same ring energy reserve twice.

A monotone pressure response is helpful but is not sufficient by itself. A unique threshold release follows if, for fixed interval inputs and fixed `J_cap`, the donor pressure is continuous and strictly increasing in `J` over `[0,J_cap]`, the endpoints bracket `p_block`, and the map has no other coupled state or switch discontinuity on that branch. Nondecreasing pressure can give an interval of roots. A jump can skip the threshold, and gas/target cross-coupling can make the response non-monotone. In those cases the interval fails with a logged no-root/multiple-root reason. Do not choose a root by experiment agreement.

**Exact prospective registration text**

> **Threshold completion of the PE pressure veto.** Preserve the registered PE offer, limit temperature, donor-cell back-pressure law, sonic cap, and available-energy bound. On each ring and gas/target overlap, let `J_cap` be the existing PE mass offer after those bounds. Set `p_block = p_sat(T_lim)` from the registered ring limit temperature for that interval. Apply the pressure switch to that overlap's donor-cell pressure `p_d`: release `J_cap` for `p_d < p_block`, release zero for `p_d > p_block`, and at equality solve for `0 <= J <= J_cap` as part of the coupled interval so that the donor pressure equals `p_block`. This is the set-valued graph of the registered binary switch, not a fitted release fraction. The ring's available PE energy is shared conservatively across its overlaps and cannot be spent more than once; the per-overlap sonic cap remains enforced. Book actual overlap mass and its registered energy and momentum identically on the gas and target sides, and log offered, released, blocked, retained, and settled quantities by ring and overlap. Accept a threshold root only when the coupled pressure map is continuous and strictly increasing on a bracket spanning `p_block`, with exactly one root to the existing solver tolerance. Fail the interval on no bracket, non-monotonicity, a jump across the threshold, multiple roots, an exhausted iteration cap, or any mass/energy/admissibility ledger failure. Keep all existing member and pair limits and norms unchanged. Preserve the original binary-veto results and report the amended variant separately.

## 2. Exact interval-end alignment

This is a numerical repair for the 15-versus-16 hydro-step cycle, not a physical change. It cannot fix the equal-step veto cycle. Register it before applying it. Exact text

> **Exchange-time alignment.** End each coupling interval at its prescribed exchange time by clipping the final PLUTO hydro step to the remaining interval duration. Do not move exchange times, change the nominal interval, alter any physical parameter, or force any other hydro step. Integrate source, transfer, and ledger terms over the clipped duration. Log every clipped step and verify that the interval endpoint is exact within floating-point time representation, with no accumulated endpoint drift. Before production, show deterministic serial replay, off-mode byte identity against the frozen build, and matching coarse-grid results when the old interval happened to end on a completed hydro step. Report the changed step sequence. This alignment addresses only trial-dependent interval duration; all pressure-veto and registered convergence gates remain in force.

## 3. Eight-nanosecond windows

Withdraw 8 ns windows as the next step for the equal-step veto cycle. A window may limit how long a waveform is extrapolated, but it does not create a fixed point when the within-window binary map alternates between zero and full release at equal step count. It may still be useful for a separate, demonstrably time-lagged error after a stable threshold treatment, but that is not what the reported two-cycle shows. Do not run the expensive 800 ns case on the assumption that windowing resolves this failure.

## 4. If only pointwise wall pressure fails

The registered verdict remains **FAIL**. Passing ring impulse or other aggregate diagnostics cannot replace the pointwise pressure norm after results are known. Preserve and report pressure traces by ring and time, impulse, vapour, transmission, absorption, and ledgers side by side.

Exact paper wording

> The registered time-refinement test for the two-way calculation did not pass: the wall-pressure comparison between the two finest intervals exceeded the predeclared limit. Ring-integrated impulse and the other reported coupling diagnostics [name each metric and state its measured value] satisfied their respective limits, but these aggregate agreements do not establish convergence of the wall-pressure field. We therefore do not claim a time-converged two-way prediction from this pair; the finer run is reported as a diagnostic result.

Only use the bracketed clause after inserting the actual scored metrics and confirming each passed. This statement does not rescue the failed pair or authorize treating S4 as the converged paper member.

## 5. Smallest credible route by the deadline

If S3/S4 fails, do **not** start an 800 ns run under an unverified replacement closure. The binary model already has a demonstrated equal-step cycle; the coarse rollback record shows that longer windows do not fix its mechanism. A credible minimum is:

1. Register the threshold completion and exact interval-end alignment prospectively, preserving the original S3/S4 failure and all limits.
2. On the small deterministic problem, test the scalar/overlap pressure map with below-, above-, and exactly-at-threshold cases. Verify full offer, zero offer, unique intermediate root, no-root and nonmonotone rejection. Check equality of gas/target mass and energy books to roundoff, sonic and shared ring-energy bounds, restart determinism, and unchanged W-off/off-mode identity.
3. Repeat the prior coarse case across the onset of PE and through the former 26.60–27 ns failures. Require no unresolved two-cycle, all ledger/admissibility gates, and a stable interval refinement with the existing pressure and other pair limits. Add diagnostics of threshold-root count and pressure-vs-release curves. A coarse pass is only a method test.
4. Only after that review, run a production-grid 60 ns pair with the new closure at 0.0125/0.00625 ns. Require every existing member gate and every original pair limit, plus the existing refinement-margin rule. No pressure-only waiver.
5. Only if that pair passes, assess whether there is enough time for a registered 800 ns pair and its full replay, parcel, depth, and independent-ledger prerequisites. Given the stated remaining schedule and the need to implement and validate a new closure, the realistic advice is not to promise or launch that pair before Monday 28 December 14:00 UTC+8.

The reported coarse rollback test supports this caution: 196 intervals converged before a 15/16-step cycle at 26.60 ns; at 27 ns an equal-step veto cycle alternated between 0.05% above and 0.81% below blocking pressure. In the diagnostic continuation, 230 of 263 failures were two-cycles, with veto flips in rings 0–6 in 255 failures. Those observations motivate the proposed test, but they do not establish production-grid behavior.

