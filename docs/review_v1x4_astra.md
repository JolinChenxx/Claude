# Independent code review of the v1x4 conservative walls (desk PC, gpt-6.2-astra high, 2026-12-02 23:14 UTC+8, read-only)

The reviewer saw the diff and the call order only; there was no checkout and nothing was run. Below is a summary of its findings in its own ranking, with Claude's assessment in brackets.

1. **High: released wall cells add their cold ambient air to the fluid inventory** (mass and energy, no Cu).
   [Known and declared in PREREG v1x4. Production domain drift is +1.0 to +1.3e-15 kg against a limit of 2e-13 kg. The energy is negligible next to the plume. Accepted; a conservative refill is a possible v1x5 item.]
2. **High: a newly solid cell with no fluid cell above it in its column (wall reaching JEND) is silently cleared.**
   [Cannot happen in production: the walls are a few µm high and the domain is 1500 µm. A guard that logs and aborts goes into the next build. The running T060/T061 builds are not changed.]
3. **High: the hand-over commits before ConsToPrim's result is checked.** A failed or floored inversion would make the pushed count differ from what actually arrived.
   [Plausible in principle. The smoke run showed no ConsToPrim warnings at hand-over cells. Add a check in the next build.]
4. **High (speculative): restart and MPI halo order.**
   [No restarts are used. UserDefBoundary(side 0) runs before the MPI exchange in Boundary(), and the receiver is in the same column on the same rank, so the ghosts see the updated state. No action.]
5. **Medium-high: thin walls.** Both sides still write the same wall cell in FluidInterfaceBoundary, which affects the fluid-side PLM slope.
   [Accuracy only. The face mirror makes the flux conservative regardless. No action.]
6. **Medium: on odd steps, LipSource sees the new mask before the hand-over at its end.**
   [The skipped source is not booked, so it is consistent; it is a small timing difference. No action.]
7. **Medium: the plm_states face pairing vp[i]/vm[i+1] is correct.** The beg..end-1 range should be checked against the Riemann range.
   [States is called on beg-1..end+1 and Riemann on beg-1..end, so the faces match. No action.]
8. **Medium: tc_flux wall-face indices are correct.** Transverse gradients near wall corners can still read the cold wall (saturation magnitude only).
   [TC_SATURATED_FLUX is NO, so there is no effect on the flux. No action.]

**On the remaining −0.03% to −0.06% Cu residual:**
- The reviewer suggests closing the budget per stage and per hand-over.
- [The static crater, xc4, closes exactly. The residual appears only in the growing crater and plateaus after the melt stops growing (−0.018/−0.054/−0.056/−0.058% at 100/200/300/400 ns). So it is tied to the moving ring. It is well inside the 1% rule; a per-hand-over counter goes into the next build to locate it.]

**Verdict:** the review found no defect that invalidates the T060/T061 conservation claim at the stated tolerance. The narrower claims it supports are Cu closure ≤ 0.06% and domain drift ~1e-15 kg; both are already the rule's quantities.
