# Referee report and editorial review | Journal of Applied Physics

**Recommendation — Major revision.** I would reconsider a regular Article on what the diagnostic comparisons can establish. A paper claiming predictive energy partition or a validated mechanism of ejection would require new calculations. The subject fits [JAP’s scope in plasma–surface interactions](https://pubs.aip.org/aip/jap/pages/about). The central question is whether an apparently successful shock comparison discriminates among plausible descriptions of the surface and plume.

**Scope.** I fetched ws into a separate bare repository on D: and verified ancestry of 4d1b7f1907d3651498982a9bda219082277c0f73. All draft line numbers below refer to that commit, including blank lines. I used the delivery list to select seven main graphics and seven supplementary graphics, read the specified notes, captions, supplements and bibliography, and checked the numbered results against archived outputs. I used the recorded solver revision 83b49f23 for the release rule. The Chen article and supplement matched the archived PDF hashes. I did not change the working repository, run a solver, replay exchanges or inspect running jobs. The additional comparisons below are calculations on archived outputs.

## Part 1 · Referee report

### A. Contribution in two sentences

In simulations of single-pulse copper ablation in air, several treatments of the surface and gas reproduce the late axial shock at the available resolution after a common time calibration, yet the computed emission is vertically too narrow and fades too quickly, and the separately driven liquid falls short of the observed plateau. An audit of the transferred copper shows why the shock agreement cannot establish the energy partition, while temperature-resolved emission identifies the hot gas responsible for the simulated fading.

**Is that enough?** Potentially. Coupled evaporation, synthetic frames and comparisons at multiple delays all have precedents. The strongest contribution here is a quantitative demonstration of which model differences the diagnostics can distinguish, including a specific failure of energy transfer that the separately closed budgets conceal. The present draft makes readers assemble that result from several sections. It gives more prominence to a single fitted statistic than to the comparison across cases.

### B. Major points in decision order

#### 1. Test how much the shock can resolve before interpreting the agreement

**IV.A, lines 95–97.** “The two trajectories agree closely with the late measurements despite the difference in wall pressure.”

**Finding.** This is descriptively fair. The numerical front is a cell center, and the 0.018 score is easily mistaken for a measure of physical accuracy. On the main trajectory the late radius RMS difference is 9.69 µm. The main and finer tracks give identical radii at 13 of 15 late observations after interpolation. At 327.4 ns seven of the eight Fig. 3 cases give 521.467 µm and one gives 505.750 µm. These are adjacent axial centers, 15.717 µm apart. At 759.48 ns the adjacent center below the selected front is 24.08 µm away. A common numerical staircase can mask physical differences. The 1.2 pressure crossing is also a proxy for a shadowgraph feature. Neither problem invalidates the observed scale of expansion.

**Existing data.** I interpolated each shock track at the high-fluence markers, retaining both 25.2 ns points. The late RMS of ln(model/measurement) ranges from **0.0116 to 0.0259 across all 14 conducting cases**. The corresponding 300 ns axial image spreads are **113.6–118.8 µm versus 150.9 µm**, and the processed 200-to-450 ns signal ratios are **6.62–10.11 versus 2.55**. The explicit 300 ns normalizer cancels in this last ratio, although clipping and the mask still depend on gain. The two copper-property repeats give late errors 0.0339 and 0.0184 and spreads 119.2 and 114.9 µm. The cases are related sensitivity tests, not independent replicates. This comparison should lead the Results.

**Timing control.** The archived T026 and T031 iteration-2 tracks both select 28 ns on the 21 covered points in an integer 10–40 ns scan with equal marker weights. Both tracks end at solver time 800 ns. The two uncovered markers at 839.7 and 936.7 ns cannot be scored by interpolation. The earlier 23-point fit is documented, but its treatment of those two points could not be verified. An integer 0–40 ns scan on the main track instead selects 22 ns on all 21 and on the first six. Keep the inherited offset. Expose the sensitivity rather than retuning.

| Offset added to measured delay (ns) | All 21 | First 6 | Late 15 | Late RMS (µm) |
|---:|---:|---:|---:|---:|
| 0 | 0.7183 | 1.3428 | 0.0337 | 15.78 |
| 23 | 0.0702 | 0.1290 | 0.0155 | 8.01 |
| 28 | 0.0937 | 0.1730 | 0.0180 | 9.69 |
| 33 | 0.1275 | 0.2366 | 0.0194 | 10.92 |

The split falls in a sampling gap between 124.7 and 175.1 ns. Explain why 150 ns was used and report the full score alongside the late score. At 25.2 ns the two measured values are 86.5 and 114.1 µm. At 51 ns the main prediction is 186.35 µm against 137.7 µm. These few discrepancies deserve visibility. The stated digitization precision (about ±1.2 ns and ±2 µm) excludes shot variability, trigger uncertainty and front selection.

**Further archive test.** In the saved main field at 329.50 ns, raising the pressure ratio from 1.2 to 1.5 moves the front from 521.47 to 505.75 µm. At 759.48 ns it moves from 760.88 to 736.81 µm. The 1.2 and 1.3 criteria agree at those two times. Show alternative thresholds and interpolated crossing positions on saved fields, with a rule for missing or disconnected fronts. The 11 exported fields alone cannot rescore all 21 observations at a new threshold. Full stored pressure dumps would allow that. **New computation** is necessary to establish gas-grid convergence. An independent timing test requires independent trigger information.

**Replacement for IV.A.** “With the inherited 28 ns offset, the RMS logarithmic radius difference was 0.094 over 21 observations and 0.018 over the last 15. The two finest exchange intervals gave the same cell-based radius at 13 of the last 15 delays. At 327.4 ns the eight cases occupied two adjacent axial cells, so the shock track discriminates weakly among them at this resolution.”

#### 2. Make relative fading the positive result and separate it from early radiance

**Abstract, line 13.** “The early excess remains unexplained.”

**Finding.** The statement is appropriately cautious about causation but hides useful exclusions. There are three distinct comparisons — instantaneous optically thin power, gate-averaged radiance, and a clipped, masked image sum. A high model-to-reference ratio can reflect weak simulated light at 300 ns, excess at earlier times, or both. A published gray scale cannot establish the absolute error. At 30 and 200 ns neither experimental frame contains a level ≥250, while the simulated frames contain 880 and 944 such pixels. Comparing full linear model sums to processed experimental sums mixes observables.

**Existing data.** The like-for-like processed ratios at 30 and 200 ns relative to 300 ns are **1.592 and 2.325 versus 1.005 and 1.397**. The same main calculation falls by a factor **5.96** between 250 and 450 ns versus **2.30** measured, with zero pixels ≥250 at either endpoint in either series. That result avoids both a flagged endpoint and explicit division by the gain frame. The processed 30/200 ratios are much closer, 0.685 versus 0.719. The corresponding linear model ratio is 1.120. Clipping has materially changed the inference about the early shape of the light curve.

The archived early-brightness tests give 1,176 and 1,202 model pixels ≥250 at 80 ns for gate shifts of −5 and +5 ns, versus 1,194 nominal and 29 measured. Choosing 200 ns for gain leaves 678 at 80 ns but removes the 200 ns flags. The two alternative bands give 750 and 1,638 at 80 ns in **instantaneous** tests. A Gaussian blur matched in uncut variance gives 1,012. At level ≥27 the nominal area ranking reverses (1,896 versus 2,075). These are separate perturbations. They exclude a small gate shift as a complete remedy in this setup and show why the exact flagged area is instrument-dependent. Use the archived frames, timing, camera_variations, gaussian and spectral_variations tables in DIAG_1226/early_brightness. Mark the 0, 20 and 30 ns blur-selection frames and the 300 ns gain frame. Use a common positive-delay set and show zeros as nondetections.

**What remains open.** A measured response curve, raw unsaturated frames and time-resolved spectra would constrain the optical alternatives. A new plasma calculation is needed to test whether energy conservation, non-equilibrium populations or radiation trapping change the early signal. The detector decomposition alone cannot do that.

**Replacement for IV.B, lines 107–109.** “Relative to 300 ns, the processed signals at 30 and 200 ns were 1.59 and 2.32 in the calculation and 1.00 and 1.40 in the images. Before clipping and masking, the corresponding model ratios were 3.08 and 2.75. From 250 to 450 ns the processed signal fell by a factor of 5.96 in the calculation and 2.30 in the experiment, with neither endpoint reaching level 250 in either series.”

#### 3. Resolve the contradictory surface prescription and show the energy audit

**III.B, line 83.** “Energy is not conserved across the target–plume interface.”

**Finding.** Retain this sentence. The error is central to the applied physics. The supplementary parameter row for phase explosion describes a different algorithm from the one used. It omits the kinetic cost in the flux equation and implies an instantaneous receiver veto. The frozen target source and gas injection branch confirm that the receiving pressure test is diagnostic. The 66% figure cannot estimate the mass a revised model would reject.

**Existing data and wording.** Give the following in II.B or SI Methods §1.2 and replace the conflicting parameter row. The budget terms are independently traceable to the interface ledger and its archived recheck.

> Let p⋆ = p₀ exp[(Lᵥ/R)(1/Tᵦ − 1/T)], ρ⋆ = p⋆/(RT) and Tₗ = clip[Tₛₐₜ(p̄), 0.9T꜀, 0.999T꜀], where p̄ is the returned mean pressure and R is the copper-specific gas constant. At Tₗ solve J[Lᵂ + (J/ρ⋆)²/2] = qₑₓ for the nonnegative mass flux J, with Lᵂ = Lᵥ[(T꜀ − Tₗ)/(T꜀ − Tᵦ)]^(0.38) and qₑₓ the excess surface energy per area and time. Limit J to ρ⋆√(5RTₗ/3), set it to zero for p̄ ≥ p⋆(0.999T꜀), and retain unused energy in the surface cell. The receiving gas records local pressure exceedances without rejecting this source.

**Replacement for SI Table S-interface note.** “Relative to solid Cu at the initial temperature, the converted energy carried by mass M is E_g − sM, where E_g is the native gas energy and s = 5RTᵦ/2 − Lᵥ − Hₗ(Tᵦ) = −5.18976 MJ kg⁻¹ and Hₗ(Tᵦ) = 1.38710 MJ kg⁻¹. For rapid release the gas receives 12.412 µJ on this reference and the target loses 2.166 µJ, including 0.940 µJ of exit kinetic energy on each side. The difference comprises 5.022 µJ of retained liquid enthalpy and 5.224 µJ of incompatible vaporization costs. Ordinary evaporation adds 0.994 µJ.”

The 11.240 µJ total equals 36.7% of the target’s own 30.631 µJ laser integral and 2.86% of incident light. The 11.2 µJ **finest** entry denotes rapid release alone. Gross evaporation, net gas energy carried by copper (3.011 µJ on its native reference), the 0.150 µJ optical quadrature difference and missing heat returns must stay separate. Of 64.938 µJ conducted to the wall, 40.812 µJ lies inside the represented annuli and 24.126 µJ outside. Specify the last center (27.5 µm) and outer edge (28.098 µm). Recondensation heat uses the boiling-liquid reference.

**New computation.** Only a full-duration, jointly refined calculation with consistent mass and enthalpy removal, heat return and recession could establish corrected absorption, shock or ejection. The combined short trial changes gas absorption by +25%, target absorption by −7% and radius by +9% at 32 ns experimental delay. Its own pressure, gas absorption, target absorption and recession differences are 0.109, 0.060, 0.079 and 0.160, respectively. No isolated heat-return effect or late correction follows. For this diagnostic article I would accept the explicitly limited comparison without requiring a successful replacement model.

#### 4. Specify what was refined and what was held fixed

**III.A, line 69.** “We halved the coupling interval successively from 0.05 to 0.003125 ns.”

The second and third pair comparisons use different 0.0125 ns realizations. The first chain is S1/S2/S3 and the next is S3r/S4r/S5r. The five quoted mass values use S3r. The final pair holds parcel inputs fixed. The preceding 0.099 pass has little margin. The successful aggregate gates cannot certify pressure history. Report the 0.120 vapor failure in the second pair as well as the pressure failures. S5r replay verifies recorded replies, while the original close check remains failed.

**Existing data.** Show a case matrix with solver, source origin, parcel inputs, wall law, conducted channels and valid diagnostics. State why S4r was retained before the finer comparison. Use the registered pair files, pressure summaries and interface decomposition. In the 72–172 ns window, active area integrated over time increases from 1,674 to 2,702 µm² ns and mean active flux from about 195,000 to 308,000 kg m⁻² s⁻¹ across the end members. Mass released in that window increases from 0.326 to 0.831 ng. This localizes the change better than a coincident pressure residual. The emitting area, stored heat, evolving opacity and pressure switch all vary.

**Replacement.** “We compared successive nominal target intervals in two overlapping series. The 0.025/0.0125 ns pair used the original droplet inputs and failed the pressure and transferred-mass limits. The two finer pairs used rebuilt inputs. Halving the final target interval doubled the number of target steps but increased exchanges with fresh gas data from 47,955 to 61,074. This test varies the exchange schedule under adaptive gas stepping.”

**New computation** is required for a joint gas-step and exchange limit, pressure-switch causality, and target-depth or gas-grid independence. A simultaneous veto cannot be evaluated by deleting recorded mass after the fact. The already reported language about failure of a specific criterion is fair. Avoid claims of proven divergence.

#### 5. Distinguish an informative contrast from a controlled conduction experiment

**VI, line 139.** “The two builds also used different compilers, whose effect was estimated to be at the level of roundoff.”

The common prescribed target arrays are a strength. The original executable used a solver status code in place of a temperature in the bulk conduction routine. Interior values were generally zero and exceptional ones could be 1–3. The separate gas–wall heat term remained active, explaining the 40.6 µJ wall loss even in the defective run. The executable and runtime also changed. I found clear provenance for those changes in conduction_check and C1_launch, but no quantitative bound on their effect on the full 800 ns light curve in the cited evidence. A one-step or short restart comparison would need its duration, fields and norm reported. The common prescribed source came from an unconverged earlier exchange. Fixed input arrays do not imply identical realized evaporation or recondensation.

**Replacement for VI and caption.** “The two runs used the same prescribed target history. The earlier build passed inversion status codes to the bulk conduction routine, effectively suppressing intercell heat transport while retaining heat exchange with the wall. Correcting the temperature input also involved a change of compiler and runtime. We therefore interpret the difference as a sensitivity to restoring bulk conduction in these builds.”

**Existing data.** Use the C1 input manifest, return comparison, gas budgets and saved fields. Near 200–330 ns the prescribed conducting hot volume falls from 21.33 to 5.88 million µm³ while the defective run rises from 25.58 to 29.68. In the eight decomposed conducting cases the ≥8,000 K contribution falls by **115.3–125.2% of the net decrease** in instantaneous thin band power. Cooler gas partly offsets it. The analogous shares at 7,000 and 10,000 K are 102.6–105.5% and 58.9–96.5%. The diagnostic identifies where the light was lost. Advection, cooling through a threshold, falling density, recombination and changing Cu concentration can all contribute. A joint temperature–composition binning of the saved fields, with the same volume weights, would help separate these effects. The archive’s gated species tallies already give a useful complementary view.

**New computation.** For a clean causal attribution use the same executable and input history with a deliberate bulk-conduction switch, keeping wall exchange fixed. A matched stepwise pair is needed to test its interaction with feedback. The deficient run’s lower normalized image error is effectively a warning about compensating errors. It cannot select a physical transport model. A reactive conductivity for the actual mixture and self-consistent radiative losses need their own calculations.

#### 6. Compare the measured edge with the same sampled observable

**VII.B, line 163.** “The calculated late mean height is about half the measured value, and the spatter continues to rise.”

The four late measurements have a range of only 2.7 µm, comparable to digitization uncertainty. A slope of −3.3 m/s is consistent with a level edge. The model fit uses 169 one-nanosecond samples in that window, versus four measurements. The rise fit uses 317 versus 12. Some simulated branches switch abruptly. A fit to the top envelope is not a velocity measurement of a tracked drop.

**Existing data, recalculated.** Using the four archived crown logs, subtracting 28 ns and interpolating the maximum at the actual measured times gives the following sensitivity check. The native fits reproduce Fig. 5(d). The matched fits are supplementary analyses, with duplicate rise-time markers retained.

| Forcing and cell size | Rise speed, native / matched (m/s) | Late slope, native / matched (m/s) | Late mean, native / matched (µm) |
|---|---:|---:|---:|
| Measured edge | 288.0 | −3.3 | 161.5 |
| Main, 0.125 µm | 155.1 / 148.7 | 86.6 / 89.6 | 84.8 / 82.6 |
| Finer exchange, 0.125 µm | 161.1 / 154.4 | 87.6 / 94.1 | 87.7 / 83.2 |
| Main, 0.25 µm | 131.8 / 108.4 | 130.6 / −46.7 | 72.3 / 79.1 |
| Finer exchange, 0.25 µm | 120.6 / 122.8 | 73.9 / −33.9 | 66.5 / 63.1 |

The **height deficit** is much better supported than the sign of a coarse-grid slope. For the projected visible top, averaging the 17 saved median heights within 474–642 ns at 2.5 µm pixel size gives 49.0–95.3 µm for the main forcing and 50.0–105.9 µm for the finer forcing across the four coverage thresholds. No tested threshold recovers the observed mean. This does not bound other breakup or optical models. Ring breakup and projection can put the visible top above a geometric top defined by a volume-fraction cutoff.

**Replacement.** “At the four late experimental delays, 474, 542, 558 and 642 ns, the two 0.125 µm calculations gave mean geometric heights of 82.6 and 83.2 µm against a measured visible edge of 161.5 µm. Their fitted tops continued to rise. The sign of the coarse-grid late slope depended on sampling. Neither grid reproduced the observed height.”

**New computation or measurement.** Assess liquid convergence with completed, solver-qualified finer grids and a consistent sampling rule. No result from the incomplete finer attempts belongs in the score. To attribute the plateau to evaporation or deceleration requires evidence about visibility and size-resolved trajectories, plus heat and mass exchange on moving liquid if tested numerically. The prescribed 344 m/s launch is an indirect experimental input through the gas. The liquid solver did not prescribe the measured top velocity.

#### 7. Supply enough Methods to repeat the comparison

**II.A–D and SI Methods §§1–2.** “The supplementary material details the grids, transport properties, exchange rules, and imaging procedure.”

The grid and solver descriptions are useful. Missing operational definitions matter more than adding more parameter rows. These items can be recovered from archived sources or clarified in prose.

- **Laser and observations.** Resolve the reported radius problem explicitly in II.A, as proposed in the citation audit. Distinguish the model gate start from an experimental trigger definition. Chen’s SI §2 gives an intensifier setting of 960 for acquisition, 660 for focusing, a 10 ns gate and an approximately 500 nm filter. It does not provide the assumed rectangular passband, calibrated spectral responsivity, or a record of frame-by-frame display processing. Add “We assumed a common display response across delays and a rectangular 498–522 nm passband. The delay label denotes the start of the simulated gate.”
- **Target and exchange.** Add “With x = p̄/p⋆(Tₛ), ordinary evaporation is sonic below the Knight sonic pressure ratio, zero for x ≥ 1, and subsonic between these limits. We solve pᵥ(M)/p⋆ = x by bisection in the intermediate branch. Recondensation is treated separately.” Include the saturation law above, the Drude scaling and melt enthalpy inversion, rear boundary and initial temperature, ring areas, mapping of time-averaged pressure and transmitted light, initialization and final reconciliation. Document the first predicted source, actual receipt and correction by ring in pseudocode. Supply the state tables, interpolation, boundary handling and exact builds with the case manifests.
- **Heat and transport.** Add “The no-jump wall uses the first-cell temperature difference over half a cell. In jump cases only the N₂, O₂ and NO conductivity is placed in series with molecular accommodation. Other carriers retain the original wall law.” Supply the molecular conductance equation and temperature at which it is evaluated. The two α values were reported for air on commercial copper at 243 and 77.4 K, respectively, in the compilation cited by the transport specification. Treat them as sensitivity settings and cite [Klett and Irey](https://doi.org/10.1007/978-1-4757-0549-2_27) with the secondary source, J. M. Lafferty (ed.), *Foundations of Vacuum Science and Technology*, discussion of thermal accommodation, ref. 81. Specify active diffusion version, wall coefficient and how the cold table floor affects energy, mass and emitting cells. Record fractions reaching the floor from saved states if available.
- **Images.** Add “We integrated piecewise-linear radiance over each gate, sampled 81 rows by 84 columns and convolved the finite image with a normalized disk using zero padding. For each frame, B is the median of the four 6 × 6 corner patches pooled together and s is the larger of 0.5 and 1.4826 times their median absolute deviation. We opened the region I − B > max(5, 3s) with a 3 × 3 square, retained its largest four-connected component and dilated it twice with a cross. The signal L is the sum of I − B over this mask, which also supplies the moment weights. Level counts use all pixels before background subtraction.” Report the palette inversion, scale-bar precision, transfer equation, line-list and partition-function versions, broadening, spectral quadrature and zero treatment. The disk convolves a finite image, so shifting the origin algebraically cannot test clipping at the edge.
- **Thin emission.** Add “For each exported field we recovered T from density, pressure and composition and summed band emissivity times annular cell volume over the domain. Lines were selected in band and the continuum was evaluated at the band center times its width. For threshold T₀, we divide the decrease in power from cells with T ≥ T₀ by the decrease in total power between the same two snapshots.” This is the full-domain figure series, distinct from the older radius-limited C1 diagnostic. State the numbers near 199.5 and 329.5 ns alongside gate-start labels 200 and 330 ns. The three ratios in VI are complementary, not a pure optical-depth experiment.
- **Liquid.** Add “Wall forcing was resampled every 0.25 ns, the gas field every 2.5 ns and melt geometry every 0.4 ns. The geometric top uses cells with liquid fraction above 0.5. Detached components use a 0.001 cutoff. For projection, a ring of volume V and major radius r has equivalent tube radius √[V/(2π²r)]. We choose the nearest integer number of spheres of nominal radius 1.89 times that radius, at least one, and rescale them to conserve volume. Near-axis pieces become one sphere. We combine projected disks on a 0.125 µm raster and report medians over seeds 0–19.” Document the solid constraint, connected-component convention, initial state, and what each interpolation does where pressure samples are unavailable.

### C. Balance of negative and positive results

| Issue | Is the failure clear? | What survives |
|---|---|---|
| Exchange interval | Yes in III.A and X. The SI table needs the two different intermediate runs labeled. | Four aggregate checks pass for the last pair. Local pressure and the limiting release remain unresolved. |
| Interface energy | Yes in III.B. The abstract omits the larger missing return and the SI conflicts on the source law. | Separate balances, the signed mismatch and its mechanism are publishable diagnostics. The optical shares describe this calculation only. |
| Liquid grid | Yes in VII.B and X. Restrict the rising-top statement to the tested fits. | The height shortfall persists under both drives, both grids and all plotted visibility rules. |
| Early light | Yes on the sign, less clearly on what was compared. | Excess high-level area, reduced axial spread and rapid relative fading survive useful checks. Absolute early radiance and its cause are unresolved. |

The abstract ends twice on the same pressure failure. The conclusions omit both the persistence of the optical discrepancy across cases and the missing return larger than direct target absorption. The failed checks qualify the interpretation. They need not crowd out the cross-case result.

### D. Citation-by-citation audit

I found 24 cited prose sentences and one credit placeholder, using 19 distinct keys. Every key resolves in the supplied BibTeX. Quoted text is the draft. The source links identify the publication or open copy. An abstract-level check establishes only what the abstract states. Rows follow manuscript order for lookup.

**I, line 17** · “In the copper ablation experiments of Chen et al. [@DATA], a shock continues to expand after the upper edge of the spatter has nearly stopped rising.”

**Supported as a cross-figure observation.** [Chen, Figs. 3d and 4e1 and §2.3](https://onlinelibrary.wiley.com/doi/10.1002/lpor.202400388). The shock continues beyond the last edge measurement. Keep, with “In the high-fluence series” at the start to fix the population.

**I, line 21** · “Earlier coupled calculations for copper in helium included ionization, absorption, transport, and return of vapor to the surface [@CuHe05].”

**Supported.** [Chen and Bogaerts, abstract and model](https://medialibrary.uantwerpen.be/oldcontent/container2642/files/jap05laser.pdf). The one-dimensional helium case includes ionization, absorption, transport and recondensation. Keep.

**I, line 21** · “Other studies examined how shielding and back pressure affect evaporation below the onset of phase explosion [@Couple] and how the lateral extent of the heated gas changes shielding during multipulse irradiation of copper [@Spot].”

**Supported with narrower scope.** [Wu and Shin, abstract](https://doi.org/10.1063/1.2190718) relates shielding and vapor pressure to evaporation below phase explosion. [Ranjbar et al., Figs. 6–7](https://volkov.eng.ua.edu/Publications/2020-APA-Ranjbar.pdf) vary spot size in multipulse Cu ablation in argon. Replace with “Wu and Shin examined how shielding and vapor pressure affect evaporation in the absence of phase explosion [@Couple]. Ranjbar et al. related spot size to shielding during multipulse ablation of copper in argon [@Spot].”

**I, line 21** · “Radiation hydrodynamic models have also been tested against photography, shadowgraphy, spectroscopy, and interferometry [@RHD].”

**Supported at abstract level.** [Min et al.](https://doi.org/10.1088/1361-6463/ac9c12) name all four diagnostics for one moderate-intensity model. Prefer “Min et al. compared a radiation hydrodynamic model with fast photography, shadowgraphy, optical emission spectra and interferometry [@RHD].”

**I, line 23** · “He et al. [@Reco] combined hydrodynamics, ray tracing, and radiative transfer to reconstruct transient images of aluminum plasmas.”

**Supported at abstract level.** [He et al.](https://pubmed.ncbi.nlm.nih.gov/38300060/) give all three steps and aluminum in air at 2,000 Pa. Keep.

**I, line 23** · “Min et al. [@RCode] compared calculated images and axial intensity profiles with measurements at several delays, using a broad spectral band.”

**Supported.** [Min et al., §5.3 and Figs. 16–17](https://arxiv.org/pdf/2401.01718) compare normalized images and on-axis profiles. Replace “using a broad spectral band” with “over 200–850 nm” to make the distinction from the present band specific.

**I, line 23** · “For copper, published images illustrate the dependence of the apparent plume structure on spot size and exposure time [@IM].”

**Qualify.** [Yu et al., Figs. 5–6](https://www.mdpi.com/2226-4310/10/6/544) show two spot sizes and use 500 ns and 10 ns gates for different views. Do not imply an isolated exposure-time test. Use “Yu et al. showed copper plumes at two spot sizes using a 500 ns exposure and a sequence of 10 ns gates [@IM].”

**I, line 25** · “For the high-fluence series of Chen et al. [@DATA], we compare simulated and measured emission images frame by frame and test the shock radius and spatter height against shadowgraphy.”

**Supported as a description of the authors’ comparison.** [Chen, SI Fig. S4 and main Figs. 3d and 4e1](https://doi.org/10.1002/lpor.202400388) supply the images and curves. Replace “test the shock radius and spatter height against shadowgraphy” with “compare the axial pressure front and liquid top with digitized shadowgraph measurements.”

**II.A, line 31** · “The experimental designation of 105 J cm⁻² [@DATA] corresponds to the nominal energy divided by the area of this disk, half the on-axis Gaussian fluence.”

**Material qualification required.** [Chen, supporting information, Table 1](https://onlinelibrary.wiley.com/doi/10.1002/lpor.202400388#support-information-section) lists 0.4 mJ, 60 ns and 105 J cm⁻² but labels 22 µm as a beam-waist radius. Using 22 µm literally as radius gives 26.3 J cm⁻² by E/(πw²), versus 105.2 for w = 11 µm. The published table does not specify FWHM. Use “Chen et al. report 0.4 mJ, 60 ns and 105 J cm⁻² [@DATA]. Their Table 1 labels 22 µm as a radius. We use it as the 1/e² diameter because E/(πw²) then gives 105 J cm⁻², with an on-axis fluence of 210 J cm⁻². We model the stated duration as the FWHM of a Gaussian.” If a citable correction is available, cite it. A literal-radius sensitivity run would be new work.

**II.B, line 43** · “Measurements near melting constrain the optical properties there [@Drude], leaving the extrapolation to much higher temperatures uncertain.”

**Supported narrowly.** [Watanabe et al.](https://doi.org/10.1023/A:1025013320127) measured normal spectral emissivity from 1,000 to 2,500 nm at melting. Use “Normal spectral emissivity has been measured for solid and liquid copper at melting [@Drude]. The extrapolation of absorptivity to the rapid-release temperatures remains uncertain.”

**II.B, line 45** · “For ordinary evaporation, the gas pressure enters the Knight relations across the Knudsen layer, the region of nonequilibrium flow immediately above the surface [@Vap] [@RCode].”

**Supported for the framework.** [Knight, abstract](https://doi.org/10.2514/3.61164) and [Min et al., §3.7](https://arxiv.org/pdf/2401.01718) support nonequilibrium jump relations and pressure-dependent branches. The separate return law and empirical rapid-release switch belong to this model. Retain with the branch description in B7.

**II.B, line 47** · “We use PLUTO [@PLUTO] for axisymmetric compressible flow on a stretched grid of 188 radial by 270 axial cells.”

**Supported for solver identity.** [Mignone et al.](https://arxiv.org/abs/astro-ph/0701854) describe the code. The mesh and implementation are local choices. Use “We solved the axisymmetric compressible-flow equations with PLUTO 4.4, patch 4 [@PLUTO], using 188 radial and 270 axial cells.”

**II.C, line 53** · “The atomic data include transition probabilities from the NIST Atomic Spectra Database [@ASD].”

**Supported.** [NIST ASD lines](https://physics.nist.gov/PhysRefData/ASD/lines_form.html) and [version history](https://physics.nist.gov/PhysRefData/ASD/Html/verhist.shtml) support transition probabilities and the 5.12 bibliography entry. Add “The camera line list also includes Kurucz data.” Supply the actual list/version and source. [Popov et al.](https://academic.oup.com/mnras/article/488/4/5594/5530776) support the three SI widths 17, 152 and 180 pm at 10¹⁷ cm⁻³, not unrestricted temperature extrapolation.

**II.C, line 55** · “We recovered gray levels by inverting the published color map [@DATA].”

**Correct source, local operation.** [Chen, SI Fig. S4](https://doi.org/10.1002/lpor.202400388) supplies pseudocolor frames. Use “We estimated gray levels by inverting the color scale in Chen et al.’s Fig. S4 [@DATA].” Give the color lookup, ambiguous-color rule and reconstruction uncertainty. Inversion does not restore clipped detector data.

**II.C, line 57** · “The separate 515 nm pump–probe shadowgraphs supply the shock radius on the axis and the height of the upper spatter edge [@DATA].”

**Supported for the probe and observations.** [Chen, §2.3, experimental section and Figs. 3d, 4e1](https://doi.org/10.1002/lpor.202400388) distinguish the 515 nm probe from the pump. Use “We digitized shock distance and spatter-top height from Figs. 3d and 4e1 of Chen et al. [@DATA] and compared them with the modeled axial front and liquid top.” This avoids assigning the model threshold to the experiment.

**II.D, line 61** · “The melt history and plume pressure drive a separate axisymmetric volume-of-fluid calculation in Basilisk [@VOF] [@Tension].”

**Supported for the numerical methods.** The [Basilisk advection](https://basilisk.fr/src/vof.h) and [surface-tension](https://basilisk.fr/src/tension.h) sources document geometric advection and curvature forcing. The applied pressure and prescribed melt history are study-specific. Keep, adding the actual source revision to the SI.

**IV.A, line 95** · “The clock offset of 28 ns was fitted with earlier calculations to all 23 high-fluence shock radii of Chen et al. [@DATA] and then held fixed.”

**Mixed attribution.** [Chen, Fig. 3d](https://doi.org/10.1002/lpor.202400388) provides radii only. The fitting record is local. Replace with “We retained the 28 ns offset selected with two earlier calculations using the shock data of Chen et al. [@DATA]. The original analysis records 23 markers. Refitting either earlier track to the 21 in-range markers gives the same integer offset.” Add the undocumented endpoint qualification from B1 to the SI.

**VII.B, line 161** · “Chen et al. [@DATA] report approximately 344 m s⁻¹.”

**Supported.** [Chen, p. 5 and SI p. 13](https://doi.org/10.1002/lpor.202400388) refer to edge rise before about 500 ns. Use “Chen et al. report an edge rise speed of approximately 344 m s⁻¹ before 500 ns [@DATA], without specifying the regression window.” The 288 m/s re-fit need not contradict it.

**IX, line 175** · “Benavides et al. [@CuR] measured a reflected fraction near 19% at high fluence for polished copper in atmospheric air, compared with 46% escaping in our calculation.”

**Supported, including the following methods sentence.** [Benavides et al., experimental section and Fig. 2](https://doi.org/10.1364/OE.19.021842) report hemispherical return near 0.19, 50 ns FWHM, 19° incidence and 0.1–100 J cm⁻². I found no explicit pump wavelength in the methods inspected. Replace “An independent optical measurement offers a different check” with “A separate experiment provides context for the calculated escaping light.” Replace “the spot and surface conditions differ” with “the focal geometry and surface preparation were not matched.” Both studies describe polished copper.

**IX, line 177** · “Published estimates of the copper critical temperature span 5100–8900 K [@Scale].”

**Supported as a literature range.** [Desgranges et al., introduction](https://arxiv.org/pdf/2108.10391) survey 5,100–8,900 K. Keep. Label the different 5,000–8,500 K SI entry as an adopted scenario interval.

**IX, line 177** · “An atomistic coexistence calculation gives 6550 K [@CuCrit], below even the lower bound of 7020 K used for rapid release here.”

**Supported.** [Demin et al., Fig. 3 and Table 1](https://www.montis.pmf.ac.me/allissues/46/Mathematica-Montisnigri-46-6.pdf) estimate approximately 6,550 K from an embedded-atom calculation. 7,020 K follows from this draft’s assumptions. Prefer “One atomistic coexistence calculation estimates 6,550 K [@CuCrit], below our minimum release temperature of 7,020 K.”

**IX, line 177** · “Multiscale calculations for shorter pulses also show how a depth inferred from a temperature contour can differ from the result of a nucleation model [@Model].”

**Correct the method name.** [Cao and Shin, copper results and Figs. 21–25](https://doi.org/10.1016/j.apsusc.2015.08.251) compare a thermal criterion, a coupled molecular-dynamics/smoothed-particle-hydrodynamics calculation and measurements. The phrase “a nucleation model” misidentifies the comparator. Use “For 6 ns pulses on copper, Cao and Shin found that the 0.9 T꜀ contour and their multiscale particle model gave different ablation depths [@Model].”

**IX, line 181** · “At higher temperatures, dissociation and ionization can contribute to enthalpy transport [@Air].”

**Supported for equilibrium air.** [D’Angola et al., transport derivation around Eq. 43](https://doi.org/10.1140/epjd/e2007-00305-4) distinguish reactive and translational transport. Replace the later extrapolation with “Reactive transport contributes to the thermal conductivity of equilibrium air [@Air]. Its magnitude and effect on fading in the transient copper–air mixture have not been evaluated.” Apply the same qualification to SI §3.2 and the hot-gas caption.

**IX, line 183** · “Chen et al. [@DATA] proposed evaporation of spatter in the plume as an explanation for the plateau.”

**Supported as an interpretation.** [Chen, §2.3 and Fig. 4](https://doi.org/10.1002/lpor.202400388) infer evaporation from overlapping boundaries. Keep the verb “proposed”. The images do not follow individual particles.

**End matter, line 203** · “[Permission and credit line for the published images of Chen et al.] [@DATA]”

**Editorial placeholder.** The [article](https://doi.org/10.1002/lpor.202400388) states Creative Commons Attribution on p. 1. Check the exact SI asset terms and any separate credit before reproduction. Suggested factual credit “Experimental frames adapted from Liwei Chen et al., Laser & Photonics Reviews 19, 2400388 (2025), Fig. S4, © 2024 The Authors. Gray levels were estimated from the published color map and replotted.” Add the confirmed applicable license and link in Fig. 2 and the sheets.

### E. Decision and three changes that would matter most

1. **Make the diagnostic comparison the result.** Lead with all 14 cases, the full and late shock errors, the one-cell spread, and the optical disagreement on common measurements. Show the clock and threshold sensitivity.
2. **Make the interface reproducible.** Correct the parameter table, publish the common-reference audit and missing returns, identify the two refinement series, and limit energy claims to the calculated budgets. A predictive claim would require a qualified conserving run.
3. **Make the observation comparison fair.** Use processed-to-processed light ratios with a nonflagged interval, separate the build defect from the physical inference, and report sampled geometric and projected spatter heights separately. Remove the illustrative reconstruction from the evidentiary sequence.

I would send a revision meeting those conditions back for review. A change in wording alone would leave the first and third points unresolved. Both can be addressed substantially with the archived data, as shown above.

