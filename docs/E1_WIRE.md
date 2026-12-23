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
| `frozen_pressure` | 1: Knight flux, veto and the pressures of the records use `lip_tables/e1_pressure.txt` (one Pa value per column). Same refusal |

Refused together with E1: `sync.txt`, `target_source.bin`, `crater.txt`, `crater_knots.bin`, `preion.txt`, `pulse.txt`, any start that is not cold, `VMOM 1`,
`BD_ON 1`, `NEC_LIMIT 1`, `PULSE_TAB 1`, `CROWN_ON 0`, `BACKP 0`.

## Messages (version 2, PREREG E1-r2: `results/SYNC_1223/astra_1223L_lag.md`)

Little endian, no padding, `f8` in SI, `u1` flags 0 or 1. Header in both directions: 8 bytes `LIPSYNE1`, then four `i4`. The gas asks, the
server answers once. Version 2 only adds to version 1; the 14 receipts, the 7 packet fields, D, R and the terminal exchange are unchanged. A
client of another version is refused. nc: global gas columns; nr: rings; no: overlaps; ns: segments of the interval.

| request (`type, n, count, version = 2`) | body | answer (`status, n, nr, nf`) and body |
|---|---|---|
| 0 hello, n = N, **count = nc** | `f8` dt, p0, Lv, Tb, R; SHA256 of `eos.bin` and `opt.bin` (32 bytes each); **`f8` column centres[nc], column edges[nc+1]** | `0, N, nr, 7`: `f8` s, p_b, r[nr]; SHA256 of the server's `eos.bin` (must match); **`i8` no; `i4` column[no]; `i4` ring[no]; `f8` area[no]** |
| 1 settle, n = completed interval, -1 at the start; count = nr | `i8` first segment, segments (= ns), steps; `f8` t_from, t_to, covered time; `f8` receipt[14][nr], A_open[nr]; **`u1` open_now[nc]; ns segment records** | `0, n+1, nr, 7`: `f8` D, R, packet[7][nr]; after the last interval (n = N-1): nf = 0 and only D, R |
| 2 terminal, n = N, count = number of ledger columns | `f8` t_end, last row of `e1_ledger.csv`; **SHA256 of every byte the gas sent before this request; SHA256 of every byte it received before it** | `0, N, 0, 0` |
| 3 failure | - | none; the server fails the member |

Segment record, in time order, 8 + 17 nc + 32 no bytes:

| field | meaning |
|---|---|
| `f8` duration | s; the segment starts at t_from + the durations before it |
| `f8` p[nc] | Pa, first fluid cell above the floor or the rim, before the sources of this segment; on an open column the pressure the Knight flux used |
| `f8` trans[nc] | transmission of the column down to the target surface, laser sampled at the segment start at the column centre; 1 without light |
| `u1` open[nc] | 1: the floor of the column is exposed during this segment; 0: under the rim |
| `f8` W_J[no], C_kg[no], C_J[no], C_kin_J[no] | per overlap, as booked, after the energy limit and the half-available-Cu limit that the overlaps of a column share. W signed, positive into the target. C_J in the gas's native scale and including C_kin_J, like the receipt: the shift s is not applied |

- Interval n is settled before packet n+1 is predicted. The first packet must have D = R = 0. D and R never decrease.
- For n = -1 the receipt is zero, ns = 0, and only `A_open` and `open_now` count: empty history.
- `open_now` is the mask at the moment of the message, the basis of `A_open`. It can differ from the mask of the last segment, because the wall moves at
  the end of a source step. It holds for the prediction only.
- The terminal message is sent after the last hydro and RKL update, with the state at `tstop`. A run is complete only if it was answered.
- After that answer the gas sends nothing more, shuts down its sending side, reads until the server has closed as well, and closes the socket.
- A status other than 0, a wrong size, index, value, hash or table stops all ranks. If the connection closes without a terminal message, the member has
  failed.

### Overlaps

Ring edges: e[0] = 0, e[k] = 0.5 (r[k-1] + r[k]), e[nr] = r[nr-1] + 0.5 (r[nr-1] - r[nr-2]). For column i ascending, then ring k ascending: lo =
max(x[i], e[k]), hi = min(x[i+1], e[k+1]) with the column edges x; an overlap exists if hi > lo; its area is pi (hi - lo) (hi + lo). Written this way
the list is the same on both sides bit for bit in the indices. The server derives it from the hello and sends it; the gas derives its own and
stops if an index differs or an area differs by more than 1e-12 of the column area. The floor outside the last ring edge is not an overlap.
Columns are numbered globally from the axis. Every column belongs to exactly one MPI rank (checked at the start); the records are gathered
to rank 0 at the exchange, so their content does not depend on the decomposition beyond that of the gas itself.

### Checks of a settle message

`e1_wire.check_settle` on the server and, independently, `scripts/score_e1.py` on the journal. A failure is a refusal, not a warning.

| check | tolerance |
|---|---|
| ns = segments; first segment = sum of all earlier counts; durations > 0 and their sum = covered time | 1e-12 of dt |
| flags are 0 or 1; pressures > 0; 0 <= transmission <= 1 (1e-12); everything finite | |
| W and C zero on closed columns; C >= 0; C_kin <= C_J; no C_J without C_kg | exact |
| ring sums of W_J, C_kg, C_J, C_kin_J over overlaps and segments = receipts | 1e-12 of the sum of magnitudes in the interval |
| `open_m2s` = sum of area x open x duration; `A_open` = sum of area x open_now | 1e-12 of ring area (x dt) |
| `p_mean`, `trans_mean` = duration-weighted column means, linear in the column centres at r[k], constant inside the first centre, extrapolated beyond the last one | 1e-12 of the largest column mean |

A lost, repeated or exchanged record breaks the duration, mask, sum or mean checks. Records with equal content are exchangeable and
harmless.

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

The first two files together are the complete exchange; the hashes of the terminal message cover them up to that message. Replay of the gas reads
`e1_served.bin` and must reproduce `e1_receipts.bin`; replay of the target reads the receipts and must reproduce `e1_served.bin`. `e1_receipts.bin`
grows by 8 + 17 nc + 32 no bytes per source segment: 5.8 kB on the 188 columns with 24 rings (80 overlaps). The server journal keeps the length and SHA-256 of each
request and every reply in full.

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
