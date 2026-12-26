# What shock trajectories and gated emission reveal about nanosecond copper ablation in air

[Authors]

[Affiliations]

## Abstract

We compared calculated shock radii, gated emission images and spatter heights with published measurements of copper ablation in air. For a nominal 400 µJ, 60 ns pulse at 1064 nm, 14 calculations with gas conduction gave root-mean-square logarithmic shock-radius errors of 0.012–0.026 at 15 delays from 175 to 756 ns. With a 28 ns offset fitted to the same shock series, the main late error was 0.018 using cell centers and 0.032 using interpolated pressure crossings. Without the offset the cell-based error was 0.034. At 300 ns the axial image spread was 114–119 µm against 151 µm measured. The processed signal fell by factors of 6.6–10.1 from 200 to 450 ns against 2.55 measured. In eight calculations, the decrease in optically thin emission from gas at or above 8000 K exceeded the net decline as cooler gas brightened. The main calculation supplied 11.2 µJ of excess energy with vapor and omitted 40.8 µJ of conductive return over the target area. Wall pressure failed the exchange-interval test. Grid-sensitive liquid calculations underestimated late spatter heights. The late shock agrees within a few percent but distinguishes little among plume models.

## I. Introduction

In the high-fluence series of Chen et al. [@DATA], a shock continues to expand in air after the upper edge of the copper spatter has nearly stopped rising. During the same interval the plume fades. The shock records expansion into the surrounding air. A gated image weights the gas by its ability to emit and transmit light in the observed band. The spatter edge depends on which pieces of liquid remain visible. Among calculations that reproduce the late shock trajectory, how much do the predicted image profiles, fading rates and liquid heights vary?

Vapor from the target attenuates the laser beam, and pressure in the plume affects further evaporation. Earlier coupled calculations for copper in helium included ionization, absorption, transport and return of vapor to the surface [@CuHe05]. Wu and Shin examined how shielding and vapor pressure affect evaporation in the absence of phase explosion [@Couple]. Ranjbar et al. related spot size to shielding during multipulse ablation of copper in argon [@Spot]. Min et al. compared a radiation hydrodynamic model with fast photography, shadowgraphy, optical emission spectra and interferometry [@RHD].

Synthetic images allow comparison at several stages of plume expansion. He et al. [@Reco] combined hydrodynamics, ray tracing and radiative transfer to reconstruct images of aluminum plasmas in air at 2000 Pa. Min et al. [@RCode] compared calculated images and axial intensity profiles over 200–850 nm with measurements at several delays. Yu et al. showed copper plumes at two spot sizes using a 500 ns exposure and a sequence of 10 ns gates [@IM]. A common intensity scale across delays preserves information about fading that would be lost if each frame were normalized to its peak.

Here we compare calculated emission images frame by frame with the published copper series and compare the axial pressure front and liquid top with digitized shadowgraph measurements [@DATA]. We vary the way the target and plume exchange information and the way the gas transfers heat to the wall. We ask which differences remain visible at the resolution of the shock calculation and which appear in the image sequence. To interpret the comparison, we separate the emission by gas temperature and compare the energy lost by the target with that received by the gas for the same copper mass. Two pressure and melt histories also drive liquid calculations on two grids.

## II. Methods

### A. Irradiation and timing

Figure 1 relates the calculation to the three observations. Chen et al. [@DATA] report 0.4 mJ, 60 ns and 105 J cm⁻². Their supplementary Table 1 labels 22 µm as a beam waist radius. Taken literally, that radius gives 26.3 J cm⁻² for the nominal pulse energy E divided by πw², where w is the 1/e² intensity radius. We use 22 µm as the 1/e² diameter because w = 11 µm gives 105 J cm⁻² by this convention and 210 J cm⁻² on axis. We interpret the reported duration as the full width at half maximum of a Gaussian pulse. The 1064 nm beam strikes copper normally in air initially at 101 325 Pa and 293.15 K.

Solver time starts at 10% of peak intensity on the rising edge. The peak occurs at 54.7 ns of solver time. Laser fractions use the incident energy integrated by the plume solver from startup, 393.6 µJ in the main case. Unless specified otherwise, we report experimental delays given by

$$
t_{\mathrm{exp}} = t_{\mathrm{solver}} - 28\ \mathrm{ns}.
$$

Cumulative quantities include the interval before experimental zero. The calculation ends at 800 ns of solver time, or 772 ns on the experimental clock. The offset was fitted using the shock measurements, as described in Sec. IV A.

### B. Target and plume

The target model solves heat conduction in depth in 24 independent concentric rings and accounts for melting through the enthalpy. We add the change in Drude absorptivity since room temperature to an adopted initial value and extrapolate the liquid resistivity linearly above 2000 K. Normal spectral emissivity has been measured for solid and liquid copper at melting [@Drude]. Extrapolation of absorptivity to the much higher release temperatures remains uncertain. The fixed mesh excludes lateral conduction and surface recession.

The target supplies ordinary evaporation and a near-critical vapor source that we call phase explosion. The target predicts ordinary evaporation from the mean wall pressure using the Knight relations [@Vap] [@RCode]. Each receiving gas cell solves them again at its local pressure before adding vapor. For phase explosion the model limits the temperature used for the fluxes to the saturation temperature at the returned mean pressure, bounded between 0.9 and 0.999 of the assumed critical temperature of 7800 K. Excess enthalpy supplies latent heat and exit kinetic energy for saturated vapor up to the sonic mass flux. Release stops when the mean pressure reaches saturation at the upper bound. Unused enthalpy remains in the surface layer. This prescription does not resolve bubble nucleation or liquid breakup.

We solved the axisymmetric compressible-flow equations with PLUTO [@PLUTO] (Table S20), using 188 radial and 270 axial cells. We assume local thermodynamic equilibrium for the copper–air mixture. The gas receives copper mass and stagnation enthalpy. Pressure gradients accelerate the added vapor without a direct momentum source. The gas sees a reflecting wall with a raised ring at the melt perimeter. The optical model reflects unabsorbed light back along the axial columns. Absorption includes free–free processes involving ions and neutrals and photoionization from excited states. The gas model includes heat conduction, copper–air diffusion, optically thin radiation losses and recondensation on wall cells without a copper source. A table error omitted nitric oxide from heavy-particle conductivity and diffusion (supplementary Sec. 1.3).

The main gas calculation also includes 5.45 ng of prescribed ballistic droplets with initial radius 4.54 µm and speed 344 m s⁻¹. They can evaporate into the gas. The separate liquid calculation supplies none of these droplets.

The exchange interval is the nominal target step. The gas takes adaptive steps and requests target states as needed. Feedback contains time averages of wall pressure and transmitted light over newly completed gas steps and integrated transferred masses. With no completed step the target reuses the preceding intensive values and records zero new transfer. Each ring reconciles predicted and received ordinary evaporation through a correction to the latent heat. A prescribed source instead holds the input target history fixed throughout the gas calculation. Table I groups the 14 cases with bulk conduction.

**Table I.** The wall jump models a temperature discontinuity for molecular air with accommodation coefficient α of 0.698 or 0.823. Rebuilt droplet masses and radii come from an earlier target solution. The 0.05 ns case failed the droplet input check but retains the same inputs as the 0.025 ns case (supplementary Sec. 3.1).

| Target history | Exchange intervals (ns) | Droplet inputs | Wall condition | Cases |
|---|---|---|---|---|
| Prescribed | Fixed history | Original | No jump and both α | 3 |
| Stepwise | 0.05, 0.025 | Original | No jump | 2 |
| Stepwise | 0.0125, 0.00625, 0.003125 | Rebuilt | No jump | 3 |
| Stepwise | 0.0125, 0.00625, 0.003125 | Rebuilt | Both α | 6 |

We chose the 0.00625 ns no-jump case before the finer refinement check. Table S3 includes an additional original-input case at 0.0125 ns. We consider an earlier defective build and two copper-property repeats separately.

### C. Observables

We digitized the axial shock distance and spatter height from Figs. 3d and 4e1 of Chen et al. [@DATA], obtained with a 515 nm pump–probe system. Our shock radius is the axial coordinate of the outermost cell center in the first radial column with pressure above 1.2 times the far-field pressure. The front drawn along rays in Fig. 2(a) uses 1.3 times the initial ambient pressure. Neither construction simulates the shadowgraph optics.

For the emission images we integrated line and continuum emission with self-absorption along parallel lines of sight. The line list includes transition probabilities from the NIST Atomic Spectra Database [@ASD] and additional Kurucz data [@KuruczCu]. We assumed a rectangular 498–522 nm passband and a common display response across delays. Each delay labels the start of a simulated 10 ns gate. The 81 rows and 84 columns have a pitch of 10.72 µm. A uniform disk of radius 218 µm represents defocus, selected using the frames at 0, 20 and 30 ns. The simulated target lies at the bottom edge. Its precise position in the published frames is uncertain.

We estimated gray levels by inverting the color scale in Fig. S4 of Chen et al. [@DATA]. For each calculation a single gain matches the summed linear image after defocus to the masked experimental sum at 300 ns. We then round and clip the simulated levels to 0–255. The processed signal L is the sum of background-subtracted levels over the plume mask. The same weights give the horizontal and axial root-mean-square (rms) widths σx and σz about the image centroid. The axial centroid measures position within the frame. A high-level count includes all pixels at level 250 or higher.

### D. Liquid motion

The melt history and plume pressure drive a separate axisymmetric volume-of-fluid calculation in Basilisk. We use geometric volume advection [@VOF] and curvature-based surface tension [@Tension]. Liquid copper has constant density, viscosity, and surface tension. A light passive fluid surrounds it. We apply only positive excess pressure above ambient as a jump across the liquid surface. Near the original target plane we use the wall pressure. Higher up we sample the plume along the outward normal. The melt boundary can advance only into the solid. The liquid neither evaporates nor solidifies and returns no mass, momentum, energy, or surface shape to the plume. We use the main and finer exchange histories with minimum liquid cell sizes of 0.25 and 0.125 µm.

## III. Numerical limits

The relative wall-pressure difference between the 0.00625 and 0.003125 ns calculations was 0.127, above the prescribed limit of 0.10. This measure divides the Euclidean norm of the difference over rings and 0.5 ns bins by the norm of the finer history. The impulse integrated over area and time was less sensitive. Halving the target interval increased exchanges containing fresh gas data by only 27%. The two-way calculation has not been shown to converge with the exchange interval.

Energy is not conserved across the target–plume interface (Table S4). By 772 ns the gas had received 11.2 µJ more with the vapor than the target had lost on a common energy reference. Phase explosion contributed 10.2 µJ and ordinary evaporation 1.0 µJ. Of the 64.9 µJ conducted out of the gas, 40.8 µJ crossed the modeled target area, exceeding its 30.6 µJ of direct laser heating. The target received neither this heat nor the 4.7 µJ released by recondensation. These transfers occur at different times and cannot be corrected by subtracting their totals.

A trial that changed energy transfer, heat return and recession together failed its own refinement test. At 60 ns of solver time (32 ns experimental delay) and an exchange interval of 0.0125 ns, the trial gave 25% more gas absorption and 7% less target absorption than the original scheme at that interval. The radius increased from 135 to 147 µm, about 9%. This comparison from a failed scheme provides no late-time correction. The late shock agreement could change with a conserving interface.

## IV. Shock trajectories and gated images

### A. Resolution and timing of the shock

At 299.5 and 499.5 ns the pressure front in Fig. 2(a) lies outside the copper-rich region. By 759.5 ns the apex is beyond the plotted field. The numerical schlieren images retain structure within the front as the emission in Fig. 2(b) becomes faint. The schlieren contrast is scaled separately in each frame.

We retained the 28 ns offset selected with two earlier calculations using the shock data of Chen et al. [@DATA]. The band in Fig. 2(c) spans the 14 conducting trajectories at the main output times. Of the 23 measured markers, the two open squares lie beyond the calculated trajectories and are excluded from the comparison. On the 21 covered measurements, the integer-nanosecond minimum was 28 ns for each earlier track. The timing calibration and the test of the shock therefore use the same data.

We interpolate the radius linearly in time and compute the rms of the natural logarithm of the calculated-to-observed ratio, weighting every marker equally. To distinguish the early expansion, when a small timing change represents a large fraction of the elapsed time, we split the series at 150 ns in the gap between 124.7 and 175.1 ns. The main error is 0.094 over all 21 observations, 0.173 for the first six and 0.018 for the last 15, spanning 175.1–756.1 ns. At 25.2 ns the measured radii are 86.5 and 114.1 µm against a calculated 113.7 µm. At 51 ns the calculation gives 186.3 µm against 137.7 µm measured.

Without any offset the late error is still only 0.034, whereas the early error rises to 1.343. Offsets of 23 and 33 ns give late errors of 0.0155 and 0.0194 and early errors of 0.129 and 0.237, respectively. The late agreement depends little on the fitted offset on the scale of the expansion. The early comparison depends strongly on it. Table S6 gives selected offsets from the sensitivity check. The calibration is unchanged.

Across the 14 conducting cases the late error ranges from 0.0116 to 0.0259 (Table S5). The full-series errors range from 0.090 to 0.105. The calculations share a grid and front definition. The main late rms difference of 9.69 µm is smaller than the local spacing between axial centers at several late delays. The two finest no-jump exchange intervals give radii within 0.01 µm at 13 of the 15 delays after interpolation. At 327.4 ns seven of the eight cases compared in Sec. VI give 521.47 µm and one gives 505.75 µm, against 509.3 µm measured. The calculated radii occupy adjacent axial cells.

The late error also depends on where the front is placed within a cell. In the main case at 1.2 times ambient pressure the late error changes from 0.018 at the cell center to 0.032 when we interpolate the crossing between neighboring centers. At pressure ratios of 1.1, 1.2, 1.3 and 1.5, the errors span 0.016–0.021 for cell centers and 0.019–0.041 for interpolated crossings (Tables S7 and S8). At twice ambient pressure the outer front is lost at 756.1 ns. Only the first cell next to the wall exceeds the threshold in both bracketing fields.

Changing the position rule at a pressure ratio of 1.2 shifts the error by 0.014, comparable to the entire range of 0.012–0.026 among cases. The late radius agrees with the observations to within a few percent for the criteria that retain the outer front. The trajectory alone can scarcely distinguish the models or constrain the local pressure on the target.

### B. Spatial distribution and relative fading

Figure 2(b) shows eight of the 29 paired images. Figures S1–S6 compare the cases at these delays. At 20 ns the bright region in the calculation meets the lower edge. At 80 and 150 ns much of the center approaches the maximum gray level while the observed intensity decreases appreciably away from the center. The calculated bright region lies too low in the frame. Uncertainty in the location of the target affects the interpretation of this displacement. Measuring the spread about the centroid removes a constant shift of coordinates, although light outside the field is still lost.

At 300 ns the 14 calculated axial widths range from 113.6 to 118.8 µm against 150.9 µm measured. The horizontal widths span 138.5–155.6 µm and include the measured 141.4 µm. In the main case σz is 102 µm against 148 µm at 80 ns and 127 µm against 152 µm at 500 ns. At 510 ns the widths are nearly equal [Fig. 2(d)]. At 580, 730 and 740 ns the pattern reverses. Calculated widths of 121.3, 117.1 and 117.6 µm exceed the measured 108.0, 108.0 and 89.5 µm, respectively.

Relative to the 300 ns frame, the calculated plume is too bright before 200 ns. At 30 and 200 ns no recovered experimental pixel reaches level 250, whereas 880 and 944 calculated pixels do. The processed ratios L(30)/L(300) and L(200)/L(300), with delays in ns, are 1.592 and 2.325 in the calculation and 1.005 and 1.397 in the experiment. Before clipping and masking the model ratios are 3.08 and 2.75. The published color maps cannot recover the corresponding linear experimental signals. Processing reverses the apparent ordering of the two early model frames.

The area of the bright region depends on the chosen level. At 80 ns the high-level count is 1194 against 29 measured. At level 27 or higher the ordering reverses, with 1896 pixels against 2075. Shifting the simulated gate by −5 or +5 ns gives high-level counts of 1176 and 1202. A Gaussian blur matched in variance gives 1012. These separate tests leave a large excess at high levels. They do not establish an absolute radiance error or identify the cause of the early excess.

The clearest temporal discrepancy is the decline through the reference frame [Fig. 2(e)]. From 200 to 450 ns the processed signal decreases by factors of 6.62–10.11 in the 14 cases, compared with 2.55 in the experiment. From 250 to 450 ns the corresponding factors are 5.02–7.94 against 2.30. In the main calculation the latter factor is 5.96. Neither endpoint of this second comparison reaches level 250 in the main calculation or experiment. The explicit normalization at 300 ns cancels from these ratios, although gain can still affect rounding, clipping and mask selection.

We define an effective decay time as the negative reciprocal of the fitted slope of ln L over positive signals from 300 to 630 ns. It ranges from 89 to 168 ns in the conducting cases, compared with 182 ns measured. This fit describes only the stated window. Two cases give no detection at either 730 or 740 ns, one at 0.0125 ns with α = 0.698 and one at 0.003125 ns with α = 0.823. Across the eight settings compared in Sec. VI, which include the defective build, L(730)/L(300) spans 0.00538–0.204 against 0.107 measured. Thus settings separated by at most one axial cell in the earlier shock comparison give widely differing late signals.

We normalize L at 300 ns and compute the rms logarithmic error over positive pairs excluding that reference. The main and finer cases give 0.489 and 0.487. At 730 ns the main case exceeds the finer one by 23.8% in processed signal and 28.6% in summed radiance before defocus and gain. At 740 ns the differences reach 28.2% and 31.5%, respectively. The calculation with defective bulk conduction is closer by this measure, with an error of 0.314. On the 26 common positive nonreference delays the corresponding errors are 0.499, 0.483 and 0.247. All 14 conducting cases have larger errors than the defective case on this common set.

## V. Hot gas and fading

Figure 3 compares two builds supplied with the same prescribed target history from an earlier exchange that had failed to converge. A program defect passed temperature-inversion status codes to the bulk conduction routine. This effectively suppressed heat transport between cells while leaving heat transfer to the wall active. Correcting the temperature input also involved a change of compiler and runtime. The comparison measures sensitivity to restoring bulk conduction in these builds. The closer normalized signal of the defective calculation provides no evidence for omitting conduction.

The temperature maps in Fig. 3(a) show fields at 149.5, 249.5, 299.5 and 499.5 ns. The curves in panels (b) and (c) also sample the intervening evolution. Between approximately 200 and 330 ns the volume above 8000 K falls from 21.33 to 5.88 million µm³ in the conducting prescribed-source calculation. It increases from 25.58 to 29.68 million µm³ in the defective calculation. In the main stepwise calculation the corresponding volume at 330 ns is 3.47 million µm³. By 500 ns distinct hot regions remain off axis in the defective calculation, while neither conducting case shown retains gas at this temperature.

To locate the loss of light, we summed optically thin band power over the entire gas domain by temperature. Figure 3(d) shows absolute band power per steradian for gas at or above 8000 K and for cooler gas on separate linear scales. In the main case the hot contribution falls from 17.87 to 1.86 mW sr⁻¹ between 199.5 and 329.5 ns, while the cooler contribution rises from 1.51 to 4.22 mW sr⁻¹. With the prescribed source the hot contribution falls from 17.00 to 2.72 mW sr⁻¹ in the conducting build and from 12.46 to 6.27 mW sr⁻¹ in the defective build. For the eight conducting cases with this decomposition (Table S9), gas at or above 8000 K supplies 91–93% of the band power near 200 ns. Between the fields at 199.5 and 329.5 ns the loss from that gas amounts to 115.3–125.2% of the net decline. Cooler gas brightens and partly offsets the loss. Lowering the threshold to 7000 K gives 102.6–105.5% and raising it to 10 000 K gives 58.9–96.5%. The division at 8000 K identifies a temperature range that contributes strongly to fading. It does not define a material boundary or follow the same gas through time.

In the prescribed-source calculation with functioning bulk conduction the ratio of late to early instantaneous band power is 0.35 for these fields. For gates starting at 330 and 200 ns the ratio of summed gate-averaged radiance with self-absorption is 0.29 before defocus and gain. The processed ratio is 0.33 [Fig. 3(e)]. The measures differ in time averaging, spatial coverage and optical treatment. Their differences cannot isolate self-absorption. In particular, the temperature decomposition alone cannot distinguish cooling through the threshold from advection, dilution, recombination or a change in copper concentration.

## VI. Energy and copper budgets

Figure 4 compares the two prescribed-source builds, stepwise histories at 0.05 and 0.00625 ns and changes to the wall condition. Across all 14 conducting cases the gas absorbs 45.0–49.1% of the integrated incident energy and the target absorbs 7.0–8.0%. The final mass of copper in the gas varies from 0.858 to 1.529 ng. The small range of late shock errors therefore coexists with considerable variation in the amount of copper remaining in the gas.

The incident energy in Fig. 4(a) reaches nearly its final value while heat transfer to the wall is still increasing in panel (b). Of the 393.6 µJ incident in the main calculation, the gas absorbs 181.7 µJ, the target absorbs 30.5 µJ, and 181.4 µJ escapes. These amounts correspond to 46.2%, 7.7%, and 46.1%, respectively. Gas absorption includes both passes through the plume. The target fraction is referred to the incoming pulse, including light that never reaches the surface. The target's own time integration gives 30.63 µJ of absorption compared with 30.48 µJ in the plume solver. We use the latter throughout the optical comparison.

Panel (b) follows the energy supplied to the gas. This includes the same 181.7 µJ of absorbed light as panel (a) and a net 3.0 µJ carried by copper on the gas energy reference. By the end of the calculation the gas has gained 74.8 µJ of internal energy and 9.6 µJ of kinetic energy. It has radiated 35.5 µJ and transferred 64.9 µJ to the wall. The net copper term differs from the surplus on the common interface reference. These optical fractions and gas energy changes are results of the present model. They cannot be combined into a conserved partition for the entire system.

Gross evaporation is the sum of ordinary target evaporation and evaporation of prescribed droplets before recondensation. In the main case these sources contribute 0.390 and 0.00687 ng, respectively. Phase explosion supplies another 1.327 ng. Recondensation removes 0.362 ng, leaving 1.361 ng in the gas at the final time [Fig. 4(c)]. The gas copper mass passes through a maximum as recondensation continues after rapid release has ended.

With bulk conduction and no temperature jump, gross evaporation is 0.639 ng for the prescribed source and 0.348–0.422 ng for the five stepwise calculations, a reduction of 34–46%. This reduction holds for the present interface only. As the exchange interval decreases, the phase-explosion mass crosses the prescribed-source value of 1.23 ng. The sequence is 0.95, 1.07, 1.24, 1.33 and 1.44 ng, with rebuilt droplet inputs for the last three values. During 72–172 ns the area integrated over time where rapid release is active increases from 1674 to 2702 µm² ns between the two extremes. The mean flux there increases from about 195 000 to 308 000 kg m⁻² s⁻¹. Both changes contribute to the increase from 0.326 to 0.831 ng in that window. The histories of pressure, stored heat and shielding change together.

For the prescribed source the build with functioning bulk conduction transfers 62.4 µJ to the wall and radiates 35.7 µJ, compared with 40.6 and 45.6 µJ in the defective build. The effective decay time falls from 257 to 111 ns. Both accommodation settings reduce wall heat transfer relative to their respective no-jump cases. They lengthen the prescribed-source decay time from 111 ns to 160 and 132 ns in order of increasing α. They shorten the main stepwise decay time from 154 ns to 132 and 122 ns. The 730/300 ns signal ratio changes in the same respective directions. These pairs give no single correction to fading for a change in the molecular wall law.

One repeat used tabulated copper properties. A second used lower room-temperature absorptivity and liquid resistivity (Table S12). Gas absorption spans 42.6–48.8% and target absorption 6.5–8.6% across the alternatives. The phase-explosion mass spans 1.03–1.57 ng. Both alternatives preserve three relations. Gas absorption and escaped light each exceed target absorption, and heat transfer to the wall exceeds radiation. The ordering of gas absorption and escaped light changes. Most energy measures change by more than the prescribed 5% relative tolerance, and the largest copper change is 28.4% in the final gas inventory with low absorption. The spread across two alternatives provides no error bound. The late shock differences remain small, with logarithmic root-mean-square values of 0.034 and 0.018 under the same time calibration. The axial widths at 300 ns are 119.2 and 114.9 µm.

## VII. Melt pool and spatter

At 202 ns a sheet rises outward from the pool and bends near its tip [Fig. 5(a)]. At 302 ns the enlargement shows detached sections above a short lip at the pool edge. At 502 ns little connected liquid extends above the original surface. The detached sections occupy a wider region. Each off-axis section represents a ring. Figure 5(c) locates the centroids at the three times shown. Individual pieces are not tracked. The final detached masses on the 0.125 µm grid are 10.3 and 10.9 ng for the main and finer exchange histories. These and the prescribed droplets in Fig. 4(d) are separate descriptions of ejected material and cannot be added.

Figure 6 compares three definitions of the top with the same measured visible edge. The connected top falls after sheet separation. The geometric top is the highest nonsolid cell center with liquid fraction above 0.5, connected or detached, with no additional minimum component size. Panel (b) shows it only where it exceeds the connected top. Panel (c) estimates a visible top by distributing the liquid in each ring among droplets at random azimuths and projecting them onto 2.5 µm pixels. For minimum pixel coverages from 5% to 50%, late averages of the median over 20 realizations span 49–95 µm and 50–106 µm on the 0.125 µm grid for the main and finer exchange histories, respectively (Table S11). Neither the breakup rule nor the detection threshold is known for the experiment.

Panel (d) uses the geometric top, with fits at native output times. Table S10 also gives fits at matched delays. A fit to the measured edge over 130–446 ns gives 288 m s⁻¹. Chen et al. [@DATA] report approximately 344 m s⁻¹ before 500 ns without specifying the fit window. Their speed sets the prescribed droplet launch speed in the gas, an indirect experimental input. At the measured rise delays the two 0.125 µm calculations give fitted speeds of 149 and 154 m s⁻¹. The rms height errors over 90–645 ns are 44.9 and 44.2 µm.

At the four late experimental delays, 474, 542, 558 and 642 ns, the mean geometric heights are 82.6 and 83.2 µm against a measured visible edge of 161.5 µm. The fitted slopes are 90 and 94 m s⁻¹ against approximately −3 m s⁻¹. The four measurements span only 2.7 µm. A fitted slope describes the envelope as different pieces define the top. On the 0.25 µm grid the late slopes are positive with 1 ns sampling and negative at the measured delays. Neither grid reproduces the plateau near 160 µm.

For the fits and means at native output times and the rms error at measured delays, changing the forcing at 0.125 µm changes the four measures by 1–4% relative to the main forcing. Refinement changes them by 13–34% relative to each coarse result. Grid convergence has not been demonstrated.

Figure 7 combines the gas at 199.5 ns with liquid and target fields at 202 ns, showing the copper mass-fraction contour of 0.5 behind the shock. The renderings assume azimuthal waves, fingers and drop positions. Joining sections for display adds 22.5%, 9.5% and 27.8% to the liquid volume shown at 152, 202 and 302 ns, respectively.

## VIII. Discussion

The three observations constrain different parts of the calculation. The late shock gives a check on the scale of expansion even without timing adjustment. Its cell-based radius changes little among cases whose hot volumes and signals differ markedly. All 14 conducting cases give too little axial spread at 300 ns and too large a signal ratio between 200 and 450 ns. The images distinguish the calculated light curves, although the build with the smallest signal error contains a transport defect. The spatter measurements reveal a height deficit with both forcings. Their interpretation depends on how a liquid distribution becomes a visible edge.

A separate experiment provides context for the fraction of light that escapes. Benavides et al. [@CuR] measured hemispherical reflectivity near 19% at high fluence for polished copper in atmospheric air, compared with 46% escaping here. They collected specular and diffuse reflection for 50 ns Nd:YAG pulses incident at 19° from the normal over 0.1–100 J cm⁻². The exact pump wavelength could not be established from their methods. Our pulse is longer, incidence is normal and the focal geometry and surface preparation were not matched. The comparison suggests that too much light may escape in the calculation. The flat optical surface, extrapolated liquid absorptivity and omission of droplet scattering warrant examination. Neither the measured return nor its complement isolates target absorption.

Published estimates of the copper critical temperature span 5100–8900 K [@Scale]. One atomistic coexistence calculation gives 6550 K [@CuCrit], below our minimum release temperature of 7020 K. We held the critical temperature fixed in both the surface limit and the latent heat. For 6 ns pulses on copper, Cao and Shin found different ablation depths from the 0.9 T꜀ contour and from a coupled molecular-dynamics and smoothed-particle-hydrodynamics model [@Model]. A consistent energy balance would still leave the physics of rapid release to be tested.

The early brightness excess remains unexplained. In the simulated images, continuum and copper ion lines contribute strongly at 30 ns. Singly ionized copper supplies about 48% of the band signal at 80 ns, whereas neutral copper supplies 97% at 200 ns after self-absorption and before clipping. A high early ratio could reflect excess early radiance, weak radiance at the reference delay or both. The published frames provide neither absolute radiance nor a spectral decomposition. The interface trial ended at 32 ns experimental delay and cannot establish the effect of the surplus on the 200–450 ns decline. Calibrated spectra at successive delays, together with the filter transmission and camera response, could help separate errors in plasma evolution from errors in spectral transfer and detection.

Photons escape freely in the gas energy equation while intervening gas attenuates the simulated image. Local thermodynamic equilibrium may fail in the expanding plume. Some copper-rich gas reaches the 200 K lower limit of the property table and the model omits condensation within the gas. Reactive transport contributes to the thermal conductivity of equilibrium air [@Air]. Its magnitude and effect on fading in the transient copper–air mixture have not been evaluated.

Chen et al. [@DATA] proposed evaporation of spatter in the plume as an explanation for the plateau. A visible edge could also change as different pieces enter or leave the detectable population. Only 0.13% of the prescribed droplet mass evaporates in the main gas calculation, a result conditional on the assumed radius and trajectories. The resolved liquid model cannot test evaporation or feedback on the gas. Establishing whether the same pieces decelerate or disappear would require size-resolved trajectories and heat and mass transfer at the moving surface.

## IX. Conclusions

The 14 conducting calculations reproduce late shock radii to within a few percent under a common time offset fitted to the same data. The spread among cases is comparable to the sensitivity to how the front is located on the grid. Removing the offset changes the early comparison much more than the late one. The calculated bright region sits lower in the frame, with an uncertain experimental surface position. All 14 calculations underestimate the axial width at 300 ns and overestimate the decline from 200 to 450 ns. In eight cases the declining optically thin emission from gas at or above 8000 K exceeds the net loss between about 200 and 330 ns. The images thus reveal a discrepancy shared by calculations that the late shock scarcely distinguishes.

The model assigns about 46% of incident light to the gas and 8% to the target. The interface supplies 11.2 µJ of excess energy with vapor and omits 40.8 µJ of conductive return over the target area. Wall pressure fails the exchange-interval test. Whether the late shock agreement and lower evaporation with stepwise coupling persist with a conserving interface remains open. The liquid calculations miss the spatter plateau with both forcings. The height measures change by 13–34% under the tested grid refinement.

## Data availability

[Persistent identifier and access terms for case definitions, source revisions, tables, digitized measurements, outputs, analysis code and a case-to-file index for Figs. 1–7. Specify access to large fields and third-party images separately.]

## Funding

[Funding sources and grant numbers.]

## Acknowledgments

[Acknowledgments.]

[Permission and credit line for the published images of Chen et al.] [@DATA]
