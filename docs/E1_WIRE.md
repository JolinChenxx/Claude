# E1: exchange between PLUTO and the target server

Field meaning and units: `docs/E1_INTERFACE.md`. This file: transport, order, gas-side files. Codec for the server: `src/lipsim/target/e1_wire.py`;
gas side: `pluto/lip/lip_sync_io.c` (`lip_e1_*`), called by rank 0 only from `pluto/lip/lip_e1.c`.

## Switch

`lip_tables/e1.txt`, one `key value` per line. Without the file the solver is unchanged.

| key | meaning |
|---|---|
| `port` | port of the server on 127.0.0.1 |
| `intervals` | number of exchange intervals N; `tstop` must equal N dt |
| `dt_s` | interval length dt in s; knots t_n = n dt |
| `replay` | 1: answers are read from `lip_tables/e1_served.bin`, no server |
| `radiation_off` | 1: no radiation. Refused unless built with `build_pluto.py --test-hooks` |

Refused together with E1: `sync.txt`, `target_source.bin`, `crater.txt`, `crater_knots.bin`, `preion.txt`, `pulse.txt`, any start that is not cold, `VMOM 1`,
`BD_ON 1`, `NEC_LIMIT 1`, `PULSE_TAB 1`, `CROWN_ON 0`, `BACKP 0`.

## Messages

Little endian, no padding, `f8` in SI. Header in both directions: 8 bytes `LIPSYNE1`, then four `i4`. The gas asks, the server answers once.

| request (`type, n, count, version = 1`) | body | answer (`status, n, nr, nf`) and body |
|---|---|---|
| 0 hello, n = N | `f8` dt, p0, Lv, Tb, R; SHA256 of `eos.bin` and `opt.bin` (32 bytes each) | `0, N, nr, 7`: `f8` s, p_b, r[nr]; SHA256 of the server's `eos.bin` (must match) |
| 1 settle, n = completed interval, -1 at the start; count = nr | `i8` first segment, segments, steps; `f8` t_from, t_to, covered time; `f8` receipt[14][nr], A_open[nr] | `0, n+1, nr, 7`: `f8` D, R, packet[7][nr]; after the last interval (n = N-1): nf = 0 and only D, R |
| 2 terminal, n = N, count = number of ledger columns | `f8` t_end, last row of `e1_ledger.csv` | `0, N, 0, 0` |
| 3 failure | - | none; the server fails the member |

- Interval n is settled before packet n+1 is predicted. The first packet must have D = R = 0. D and R never decrease.
- For n = -1 the receipt is zero and only `A_open` counts.
- The terminal message is sent after the last hydro and RKL update, with the state at `tstop`. A run is complete only if it was answered.
- A status other than 0, a wrong size, index, value or table stops all ranks. If the connection closes without a terminal message, the member has failed.

## Time

A source step covers [t, t+dt_step] and is cut at every knot inside it. Each segment uses the packet of its interval and the pressure before it.
A knot within 1e-9 dt of a segment end counts as reached. The wall is a step function of the latest committed knot; it is applied at the end of the
source step, so `A_open` is what the first segment of the next interval sees unless a wall update falls inside that interval.
Every source, laser and radiation term is evaluated per segment.

## Files written by the gas

| file | content |
|---|---|
| `e1_receipts.bin` | every request, byte for byte |
| `e1_served.bin` | every answer, byte for byte (input of `replay`; a replay does not write it) |
| `e1_ledger.csv` | cumulative totals at every analysis output |
| `e1_walls.csv` | wall actually applied: step, time, knot, D, R, solid cells, covered columns |

Columns of `e1_ledger.csv` (full 2 pi, kg and J, native gas energies, energies include kinetic energy):

| columns | meaning |
|---|---|
| `E_g_J`, `M_Cu_kg`, `M_g_kg`, `*0_*`, `s_J_kg` | gas inventory now and at t = 0; shift s |
| `L_inc_J`, `L_g_J`, `L_t_J`, `L_esc_J` | laser: incident, into the gas, into the target, reflected and escaped |
| `R_g_J`, `R_withheld_J` | radiated by the gas; withheld by the limiter |
| `K_*`, `P_*`, `C_*`, `W_J` | sums over the rings of the receipt quantities |
| `X_W_J`, `X_C_*` | wall heat and condensate on the floor outside the rings |
| `D_kg`, `D_J` | parcel evaporation |
| `U_*`, `F_*`, `pushed_*`, `covered_n`, `uncovered_n` | moving wall: gas without a place, refill of uncovered cells, gas pushed out, events |
| `rejected_P_*`, `veto_P_kg`, `over_capacity_kg` | phase explosion offered on covered area; emitted against p >= p*(Tlim); emitted with (J_K + J_P) > rho_v a |
| `K_impulse`, `P_impulse` | outflow momentum that is not given to the gas, kg m/s |
| `W_limited_*`, `C_limited_*`, `C_trace_n` | limiters; condensate below the density range of the table |
| `clamp_*`, `repair_n`, `rho_outside_n` | temperature inversions that left the table in the source step and in the hydro step; densities outside it. A valid run has zero |
| `Oh_*`, `Op_*`, `O_*` | outflow at r_max and z_max: hydro, conduction with diffusion (`dh`: its interdiffusion part), sum |
| `leak_*`, `leak_abs_*` | flux through faces of solid cells, signed and absolute |
| `load_max`, `pvte_min`, `pvte_max` | largest (J_K + J_P)/(rho_v a) with J_P > 0; range of p_table/(rho R T) of the Knight vapour |
| `res_E_native_J`, `res_E_shifted_J`, `res_Cu_kg`, `res_M_kg` | gas balance: inventory change minus all of the above |
| `tally_defect` | receipts summed over intervals against the independent sums, relative; -1 until the last interval is settled |
