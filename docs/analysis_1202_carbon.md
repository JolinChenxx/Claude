# Independent analysis: gemini-4-carbon (thought_level high), desk PC t3 thread "Cu羽流独立分析-carbon-high", 2026-12-01 22:23 (UTC+8)
Summary of the reply (full text in the t3 thread).

## A. Diagnosis (ranked)
1. **Missing 2D melt-piston dynamics.**
   - (a) A static wall at t = 0 against dynamic crater excavation: τ_exc ~ R_m/u_m ≈ 28 ns after melting starts. The leading shock should launch from a nearly flat surface, with only the trailing vapour collimated.
   - (b) The 1D "hot foot": the superheated melt (about 25–30 µJ) stays at the face and keeps evaporating after the pulse, because its conductive cooling takes h²/α ≈ 580 ns. That pins a warm Cu I layer at 10–50 µm. In reality the melt is expelled radially, which quenches the source.
2. **Forward-imaging clipping at z = 0, plus a missing grazing Cu reflection.** A half-Gaussian cut gives σz/σx = 0.603, against T055's 0.608. [Checked by Claude: occlusion is in object space before the blur; the frame edge about 140 µm below the face clips the blur equally in experiment and model. Not a procedural error.]
3. **2D axisymmetric inviscid flow and an atomic-only EOS.** Missing 3D RT/KH mixing (τ_RT ≈ 15–30 ns), physical viscosity (δν ≈ 0.5–1 µm, which also explains why the walls do not converge with the grid) and CuO formation. These give the slow late decay and the wide late σx.
4. **The ad-hoc NEC limiter** and pre-80 ns optical/detector effects (VUV mean free path 1–30 µm; schlieren; gate).

## B. Plan
1. Optical-train order and a Cu reflection audit (Johnson & Christy n + ik = 1.12 + 2.60i at 510 nm). Imaging only.
2. Dynamic paraboloidal crater: (2a) crater only; (2b) plus radial melt-enthalpy advection, ḣ = −2 u_m h_m/R_m with u_m from the recoil pressure. Adds a detachment check: an interior on-axis peak above 70 µm.
3. Navier–Stokes viscosity and diffusion (Chapman–Enskog / Braginskii), with a finer-grid convergence check.
4. Late time: (4a) CuO equilibrium in the imaging; (4b) a 3D quadrant from 100 ns.
5. Multigroup FLD radiation.

## C. T056
- Lock-in happens before about 120 ns; the late crown is passive.
- Raising the cavity aspect ratio H/R from 0.5 to about 1.15 crosses from a dish to a confining nozzle.
- A dynamic crater will "almost certainly" bring the shock below 0.10, but the 1D hot foot must be removed to detach the core.

## D. Risks
- σz is blind to detachment: add skewness or inter-decile ratios.
- Unconverged corner vorticity at inviscid sharp walls.
- The hard 0.10 shock cliff with a fixed Δ.
- Gain and threshold interplay in σx at 730 ns.
- Testing single mechanisms one at a time can reject coupled physics.
