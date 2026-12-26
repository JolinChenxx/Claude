# SI: methods and limitations

Draft 2 (26 December 2026). Run names are internal and are removed before submission. The settings in section 1 were read from the files and the build of the paper run (S4r), those in section 2 from the source of the liquid model, both on 26 December. Material data: parameter table.

## 1. Target, plume, exchange and camera
### 1.1 Laser
Nominal pulse energy 400 µJ at 1064 nm, normal incidence. Gaussian in time with 60 ns full width at half maximum; solver time zero is the point where the leading edge reaches 10% of the peak, and the peak is at 54.7 ns. The energy that arrives from then on is 393.6 µJ, to which all shares refer. Gaussian in radius with a 1/e2 diameter of 22 µm. The light travels along the axial grid columns without refraction. The target absorbs a part that depends on its surface temperature; the rest is reflected and passes the plume a second time.

### 1.2 Target
24 independent rings up to a radius of 27.5 µm, each with one-dimensional heat conduction in depth (163 cells, 10 nm at the surface, growing by 3% per cell, 40.9 µm in total). Melting is included through the heat capacity. There is no lateral conduction and the surface does not recede. Evaporation follows the Knight relations with the pressure of the gas above. Phase explosion removes the energy that would heat the surface above the saturation temperature at the local pressure, limited to between 0.9 and 0.999 of the critical temperature (7020 to 7792 K); it is stopped where the gas pressure exceeds the saturation pressure at the upper limit.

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
| Radiation loss | optically thin, lines and continuum (NIST, with Kurucz lines for Cu I to III) |
| Conduction and diffusion | tabulated conductivity; copper-air diffusion limited by the one-way thermal flux |
| Recondensation | Hertz-Knudsen with coefficient 1, where the target does not evaporate |
| Droplets | 5.45 ng with a radius of 4.54 µm, launched at 344 m/s between 84.7 and 300 ns solver time; ballistic flight, evaporation by heat from the gas |
| Crater | a reflecting ring at the edge of the melt, as high as the mean melt depth; the target face is otherwise flat |

### 1.4 Exchange
Target and plume advance together and exchange data every 0.00625 ns. The plume returns the transmitted light and the wall pressure, averaged over its own time steps, and the vapour mass that it actually received. The target returns surface temperature, absorptivity, vapour state, phase-explosion flux and melt size. The target uses the feedback of the preceding interval. The difference between the vapour mass booked by the target and the mass received by the gas is settled in the next step together with its latent heat. There is no iteration, relaxation or fitted constant in the exchange.

### 1.5 Camera
Side view, 81 x 84 pixels of 10.72 µm. The emission in the band 510 +/- 12 nm (lines with Stark widths where configured, and continuum) is integrated along parallel lines of sight with self-absorption, over a gate of 10 ns. A uniform disk of 218 µm radius represents a defocus of 500 µm at the numerical aperture of 0.4. One gain per run makes the summed signal at 300 ns equal to the measured one. The signal is then clipped at 255. The crater rim does not hide any light in these images.

## 2. Liquid model
The ejected liquid is computed with Basilisk as an axisymmetric two-phase flow with a sharp interface (volume of fluid) and surface tension.

| Item | Setting |
|---|---|
| Liquid copper | density 8000 kg/m3, viscosity 4e-3 Pa s, surface tension 1.30 N/m, all constant |
| Gas around the liquid | density 1 kg/m3, viscosity 1e-4 Pa s; a light passive fluid, not the plume |
| Domain | 512 x 512 µm in r and z, from 16 µm below the original surface |
| Grid | adaptive; finest cells 0.25 or 0.125 µm; the pool region (r < 30 µm, -14 < z < 4 µm) is always at the finest level |
| Refinement | wavelet tolerance 0.001 for the liquid fraction and 2 m/s for each velocity component |
| Time step | at most 0.1 ns, further limited by a CFL number of 0.8 and by the capillary limit |
| Outer and upper boundary | ambient pressure, free outflow |

**Drive.** The pressure of the plume run acts on the liquid as a pressure jump at the interface, added to the capillary term. Near the original surface it is the wall pressure of the plume run. Higher up the pressure is sampled from the plume field along the outward normal, within 8 µm of the interface. Where no valid sample exists the excess pressure is zero.

**Melt history.** Depth and radius of the melt come from the target model of the same plume run and may only grow. The solid is a paraboloid below which the copper is held at rest. The liquid therefore does not solidify in this model.

**One-way.** The liquid returns no mass, momentum, energy or shape to the plume.

## 3. Limitations
### 3.1 Numerical
- **Coupling interval.** The two-way calculation is not shown to converge with the exchange interval. Between the paper run (0.00625 ns) and the next finer run (0.003125 ns) the wall pressure differs by 0.127, above the limit of 0.10 set beforehand. Transmission, ring impulse, copper vapour and absorbed laser energy meet their limits, which does not establish convergence of the pressure field. No order of convergence and no extrapolated value is given.
- **Phase explosion.** The mass from phase explosion rises with every refinement (0.95 to 1.44 ng over five intervals).
- **Late brightness.** The camera signal at 730 ns differs by 29% between the two finest intervals.
- **Spatter height.** Refining the liquid grid from 0.25 to 0.125 µm changes the height measures by 13 to 34%. Grid convergence is not shown. Runs with 0.0625 µm cells were not complete at the closing date and are not used. Their solver also reported that the implicit step for the axial velocity did not reach its tolerance in several hundred steps; the effect on the heights has not been assessed.

### 3.2 Physical
- **Energy at the surface.** Phase explosion supplies the gas with more energy than the target pays for. In the earlier run where this was evaluated in full the difference is 8.7 µJ. A corrected interface failed its own time-step test and is not used.
- **Target geometry.** The target has no lateral conduction and its surface does not recede; the gas sees a flat face with a raised ring, not the crater.
- **Radiation** leaves the gas without reabsorption, while the camera images include self-absorption.
- **Heat to the wall** leaves the gas but is not returned to the target.
- **Conduction in the gas** contains no contribution from chemical reactions. Including it would strengthen conduction.
- **Local thermal equilibrium** is assumed in the gas. The property table ends near 200 K, a limit that the expanding vapour reaches often; there is no condensation in the gas.
- **Material data.** With two other copper data sets the shock wave and the order of the energy shares hold, but the shares and copper masses change by more than 5% (SI, sensitivity to the copper data). The critical temperature is uncertain (published estimates from 5100 to 8900 K, 7800 K used) and sets the highest surface temperature of the target. The electron-atom cross-sections are order-of-magnitude values.
- **Droplets in the plume run** are prescribed: 5.4 ng, launched at 344 m/s, a speed taken from the experiment. The liquid model gives 10.3 and 10.9 ng of detached liquid for the two plume runs, about twice as much. In the plume run 0.13% of the droplet mass evaporates by 800 ns, which takes 0.03 µJ of latent heat, so the amount of droplets of this size hardly matters for the gas in this model. Smaller droplets would evaporate faster; the measured size is not known. Drag and light scattering by droplets are not included.
- **Axial symmetry.** Detached liquid off the axis is a ring. Break-up around the axis is not computed; the three-dimensional crown is an illustration.

### 3.3 Against the experiment
- The shock radii before 150 ns are no independent test, because the time offset of 28 ns was fitted to the same data.
- The plume is too bright before 200 ns (at 80 ns 1194 pixels at level 250 or above, against 29). The cause is not known.
- It fades too fast between 200 and 450 ns, and at 300 ns its image height is 117 µm against 151 µm.
- The spatter plateau near 160 µm is not reproduced. The computed late mean height is about half the measured one and still rising.
- Absolute brightness is not tested, because the camera gain is set at 300 ns.
