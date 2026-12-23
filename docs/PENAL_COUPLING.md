# Liquid-to-gas feedback by volume penalisation (branch penal-v1x9, 2026-12-23)

Feasibility model, off unless `lip_tables/penal.bin` exists. Sections 1-4 were committed before any test was run.

## 1. Model
Table (per ns, sparse): liquid volume fraction α and volume-weighted velocity w on PLUTO cells, w_z = u_z + dD_P/dt, z_P = z_V + D_P. α and αw are linear in time between frames. At the end of LipSource, once per step, in every non-solid cell with α > 0, with d = w − u and β = 1 − exp(−α Δt/η):

- u' = u + β d (exact solution of du/dt = (α/η)(w − u); no time-step limit)
- impulse on the gas per volume J = ρ β d; the liquid receives −J (booked, **not applied**: crown.c applies gas pressure only)
- work of the liquid on the gas P = J·w
- dissipated relative kinetic energy Q = ½ρ d²(1 − (1−β)²) ≥ 0, which **heats the gas** (adiabatic liquid; no heat enters the liquid)
- ρ and Y unchanged; Δ(E_gas) = P, and Δ(ρe) = Q, exactly.

Laser absorption and radiation of a cell are multiplied by (1 − α), so gas inside the liquid neither absorbs nor emits. The beam passes the liquid unattenuated.

**Why not reduced volume.** The porosity form (φ = 1 − α, fluxes φF, source p∇φ) removes the fictitious interior gas, but it needs face apertures and small-cell treatment in the hydro update. That is the machinery whose depleted cells drove S-v1a to 0.07 ns/h. Here the fictitious gas is kept and measured instead. It moves with w, so a translating body displaces gas correctly; the errors are (a) leakage through the first interior cells while p equalises, (b) rarefied gas where liquid emerges from the pool, (c) release of interior gas where liquid leaves a cell, (d) partially covered cells block as if the liquid were spread over the cell. The size of (a)-(c) is of order ρ_gas V_liq.

**Omitted channels:** laser occlusion, liquid evaporation and condensation, gas-liquid heat exchange, viscous drag, the reaction force on the VOF beyond pressure.

## 2. Ledger (`penal.csv`, analysis cadence)
V_liq, covered cells; interior gas mass, Cu and internal energy, Σα(ρ, ρY, ρe)V; the change of interior mass split into table motion (Σ Δα ρ V) and flow (Σ α Δρ V), whose sum is the net leakage plus shape change; cumulative gas impulse (r, z), liquid impulse (= −), work P, dissipation Q.

## 3. Gates (limits fixed before running; coarse Δz = 1/400, fine 1/800)
Ideal gas γ = 1.4, ρ0 = c0 = 1, real PLUTO 4.4-p4, same solver settings as gate 3 of S-v1a. η = 0.01 Δz/c0.

| gate | test | limit |
|---|---|---|
| P0 | no table: output against a build without the module | bitwise |
| P1 | uniform flow u0 = 0.5 onto a static slab, 0.1 thick | windward and lee plateau p within 6% / 4% of the jump; mass leaked into the slab ≤ 5% / 3% of ρ0 u0 T |
| P2 | gas and slab both at w | |u − w|, |p − p0| ≤ 1e-12 |
| P3 | piston w = ±0.2 against the frozen S-v1a gate-3 references | shock speed 3% / 2%; p 6% / 4%; v 5% / 3%; ρ 8% / 5%; impulse and work delivered to the exterior gas 5% / 3%; exterior mass error ≤ 5% / 3% of ρ0 |w| T; Cu ≤ 1e-11 |
| P4 | P3 with η/10 and 10 η | plateau p, impulse change ≤ 1% of the jump / value between η and η/10 |
| P5 | P1 with a sheet of 1 cell and of 0.3 cell | same as P1 (report; a miss limits the claim to resolved liquid) |
| P6 | slab and 2-D ring, waves away from the boundaries | gas momentum change = booked impulse, energy change = booked work, ≤ 1e-10 relative |

**Workstation gates before any physical reading:** W0 production build without table bitwise equal to v1x9 (budget.csv prefix, 2 ns, 16×1). W1 table volume and momentum within 2% of crown.log V_up and of the pieces momentum at every frame. W2 η, η/10 and frame stride 1, 2 ns: surface-pressure impulse on the liquid within 5%. W3 interior gas mass ≤ 2% of the gas mass within 50 µm of the axis, and interior Cu release ≤ 1% of plume Cu. W4 budget closure as v1x9 plus P.

## 4. What may be claimed
With the VOF rerun on the new gas pressure: "iterated pressure feedback of the liquid on the plume (mechanical blocking only)". Convergence needs successive geometry, load and work histories to agree. No claim of full two-way coupling, evaporation feedback or shielding.

## 5. Results (2026-12-23, real PLUTO, serial, ideal gas; limits above unchanged): **FAIL, not fit for the it15 grid**
| gate | result |
|---|---|
| P0, P2, P4, P6 | pass (bitwise; 0; plateau p ≤ 2.1e-4, impulse ≤ 4.7e-4; closure ≤ 3.9e-12) |
| P1, 40 / 80 cells thick | pass (windward 3.7% / 2.6%, lee 5.5% / 4.0%) |
| P3 | **fail**: work 15% / 10% (limit 5% / 3%), both directions; advancing exterior mass 3.2% at 1/800 (limit 3%). Shock speed, p, v, ρ, impulse, Cu pass |
| P5 | **fail**: a one-cell sheet misses 50% of the windward and 69% of the lee pressure jump |

- **Cause.** Each step the Riemann solver moves mass through faces between covered cells before the velocity is reset, so a sheet of N cells passes about 1/N of the jump: 50, 31, 16, 8, 4% for N = 1, 2, 4, 8, 16. Smaller η does not help. The leaked enthalpy is the missing work.
- **Consequence.** On the it15 grid, T104 X_mC liquid is mostly 1-2 cells thick (cells with α ≥ 0.05: 65-85% of the volume in 5 of 7 frames checked, 80-480 ns; 43-58% in the other two). The crown would leak at order one.
- **Interior gas.** The estimate in section 1 (errors of order ρ_gas V_liq) was wrong. Where liquid emerges the base cell empties (ρ 3e-5 at 1/800). Where it retracts the gas is crushed (p 280 against 0.71) and steps per unit time rise 5.4-fold. This is the stiffness of S-v1a in another form.
- **Table.** Archives carry no liquid velocity field and only 10 ns cadence. Facets are not closed everywhere: W1 fails on them (`results/PENAL/table_T104_*.txt`). A VOF rerun needs `spatter/crown_liqcells.patch` and CROWN_POOLGEOM=3 (all liquid cells, 1 ns).
- **What would fix it.** Zero mass flux relative to the liquid at covered faces (face apertures or the S-v1a wall-frame mirror), not a different η.

**Not tested:** the table-EOS branch (compiles and links, no eos.bin here), MPI, W0-W4. Restart does not restore the ledger. Builds need `--extra-obj ... lip_penal.o`. Repeat: `python pluto/tests/penal/run_gates.py WORK --pluto-dir PLUTO`; gcc ≥ 14 also needs `-D_DEFAULT_SOURCE -Wno-implicit-function-declaration -Wno-incompatible-pointer-types`.
