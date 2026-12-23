# Replaced upstream PLUTO files (PLAN v3 §5 rule 2)

The physics enters through official extension points (init.c, pvte_law.c, userdef_output.c) and
the upstream replacements listed below. The full diffs against the official 4.4-patch4 sources are in this directory and
are also regenerated automatically in every build's `build_provenance.json` (`scripts/build_pluto.py`).

| Upstream file | Replacement | Reason |
|---|---|---|
| Src/restart.c | pluto/lip/restart.c | Save the applied wall time, cumulative ledgers and parcel history beside each native double checkpoint. Restore them after reading the restart clock and before advancing the gas. |
| Src/split_source.c | pluto/lip/split_source.c | One added call `LipSource(d, dt, Dts, grid)` (laser, radiation, evaporation as operator-split sources). The function's own documentation lists "additional user-defined terms" as the intended use. |
| Src/EOS/PVTE/thermal_eos.c | pluto/lip/thermal_eos.c | The upstream LTE branch tabulates T(p/ρ, ρ) from GetMu(T, ρ), which cannot depend on the Cu tracer; p(ρ,T,Y) and its exact inverse come from the lipsim LTE table instead. |
| Src/EOS/PVTE/internal_energy.c | pluto/lip/internal_energy.c | Same reason for ρe(ρ,T,Y) and T(ρ,ρe,Y); the sound speed uses Gamma1() from the table's equilibrium c². |
| Src/parabolic_update.c | pluto/lip/parabolic_update.c | v1 heat conduction: upstream sets the conduction temperature to p/ρ (ideal gas). One line changed: T from the LTE table inverse `lip_T_from_prim` (K). |
| Src/Thermal_Conduction/tc_flux.c | pluto/lip/tc_flux.c | Same reason: the diffusion coefficient used for the RKL stage count is (γ−1)κ/ρ upstream; replaced by κ/(ρ c_v) with the table c_v. The flux κ∇T itself is unchanged. κ comes from user file tc_kappa.c (table field `kappa`, registry `kappa_e_model`/`kappa_h_model`). |
| (tc_flux.c, v1 step 2) | | Adds the Cu–air interdiffusion flux on the same interfaces: ρD∂Y/∂x on the tracer and (h_Cu−h_air)ρD∂Y/∂x on the energy; RKL coefficient max(κ/(ρc_v), D). D and h_Cu−h_air are table fields (registry `diff_cuair_model`). |
| Src/Thermal_Conduction/tc_rhs.c | pluto/lip/tc_rhs.c | The divergence of the parabolic flux is applied to the tracer ρY as well as the energy (loop over {ENG, TRC}); the arithmetic per variable is the upstream one. |
| Src/rkl.c | pluto/lip/rkl.c | One added entry: TRC in the list of variables advanced by the RKL super-time-stepping, so the tracer diffusion is integrated with the same stable stages as conduction. |
| (tc_flux.c, v1x4) | | With INTERNAL_BOUNDARY: conduction and Cu diffusion fluxes are zero on faces touching a wall cell (adiabatic, Cu-tight walls; `lip_wall_face`). |
| Src/States/plm_states.c | pluto/lip/plm_states.c | v1x4 (internal boundaries only): after reconstruction, the state on the solid side of every fluid/solid face is set to the exact mirror of the fluid-side state (normal velocity reversed), so the Riemann flux carries no mass, tracer or energy through a wall of any thickness. Without INTERNAL_BOUNDARY the file is the upstream one. |
| Src/fluid_interface_boundary.c | pluto/lip/fluid_interface_boundary.c | v1x4: the mirror fill stops at the first fluid cell (upstream overwrote fluid cells behind walls thinner than NGHOST); the solid-left branch uses MAX(send,0) as intended (upstream MAX(sbeg,0)); the flag buffer is filled over the range the fill loops read. |
| Src/Time_Stepping/update_stage.c | pluto/lip/update_stage.c | E1 (PREREG 2026-12-23): two added calls after the Riemann solver, both without effect unless `lip_tables/e1.txt` exists. `lip_e1_flux_hydro` records what the used fluxes carry through the outer faces and through faces of solid cells. `lip_e1_wall_speed` drops the face shared with a solid ghost cell from the CFL condition, as `InternalBoundaryReset` does for solid cells of the own rank. |
| (tc_rhs.c, tc_flux.c, rkl.c, E1) | | Record of the conductive and diffusive fluxes through the same faces, with the weights of the RKL recurrence. No change of the update. |
| (internal_energy.c, E1) | | Counts temperature inversions that left the EOS table. The returned values are unchanged. |
| (fluid_interface_boundary.c, E1) | | With `lip_tables/e1.txt` only: one mirror layer on each side of a wall, also for the cells next to a rank boundary. The older fill gives two ranks different slopes in a shared cell when a wall is one cell away from the rank boundary, so mass and energy are not conserved there. That fill is kept with E1 off (bitwise the same results as before). |

Riemann solvers, the Runge-Kutta scheme, geometry and MPI exchange are unmodified: update_stage.c is a copy with the two calls above. The two v1x4 reconstruction-side changes and the E1 mirror act only at internal-boundary faces.
