# T100 it15 native gas field export

Source: the read-only T078 r3 it15 run at `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15`.

Coordinates are full-grid cell centres in micrometres. The frame uses `z = 0` at the original target surface. Primitive variables retain PLUTO code units in snapshot files (`prs` in MPa, density in kg/m^3, velocity in code units); temperature `T` is the solver user variable in kelvin. In the pressure window archive, `p` is gas pressure in Pa, `t` is solver time in ns, and `r`/`z` are micrometres. Pressure and mask axes are `[t][z][r]`.

The snapshot requests use the nearest native `.dbl` output to each requested time. Each snapshot records its actual native time in `t_ns` and output number in `nfile`. The `ne` field (m⁻³) is interpolated from `lip_tables/eos.bin` over `log10(rho)`, `log10(T)`, and `Y_cu`, using the same table and interpolation convention as `scripts/absorption_front.py`.

The script is `scripts/export_it15_fields.py`. It reads `dbl.out`, `grid.out` and `.dbl` arrays using `lipsim.io.pluto`.

Wall limitation: the run contains fixed crater tracer `tr2`, but no dynamic wall flag. No VOF wall geometry was found on this workstation. The exported `wall` array in each snapshot and `it15_p_window.npz` is all zero as a placeholder and must not be interpreted as a physical wall mask. A valid dynamic wall field requires the corresponding VOF geometry; VOF mode-B gas sampling must not treat this placeholder as that mask.
