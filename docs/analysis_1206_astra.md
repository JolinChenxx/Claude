# Independent code and derivation audit: astra, 2026-12-06 (transcribed from the review thread, condensed; numbers verbatim)
Audited `ws` at eefa2915. The reviewer read the archived T060 frame arrays and metric CSVs and ran small calculations. No PLUTO run, no pytest.

## A. Findings
1. **Bug: spectral quadrature and filter do not conserve line power** (`forward.py:54, 216, 237`).
   - Each row gets 161 uniform wavelengths, set by its broadest Stark profile. Narrow profiles elsewhere in the row are sampled almost entirely at line centre.
   - Lines are selected by their centre wavelength, but their wings are integrated beyond 498–522 nm.
   - **On the T060 frames themselves:** the unblurred self-absorbed/thin ratio is 1.26, 1.35 and 1.62 at 20, 30 and 50 ns, which is impossible for positive opacity. At 50 ns, 204 bright pixels exceed their thin value.
   - At the 150 ns axial state (n_e = 1.16e24), only 54% of Cu I 521.82 nm lies inside the band.
   - Early L is materially biased; widths need re-imaging.
   - Cost: post-processing, 0.5–1 day.
2. **Physics: lines and continuum do not absorb one another** (`forward.py:195, 205, 240`). Residual lines beyond the 24-line cap are added thin. The fix is joint transfer with κ_c + Σκ_l (Rybicki & Lightman §1.4). For two τ = 1 components: 1.264 B (separate) vs 0.865 B (joint), 46% high locally. Bundle with item 1.
3. **Bug: the target axis gets full transmission and zero back-pressure** (`target/build.py:36, 42, 56`).
   - The target rings at r = 0 and 1.196 µm lie outside the imported G0 feedback grid (which starts at 1.25 µm), so they get the interpolator fill values: τ = 1, p_w = 0. They hold 5.18% of the incident energy.
   - T060 it2 imports **T026 G0 it1** (different walls, grid, tables), so no fixed-point residual exists for T060.
   - Cost: target rebuild + hydro, 6–7 h per iteration.
4. **Bug: evaporated mass takes the cell's radial momentum** (`lip_glue.c:466, 555`).
   - The correct update is u_r' = ρu_r/(ρ + Δρ); the code dilutes only for droplets.
   - `VMOM = 0` in the adopted case (`batch.py:182`): the deliberate axial choice should be stated explicitly in the equations.
   - Cost: hydro member.
5. **Bug: the exported vapour state can bypass the T_s cap** (`target/model.py:243, 267, 295`).
   - A, ṁ, T_v, ρ_v, u_v come from the unconstrained inner iterate; the cap is applied afterwards.
   - The Knight flux at 8020 K vs 7020 K is ×1.78 (sensitivity only; the actual overshoot is not established).
   - Cost: target-only replay, ~1 h.
6. **Bug: trace and atomic limits disagree across tables.**
   - Imaging interpolates log n from a 1e-300 floor at Y = 0 (`forward.py:77, 193`): at Y = 0.0005, 1e-140 instead of ~5e19.
   - Binary D returns 0 at zero Cu (`diffusion.py:122`), although the tracer coefficient is finite.
   - Hydro NEC excludes dissolved levels (`props.py:85`), while imaging still emits and absorbs them.
7. **Bug: the 10 ns gates integrate about 7.5 ns** (`run.py:178, 213`).
   - The span of the surviving snapshots is 7.48–7.52 ns; the first gate covers 29.999–37.5 ns, a midpoint 0.75 ns late.
   - Bias: ~6% on the early rise, 0.3% late.
8. **Physics: the rim mask removes foreground emission** (`run.py:142, 186`).
   - It zeroes the whole ray instead of restarting the transfer at the near rim surface.
   - It uses the final melt radius and mean depth at all times.
   - The mask removes 49% / 33% / 1.3% of radiance at 0 / 30 / 300 ns; σz at 30 ns changes by only 0.05 µm.

## B. Passed
- EOS (Saha spin and translational factors, molecular reduced mass, energy reference);
- line emissivity and λ⁴/(8πc), stimulated emission, Q_rad = 4π·NEC, Kramers–Unsöld as declared;
- laser column closure; Knight back-pressure limits; vapour enthalpy on the same EOS reference;
- Fick flux and enthalpy flux signs; RKL on energy and tracer; wall mirroring and zero parabolic flux;
- half-chords and the formal solution; gate → blur → gain → 8-bit order; shared metrics. Synthetic widths can still respond to gain through the signal-dependent mask.

## C. Plan
1. Pre-register a band-b reprocessing pass of the existing T060/T061 fields. Fix the spectral integration, joint opacity, dissolved levels, trace populations and gate endpoints. Require profile-area convergence, the uniform LTE slab solution, and pixelwise I_sa ≤ I_thin. Run the foreground-rim treatment as a separate geometry comparison.
2. Bundle the source and diffusion fixes into one hydro configuration:
   - axis-symmetric feedback, conservative radial momentum, tracer-limit D, capped T_s;
   - same-configuration Picard convergence on transmission, mass and latent energy;
   - ~13–20 workstation hours for 2–3 G0wr solves.
3. Qualify the conservation and convergence claims:
   - The energy inversion returns status 2 at the upper table edge, which is accepted silently (`lip_tables.c:136`, `internal_energy.c:21`). Report the clipped energy, floor repairs, wall transfers and boundary fluxes.
   - 21,945 primitive-recovery warnings were logged; the Cu residual is −0.066%.
   - T061 refines radially only, at 0.25 µm axial. Axial and late-time convergence remain open.
