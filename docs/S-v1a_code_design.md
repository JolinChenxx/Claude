# S-v1a moving wall: code design for review (2026-12-17 09:20, before any code)

This document supersedes Step 2b/2c of docs/S-v1a_impl_plan.md and goes to astra for review before implementation.

## The issue
PLUTO advances on a fixed grid. Today the walls (v1x4) are cells flagged FLAG_INTERNAL_BOUNDARY, with mirror states at fluid|solid faces (plm_states 7b). For a static wall the HLLC flux then carries zero mass, tracer and energy; the momentum flux is just p*.

A naive moving wall would mirror in the wall frame, v_ghost,n = 2w_n − v_n. HLLC then puts the contact at S* = w_n exactly, and the lab-frame fluxes become:

| quantity | lab-frame flux |
|---|---|
| mass | ρ* w |
| normal momentum (excluding pressure) | ρ* w² |
| tangential momentum | ρ* w v_t |
| energy | (E* + p*) w |
| tracer | ρ* Y w |

The face does not move. So that mass would flow into or out of a cell that is never updated and is reset to ambient: mass would be created or destroyed at every wall face.

## Proposed design A (flux level)
At each fluid|solid face of a sweep, after the Riemann solve (one new hook in Src/update_stage.c: `lip_wall_flux(sweep, beg, end, grid)`, the 8th replaced upstream file), take w_n from the solid cell of the face and replace the fluxes:

| flux | replaced by |
|---|---|
| F_ρ, F_tracer, F_m,t | 0 |
| F_m,n (excluding pressure) | 0; sweep->press[i] keeps p* from the solver |
| F_E | p* w_n |

So the face acts as a piston: it transmits pressure p* and work p* w_n, and no mass.

- **p\*** comes from HLLC with the wall-frame mirror states. Mirroring stays in plm 7b and in FluidInterfaceBoundary, with v_n → 2w_n − v_n and the tangential component copied (free slip).
- **Static wall (w = 0):** reduces exactly to v1x4 (zero flux, momentum p*). This is gate 2.
- **Ledger:**
  - wall impulse Σ p* A dt per direction;
  - wall work Σ p* w_n A dt.
  These are accumulated per rank and reduced at output.

## The wall moves cell by cell (staircase)
The mask switches when the table frame changes (each ns at t_wall).

**Cover.** A fluid cell that becomes solid hands its full conserved content to the nearest fluid cell along −n_wall, the direction of wall motion.
- The current v1x4 code hands it upward in the same column. It is generalised to the four face neighbours, choosing the one most aligned with the wall velocity, then the column-up fallback.
- If the receiving cell is on another rank, the content goes into a per-step exchange buffer (MPI_Allreduce of a small list: rank, i, j, ΔU[NVAR]).
- Booked in lip_wall_pushed[].

**Uncover.** A solid cell that becomes fluid is filled from its fluid face neighbours.
- It takes a volume-weighted share of their conserved content, so that its density matches theirs and nothing is created: the donors lose exactly what it gains.
- If it has no fluid neighbour, it keeps ambient air and the mass is booked as created. The ledger tolerance covers this, and the count is reported.

**Consistency.** Between switches, the piston flux p* w does work on the adjacent fluid, but the fluid volume does not change. The compression is represented only by the cover handoff at the switch. Over 1 ns at w of about 100 m/s the wall moves 0.1 µm, which is below the near-wall cell (0.25–0.5 µm). Within one frame the swept volume is therefore below one cell, and that is how the staircase representation behaves. The p* w work over that interval is the energy the real piston would have done. Gate 3 (analytic piston) tests this: shock speed, p and v behind the shock, impulse and work.

## Wall-velocity table
poolgeom_wall.py writes mask, w_z and w_r per frame. The format is extended to v2 with the cell-centre arrays rc[nr], zc[nz], so PLUTO looks cells up by coordinate rather than by global index. Wall-velocity units are converted m/s → code units at load.
- Control (ring/crater) solid: w = 0.
- VOF liquid: the volume-weighted liquid velocity of the cell (CROWN_POOLGEOM=2 cells).

## Source replay (PREREG item 4)
- The control run writes the admitted Knight/PE budgets per floor ring and per step to `lip_replay.bin`.
- The moving run reads the file and replays them at the same rings.
- If a replay ring is covered, the pair is flagged invalid. Under amendment A this cannot happen: the floor rings stay below the face.

## Questions for review
1. Is the flux-level piston (zero mass flux, p* and p* w) the right conservative choice on a fixed grid? Or should the swept mass be carried in a per-face reservoir instead (alternative B)?
2. Is cover/uncover with neighbour handoff plus an MPI buffer sufficient, given that the wall moves at most one cell per frame?
3. Does sweep->press hold p* in PLUTO 4.4-p4 HLLC for this geometry (cylindrical, IDIR = r)? Is overriding sweep->flux after Riemann() in update_stage.c safe with the geometric source term and with CT/RKL, which are not used here?
4. Is anything missing for gates 1–3?
