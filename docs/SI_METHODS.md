# SI: methods and limitations

Draft 4 (26 December 2026, after reviews astra 1226-A and 1226-B). Run names are internal and are removed before submission. The settings in section 1 were read from the files and the build of the paper run (S4r), those in section 2 from the source of the liquid model, both on 26 December. Material data: parameter table.

## 1. Target, plume, exchange and camera
### 1.1 Laser
Nominal pulse energy 400 µJ at 1064 nm, normal incidence. Gaussian in time with 60 ns full width at half maximum; solver time zero is the point where the leading edge reaches 10% of the peak, and the peak is at 54.7 ns. The incident energy integrated by the plume solver from then on is 393.6 µJ; laser shares refer to this plume-integrated energy unless stated otherwise. Gaussian in radius with a 1/e2 diameter of 22 µm. The light travels along the axial grid columns without refraction. The absorptivity of the target follows a Drude temperature dependence anchored at room temperature, with the resistivity of the liquid extrapolated linearly above 2000 K; the rest is reflected and passes the plume a second time.

### 1.2 Target
24 independent rings up to a radius of 27.5 µm, each with one-dimensional heat conduction in depth (163 cells, 10 nm at the surface, growing by 3% per cell, 40.9 µm in total). Melting is included through the heat capacity. There is no lateral conduction and the surface does not recede. Evaporation follows the Knight relations with the pressure of the gas above. The temperature used for the surface fluxes is limited to the saturation temperature at the returned wall pressure, bounded between 0.9 and 0.999 of the critical temperature (7020 to 7792 K). Excess surface enthalpy drives the ejection of saturated vapour (phase explosion). The target pays its temperature-dependent latent heat and its kinetic energy, and the mass flux is limited to the sonic value. Ejection stops when the returned pressure reaches the saturation pressure at the upper bound. Unused energy stays in the surface layer. The gas accepts this source without a second test of its own pressure.

### 1.3 Plume
PLUTO 4.4 (patch 4), axisymmetric compressible flow with a tabulated equation of state for copper and air in local thermal equilibrium. HLLC solver, linear reconstruction with the van Leer limiter, second-order Runge-Kutta, CFL number 0.3. Viscosity is not included.

| Item | Setting |
|---|---|
| Domain | r = 0 to 1200 µm, z = 0 to 1500 µm |
| Grid | 188 x 270 cells. r: 0.5 µm to 30 µm, 2.5 µm to 150 µm, then growing to 37 µm. z: 0.25 µm to 20 µm, 1 µm to 100 µm, then growing to 50 µm |
| Boundaries | symmetry axis, reflecting target face, outflow at the outer and upper sides |
| Start | air at rest, 101 325 Pa, 293.15 K |
| Equation of state and opacity | 81 densities (1e-5 to 1e3 kg/m3), 160 temperatures (200 K to 2.99e5 K), 14 copper mass fractions; N2, O2, NO, Cu I to X, N I to V, O I to V, Ar I to IV |
| Absorption at 1064 nm | free-free with ions and with neutrals, photoionization from excited levels |
| Copper source | mass and stagnation enthalpy, including the kinetic energy at the exit; no direct momentum source, so pressure gradients accelerate the added vapour |
| Radiation loss | optically thin, lines and continuum (NIST, with Kurucz lines for Cu I to III); a limiter keeps radiation from cooling a cell below 293.15 K and withheld a negligible energy |
| Conduction and diffusion | tabulated conductivity; copper-air diffusion limited by the one-way thermal flux |
| Recondensation | Hertz-Knudsen with coefficient 1 on wall cells without a copper source, at most half of the copper in the cell per step |
| Droplets | 5.45 ng with a radius of 4.54 µm, launched at 344 m/s between 84.7 and 300 ns solver time; ballistic flight, evaporation by heat from the gas |
| Crater | flat reflecting face with a reflecting ring at the outermost molten radius; height and width equal the largest area-mean melt depth so far, with a width of at least one cell |

### 1.4 Exchange
The target advances in fixed intervals of 0.00625 ns. The plume advances with its own adaptive steps and requests the target states that it needs: surface temperature, absorptivity, vapour state, phase-explosion flux and melt size. It returns the transmitted light and the wall pressure, averaged over its completed steps since the preceding exchange, and the vapour mass that it received. When no new plume step is available, the preceding averages are used again, without repeating transferred mass. At each target step the cumulative difference between received and predicted evaporation (Knight part) at the common time is settled on each ring together with its latent heat. There is no iteration, relaxation or fitted constant in the exchange.

### 1.5 Camera
Side view, 81 x 84 pixels of 10.72 µm. The target face is at the lower edge of the image. The emission in the assumed band of 498 to 522 nm (lines with Stark widths where configured, and continuum) is integrated along parallel lines of sight with self-absorption, over a gate of 10 ns that starts at the experimental time plus 28 ns on the solver clock. A uniform disk of 218 µm radius represents a defocus of 500 µm at the numerical aperture of 0.4; this scenario was selected with the measured frames at 0, 20 and 30 ns. One gain per run makes the summed signal at 300 ns equal to the measured one, before rounding and clipping to 0 to 255. The crater rim does not hide any light in these images.

## 2. Liquid model
The ejected liquid is computed with Basilisk as an axisymmetric two-phase flow with a sharp interface (volume of fluid) and surface tension.

| Item | Setting |
|---|---|
| Liquid copper | density 8000 kg/m3, viscosity 4e-3 Pa s, surface tension 1.30 N/m, all constant |
| Gas around the liquid | density 1 kg/m3, viscosity 1e-4 Pa s; a light passive fluid, not the plume |
| Domain | 512 x 512 µm in r and z, from 16 µm below the original surface |
| Grid | adaptive; finest cells 0.25 or 0.125 µm; the pool region (r < 30 µm, -14 < z < 4 µm) is always at the finest level |
| Refinement | wavelet tolerance 0.001 for the liquid fraction and 2 m/s for each velocity component |
| Time step | at most 0.1 ns, further limited by the CFL number of 0.5 of the interface scheme and by the capillary limit |
| Outer and upper boundary | ambient pressure, free outflow |

**Drive.** The pressure of the plume run acts on the liquid as a pressure jump at the interface, added to the capillary term. Only pressure above ambient is applied. In interface cells within one cell width of the original surface or below it, it is the wall pressure of the plume run. Higher up the first valid sample of the plume field is taken along the outward normal, in steps of 0.25 µm up to 8 µm, with heights shifted by the melt depth to match the plume grid. Where no valid sample exists the excess pressure is zero.

**Melt history.** Depth and radius of the melt come from the target model of the same plume run and may only grow. The solid is a paraboloid below which the copper is held at rest. The liquid therefore does not solidify in this model.

**One-way.** The liquid returns no mass, momentum, energy or shape to the plume, and it does not evaporate.

## 3. Limitations
### 3.1 Numerical
- **Coupling interval.** The two-way calculation is not shown to converge with the exchange interval. Between the paper run (0.00625 ns) and the next finer run (0.003125 ns) the wall pressure differs by 0.127, above the limit of 0.10 set beforehand. Transmission, ring impulse, copper vapour and absorbed laser energy meet their limits, which does not establish convergence of the pressure field. No order of convergence and no extrapolated value is given.
- **Phase explosion.** The mass from phase explosion rises with every refinement (0.95 to 1.44 ng over five intervals; the finer three use rebuilt droplet inputs). The stop acts on the returned mean pressure. In the main run 66% of the phase-explosion mass entered while the pressure in the receiving cell at that instant was at or above the saturation pressure at the locally interpolated ejecta temperature. This diagnostic differs from the fixed upper-pressure stop of the target. The effect of an instantaneous stop is not known.
- **Late brightness.** Between the two finest intervals the summed radiance before defocus and gain differs by at most 18% up to 630 ns (at 330 ns) and by 29% at 730 ns, and the 8-bit camera signal by 24% at 730 ns.
- **Finest run.** The closing files of its target model were rebuilt by exact replay of the recorded exchange after a time limit of the launcher; its original close check remains failed. The rebuilt target outputs serve the interval comparison, Table S-interface and the forcing of the liquid model from this run; plume fields and images come from the original gas calculation.
- **Spatter height.** Refining the liquid grid from 0.25 to 0.125 µm changes the height measures by 13 to 34%. Grid convergence is not shown. As of 26 December both runs with 0.0625 µm cells are incomplete and are not used. In each, several hundred implicit viscosity solves stopped at the limit of 100 iterations without meeting the tolerance of 0.001; the effect on the heights is unknown. The complete runs with 0.25 and 0.125 µm cells gave no such warning. (Status to be updated on 28 December, 10:00.)

### 3.2 Physical
- **Energy at the surface.** On a common energy reference phase explosion supplies the gas with 10.2 µJ more than the target pays in the main run, a third of the energy that the target absorbs and 2.6% of the incident energy. The surplus grows as the coupling interval gets finer (6.9, 8.1, 9.5, 10.2 and 11.2 µJ for 0.05 to 0.003125 ns). Evaporation adds a further surplus of 1.0 µJ. Of the 10.2 µJ, 5.0 µJ are the heat content of the ejected liquid, which the target does not pay because its surface does not recede, and 5.2 µJ come from a latent heat that does not match the energy of copper vapour in the property table of the gas. The balances of target and gas each close, but energy is not conserved across the interface between them (Table S-interface). The energy shares are therefore results of this model and not a conserved partition of the whole system, and whether the qualitative relations, the lower evaporation with stepwise coupling and the shock agreement hold with a conserving interface was not tested. A corrected interface, which also returns the heat and lets the surface recede, failed its registered time-step test at 60 ns solver time and is not used. In that test, at the same interval of 0.0125 ns, it gave 25% more absorption in the gas, 7% less in the target and an axial shock radius 9% larger than the interface used here (147 against 135 µm); two coarser intervals gave the same directions. The late agreement of the shock wave could therefore change with a conserving interface.
- **Target geometry.** The target has no lateral conduction and its surface does not recede; the gas sees a flat face with a raised ring, not the crater.
- **Radiation** leaves the gas without reabsorption, while the camera images include self-absorption.
- **Heat to the wall** (64.9 µJ in the main run, 40.8 µJ of it on the area of the target rings) and the heat released by recondensation (4.7 µJ) leave the gas but are not returned to the target. The heat on the ring area is larger than the laser energy that the target absorbs (30.5 µJ), so returning it would not be a small correction.
- **Conduction in the gas** contains no contribution from chemical reactions. Including it would strengthen conduction.
- **Local thermal equilibrium** is assumed in the gas. The property table ends at 200 K. Expanding copper-rich gas reaches this limit often, so the lowest temperatures are uncertain; there is no condensation in the gas.
- **Material data.** With two other copper data sets the shock wave and the qualitative energy partition hold, but most shares change by more than 5% and the copper masses by up to 28% (SI, sensitivity to the copper data). The critical temperature is uncertain (published estimates from 5100 to 8900 K, 7800 K used); it sets both bounds of the surface temperature limit and enters the latent heat. Its effect was not tested. The electron-atom cross-sections are order-of-magnitude values.
- **Droplets in the plume run** are prescribed: 5.45 ng with an initial radius of 4.54 µm, launched at 344 m/s, a speed taken from the experiment. The liquid model gives 10.3 and 10.9 ng of detached liquid for the two plume runs, about twice as much. In the main run 0.13% of the prescribed mass evaporates by 800 ns solver time, which takes 0.032 µJ of latent heat. With twice the mass, the same radius and unchanged gas this would be about 0.065 µJ, which suggests a small part in the overall energy budget. The effect on local gas conditions was not tested. The real droplet size is not known; drag and light scattering are not included.
- **Liquid model.** The ejected liquid neither evaporates nor solidifies and does not act on the gas. The calculations therefore cannot test whether evaporation or feedback from the liquid causes the plateau in the measured height.
- **Axial symmetry.** Detached liquid off the axis is a ring. Break-up around the axis is not computed; the three-dimensional crown is an illustration.

### 3.3 Against the experiment
- The time offset of 28 ns was fitted to all 23 measured shock radii at high fluence, with earlier versions of the model, and then kept. The last two radii lie beyond the computed 800 ns of solver time; the 21 covered radii alone also give 28 ns. The agreement after 150 ns is agreement under this calibration, not a fully independent test; the radii before 150 ns depend most on the offset.
- The plume is too bright before 200 ns (at 80 ns 1194 pixels at level 250 or above, against 29), also in the frames without clipping. In the model the light changes from a mixture of continuum and ionic lines at 30 to 80 ns to neutral copper at 200 ns. The fast loss of hot gas up to the reference frame at 300 ns amplifies the excess but does not explain all of it. The published images give no absolute radiance, and the data do not separate errors in the plasma evolution, in the energy at the interface, in the spectral data and filter band, and in the camera response.
- It fades too fast between 200 and 450 ns, and at 300 ns its image height is 117 µm against 151 µm.
- The spatter plateau near 160 µm is not reproduced. The computed late mean height is about half the measured one and still rising.
- In the main run 46% of the incident laser energy is not absorbed. A published measurement on copper in air with 50 ns Nd:YAG pulses gives a reflected share near 19% at high fluence (Benavides et al. 2011, doi 10.1364/OE.19.021842). Angle, spot and surface differ, and the pump wavelength was not found in the text, so this is not a direct test, but it suggests that the model may let too much light escape. The flat target face without a crater and the absorptivity of the hot liquid are possible reasons; neither was tested.
- Absolute brightness is not tested, because the camera gain is set at 300 ns.

**Table S-interface. Energy at the interface between target and plume, 800 ns solver time (µJ).** Surplus: energy given to the gas minus energy paid by the target on a common reference; in brackets, percent of the energy absorbed by the target.

| Run | Coupling interval | Phase explosion, surplus | Evaporation, surplus | Wall heat, not returned | Heat of recondensation, not returned |
|---|---|---|---|---|---|
| S1 | 0.05 ns | 6.9 (25%) | 0.9 (3%) | 71.4 | 5.4 |
| S2 | 0.025 ns | 8.1 (28%) | 0.9 (3%) | 68.2 | 5.1 |
| S3r | 0.0125 ns | 9.5 (32%) | 1.0 (3%) | 68.6 | 5.2 |
| S4r, main run | 0.00625 ns | 10.2 (33%) | 1.0 (3%) | 64.9 | 4.7 |
| S5r (target rebuilt by replay) | 0.003125 ns | 11.2 (35%) | 1.1 (3%) | 62.2 | 4.5 |
| T_r2, tabulated copper data | 0.00625 ns | 12.1 (36%) | 1.1 (3%) | 68.2 | 5.4 |
| Lstar_r2, low absorption | 0.00625 ns | 8.0 (31%) | 0.7 (3%) | 64.1 | 4.5 |

Percentages use the absorption in the target's own ledger (`budget_J.abs`; 30.63 µJ in the main run, against 30.48 µJ in the laser ledger of the plume used in Fig. 3). Evaporation here is the Knight contribution alone. The heat of recondensation is evaluated relative to liquid copper at its boiling point.

Sources: `source/source_meta.json` of each run, `sync.totals` and `sync.h_shift_J_per_kg`; surplus = gas energy - shift x gas mass - target energy.
