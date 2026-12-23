# Threshold form of the phase-explosion (PE) veto: design note (branch sync-threshold, from 2126881a)

**Status: stopped before any code. The registered rule (PREREG_v0, "SYNC-1, if S3/S4 fails"; astra 1224-C) contradicts the switch it is meant to
complete.** Two decisions are needed (last section). Numbers: coarse case (30 x 30 cells of 1 um, 0.05 ns, no droplets), old switch, to 60 ns.

## 1. The contradiction

| | Registered text | P2-PE v2 as registered (PREREG 787, 806-807) and coded |
|---|---|---|
| threshold | `p_block = p_sat(T_lim)` | `p_sat(0.999 T_c)` = 337.91 MPa, fixed. "Coexistence (p_wall = p_sat(T_lim)) admits ejection" |
| pressure | donor cell, "because the gas applies the veto locally" | lagged ring mean, in the target. The gas has "no live-pressure veto"; `M_pe_suppressed` is a diagnostic |

`T_lim = clip(T_sat(p_wall), 0.9 T_c, 0.999 T_c)`. Between 202.85 and 337.91 MPa `p_sat(T_lim)` is therefore the lagged ring pressure itself, not a property of
the surface. 98.1% of the PE mass leaves in that range. The literal rule would stop ejection whenever a donor cell is above the ring mean of the interval before:
78.6% of the PE mass leaves in intervals whose own ring mean is above it. It would hold the pressure at its last value instead of at a limit, and its result would depend
on the interval. **It is a new law and not the "set-valued graph of the registered binary switch".** With the fixed 337.91 MPa the text is that graph,
apart from the move from ring mean to donor cell, which is a change of its own.

## 2. Can the release be found inside the hydro step?

Yes, for a fixed threshold. All other sources of the step (laser, radiation, wall heat, Knight) act first. Adding PE mass `m` with enthalpy `h_pe` and no momentum
makes the cell pressure a function `P(m)` alone:

- `P(0) >= p_block`: release 0. `P(offer) <= p_block`: release the offer. Otherwise solve `P(m) = p_block` by bisection.
- `P` must rise strictly on the bracket, else the run stops. Checked with the solver's own table routines on 1072 recorded wall-cell states and offers (206 real
  offers, 866 at the sonic cap; cells of 6 to 88 kK): it rises everywhere (400 points each). One real offer raises the pressure by 0.33% (median), 5.8% at most.

- Limits of that check: vetoed rows record no offer, so they were tested at the sonic cap only. No real offer crossed 337.91 MPa within one step, and 8 of the 866 sonic-cap
  cases did. So B would mostly give full or zero release step by step, with the partial value appearing only as the average over the steps of an interval.

**This is not the registered text.** Keep the two apart:

| | A. Interval solve (registered) | B. In-step release |
|---|---|---|
| unknown | one J per overlap and interval | one release per donor cell and step |
| condition | "donor pressure equals p_block", but not whether as interval mean or at its end | pressure right after the source update <= p_block |
| cost | whole intervals repeated, coupled over all overlaps | one scalar solve per cell and step |
| interval length | sets how long J is constant | enters only through T_lim and the offer |

Under B the hydro step moves the pressure again, so the measured pre-source pressure and its interval mean need not equal `p_block`. Both express the same switch;
that they agree as the interval shrinks is expected, not shown.

## 3. Bookkeeping under B

- **Offer.** The target drops its own veto and offers what it offers now: min(over-cap energy / (L_W + u^2/2), sonic cap), at T_lim. It is a debit for one row.
- **Refusal.** Released mass keeps the row's enthalpy and kinetic energy per kg, as in the present sonic cap of `remap_pe`. So a refusal means a shorter emission, not a slower one.
- **Return, once.** At the end of row n each ring gets back (offer - release) x (L_W + u^2/2) of row n, into the surface cell where vetoed energy stays today, before the
  next conduction step. It is a difference of cumulative sums, as in `knight_settle`; 0 <= release <= offer, so it is never negative. The last row is closed by FINAL.
- **Next step.** Nothing is carried over in the gas. The returned heat raises the surface above T_lim again and enters the next offer. It misses conduction for one
  interval, an error that shrinks with the interval.
- **Side effect.** Mass now lost as `M_pe_capped` and `M_pe_unplaced` would be returned too. This goes beyond the switch and must be registered with it.

## 4. Exact interval ends

Possible in main.c, as a separate switch, with two points for the registration. PLUTO limits the next step to 1.1 x the last one, so a clipped sliver would force small steps
after it, against "or force any other hydro step": the unclipped dt must stay the reference for growth. And a step that ends exactly on a row time now asks for the next row
(`>=` in `lip_sync_advance`); this must become the first step after it, or the lag changes.

## 5. Scorer checks that do not know the iterated mode (unchanged, sync-rollback)

"journal: hello" (flag 4), and "journal: feedback used = feedback sent" (the accepted row uses the means of the trial before it).

## Decisions needed

1. **Threshold.** Proposed: `p_block = p_sat(0.999 T_c)`, the registered blocking bound. `p_sat(T_lim)` only if a new law is wanted.
2. **Where it is solved.** Proposed: B, registered as its own rule, with the donor cell pressure after all other sources of the step and the return of section 3. A needs a definition of
   "donor pressure" over an interval first.
