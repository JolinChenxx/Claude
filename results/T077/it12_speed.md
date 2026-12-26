# T077 timestep / speed diagnosis

**Sampled:** 2026-12-10 09:31 UTC+8. Read-only inspection; no solver or worker was started, stopped, or modified. Paths below are on `D:\sim_runs`.

## Executive finding

The primary slowdown is real and is strongly associated with a collapse in accepted hydro-step `dt` after about 30–40 ns, not a merely stale budget: it12's latest `dbl.out` timestep is about 0.0021 ns, versus about 0.0245 ns near the end of it11 (roughly 12× smaller). The most recent PLUTO source-limit diagnostic for it12 says **kind 2, heat/radiation energy source**; that diagnostic's limiter cell is at the axis/target-adjacent crater opening. RKL work also increased (16–17 stages versus 8 in it11). The log does not separate the heat and radiation contributions within kind 2, so it cannot identify which of those two dominates. This evidence does not support calling RKL the accepted-`dt` limiter by itself; RKL stage count is an additional per-step cost.

The r25 hedge's accepted `dt` recovered after an early low-dt period, but its most recent output `dt` is 0.00828 ns. Its latest sampled log checkpoint has **Nrkl=63** (step 52,000), and the logs contain extensive `ConsToPrim` floor-repair warnings. The exact current limiter for the hedge is not established: its last located `lip dt-limit` record is an older kind-3 mass-source event at step 42,000, not a current-time report.

## Progress and sampled `dt` history

`dt` below is the accepted timestep recorded in PLUTO `dbl.out` (time units are ns). Values are representative output rows, not every solver step.

| Member | Latest budget `t_ns` | Latest snapshot `t_ns` | Latest snapshot `dt` (ns) | Recent step samples `(t_ns, dt_ns)` | Latest short-window snapshot rate* |
|---|---:|---:|---:|---|---:|
| it11 (completed) | 800.000 | 800.000 | 0.01786 | (400, .02490), (600, .02609), (797.48, .02491), (800, .01786) | 326 ns/h at final 5 intervals |
| it12 primary (active) | 90.000 | 87.499 | 0.002054 | (40, .001079), (60, .001095), (70, .001237), (80, .001425), (84.999, .001687), (87.499, .002054) | 11.1 ns/h at final 5 intervals to 09:20 |
| it12b hedge (active) | 199.494 | 197.494 | 0.008285 | (40, .001099), (60, .001183), (80, .002254), (100, .008794), (150, .017689), (180, .021285), (194.986, .014458), (197.494, .008285) | 30.5 ns/h at final 5 intervals to 09:24 |

\*Computed from adjacent snapshot timestamps and file modification times; short windows are noisy and should not be treated as a long-run throughput estimate. it11's late rate is not representative of its full 800 ns runtime.

### Limiter and RKL evidence

| Member | PLUTO log evidence | Interpretation / confidence |
|---|---|---|
| it11 | At step 51,000, `dt=0.027463 ns`; `lip dt-limit kind 3` (mass source), `[i,j]=[3,3]`, `dt_src=2.774e-10 s`; `Nrkl=8`. | The custom diagnostic reports the mass-source stability bound stricter than its pre-existing hyperbolic inverse-step estimate. This is a completed-run endpoint, not the active state. |
| it12 | At step 54,000 (`t=89.049 ns`), `dt=0.0022015 ns`; repeated `lip dt-limit kind 2` (heat/rad), `[i,j]=[3,3]`, `q≈1.00e19`, `dt_src=2.224e-11 s`; `Nrkl=16` (step 53,000: 17). | Direct source-limit evidence. Kind 2 combines the net heating/radiation energy term; the diagnostic does not disaggregate it. Overall accepted `dt` can be further reduced by another global bound, so `dt_src` is not equated to logged `dt`. |
| it12b hedge | Latest located `dt-limit` line is step 42,000, kind 3 (mass), cell `[4,3]`, `dt_src=9.424e-10 s`; at step 52,000 (`t=186.83 ns`) log has `dt=0.018936 ns`, `Nrkl=63`; latest snapshot at 197.494 ns says `dt=0.008285 ns`. | The 42k limiter record is stale relative to the latest state. The high RKL stage count is clear per-step overhead; no current source-vs-hydro limiter record was found in the sampled log tails. Do not attribute current accepted `dt` to that older mass limit. |

The code's log diagnostic is emitted only when a custom source inverse-step bound exceeds PLUTO's current hyperbolic inverse-step estimate. In `lip_glue.c`, kind 2 is `abs(q_laser - net_radiative_loss)/(F_E*rhoe)`; kinds 3 and 4 are mass and vapour limits. The RKL count is reported separately after the `lip dt-limit` diagnostic. The messages do **not** prove that one mechanism alone accounts for wall-clock throughput.

## Cell/state inspection

The latest complete snapshots were read from `dbl.out`/`data.NNNN.dbl`. Sound speed was evaluated from the same `v1d_kz/eos.bin` table derivatives and Gamma1 clipping used by the production C EOS routine; `|v|` uses the saved radial/axial velocity components. Coordinates are cell centres in microns.

| Member / snapshot | Maximum T (K), location `(r,z)` | Maximum `cs+|v|` (m/s), location `(r,z)` | Source-limit cell / geometry |
|---|---|---|---|
| it11 / 800 ns | 11,809 at (265.41, 92.50) | 3,021 at (108.75, 210.65) | Last reported kind-3 cell `[3,3]` = approx. (0.25, 0.5); in the crater opening, adjacent to the target floor, not a solid wall cell. |
| it12 / 87.499 ns | 116,071 at (20.25, 137.39) | 27,600 at (0.25, 95.50) | Current kind-2 cell `[3,3]` = approx. (0.25, 0.5), target-adjacent axis cell in the crater opening; it is not itself the crater rim/wall. At step 54k its logged T was 27,930 K. |
| it12b / 197.494 ns | 82,849 at (3.25, 250.00) | 8,664 at (3.25, 250.00) | Last identified limiter `[4,3]` ≈ (0.75, 0.5), also in the crater opening; kind 3 mass bound is from step 42k only. |

For it12, the highest `cs+|v|` and maximum T occur in the plume and are **not** the source-limiter cell. The most recently logged speed maximum is step 54,000 at `[4,158]`, `|v|=23.08 km/s`, `T=35,700 K`; it is distinct from the source-limit cell.

## Retry / warning check

- it12's sampled rank logs show no `NaN`, negative-pressure, table-clamp, or explicit retry/failure message. Its budget continues advancing.
- it11 completed at 800 ns / `Done`; its logs do contain repeated `ConsToPrim: rhoe < 0 or T < T_CUT_RHOE` floor-repair warnings (for example around step 31,144). These are warnings/repairs, not a recorded step abort.
- it12b logs also contain extensive `ConsToPrim: rhoe < 0 or T < T_CUT_RHOE` warnings (recent examples through step 52,762). No explicit negative-pressure, NaN, or retry/step-abort text was found in the sampled tails. Rank logs 0/1 are several GB each, so warning volume is material; its causal contribution to wall time is plausible but not proven here.

## Process state at sample

Two MPI parents and 32 `pluto.exe` ranks were present (16 per active iteration). it11 had reached 800 ns and was complete. No process was stopped or altered.

## Sources / method

- `budget.csv` (latest run progress), `dbl.out` (accepted `dt`, time, step), `grid.out` + latest snapshots (cell state), and per-rank `pluto.*.log` tails.
- `pluto/lip/lip_glue.c` source-limit definitions and `pluto/lip/lip_tables.c`/`pvte_law.c` EOS sound-speed calculation.
- Log-tail searches were bounded to recent bytes; therefore absence statements are scoped to examined log tails, not a full forensic scan of multi-GB logs.
