# Proposed titles

1. Plume emission, shock propagation, and liquid ejection during nanosecond laser ablation of copper in air
2. Energy and copper transfer between a laser-heated target and its plume during nanosecond ablation
3. Testing a coupled model of copper ablation against gated emission images and shadowgraphy

[Authors]

[Affiliations]

## Abstract

We compare a calculation of nanosecond laser ablation of copper in air with published emission images, shock radii, and spatter heights. A target model exchanges vapor, pressure, and transmitted light with an axisymmetric plume model. The calculated pressure and melt history drive a separate liquid model. For a 400 µJ, 60 ns pulse at 1064 nm, the root-mean-square logarithmic difference in shock radius after 150 ns is 0.018 under a 28 ns offset fitted to the same data. Relative to the 300 ns image, the plume is too bright before 200 ns, fades too rapidly from 200 to 450 ns, and has insufficient vertical extent. Gas conduction accelerates the loss of emission from hot gas. The early excess remains unexplained. The liquid continues to rise where the measured height levels off near 160 µm. In the model, the gas and target absorb 46% and 8% of the incident light. These shares depend on an interface that supplies 11.2 µJ of excess energy to the gas. Halving the coupling interval gives a relative wall-pressure difference of 0.127, above the prescribed limit of 0.10. The two-way calculation fails this convergence test.

## I. Introduction

In the copper ablation experiments of Chen et al. [@DATA], a shock continues to expand after the upper edge of the spatter has nearly stopped rising. The plume emission changes shape and intensity during the same interval. Each observation samples a different part of the flow. The shock records expansion into the surrounding air. Gated images weight the gas by its ability to emit and transmit light in the observed band. The spatter edge depends on which pieces of liquid remain visible.

Vapor leaving the target attenuates the laser beam, and the resulting gas pressure affects further evaporation. Different distributions of copper among the hot emitting gas, the cooler interior, and the liquid may give similar shock radii. How tightly does agreement with the measured shock constrain the calculated emission and liquid motion?

Earlier coupled calculations for copper in helium included ionization, absorption, transport, and return of vapor to the surface [@CuHe05]. Other studies examined how shielding and back pressure affect evaporation below the onset of phase explosion [@Couple] and how the lateral extent of the heated gas changes shielding during multipulse irradiation of copper [@Spot]. Radiation hydrodynamic models have also been tested against photography, shadowgraphy, spectroscopy, and interferometry [@RHD]. Rapid mass release near the critical region poses an additional problem in accounting for energy transferred across the surface.

Synthetic images provide a way to test the calculated state beyond the leading front. He et al. [@Reco] combined hydrodynamics, ray tracing, and radiative transfer to reconstruct transient images of aluminum plasmas. Min et al. [@RCode] compared calculated images and axial intensity profiles with measurements at several delays, using a broad spectral band. For copper, published images illustrate the dependence of the apparent plume structure on spot size and exposure time [@IM]. A comparison over a sequence of delays can retain information about fading if the same detector gain applies throughout the sequence.

Here we follow energy and copper transfer during a single pulse in air. For the high-fluence series of Chen et al. [@DATA], we compare simulated and measured emission images frame by frame and test the shock radius and spatter height against shadowgraphy. We examine the exchange interval and the energy transferred on a common reference. We then separate the contributions of different gas temperatures to the light and use the same pressure and melt history to calculate liquid ejection.

## II. Methods

### A. Irradiation and time convention

Figure 1 shows the model and experimental diagnostics. A nominal 400 µJ pulse at 1064 nm strikes copper normally in air initially at 101 325 Pa and 293.15 K. The Gaussian pulse has a temporal full width at half maximum of 60 ns and a 1/e² diameter of 22 µm. The experimental designation of 105 J cm⁻² [@DATA] corresponds to the nominal energy divided by the area of this disk, half the on-axis Gaussian fluence.

Solver time starts at 10% of peak intensity on the rising edge. The peak occurs at 54.7 ns. All laser fractions use the 393.6 µJ integrated by the plume solver from startup. Unless specified otherwise, we report experimental delays given by

$$
t_{\mathrm{exp}} = t_{\mathrm{solver}} - 28\ \mathrm{ns}.
$$

Cumulative quantities include the interval before experimental zero. The calculation ends at 800 ns of solver time, or 772 ns on the experimental clock. The offset was fitted using the shock measurements, as described in Sec. IV.

### B. Target and plume

The target model solves heat conduction in depth in 24 independent concentric rings. An effective heat capacity accounts for melting. The surface absorptivity follows a Drude model anchored at room temperature. We extrapolate the liquid resistivity linearly above 2000 K. Measurements near melting constrain the optical properties there [@Drude], leaving the extrapolation to much higher temperatures uncertain. The target mesh remains fixed. It includes neither lateral conduction nor surface recession.

We distinguish two sources of copper vapor at the target. For ordinary evaporation, the gas pressure enters the Knight relations across the Knudsen layer, the region of nonequilibrium flow immediately above the surface [@Vap] [@RCode]. For the second source, termed phase explosion here, the model limits the temperature used for the surface fluxes to a pressure-dependent saturation temperature bounded between 0.9 and 0.999 of the assumed critical temperature of 7800 K. Excess enthalpy drives ejection of saturated vapor at up to the sonic mass flux. The target loses the temperature-dependent latent heat and exit kinetic energy. Ejection stops when the returned pressure reaches the saturation pressure at the upper temperature bound. Unused enthalpy remains in the surface layer. This prescription represents rapid release without resolving nucleation or bubble growth.

We use PLUTO [@PLUTO] for axisymmetric compressible flow on a stretched grid of 188 radial by 270 axial cells. The copper–air equation of state assumes local thermodynamic equilibrium. The gas receives copper mass and stagnation enthalpy. Pressure gradients accelerate the added vapor, with no direct momentum source. The reflecting target face has a raised ring at the melt perimeter. The beam travels along axial columns and the reflected light passes through the plume again. Absorption includes free–free processes involving ions and neutrals and photoionization from excited states. The gas calculation includes thermal conduction, copper–air diffusion, optically thin radiation losses, and recondensation on wall cells without a copper source.

In the main calculation the target advances in intervals of 0.00625 ns. The gas advances with adaptive steps and requests target states as needed. It returns the mean wall pressure and transmitted light over completed gas steps and the vapor mass received. If no gas step has finished, the preceding averages are reused without transferring mass again. At each target step the model reconciles the cumulative difference between predicted and received ordinary evaporation on each ring and adjusts the latent heat accordingly. We call this procedure stepwise coupling. For comparison, prescribed-source calculations use a previously computed target history held fixed during the gas calculation.

### C. Emission images and shadowgraph measurements

We integrate line and continuum emission along parallel lines of sight through the plume, accounting for self-absorption in an assumed 498–522 nm band. The atomic data include transition probabilities from the NIST Atomic Spectra Database [@ASD]. Each exposure lasts 10 ns and begins at the stated delay. A uniform disk of radius 218 µm represents defocus. This choice used the published frames at 0, 20, and 30 ns. The simulated image has 81 by 84 pixels of side 10.72 µm, with the target face at the bottom edge. The exact face position in the published images is unknown.

We recovered gray levels by inverting the published color map [@DATA]. One gain per calculation matches the summed linear image after defocus and cropping at 300 ns to the measured signal at that delay. We then round and clip the simulated levels to the range 0–255. From each processed frame we obtain the background-subtracted signal summed over the image mask and the intensity-weighted standard deviations in the horizontal and axial directions, σx and σz. We call these the image width and image height. In particular, image height measures vertical spread about the centroid. It is insensitive to a constant shift of the coordinate origin.

The separate 515 nm pump–probe shadowgraphs supply the shock radius on the axis and the height of the upper spatter edge [@DATA]. We use digitized positions from the published curves. We calculate the shock radius from the outermost axial cell with pressure above 1.2 times ambient. The front drawn in Fig. 2(a) uses a threshold of 1.3 times ambient along each ray. The numerical schlieren images show gradients in the computed flow. We do not simulate the shadowgraph optics.

### D. Liquid motion

The melt history and plume pressure drive a separate axisymmetric volume-of-fluid calculation in Basilisk [@VOF] [@Tension]. Liquid copper has constant density, viscosity, and surface tension. A light passive fluid surrounds it. We apply only positive excess pressure above ambient as a jump across the liquid surface. Near the original target plane we use the wall pressure. Higher up we sample the plume along the outward normal. The melt boundary can advance only into the solid. The liquid neither evaporates nor solidifies and returns no mass, momentum, energy, or surface shape to the plume.

The plume model separately prescribes evaporating ballistic droplets. The supplementary material details the grids, transport properties, exchange rules, and imaging procedure.

## III. Verification and limits of the calculation

### A. Exchange interval

We halved the coupling interval successively from 0.05 to 0.003125 ns. Before comparing the results we specified limits for changes in wall pressure, transmission, impulse integrated on each ring, total vapor mass transferred from the target, and laser energy absorbed in the gas. We normalize the Euclidean norm of the pressure difference over rings and 0.5 ns bins by the norm of the finer pressure history. The supplementary material reports all pairs and identifies where droplet inputs were recalculated from the target history.

The relative wall-pressure difference fell to 0.099 between 0.0125 and 0.00625 ns, then rose to 0.127 between 0.00625 and 0.003125 ns. The latter exceeds the limit of 0.10. For this last pair the root-mean-square difference in transmission was 0.004. The relative differences in ring impulse, copper vapor mass, and gas absorption were 0.017, 0.077, and 0.027, respectively. All four met their limits. The two-way calculation has therefore not been shown to converge with the coupling interval. We retain the main interval of 0.00625 ns and use the finer calculation to assess sensitivity. The sequence does not support extrapolation.

The discrepancy is concentrated near the axis. Of the squared pressure difference for the finest pair, 76% lies within 3 µm of the axis and 84% occurs between 72 and 172 ns. These spatial and temporal subsets overlap. A 10 ns running mean still gives a relative difference of 0.117. The pressure measure weights each ring equally, whereas the impulse comparison weights the rings by area and integrates in time. Consequently, small differences in impulse can coexist with substantial changes in local loading.

Halving the target interval increased the number of exchanges containing new gas information by only about 27%. The target can take several steps while the gas completes one. In the main calculation, 66% of the phase-explosion mass entered cells whose instantaneous pressure reached or exceeded saturation at the locally interpolated ejecta temperature. The target tests a preceding mean pressure against the threshold at the upper temperature bound. These tests concern different states. The 66% gives no estimate of the mass that a simultaneous pressure condition would reject. The origin of the pressure sensitivity remains open.

For the finest interval, a time limit interrupted the target program before it wrote its closing records. Replaying the recorded exchanges reproduced every reply and supplied the missing target outputs for the refinement comparison, energy balance, and liquid forcing. The original closing check failed. The plume fields and images are those of the original gas calculation.

### B. Energy across the interface

The laser energy, gas energy, and gas copper mass balances each close to within 0.002% in the fourteen calculations with gas conduction considered in the principal comparison. These checks use the source terms recorded by each calculation. To test conservation across the interface, we separately subtract the energy removed from the target from that added to the gas with the same copper mass, after putting both on a common enthalpy reference.

Energy is not conserved across the target–plume interface. By 772 ns the main calculation has supplied the gas with 11.2 µJ more than the target has lost through vapor release. Phase explosion accounts for 10.2 µJ and ordinary evaporation for 1.0 µJ. The fixed target mesh fails to remove 5.0 µJ of hot liquid enthalpy carried by the ejected mass. A further 5.2 µJ arises because the latent heat charged to the target differs from the energy required to reach the tabulated vapor state from that liquid. The phase-explosion contribution alone rises from 6.9 to 11.2 µJ as the interval decreases across the five calculations.

Heat flow in the opposite direction also affects the balance. The gas loses 64.9 µJ by conduction to the wall. Of this amount, 40.8 µJ reaches the area covered by the target rings, more than the laser energy absorbed there. The target receives neither this heat nor the 4.7 µJ released by recondensation. The source surplus and these missing returns arise from different transfers. Subtracting one from the other after the calculation would leave the entire history of surface heating, vapor flow, and shielding unchanged.

A trial conserving scheme included heat return, surface recession, and a consistent energy charge for transferred copper. It failed its refinement test at 60 ns of solver time, only 32 ns after experimental zero. Between 0.025 and 0.0125 ns the wall pressure, gas absorption, target absorption, and recession profile all exceeded their respective difference limits. At the matched interval of 0.0125 ns, the trial gave 25% more gas absorption and 7% less target absorption than the original scheme. The axial shock radius increased from 135 to 147 µm, about 9%. These short calculations changed several aspects of the interface together. They establish neither the separate effect of heat return nor the sign of a change at late times. The late shock agreement reported below could change with a conserving interface.

## IV. Plume and shock wave compared with experiment

### A. Shock propagation

In Fig. 2(a) the outer pressure front advances beyond the contours of copper mass fraction. The separation is especially apparent at the later delays, when the compressed air extends well beyond the region rich in copper. The structures inside the front remain visible in the numerical schlieren images as the emission in Fig. 2(b) becomes faint. The schlieren contrast is normalized separately for each field and therefore does not measure the change in gradient magnitude between frames.

The clock offset of 28 ns was fitted with earlier calculations to all 23 high-fluence shock radii of Chen et al. [@DATA] and then held fixed. The last two observations fall beyond the present calculation. Restricting the calibration to the 21 covered positions also gives 28 ns. Thus Fig. 2(c) tests agreement under a calibration obtained from the same shock data. The earlier positions are particularly sensitive to the time origin.

For each covered delay we interpolate the axial shock radius in time and take the natural logarithm of the calculated radius divided by the measured radius. The root mean square of these values is 0.094 over the full set. It is 0.173 for the six points before 150 ns and 0.018 for the remaining fifteen, which span 175–756 ns. The finer calculation gives 0.017 for the latter group. The two trajectories agree closely with the late measurements despite the difference in wall pressure. This observation limits what the trajectory alone can tell us about the pressure acting on the target.

### B. Image shape and brightness

Figure 2(b) shows eight of the 29 paired frames. At 20 ns the bright part of the simulated image meets the lower edge of the frame. At 80 and 150 ns a broad central area approaches the maximum camera level, while the measured intensity decreases appreciably away from the center. The model plume is too bright before 200 ns and lies too low in the frame. The unknown surface position complicates a comparison of absolute elevations. The smaller vertical spread persists when each image is measured about its own centroid.

At 80 ns the calculated image height is 102 µm compared with 148 µm measured. At 300 ns the corresponding values are 117 and 151 µm, while the image widths are 149 and 141 µm [Fig. 2(d)]. The discrepancy therefore differs in the two directions even at the delay used to set the gain. The image height remains too small until roughly 500 ns. At 730 ns the calculated and measured heights are 117 and 108 µm, respectively, when both images are faint.

We counted pixels at level 250 or above to identify regions near the upper end of the published color scale. The calculated and measured counts are 1194 and 29 at 80 ns, 962 and 17 at 150 ns, and 944 and zero at 200 ns. Compression and color inversion preclude identifying detector saturation exactly. The area comparison depends on the threshold. At 80 ns fewer calculated than measured pixels reach level 27.

The excess persists in frames without visible clipping in the experiment. Before clipping, the simulated image sums at 30 and 200 ns are 3.08 and 2.75 times the linear sum at 300 ns. The corresponding ratios of the measured sums are 1.00 and 1.40. Clipping reduces the contrast in the displayed comparison. In the processed series [Fig. 2(e)] the simulated signal relative to 300 ns falls from 2.32 at 200 ns to 0.27 at 450 ns. The measured signal falls from 1.40 to 0.55. The calculation thus fades too rapidly through the interval containing the gain reference.

We define the decay time as the negative reciprocal of the least-squares slope of the logarithm of the positive summed signal from 300 to 630 ns. It is 154 ns in the main calculation and 182 ns in the experiment. At 730 ns the signals relative to 300 ns are 0.072 and 0.107. Late brightness remains sensitive to the coupling interval. At 730 ns the main calculation exceeds the finer calculation by about 29% in summed radiance before defocus and gain and by 24% in processed signal. A similar overall fit to the images can therefore conceal appreciable differences in the tail.

## V. Energy and copper transfer

### A. Laser absorption and gas energy

The eight columns in Fig. 3 compare prescribed and stepwise sources, gas conduction, and two wall treatments. The stepwise intervals are 0.05 and 0.00625 ns. At the shorter interval, labeled 1/8, droplet mass and radius were also updated from a preceding target solution.

The incident energy in Fig. 3(a) reaches nearly its final value while heat transfer to the wall is still increasing in panel (b). Of the 393.6 µJ incident in the main calculation, the gas absorbs 181.7 µJ, the target absorbs 30.5 µJ, and 181.4 µJ escapes. These amounts correspond to 46.2%, 7.7%, and 46.1%, respectively. Gas absorption includes both passes through the plume. The target fraction is referred to the incoming pulse, including light that never reaches the surface. The target's own time integration gives 30.63 µJ of absorption compared with 30.48 µJ in the plume solver. We use the latter throughout the optical comparison.

Panel (b) follows the energy supplied to the gas. This includes the same 181.7 µJ of absorbed light as panel (a) and a net 3.0 µJ carried by copper on the gas energy reference. By the end of the calculation the gas has gained 74.8 µJ of internal energy and 9.6 µJ of kinetic energy. It has radiated 35.5 µJ and transferred 64.9 µJ to the wall. The two panels overlap through the absorbed light. Moreover, the net copper term in the gas balance differs in definition from the excess energy obtained by comparing both sides of the interface. These optical fractions and gas energy changes are results of the present model. They cannot be combined into a conserved partition for the entire system.

We repeated the coupled calculation with tabulated copper properties and with a second set having lower room-temperature absorptivity and liquid resistivity. Gas absorption spans 42.6–48.8% and target absorption 6.5–8.6% across the alternatives. The phase-explosion mass spans 1.03–1.57 ng. Both alternatives preserve three relations. Gas absorption and escaped light each exceed target absorption, and heat transfer to the wall exceeds radiation. The ordering of gas absorption and escaped light changes. Most energy measures change by more than the prescribed 5% relative tolerance, and the copper masses change by up to 28%. The spread across two alternative data sets cannot bound the error. The late shock differences remain small, with logarithmic root-mean-square values of 0.034 and 0.018 under the same time calibration.

### B. Sources and removal of copper

Figure 3(c) separates cumulative release and recondensation from the mass present in the gas. In the main calculation phase explosion supplies 1.327 ng. Gross evaporation supplies another 0.397 ng, including 0.390 ng from ordinary evaporation at the target and the remainder from prescribed droplets. Recondensation removes 0.362 ng. The gas contains 1.361 ng at the final time. The gas copper mass passes through a maximum and then declines as recondensation continues after the rapid release has ended.

With conduction active, the prescribed source gives 0.639 ng of gross evaporation. The five stepwise calculations give 0.348–0.422 ng, a reduction of 34–46%. The difference decreases as the coupling interval is shortened. This reduction holds for the present interface only. In particular, the short conserving calculations end before much of the copper has been released. They cannot establish whether the reduction persists when the target receives heat from the gas and pays the full energy of the emitted mass.

The result for phase explosion differs. As the interval decreases, the mass increases successively from 0.95 to 1.07, 1.24, 1.33, and 1.44 ng. The prescribed source gives 1.23 ng. Thus even the sign of the difference depends on the interval. Most of the change between the coarsest and finest calculations occurs during 72–172 ns, the same period in which the pressure histories differ most. This coincidence does not determine whether the pressure sampling, the release rule, or the preceding history of laser heating controls the change.

### C. Gas conduction and the wall condition

In the prescribed-source pair, activating gas conduction increases the heat transferred to the wall from 40.6 to 62.4 µJ and reduces the radiated energy from 45.6 to 35.7 µJ. The axial shock radii at the measured delay nearest 300 ns remain close to one another on the scale of the expansion. At 327.4 ns the eight calculations in Fig. 3(e) give 505.8–521.5 µm against 509.3 µm measured. The brightness ratios in the same panel vary much more widely.

The two modified wall treatments allow a temperature jump for molecular air with accommodation coefficients of 0.698 and 0.823. Both reduce wall heat transfer relative to the corresponding calculation without a jump. With the prescribed source they increase the decay time from 111 ns to 160 and 132 ns, respectively. With stepwise coupling they decrease it from 154 ns to 132 and 122 ns. We find no consistent direction for the change in late brightness. The jump treatment covers only molecular air and lacks a kinetic benchmark for the evolving mixture.

## VI. Gas conduction and fading of the plume

Figure 3b examines why the simulated light fades sooner when gas conduction is active. The temperature maps compare the two prescribed-source calculations. In the upper row a program defect disabled gas conduction. The two builds also used different compilers, whose effect was estimated to be at the level of roundoff. We use this pair to examine the effect of restoring conduction while holding the copper source fixed. The stepwise result is included in the curves below the maps.

Through about 330 ns the volumes above 5000 K in the prescribed-source pair differ by less than 5%. The volumes above 8000 K evolve quite differently. With conduction the volume above 8000 K falls from about 21 to 6 million µm³ between 200 and 330 ns. Without conduction it grows from about 26 to 30 million µm³. By 500 ns the hotter region has disappeared in the conducting calculation, while distinct off-axis regions remain in the calculation without conduction. In the main stepwise calculation the volume above 8000 K is about 3.5 million µm³ at 330 ns and also vanishes by 500 ns.

To determine how much light these regions produce, we grouped the optically thin band emission by local temperature [Fig. 3b(d)]. In the eight conducting calculations with this decomposition, gas above 8000 K supplies 91–93% of the emission near 200 ns. Between approximately 200 and 330 ns its contribution falls by more than the net decrease in emission because the cooler gas brightens. At 500 ns its share is zero with conduction and 70% without conduction. The choice of 8000 K serves to display this redistribution. Lowering the dividing temperature to 7000 K still accounts for the full decrease. Raising it to 10 000 K assigns 58.9–96.5% of the decrease to the hotter gas.

This decomposition identifies the temperature range in which emission declines. It cannot separate the effects of cooling, expansion, and changes in composition. Nor does the optically thin sum equal the camera signal. In the conducting prescribed-source calculation the emission near 330 ns is 0.35 of that near 200 ns. The corresponding ratio is 0.29 for self-absorbed radiance before defocus and gain and 0.33 for the processed camera signal [Fig. 3b(e)]. All three measures show rapid fading.

The fitted decay time is 257 ns without conduction and 111 ns with conduction in the prescribed-source pair. Across the fourteen conducting calculations it ranges from 89 to 168 ns, below the measured 182 ns. Over the full image sequence the calculation without conduction is closer to the experiment. Excluding the gain frame and zero signals, the root-mean-square logarithmic difference in normalized signal is 0.314 without conduction, 0.489 in the main calculation, and 0.487 at the finer interval. All fourteen conducting calculations have larger differences than the defective calculation. That ordering also holds on the common set of positive signals. The earlier calculation additionally failed to converge when its source was iterated over whole runs. Its closer match provides no evidence for omitting conduction.

## VII. Melt pool and spatter

### A. Liquid ejection

Figure 4 shows radial sections for the main pressure and melt history with a minimum liquid cell size of 0.125 µm. At 202 ns a thin sheet rises outward from the pool and bends toward the horizontal near its tip. Pieces have already separated beyond the rim. At 302 ns the enlargement shows a sequence of detached sections above a short lip at the pool edge. At 502 ns little connected liquid extends above the original surface. The detached material occupies a much wider region, part of it outside the field of view of Fig. 4(a). The pressure background comes from gas fields recorded about 2.5 ns earlier than the liquid sections.

Axisymmetry makes an off-axis detached section a ring. The points in Fig. 4(c) locate the centers of detached regions at each output time. They do not track individual drops. The distinction also matters for Fig. 3(d). At the end of the two liquid calculations with 0.125 µm cells, the detached masses are 10.3 and 10.9 ng for the main and finer coupling intervals. The main gas calculation prescribes 5.45 ng of droplets with initial radius 4.54 µm. Only 0.13% of that mass evaporates by 772 ns. Adding the detached mass to the prescribed mass would count ejected liquid twice.

### B. Height compared with shadowgraphy

Figure 5 distinguishes the height of the liquid connected to the pool, the highest detached liquid, and an estimate of the visible top. The connected height falls sharply after the sheet separates. The highest detached liquid continues to rise. The parallel branches in Fig. 5(b) arise as different pieces define the highest occupied cell. For the visible top we distribute the liquid in each ring among droplets at random azimuths and project them onto 2.5 µm pixels. Figure 5(c) gives the median over 20 realizations for minimum pixel coverages from 5% to 50%. The curves depend on the assumed breakup and visibility threshold. Neither is known for the experiment.

For the quantitative comparison in Fig. 5(d) we use the highest liquid of any size, connected or detached. A linear fit to the digitized experimental heights over 130–446 ns gives 288 m s⁻¹. Chen et al. [@DATA] report approximately 344 m s⁻¹. The latter speed was used to launch the prescribed droplets in the gas calculation. The fitted edge speed and the prescribed launch speed thus have different roles, and the comparison is only partly independent of the experiment.

With 0.125 µm cells, the main and finer plume histories give rise speeds of 155 and 161 m s⁻¹. The root-mean-square height differences over 90–645 ns are 44.9 and 44.2 µm. Over 474–642 ns the experimental mean height is 161.5 µm and the fitted slope is approximately −3 m s⁻¹. The computed means are 85 and 88 µm, with positive slopes of 87 and 88 m s⁻¹. The calculated late mean height is about half the measured value, and the spatter continues to rise. Neither history reproduces the plateau near 160 µm.

Changing the plume history at fixed 0.125 µm resolution changes these four measures by about 1–4%. Refining the liquid grid from 0.25 to 0.125 µm at fixed forcing changes them by 13–34%. The larger sensitivity in these comparisons is to the liquid grid. Grid convergence has not been demonstrated, and the two pressure histories cannot serve as upper and lower bounds on the forcing.

## VIII. Composite view of the expansion

Figure 6 shows the folded contour of copper mass fraction 0.5 far behind the shock at 199.5 ns. The enlargement combines this gas state with the liquid and target at 202 ns. Target temperatures refer to the original positions in the solid and melt. The liquid calculation supplies no temperature for the displaced sheet.

The three-dimensional reconstructions at 152, 202, and 302 ns in Fig. 6(c) prescribe azimuthal waves, fingers, and drop positions. Joining sections adds volume for display. Neither the drop sizes nor the rendered volume provide quantitative predictions. As the shock separates from the copper-rich region in panel (d), the contrasting trajectories in panels (e) and (f) become apparent. The shock follows the calibrated measurements while the spatter falls short.

## IX. Discussion

The late shock radii agree under the fitted time offset even as the calculated energy fractions vary. An independent optical measurement offers a different check. Benavides et al. [@CuR] measured a reflected fraction near 19% at high fluence for polished copper in atmospheric air, compared with 46% escaping in our calculation. They collected specular and diffuse reflection for 50 ns Nd:YAG pulses incident at 19° from the normal over a fluence range extending to 100 J cm⁻². The exact pump wavelength could not be established from the reported methods. Our pulse is longer, the incidence is normal, and the spot and surface conditions differ. The comparison suggests that too much light may escape in the calculation. The flat reflecting face, extrapolated liquid absorptivity, and omission of droplet scattering warrant examination. Neither the measured return nor its complement isolates absorption by the target.

The uncertainty in the vapor source extends beyond the copper properties varied here. Published estimates of the copper critical temperature span 5100–8900 K [@Scale]. An atomistic coexistence calculation gives 6550 K [@CuCrit], below even the lower bound of 7020 K used for rapid release here. The critical temperature enters both the surface temperature limit and the latent heat. We held it fixed. Multiscale calculations for shorter pulses also show how a depth inferred from a temperature contour can differ from the result of a nucleation model [@Model]. A consistent interface energy balance would still leave the physics of rapid release to be tested.

The early brightness excess has no unique explanation in the available data. In the simulated images, continuum and copper ion lines contribute strongly at 30 ns. Singly ionized copper supplies about 48% of the detected band signal at 80 ns, whereas neutral copper supplies 97% at 200 ns. These are calculated contributions after self-absorption, before clipping. The published frames provide neither absolute radiance nor a spectral decomposition. Rapid fading into the 300 ns reference frame amplifies the early excess, but it does not explain the entire discrepancy. The role of the interface energy surplus remains open. Calibrated spectra at successive delays, with the filter transmission and camera response measured independently, could distinguish errors in the plasma evolution from errors in spectral transfer and detection.

The dynamics and imaging use different radiation approximations. Photons escape freely in the gas energy equation, whereas intervening gas attenuates the simulated image. Local thermodynamic equilibrium may also fail in parts of the expanding plume. The copper-rich region near the axis often reaches the 200 K lower limit of the property table, and the model omits condensation within the gas. At higher temperatures, dissociation and ionization can contribute to enthalpy transport [@Air]. The conductivity used here omits this reactive contribution. Including it would strengthen conduction where reactions matter, but its effect on the fitted decay time remains uncertain.

Chen et al. [@DATA] proposed evaporation of spatter in the plume as an explanation for the plateau. A visible edge could also change as different pieces enter or leave the detectable population. The small evaporated fraction of the prescribed droplets applies only to the assumed radius and trajectories. The resolved liquid cannot test evaporation or feedback on the gas. Establishing whether the same pieces decelerate or disappear would require size-resolved trajectories and a calculation that follows heat and mass transfer at the moving surface.

## X. Conclusions

For nanosecond ablation of copper in air, the calculated late shock follows the measurements under a time offset fitted to those data. The plume is too low and too bright early, fades too rapidly through the reference frame, and loses most of its early band emission as the contribution from hot gas declines. The pressure-driven liquid continues to rise while the measured spatter height levels off.

The model assigns about 46% of the incident light to the gas and 8% to the target. The interface supplies 11.2 µJ of excess energy, and the two-way calculation fails the wall-pressure refinement criterion. Grid convergence of the liquid heights remains unestablished. A conserving interface that passes refinement tests is needed to establish whether the late shock agreement and the lower evaporation with stepwise coupling persist.

## Data availability

[Data and code availability statement, repository identifier, and access conditions.]

## Funding

[Funding sources and grant numbers.]

## Acknowledgments

[Acknowledgments.]

[Permission and credit line for the published images of Chen et al.] [@DATA]
