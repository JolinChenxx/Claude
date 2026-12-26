# 1224-D threshold review

**Verdict: NO-GO for the 1224-C threshold registration as written, and NO-GO for production use of proposal B before 28 December. Withdraw the 1224-C threshold line.** The evidence in `docs/PREREG_v0.md` and `docs/SYNC_THRESHOLD.md` shows that the proposed `p_sat(T_lim)` / donor-cell graph contradicts P2-PE v2 in both threshold and pressure variable. B is a plausible new discretization to investigate, but its donor-cell test is not the registered ring-pressure switch and its reported samples do not demonstrate a grid-independent or exchange-interval-independent limit.

## 1. Threshold and pressure variable

The fixed bound is the only bound consistent with the 9 December P2-PE v2 amendment. `docs/PREREG_v0.md` §P2-PE v2 lines 806–807 says equality at `p_wall = p_sat(T_lim)` admits ejection, and only relaxed wall pressure at or above `p_sat(T_lim_max = 0.999 T_c)` blocks it. Thus

`p_block = p_sat(0.999 T_c) = 337.91 MPa`.

Using `p_sat(T_lim)` as the blocking bound is a different law. As `T_lim` depends on the lagged wall pressure through `clip(T_sat(p_wall), 0.9 T_c, 0.999 T_c)`, the literal threshold tracks the previous ring pressure over the interval identified in `docs/SYNC_THRESHOLD.md`. The note's 98.1% and 78.6% mass fractions make that difference material. The set-valued graph should therefore be based on the fixed 337.91 MPa bound only.

The registered pressure variable is the relaxed/lagged **ring wall pressure** used by the target. P2-PE v2 explicitly says the gas honours the target decision and has no live-pressure veto. Proposal B's per-donor-cell `P(m)` limit changes that variable. It may be an interesting local safety constraint, but it cannot be called a realization of the registered ring switch. The proper pressure for any future set-valued completion is the same ring pressure, evaluated by the registered area/overlap map and at the same lag/update point as the current target decision. If B instead deliberately changes to donor-cell pressure, register and label it as a new local-veto model, not as completion of the registered switch.

## 2. Is B an admissible set-valued realization?

Not as written. Its strict rise of `P(m)` at 1,072 stored states is useful evidence for bisection on those states. It does not settle the model mismatch above, nor prove monotonicity for all states. Also, the proposed condition is the donor-cell pressure immediately after the PE source update, whereas the registered feedback quantity is the lagged ring pressure. B's “largest amount not lifting the cell above the bound” can be translated into a cellwise cap, but it is not the graph limit of the registered ring-level binary switch.

Even setting that distinction aside, B moves the discontinuity from the exchange interval to each hydro step. The supplied records say no ordinary PE offer crossed the fixed threshold within a step, so most steps still choose full offer or zero. The interval-average fraction would then emerge from the sequence of hydro-step switches. That may reduce dependence on the exchange interval for the veto decision, but it does not remove interval dependence: `T_lim` and the offered rate remain row-held, target return is delayed until row end, and the hydro step is adaptive to the grid and flow. No result supplied demonstrates convergence under either interval refinement or mesh refinement. The coarse monotonicity audit is a method diagnostic, not an acceptance gate.

`M_pe_capped` and `M_pe_unplaced` must be included in conservation settlement **only to the extent the target has already debited their mass/enthalpy and the gas did not receive them**. Return the target-debit minus actual gas receipt once, at the declared row settlement, including pressure refusal and any additional remap/cap shortfall. Do not return energy that the target never debited because its offer was already limited by the registered sonic/available-energy bound, or energy already retained in the surface. Report each category separately to avoid double counting. Keeping a target debit for mass that was capped or unplaced would leave the coupled energy/mass ledger open.

## 3. Exact interval ends

I agree with both additions, subject to prospective registration and tests. The clipping fixes only interval-time alignment and does not resolve threshold chatter.

> **Exact exchange-time alignment.** Clip only the final hydro step of an exchange interval to end exactly at the prescribed row time. Preserve the unconstrained proposed hydro step as the reference for the existing step-growth rule after the clipped step; do not let a short clipped remainder force artificial step shrinking. A step whose endpoint is exactly a row time continues to use the row that began that step. Request the next row at the first step beginning at or after that endpoint. Do not change the nominal exchange interval, physical inputs, CFL/accuracy limits, or any other step. Integrate sources and ledgers over the actual clipped duration, log clipped steps and row IDs, and verify exact endpoint accounting with no drift. Test an endpoint hit from below, a clipped remainder, deterministic replay, restart, and unchanged W-off/off-mode identity.

Implementation must preserve the unclipped `dt` as the growth reference, while still respecting the freshly calculated CFL/accuracy limit. In `lip_sync_advance`, row selection must key off the step start so an exact-ending step is not accidentally evaluated with the next row. Verify the source integrates the whole interval exactly once.

## 4. Recommendation

Withdraw the threshold line from 1224-C and defer a new registration until after 28 December. Do not start an 800 ns run on the strength of B or the 1,072-state check. Before a future B production test, the author must first choose and register whether the state variable remains the lagged ring pressure or becomes a donor-cell pressure, specify the interval/step settlement and return ledger, and test the actual chosen law on a small case with interval and mesh refinement. If the ring switch is retained, the cellwise B algorithm needs redesign around a ring-level pressure response. If donor-cell pressure is intentionally selected, that is a new physical/numerical model and all existing S3/S4 failures remain unchanged.

Until such a model passes its own predeclared tests, any pressure-only failure of S3/S4 remains **FAIL** even if impulse and other integrated quantities pass. No aggregate metric substitutes for the registered pressure limit.
