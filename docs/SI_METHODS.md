# SI: methods and limitations

Draft 1 (26 December 2026). Run names are internal and are removed before submission. Section 1 (gas, target, exchange, camera) follows when its settings have been read from the files of the paper run. Section 2 was read from the source of the build in use on 26 December.

## 1. Target, plume, exchange and camera
To be written.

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
- **Heat to the wall** leaves the gas but is not returned to the target.
- **Conduction in the gas** contains no contribution from chemical reactions. Including it would strengthen conduction.
- **Local thermal equilibrium** is assumed in the gas. The property table ends near 200 K, a limit that the expanding vapour reaches often; there is no condensation in the gas.
- **Material data.** With two other copper data sets the shock wave and the order of the energy shares hold, but the shares and copper masses change by more than 5% (SI, sensitivity to the copper data). The critical temperature is uncertain (published estimates from 5100 to 8900 K, 7800 K used) and sets the highest surface temperature of the target. The electron-atom cross-sections are order-of-magnitude values.
- **Droplets in the plume run** are prescribed: 5.4 ng, launched at 344 m/s, a speed taken from the experiment. The liquid model gives 10.3 and 10.9 ng of detached liquid for the two plume runs, about twice as much. The effect of this difference on the plume was not computed.
- **Axial symmetry.** Detached liquid off the axis is a ring. Break-up around the axis is not computed; the three-dimensional crown is an illustration.

### 3.3 Against the experiment
- The shock radii before 150 ns are no independent test, because the time offset of 28 ns was fitted to the same data.
- The plume is too bright before 200 ns (at 80 ns 1194 pixels at level 250 or above, against 29). The cause is not known.
- It fades too fast between 200 and 450 ns, and at 300 ns its image height is 117 µm against 151 µm.
- The spatter plateau near 160 µm is not reproduced. The computed late mean height is about half the measured one and still rising.
- Absolute brightness is not tested, because the camera gain is set at 300 ns.
