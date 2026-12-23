# E1: data contract between target (Python) and gas (PLUTO)

Data only; transport: `docs/E1_WIRE.md` (version 2). Specification: `astra_1223G_energy_spec.md` (section numbers below), surface `astra_1223K_surface.md`
(E1-r1), predictor `astra_1223L_lag.md` (E1-r2).
SI, `f8`. `nr` = 24 rings, centres `r[k]`, edges = midpoints, axis 0, last edge `r[-1] + (r[-1]-r[-2])/2` = 28.0978 um (`model.ring_area`).
Every array is per ring and covers the **full 2 pi annulus**. Interval n is the half-open `[t_n, t_n+dt)`, one row per interval.

## Constants sent once

| name | unit | meaning |
|---|---|---|
| `s` | J/kg | solid Cu at T0 on the native gas scale, `(5/2) R Tb - Lv - H_l(Tb)` = -5.18976052e6. Shifted energy = native energy - s x (Cu mass) |
| `p_b` | Pa | `p*(0.999 Tc)`; emission is blocked for `p >= p_b (1 - 1e-12)` |

Table files on both sides must have the same SHA256. `R = k_B/m_Cu`, `p*(T) = p0 exp[(Lv/R)(1/Tb - 1/T)]`.

## 1. Packet: target -> gas, valid for all of interval n, piecewise constant in time and over the ring

| # | field | unit | use on the gas side |
|---|---|---|---|
| 0 | `Ts` | K | temperature of the surface trace (E1-r1: exact conduction through half a cell), min(T_f, Tlim) >= T0: Knight, condensation, wall heat |
| 1 | `A` | 1 | absorptance (alpha_k), reflection weighted by overlap area |
| 2 | `Tlim` | K | boiling limit, thermal state of the PE vapour |
| 3 | `rho_v` | kg/m3 | table density at p*(Tlim), Y = 1 |
| 4 | `h` | J/kg | native `e + p*/rho_v` of that state |
| 5 | `a` | m/s | sqrt(lip_eos_cs2) of that state |
| 6 | `J_P` | kg/(m2 s) | PE rate per **exposed** area, 0 <= J_P <= rho_v a |

then two scalars `D`, `R` [m]: committed melt-front proxy (depth, radius) at t_n, both non-decreasing.
PE on overlap A_ki during a segment: `dm = J_P A_ki dt_seg`, `u = J_P/rho_v`, native energy `dm (h + u^2/2)`, kinetic part `dm u^2/2`.
No renormalisation to a changed area, no column limiter; nothing on covered overlaps (rejected offers are logged by the gas side).
The Knight state is evaluated by the gas from `Ts` and its instantaneous pre-source pressure (section 1, item 3).

## 2. Receipt: gas -> target, what the gas actually exchanged in interval n

Sums over all source segments and ranks, order fixed:

| # | field | unit | meaning |
|---|---|---|---|
| 0 | `K_kg` | kg | Knight mass given to the gas, >= 0 |
| 1 | `K_J` | J | its **total native** energy `sum dm b_K`, kinetic part included, `s` **not** subtracted |
| 2 | `K_kin_J` | J | kinetic part, contained in `K_J` |
| 3 | `P_kg` | kg | phase explosion, as above, >= 0 |
| 4 | `P_J` | J | `sum dm (h + u^2/2)` |
| 5 | `P_kin_J` | J | kinetic part, contained in `P_J` |
| 6 | `C_kg` | kg | condensate taken **from** the gas, >= 0 |
| 7 | `C_J` | J | total native energy taken with it, `sum dm b_C`, >= 0 sign convention as mass |
| 8 | `C_kin_J` | J | kinetic part, contained in `C_J` |
| 9 | `W_J` | J | conductive wall heat after the limiter, **positive gas -> target**, signed |
| 10 | `L_J` | J | laser energy absorbed by the target, `sum A_ki alpha_k I_s dt` (with the floor under the transparent rim) |
| 11 | `open_m2s` | m2 s | exposed area-time `sum A_ki(exposed) dt_seg`, 0 .. A_ring dt |
| 12 | `p_mean` | Pa | > 0, time mean of the pre-segment pressure, first gas cell above floor or rim, columns -> ring by the R1 linear map (even at the axis) |
| 13 | `trans_mean` | 1 | time mean of the transmission I_s/I_top, same map, 0..1 |

Also the segment records of the interval and the exposed columns at its end (`docs/E1_WIRE.md`). The predictor forms its evaporation, condensate, wall
heat and light from them (E1-r2); the settlement uses the 14 receipts alone.

With it one more array: `A_open` [m2], exposed area per ring **at the start of the next interval** (t_n+dt).
Before the first interval only `A_open` at t = 0 is needed (the target starts with tau = 1, p = p0, no W and no C).

The target refuses: non-finite values, negative masses, K/P/C mass or wall heat with `open_m2s` = 0, `open_m2s` > A_ring dt,
an energy without mass, a kinetic part above the total, `P_kg` > `J_P open_m2s`, a PE energy per kg different from the packet (relative 1e-9), transmission outside 0..1.

Not in the receipt, kept in the gas ledger by name: exterior collector (wall heat, condensate mass and energy outside the rings),
parcel supply, omitted directed impulse, rejected offers, contrary-pressure (would-be veto) PE mass, p_PVTE/p_kin.

## 3. Order per interval (Python API, `lipsim.target.e1_target`)

```
tgt = E1Target(mat, laser, r, eos)          state = tgt.initial()
tgt.columns(centres, edges)                 gas columns; default: one column per ring
packet = tgt.predict(state, feedback, t_n, dt)      feedback = Feedback(A_open, last receipt or None, open columns, segment records)
... gas advances from t_n to t_n+dt with this packet ...
state, row = tgt.settle(state, receipt, packet, segment records)     both start from the same saved state
```
After the last interval: `settle` as always, then `tgt.finish(state)` gives the totals and the checks. There is no tail. `K_miss_*`, `L_miss_J`: Knight
and light formed again from the segment records against the receipts, limit 1e-9 of the absolute sum. `K_space/delay/mask_J`, `lag0_J`, `lag1_J`,
`lag_switch_*`: parts of the lag, information only (meaning: `LAG` in `e1_target.py`).
Any violation raises `E1Error`; the session must then stop all ranks.

## 4. Comparison points

`tests/data/e1_points.json`: inputs and expected `e, p, cs2, h, a`, the pressure root and the Knight state (required agreement 1e-9 relative).
