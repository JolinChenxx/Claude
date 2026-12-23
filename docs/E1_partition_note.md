# Partition defect of the ring wall: size in the real runs

**Result.** In C1 the defect destroyed 1.52e-17 kg of Cu: 1.1e-5 of the final net Cu supply (1.42e-12 kg), 4.7e-5 of the supply up to 67 ns.
It also left +1.35e-9 J unaccounted, 2.9e-5 of the light the gas absorbed in the same window. Nothing was lost to it after 67.4 ns.

**The it15 mass balance itself was not evaluated.** Its `budget.csv` is not in the repository. C1 used it15's grid, crater table and
`-dec 16 1`, so the times below hold for it15. The amounts are C1's (corrected conduction, other compiler). For it15, run on its archive:

    python scripts/partition_residual.py <it15>/budget.csv <it15>/grid.out <it15>/lip_tables/crater.txt

**Defect.** With exactly one fluid cell between the wall and a partition boundary, the two ranks reconstruct that cell differently and use
different fluxes through the shared face. A gap of 0 or of 2 and more cells is not affected. E1 has the corrected mirror; with E1 off the
old one is kept so that results stay bitwise the same.

**Partition.** 188 cells on 16 ranks: 12 cells on ranks 0-11, 11 on ranks 12-15 (`al_decompose.c`). First cells 0, 12, 24, 36, ...
Cells are counted from 0. The wall is `R <= r < R + max(D, dr)` with cell size 0.5 um here.

| solver time, ns | wall cells | gap of one cell to | unaccounted Cu in C1 |
|---|---|---|---|
| 21.20 - 24.16 | 10 | boundary 12, outer side | none seen (6e-24 kg; hardly any Cu yet) |
| 28.90 - 29.06 | 13, then 13-14 | boundary 12, inner side | -7.2e-19 kg |
| 56.06 - 67.36 | 19-22 | boundary 24, outer side | -1.45e-17 kg |

The table knots are 0.4 ns apart, the budget records 0.5 ns, so amounts are assigned to a window within one record. Per record the loss
is always negative in these windows. In all others the Cu residual stays within 1e-22 kg, the last printed digit.

**Balance used.** Cu: `M_Cu + M_Cu_wall_unplaced - M_src`; `M_src` is net of condensation and contains phase explosion and parcels.
Total mass: change of `M_total` minus `M_src + M_wall_refill - M_wall_unplaced`. Energy: as `energy_gas` in `scripts/score_sync.py`.

**What cannot be separated.**
- `budget.csv` has no outflow column. A loss at r_max or z_max would appear in the same residual. Here it cannot explain the
  Cu loss: it occurs only in the two windows, when the shock is far from the boundary (at 800 ns it is at 761 um on the axis and
  677 um along the surface; the domain is 1500 x 1200 um).
- Air: `M_total` is printed to 1e-19 kg, and the air residual scatters within 1e-19 kg. A defect or an outflow of air below that is not visible.
- Only the net imbalance is known, not the gross flux error. The effect on the local flow between wall and boundary was not measured.
- A second energy residual, +1.38e-9 J between 169 and 201 ns, comes without mass and with the wall four cells or more from a boundary. It is not
  this defect. Its cause was not determined.
