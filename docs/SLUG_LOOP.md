# Reduced two-way verification: a planar liquid slug on the S-v1a sharp wall (branch slug-loop)

**This is a reduced verification problem.** It tests whether the loop gas pressure -> liquid motion -> gas is closed correctly by the existing
explicit moving-wall code. It is not a plume calculation and gives no plume result. Request: astra 1223-E, section 4.
Everything above the line "Results" was committed before the first run and is not changed afterwards.

## Problem
Hot gas fills 0 < z < X(t). z = 0 is a fixed reflecting end. A rigid slug of liquid Cu, mass per area m, closes the gas at z = X(t); behind it
acts a known constant pressure p_b. One dimension, planar, on the cylindrical grid (4 radial cells, r < 0.2 um). No evaporation, surface
tension, heat exchange, viscosity or radiation. The implicit scheme of branch wall-implicit is not involved.

m dV/dt = p(X, t) - p_b,  dX/dt = V

| Quantity | Value | Source |
|---|---|---|
| liquid density | 8000 kg/m3 | registry cu_rho_liquid |
| slug thickness | 0.5 um, m = 4.0e-3 kg/m2 (code 4000) | one radial or two axial cells of the it15 grid beside the crown; crown liquid there is mostly 1-2 cells thick (DECISIONS 2026-12-23 17:35) |
| gas pressure p0 | 14 MPa | archived it15 wall pressure, area mean over r < 15 um, solver 130-160 ns: 14.06 MPa (results/T091/drive_x.npz) |
| gas | ideal, gamma = 5/3, Cu atoms at 1e4 K, rho0 = 10.70 kg/m3, c0 = 1.477 km/s | reduced choice; 1e4 K is the lower bound used for the hot Cu core in astra 1223-C |
| gas length | 10 um | reduced choice, crater/crown scale |
| case E (expansion) | p_b = 0.101325 MPa (registry p_ambient), 60 ns | |
| case C (compression) | p_b = 42 MPa = 3 p0, 40 ns | chosen so that cells are covered as well as uncovered |

Code units: um, ns, km/s, kg/m3, MPa.

## Loop
Exchange interval D = M solver steps, solver step fixed. In interval n the wall moves with constant velocity w_n; the wall mask follows
X(t) = X_n + w_n (t - t_n) at every solver step. At the end:

1. J_n = impulse per area taken from the wall ledger of the solver (the gas received -J_n);
2. V_{n+1} = V_n + (J_n - p_b D)/m, X_{n+1} = X_n + w_n D;
3. next wall velocity. `midpoint` (the method under test): w_{n+1} = V_{n+1} + (J_n - p_b D)/(2m), an explicit estimate of the velocity at the middle of
   the next interval; first interval: J = p0 D with the initial gas pressure. `lag` (for comparison only): w_{n+1} = V_{n+1}.

The gas work is J_n w_n and the slug gains (J_n - p_b D)(V_n + V_{n+1})/2. With backing work p_b w_n D, the loop loses or gains
R = sum (J_n - p_b D) (w_n - (V_n + V_{n+1})/2). R is the lag residual. It is shown, not redistributed.

Baseline: dz = 0.05 um, dt = 0.005 ns, D = 0.5 ns (M = 100; the interval at which the archived runs sampled the wall pressure).

## Reference
Written separately, no code shared with the solver: Lagrangian staggered-grid gas (energy equation, quadratic artificial viscosity) with the slug as the last
node, coupled every step, 2000 cells. Checked against the exact simple-wave solution, valid until the first reflection returns to the slug:
p = p0 [1 - (gamma-1)/2 V/c0]^(2 gamma/(gamma-1)) (receding and, before a shock forms, advancing).

## Gates

| Gate | Test | Limit |
|---|---|---|
| S0 | no file under pluto/lip changed; existing piston test (advance, retreat) built with the driver file but without slug.txt against the original build | bitwise equal dumps and logs |
| S1 | reference against the simple wave (velocity, impulse) before 12 ns, cases E and C; reference with 1000 against 2000 cells over the whole run (X, V) | <= 1e-3 relative; <= 1e-3 |
| S2 | gas alone, E and C: mass drift; momentum change = end-wall impulse - impulse on the slug; energy change = -work on the slug | <= 1e-12; <= 1e-10; <= 1e-10, relative |
| S3 | loop closure, E and C, baseline: slug momentum = impulse - p_b t; energy (gas loss - slug kinetic energy - backing work) / gas work | <= 1e-12; <= 1e-3 |
| S4 | order under halving D = 2, 1, 0.5 ns, case E, midpoint, fixed mesh, against exchange at every step: X, V (max over common times); and of R | >= 1.8 at the last halving, each |
| S5 | E and C, baseline, against the reference: max error of X and V over the run divided by the final displacement and speed; interface pressure, L1 over intervals | <= 1 %; <= 1 %; <= 2 % |
| S6 | mesh halving dz = 0.1, 0.05, 0.025 um (dt likewise, D = 0.5 ns), case E: time-L1 error of X and of V against the reference | ratio <= 0.85 per halving (limit of the piston gate, PREREG amendment B) |
| S7 | very heavy slug (1e6 m), V0 = +0.15 and -0.15 km/s: against a prescribed-velocity run; mean interface pressure over 2-10 ns against the exact simple wave (+) or piston shock (-) | X, impulse, work <= 1e-5 relative; <= 4 % of the pressure jump (fine limit of the piston gate) |
| S8 | fixed-wall twin (V = 0): interface pressure stays p0 | <= 1e-10 relative |
| S9 | all runs: pressure floors, created cells, failed routes, failed conversions; transaction residual | 0; <= 1e-12 |

`lag` runs at the same three D are reported without a gate. The twin also gives the one-way prediction, i.e. the slug driven by the pressure on a fixed wall. The
difference from the loop is the size of the feedback in this reduced problem.
Failures are reported as failures. No parameter, limit or window is changed after the first run.

## Results (first run, 2026-12-23; nothing above this line was changed)
**Three of 40 checks fail.** They stay failures; no limit, parameter or window was changed.

| Failed check | Measured | Limit |
|---|---|---|
| S4 order of X, D = 1 -> 0.5 ns | 0.54 | >= 1.8 |
| S4 order of V, D = 1 -> 0.5 ns | 1.56 | >= 1.8 |
| S5 case E, interface pressure per interval, L1 | 2.85 % | <= 2 % |

The other 37 pass (all values: results/SLUG_LOOP/gates.csv):

| Gate | Measured | Limit |
|---|---|---|
| S0 | no file under pluto/lip changed; 0 of 20 piston files differ | 0 |
| S1 | simple wave <= 1.4e-6; 1000 against 2000 cells <= 8.1e-6 | 1e-3 |
| S2 gas: mass / momentum / energy | 7.8e-15 / 2.4e-14 / 5.4e-13 | 1e-12 / 1e-10 / 1e-10 |
| S3 slug momentum | 9.6e-16 | 1e-12 |
| S3 energy, E / C | 3.1e-5 / 9.1e-5 | 1e-3 |
| S4 order of the energy residual R | 2.44 | >= 1.8 |
| S5 X, E / C | 0.056 % / 0.029 % | 1 % |
| S5 V, E / C | 0.096 % / 0.106 % | 1 % |
| S5 interface pressure, C | 1.88 % | 2 % |
| S6 mesh ratio, X | 0.51, 0.69 | 0.85 |
| S6 mesh ratio, V | 0.50, 0.59 | 0.85 |
| S7 heavy slug against prescribed velocity | 3.4e-6 | 1e-5 |
| S7 pressure error, share of the jump, receding / advancing | 0.12 % / 0.06 % | 4 % |
| S8 fixed wall | 2.8e-12 | 1e-10 |
| S9 floors and failed operations / transaction residual | 0 / 8.8e-16 | 0 / 1e-12 |

- **Lag residual.** R at D = 2, 1, 0.5 ns is 0.036, 0.0087, 0.0016 J/m2 with the midpoint velocity and 1.83, 0.91, 0.45 J/m2 with `lag` (order 1.0). The gas work is 52 J/m2.
- **Size of the feedback in this problem.** Without feedback (pressure of the fixed wall) the slug ends at 208 instead of 161 m/s in case E and at -280 instead of -207 m/s in case C.

Figure: results/SLUG_LOOP/slug_loop.pdf (.png). Curves: slug_E.csv, slug_C.csv, in the code units above.

### Diagnosis of the failures (added after the first run; not a gate)
`pluto/tests/slug/diagnose.py`, with three extra runs at dz = 0.025 um.

- **The exchange rule itself is second order.** The same rule around the Lagrangian gas, which has no cells to cover or uncover, gives orders 1.99 and 2.1 for X and 1.99 and 2.07 for V.
  The `lag` rule gives 1.0.
- **Order in X and V on the solver.** The differences reach a floor: 1.3e-4 um in X (0.3 % of a cell, 2.4e-5 of the displacement) and 3.8e-6 km/s in V at D = 0.5 ns. The wall moves
  through the mesh in whole cells, and the interval impulses carry that noise, which does not vary smoothly with D. This cause is likely but not proven: at dz = 0.025 um the X floor is not
  lower (2.2e-4 um; orders 2.28, 1.04 for X and 2.21, 1.34 for V), so the order would fail there as well.
- **Pressure.** The error is an alternating scatter around the reference (mean +0.008 MPa, largest 1.17 MPa in one interval), not a drift. In case E its L1 value falls with the mesh, 5.6, 2.9, 1.5 %
  at dz = 0.1, 0.05, 0.025 um, and with the averaging window, 2.9, 1.5, 0.9, 0.3 % over 0.5, 1, 2, 4 ns. That is the pattern expected from uncovering whole cells.

### Limits
- Planar, rigid slug of constant mass, ideal gas, serial. Not tested: the table equation of state, MPI, restart, curved or thin crowns, evaporation, heat exchange, a liquid solver in the loop.
- Slug momentum closes partly by construction, because the slug is advanced with the booked impulse. The independent tests are the gas balance with the end wall (S2) and the reference (S5).
- Case E only uncovers cells and case C only covers them; no run reverses direction.
- Pressure in single 0.5 ns intervals can be wrong by more than 1 MPa at this mesh. Only impulses over several intervals should be used.
- This shows that the loop is closed correctly in a reduced verification problem. It says nothing about the size of the feedback in the plume.

Repeat: `python pluto/tests/slug/run_slug.py --work DIR --pluto DIR`, then `python pluto/tests/slug/diagnose.py --work DIR --pluto DIR --run` and `python pluto/tests/slug/figure.py`.
