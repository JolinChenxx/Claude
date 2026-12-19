# T115: G-6A/B/D engineering qualification

**Interim:** G-6A unit gates passed on the 1676d5a9 base. G-6B/D qualification is running in Task Scheduler; the 90 ns X restart is conditional on passing those gates. No G-6C or 800 ns run.

| Gate | Interim result |
|---|---|
| G-6A zero RHS | Serial and 16 MPI ranks: every stage bitwise identical for stage counts 2–33, at Cu=8.71891233510053 (upper), 8.7189123351005282 (one ULP below, astra case), and −8.71891233509181e−12 (lower). |
| G-6A nearly pure transport and conservation | Nonzero Cu transport with the production parabolic RHS, Y near [1−1e−10, 1]; zero rejected stage conversions. Weighted Cu and total-energy residuals printed as zero at all six stages on both decompositions. |
| G-6A smooth eigenmode | 16-rank N=4:N=8 ratios 3.91622741, 4.00503673, 3.83423744 (fixed 2, fixed 6, adaptive). Both serial and MPI satisfy the ±0.05 order window against T113. |
| G-6B | Uses identical ambient initialisation for the inactive solid–solid pair in scratch only, after final reflected states and before conversion. Active-flux/timestep, frame-63 replay, PVTE static, and piston checks pending. |
| G-6D | Explicit flush at every completed audit row, including rejection/restore and pre-validation source rows. Opt-in source audit uses `LIP_SOURCE_AUDIT=1`; output includes actual SI dt, pre/trial U in code units, T/Ts, signed wall/radiative debits, laser, and mass/energy/momentum removed by condensation. Replay evidence pending. |

Task Scheduler run PIDs: serial increment 71388, serial smooth 59220, MPI increment 49904, MPI smooth 10992 (all exit 0); qualification wrapper 38608. Raw logs/outcomes: `D:\sim_runs\T115` and `D:\sim_tools\T115`. Admission uses the workstation logical-CPU sampler and 90% cap.

## After astra 1219-B — 2026-12-19 08:11 +08:00

- No-solid-pair identity passed: 9,408 active face records and one inverse hydro timestep matched at full binary64 precision. This does not establish CFL independence when solid pairs exist. The CFL rule is unchanged.
- Both frame-63 F replays exited 0 at 62.510 ns, step 24591; both RK stages of the axial 17|18 scratch pair matched after the fill. This pair was local on both radial layouts, not a shared MPI face.
- PVTE static/radial comparisons at 1/2/16 ranks had zero field differences; thick static swept volume and gas-volume changes were zero. Eight piston cases and six piston restarts exited 0; all restart field maxima were zero and the maximum epoch difference was 6.78e−20.
- Item 1: X dump-33 restart is running under Task Scheduler (16-rank MPI PID 58132); last completed geometry epoch observed was step 46434 at 83.207019 ns. If X fails, trace accepted Cu drift before any numerical change.
- Items 2–5 are not started: T114 refreshes take priority and X must finish first. The 62.51 ns F replay validates the audit fields, not the dump-17 −46.5 J/m³ hypothesis. Hand off after the dump-17 comparison or on an earlier failure.

## Dump-17 audited replay (item 2) — 2026-12-19

**Confirmed:** both layouts hit the expected G-1 source rejection at step 13420, RK stage 2, t = 42.511521421777651 ns. Rank 1 local (10,3) and (9,3) yielded identical pre/trial U and debit columns. Actual dt was 1.2484685305492883e−12 s; T = 40258.4741002 K and Ts = 1137.00991253 K. The final local source check-1 row survived abort in both layouts; see [extracted rows](T115_dump17_audit.json).

| §C check (both layouts) | Value |
|---|---:|
| Mass / Cu residual (kg/m³) | +8.64e−20 / +8.64e−20 |
| Radial / axial momentum residual (kg/(m² s)) | +6.11e−16 / −9.23e−16 |
| Total-energy balance residual (J/m³) | +1.75e−11 |
| Pre-source internal energy (J/m³) | 299510.598821 |
| After laser (+0.589090) and radiation (−0.238698), then wall debit (−298081.978322) (J/m³) | 299510.949212 → 1428.970890 |
| Condensation mass (kg/m³); total / kinetic / thermal debit (J/m³) | 9.97016442e−6; 1729.239056 / 253.765446 / 1475.473610 |
| Trial internal energy (J/m³), directly from U | **−46.50272035** |

The thermal debit exceeds post-wall internal energy by 46.50272035 J/m³; negligible mass/Cu balance residuals show no additional injection is needed to explain the trial. The T113 raw candidate gives −46.50263719 J/m³. New-minus-old candidate U (code units) is [1.023e−14, 6.704e−13, −2.291e−12, 0, −6.786e−11, 1.023e−14, 0]: close but not bitwise identical.

Task Scheduler MPI PIDs: 16 ranks 67520 (projected 68.69/128), 15 ranks 39188 (79.06/128), both exit 1 as expected. X PID 58132 remained live at 84.091704 ns (step 47345) at the comparison. G-6C and CFL unchanged; no 800 ns runs. Items 3–5 remain open.

### X progress and rate — 2026-12-19 10:05 +08:00

MPI PID 58132 remained live. The completed geometry epoch advanced from 84.270987024 ns (step 49362, 10:04:23.75) to 84.272665802 ns (step 49399, 10:05:52.23): **0.0683 ns/h** over the sampled 88.47 s. That interval averaged **4.54e−5 ns/step**; the latest explicit solver dt was **5.5494e−5 ns** at step 49000. At the sampled rate the remaining 5.7273 ns would take about **84 hours**, not a completion forecast: dt fell from 9.8788e−5 ns at step 48000, and both step size and throughput can change.

### 2026-12-19 14:04 +08:00 status

T115 X (MPI PID 58132) is live. Latest post-phase wall epoch is 84.402007124562971 ns, step 55060, frame 84. Frame 85 at 84.5 ns has not been reached.

### 2026-12-19 15:04 +08:00 status

T115 X (MPI PID 58132) is live at 84.420257619155294 ns, step 56490, frame 84. Frame 85 at 84.5 ns remains pending.

## X restart to 90 ns (item 1) — 2026-12-20

The 16-rank G-6A/B/D diagnostic restart (MPI PID 58132, Task Scheduler wrapper PID 38608) exited 0 at 00:11:13 UTC+8. The terminal wall epoch is 90 ns, frame 90, step 70777 (phase 2). The final budget row is at 90 ns and dump 36 was written. Rank 0 reported zero rejected conversions, retries and depth at termination. Raw evidence is in D:/sim_runs/T115/X_restart_90 (outcome.json, wall_epochs.log, budget.csv, pluto.0.log and data.0036.dbl) and D:/sim_tools/T115/qualify.log.

This closes the T115 diagnostic X milestone. The F comparison was handed off in bcff9dfb. Items 3–5 remain open. The sampled X progress log shows up to 63 RKL stages, so that log alone cannot establish the full-run maximum required for item 3.

