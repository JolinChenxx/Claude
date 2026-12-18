# T111 report

**Blocked: historical EOS solver cannot bracket electron density at new cold nodes.** The scheduled build exited 1 before emitting any table binaries. The original it15 tables and the remaining T110 gates were left alone. No production run or lip_tables_x pack was created.

## Exact archived table set

The r3 it15 batch points at D:\sim_runs\tables\v1d_kz with NEC_LIMIT=0 (thin NEC). SHA-256 comparisons identify eos.bin and opt.bin byte-for-byte as the v1d_kz manifest inputs. Their historical builder was configs/tables/v1d_kz.yaml at e7f9db81df2e5e557654399a320fc83b0d2f5d09. The archived opt.bin includes the base builder's nec_trap field. It does not use a T076 R25/R50/R100 replacement. No T076 derived rebuild is required.

| File | Exact provenance | SHA-256 |
|---|---|---|
| eos.bin | v1d_kz EOS builder | 8d3ad1d053f9078c8df34979c2d7f1dbe2478016b941526e510bcab52aba39cb |
| opt.bin | v1d_kz optics/transport builder | b132526adad5cbe9b716cd1f3b9b549a39944f3c4629de31d13193faa1808a53 |
| pop.bin | v1d_kz manifest companion, absent from native solver lip_tables | 995cb4787a6d5a164fef56e5cd718325d3c84a697fbe99ff332a6595659a379f |
| target_source.bin | T078 r3 it15 target/source output for T078_it12_case.yaml, copied by batch from its source directory | 5deaf73ee85fbe21fdbd06a178853fca2a7feda6f194c551a775d19afe9c044c |
| crater.txt | batch.write_crater_table from it15 source/melt_history.csv | 047c9731eaf750ea9274e81ee5c4875579234154e30fe4b49cad3bc2ebed957f |
| crown.txt | batch.write_crown_table with the growing-crater mode (crater_only table) | ad8569955a0869fb7b46a79ab58c3fe00e1c8bddb097882c2f62962c674088cf |

The last three files use source/geometry axes. They are to be copied byte-for-byte into a qualified pack.

## Grid and scheduled build

The archived arrays were extracted from eos.bin. The configuration prepends 30 density nodes at spacing 0.1 and 51 temperature nodes at spacing 0.019966251572327044, yielding shape 111 x 211 x 14. The new minima are log10 rho = -8 and log10 T = 1.2827511698113208 (19.1756974913 K). The original maxima and Y nodes are unchanged. The default and extended configs were both checked using the repository grid function, and every original axis entry is bitwise identical.

Explicit arrays avoid recreating the original part of the grid with a differently rounded linspace. The builder accepts these arrays through an optional nodes key. The scheduled command used python -m lipsim.tables.build against an isolated historical source snapshot with the explicit-axis reader adapted locally. The registry and NIST manifest hashes matched the historical manifest. No EOS, optical, transport or solver parameters changed.

Task Scheduler launched PID 28240 using 24 one-thread workers after sampling 68.9 busy logical CPU equivalents out of 128. Including the worker reservation leaves the projected load below 90%. The job exited 1 in 5.0 seconds.

## Blocker

At rho = 1e-8 kg/m3, T = 19.1756974913 K and Y_Cu = 0, the historical EOS electron-density residual is -90.7755 and -733.643 at the lower and upper Brent bracket endpoints. The same-sign bracket also occurs at Y_Cu = 1 and at the old density edge with Y_Cu = 0. Read-only probes at 200.000002 K succeeded at both density points. The root bracket is [-600, log(10 n_tot)] in log electron density. The residual floor term gives log(1e-300) near the neutral cold corner, below that lower endpoint.

The build produced no binaries, so old-field bitwise equality, finite/positive field checks, cold thermodynamics/optics, boundary derivatives, and the 10,000-point C interpolation comparison remain unverified. The builder was not modified to change the charge solve. See the [raw build error](T111/build.stderr.log) and [bracket probes](T111/bracket_probe.txt).

## G-4 addendum rerun

**Blocked after the neutral-limit branch.** Commit 191d3d3c added the registered guard to mixture.equilibrium. The v1d_kz builder and its opacity and transport paths call mixture.equilibrium. They do not use saha.solve, which remains unchanged. Five in-range old-grid spots reproduced all 37 original builder fields bitwise against the pre-guard code.

The pinned historical build ran under Task Scheduler with 24 workers (builder PID 35812, scheduler runner PID 58084, service PID 4660). It passed the old bracket failure, then emitted molecular-population overflow and invalid transport warnings. A probe at rho=1e-8 kg/m3, T=19.1756974913 K, Y_Cu=0.001 yielded NaN N2/O2 populations, pressure, and energy. The first trapped floating-point error is exp overflow in the molecular population calculation at mixture.py:243. The enthalpy-difference traceback reaches the same calculation via diffusion.py:76. The live build also logged invalid divisions in conductivity and diffusion. See [tracebacks](T111/guarded_cold_traceback.txt) and [builder stderr](T111/guarded_build.stderr.log).

The scheduled task was stopped as requested. Its verified builder PID and 24 worker PIDs were terminated after the scheduler left them running. There is no natural solver exit code for this stopped attempt. Nothing was changed in the optical, transport or molecular-population formulas.

The [partial neutral-limit census](T111/guarded_neutral_limit_nodes_partial.csv) lists **2,764 distinct logged grid nodes** reached before the stop. The largest logged absolute ionic charge divided by total elemental number density was **3.7584864282408065e-280**, taking the maximum across neutral-limit Debye iterations per node. This is a partial census because the grid sweep did not finish.

| T111 check | Rerun outcome |
|---|---|
| (a) Every old field/node bitwise identical | Five old-grid spot nodes passed for all 37 fields. Full table comparison unavailable. |
| (b) Finite fields and positivity | Failed at the tested new cold node. Molecular populations, pressure and energy were nonfinite. |
| (c) Cold ionization, pressure and energy | Logged ionization was negligible at reached neutral-limit nodes. The cold failure prevents the full pressure and energy checks. |
| (d) Derivative continuity | Unverified. No completed table to compare. |
| (e) Cold emission and absorption | Unverified on the extended grid. Transport diagnostics were nonfinite. |
| (f) C interpolator lookup comparison | Unverified. No extended binary to load. |

No extended binaries were emitted or packed, and no production run was launched.

## Corrected G-4 addendum 3 build

Task Scheduler builder PID 68328 exited 0 in 1,991.9 s using 24 workers. The 111 x 211 x 14 grid contains 327,894 nodes. The 51 temperature nodes below 199 K use frozen composition, optics and populations, for 79,254 frozen grid nodes. Zero grid nodes entered the direct neutral-limit guard. The prior cold optics build was superseded. EOS and transport use actual temperature.

| Check | Result |
|---|---|
| (a) Archived grid | All 37 fields at all 181,440 original nodes were bitwise identical. Original axes were also bitwise identical. |
| (b) Finite fields and positivity | No NaN or Inf. Every positive original value stayed positive, and pressure and internal energy are positive throughout. |
| (c) T < 500 K | Max ionization fraction 3.7324e-37. Max relative pressure and frozen-cv energy deviations 1.1102e-15 and 5.3640e-3. Max alpha1064 1.9773e-37, nec_thin 1.8569e-23, nec_trap 1.5503e-25. |
| (d) Derivatives | Maximum absolute neighboring secant changes 0.0084171 for d ln p / d ln rho at the old density edge and 5.1890e-5 for d ln e / d ln T across the old temperature edge below log10 rho = -5. |
| (e) T < 200 K | Max alpha1064 1.7448e-95, nec_thin 1.1206e-79, nec_trap 8.4834e-82. |
| (f) Solver C interpolator | Per table, 9,780 interior and 220 lower-edge samples. Zero bit mismatches in all fields in both groups. |

The solver pack is alongside the archived it15 lip_tables directory as lip_tables_x. The target source, crater and crown files were byte-copied and hash-verified. The population binary was verified separately.

- eos.bin SHA-256 9c1d07ff811d3106ed6580ffdac6ccc12f7ef2c119a8f7608a75d8cf4626d1bd
- opt.bin SHA-256 66f620dc97f7312b0d41d24b101b227c8641055f29ebfaf3833f046d80f3af27

See [verification details](T111/verification.json), [EOS lookup](T111/eos.bin_lookup.csv), [optics lookup](T111/opt.bin_lookup.csv), and [population lookup](T111/pop.bin_lookup.csv).
