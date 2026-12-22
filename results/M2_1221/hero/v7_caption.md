# Overview figure v7: caption and notes

**Caption (draft).** Simulated plume, shock wave and spatter at high fluence. (a) Temperature (left) and numerical schlieren with gas streamlines (right) at 200 ns. Dashed: shock front (outermost p ≥ 1.3 p_amb along each ray). White: Cu mass fraction 0.5. (b) Melt pool and liquid crown at 200 ns. Left: temperature of the gas, melt pool and solid; the white dashed line is the melting isotherm of the target model. Right: gas pressure and liquid speed; arrows show liquid velocity. Copper colour marks ejected liquid, whose temperature is not computed. (c) Computed liquid surface (VOF f = 0.5) at three times, revolved about the symmetry axis and viewed 20° above the target; colour gives liquid speed. Detached liquid appears as rings because the model is axisymmetric. Break-up of the rings into droplets around the azimuth is not resolved. (d) Evolution of temperature and schlieren. (e, f) Shock radius on the axis and spatter top, compared with the measurements. The plume pressure drives the liquid; the effect of the ejected liquid on the plume is not included.

**Data and exact times (experiment clock = solver − 28 ns)**
- Gas: T078 r3 it15, 199.5 ns in (a, b); 149.5 / 209.5 / 329.5 / 499.5 ns in (d).
- Liquid: mode C at L13, actual dump times 202 / 302 / 502 ns (X) and 152 / 202 / 302 ns (F).
- Pool and solid temperature: target model with the it15 input, results/T091/fields_x_v2.npz. One 1-D column per ring at the original depth; it does not follow the displaced liquid.
- Gas frame: z_gas = z + D_P. Cavity cells below the gas grid take the value of the first gas cell above. Cells of the it15 ring wall take the nearest gas value.

**Known limits, to be stated in Methods**
- The dark-blue wedge near the axis is Cu vapour cooled by expansion. In the archived it15 the old property table stops at 200 K, so T there is clamped at 200 K. T123 recomputes it with tables that reach 19 K.
- Condensation of the supersaturated Cu vapour is not modelled. The real temperature there may be higher.
- X and F are the two sides of the unconverged wall-pressure iteration. They must not be selected by agreement with experiment.
