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
