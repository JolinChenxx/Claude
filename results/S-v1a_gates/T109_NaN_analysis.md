# T109 moving-wall aborts: analysis (Claude, 12-18 16:40)

Data: results/S-v1a_gates/T109/nan_dryX_mC2/ and nan_dryF_pc2/. Both aborts reproduce at the same step and time (deterministic). Units: rho in kg/m3, velocity in km/s, prs in MPa, lengths in um.

## Failure 1: dryX_mC2, 84.10 ns, cell (12.75, 2.625)
- Geometry, frame 84 (constant for the whole failure window): the cell is a corner pocket. Solid lies to its left (r <= 12.25) and directly above it (z = 2.875 for r <= 12.75, an overhang). It is open to the right (r = 13.25) and below. The r = 12.75 column under the overhang is a 1-cell-wide slot.
- Density field at 84.0 ns, for z = 2.625 / 2.375 / 2.125 / 1.875:
  - column r = 12.75: 7.6e-7 / 2.2e-5 / 4.8e-5 / 7.7e-5
  - column r = 13.25: 4.7e-3 / 1.9e-3 / 1.0e-3 / 7.3e-4
  The slot cell is 3–4 orders of magnitude below its open neighbour, with T about 2e4 K.
- Time series over steps 46807–47045: rho falls monotonically from 6.8e-6 to 3.0e-7. vz stays at about -1.5 km/s (outflow downward), vr about +0.4, and nothing refills the cell. Near-wall min rho over the whole domain was 3.5e-4 at 82.66 ns and 7.6e-6 at 83.84 ns, so the pocket drained in under 1 ns.
- From step 46957 ConsToPrim fails in RKL stages (rhoe < 0 or T < T_CUT); prs is pinned at 2.617e-7 and T = NaN is stored for 88 steps. Then E < 0 at stage 3 of the hydro step, followed by the NaN abort.
- Conduction fluxes on wall faces are already zero (tc_flux.c, lip_wall_face). What fails is positivity in a near-vacuum fluid cell, first in the RKL stages and then in the hydro step.

## Failure 2: dryF_pc2, 45.13 ns, cell (31.25, 0.625)
- No solid within 11x11 cells. The only solid at frame 45 is 27 cells at r = 6.25–9.75 um, z <= 2.4 um, more than 20 um away.
- The cell is the first coarse cell after the radial grid jump: dr = 0.5 um for r < 30 um, then 2.5 um, a 5:1 jump in one cell. It is also on the rank 4/5 boundary.
- The cell state before the abort is benign: rho 3.0e-2, T 4.8e4 K, vr -4.5 km/s (hot gas flowing inward along the floor from the coarse region into the fine region). The left neighbour (29.75) is at 1e5 K with rho 5e-3.
- The abort is a negative reconstructed density (-1.8e-5) in the X1 sweep, stage 2, in PrimToCons. This is a reconstruction or predictor overshoot at the 5:1 grid jump, not a wall effect.
- The same grid is used by ctrlW (legacy ring), which ran through 45 ns. The moving wall changes the flow enough to trigger a latent weakness of the grid jump.

## Common factor
Near-wall min rho at about 45 ns: dryX_pc2 4.8e-4 against ctrlW800 4.9e-3, i.e. the moving wall lowers it about 10x. Near-wall min rho at about 84 ns: dryX_mC2 3.5e-4 at 82.5 ns, then pocket collapse; ctrlW800 1.2e-3; dryX_pc2 1.4e-2. In both failures the moving wall produces lower-density, faster inflow states than the control.

## Not decided (needs PREREG amendment G and astra review)
Candidate safeguards, all numerical and all ledger-booked:
- G1: a density/pressure floor for fluid cells, with the added mass and energy booked in the wall ledger.
- G2: first-order (or minmod) reconstruction in fluid cells face-adjacent to solid in two or more directions (pockets), extending the existing thin-wall-only rule.
- G3: positivity fallback for the RKL stage, i.e. zero conduction in cells below a density threshold, or a per-cell RKL fallback.
- G4: smooth the 5:1 grid jump at r = 30 um (and the 4:1 jump in z at 20 um). This changes ctrl too, so it would need a new control; the alternative is flattening at grid jumps.
