# Panel 1215 brief: simulate the spatter and couple it to the plasma plume

Independent expert review for a three-way blind panel. The other panel members answer the same brief separately; do not coordinate. Read-only: do not push anything. Clone https://github.com/JolinChenxx/Claude, branch ws at commit 72107e75.

## Context

**The project.** Simulation reproduction of Fig. S4 in the supplementary material of Chen et al., Laser Photonics Rev. 2025, 19, 2400388. The figure shows band-filtered, gated (10 ns) plume-emission images of Cu at 80–730 ns after single-pulse ns-laser ablation:
- 1064 nm, 60 ns FWHM;
- 0.4 mJ, 1/e² diameter 22 µm;
- 1 atm air.

**The model.** PLUTO 2D axisymmetric LTE hydro (Cu–air), coupled by Picard iteration to a 1D-per-ring enthalpy target model, plus a synthetic camera:
- Knight back-pressure evaporation;
- phase explosion closure P2-PE v2, with a block at p_sat(0.999 Tc) = 338 MPa;
- a growing crater D(t), R(t) taken from the target melt history.

**Reference run: T078 r3 it15.**
- Light-trend log-RMSE 0.25 at 80–250 ns.
- Shock log-RMSE 0.096.
- The late decay is too slow: L730/L300 0.20 vs 0.11.
- σ_z is short early: 93 vs 148 µm at 80 ns.
- See results/FINAL/it15_closure_report.md (Chinese) and results/T078/scorecard_it15.md.

**How spatter/droplets are handled today: no hydrodynamics.**
- The droplet mass is DROP_M = removal (an assumed 2000 µm³/mJ) − vapour, about 5.4 ng.
- Droplet radius = 0.5 · rp_drop_over_jet · melt depth, about 5.5 µm.
- Parcels are launched from 84.7 ns at the measured spatter-top speed of 344 m/s.
- They evaporate by gas heat transfer (pluto/lip/lip_physics.c: lip_drop_*; lip_glue.c; docs/PREREG_v0.md v1q/v1r sections).
- The droplets enter the gas only as a mass and energy source. There is no momentum exchange, no liquid volume and no shading.
- it15 melt geometry: R_melt 9.57 µm, mean melt depth 5.82 µm (results/T086/terminal_scalars.csv).

**Measured spatter, independent of S4** (pump-probe shadowgraphy, paper Fig. 3, Fig. 4e1, Figs. S10/S11; data/exp/paper/droplets_notes.md, spatter_top_fig4e1.csv, droplets_fig4e1.png, droplets_figS12b.png, droplets_figS14.png, np_size_notes.md):
- The spatter-top height h(t) is 5–7 µm until 90 ns, 22 µm at 130 ns, 82 µm at 300 ns, and 160 µm from about 480 ns (plateau).
- Rise speed 344 m/s at high fluence, 190 m/s at low fluence.
- The authors describe a "milk crown" pushed up by recoil pressure, then a "mushroom cloud".
- The bright plume centre coincides with the spatter top at 150–450 ns.

**Earlier tests (docs/DECISIONS.md 2026-11-30 to 12-02; PREREG_v0.md "Crater + crown collimation", "Crown breakup", "Growing crater"):**
- A rigid, fully reflecting crown wall at the measured h(t) moves the early wall-hugging plume toward the experiment, but it over-collimates: the shock is too fast and the late plume too tall.
- The effect is set before about 120 ns, while the crown is only 5–7 µm high.
- A capillary estimate says the sheet breaks into droplets by about 110–130 ns, at h ≈ 15–20 µm.
- The estimated drag of the droplet cloud is negligible: projected area 1e-10 to 4e-9 m², against about 3e-8 m² of plume cross-section.
- The growing crater alone gives 60–70% of the crown's lift.

## The supervisor's new direction (2026-12-14)

1. The plume brightness trend is already very good. The main gap is that spatter must be part of the model, with the spatter–plasma coupling handled properly. Ideally, simulate the spatter morphology and physical fields directly, and combine the spatter with the plasma plume.
2. Once the spatter is computed, use it to improve the plasma's near-wall (wall-hugging) shape, so that the plume brightness, height and size match the paper better.

**Hard deadline:** by **Wednesday 2026-12-16, 14:00 Beijing** (about 38 h from now), the student needs:
- (a) spatter morphology images;
- (b) spatter physical-field images (e.g. T, velocity, pressure, liquid fraction);
- (c) images that combine the spatter with the plasma plume.

**Compute:**
- Windows workstation, 76 cores and 256 GB.
- PLUTO is built with the MinGW 5.1 + MS-MPI bundled with ANSYS, so an ANSYS installation exists; whether Fluent is licensed is unknown.
- Conda Python is available.
- WSL, OpenFOAM and Basilisk availability is unknown.
- Any new download or install needs the user's approval.
- Group rules:
  - no tuning to the experimental comparison data (S4 and the spatter-top curve are validation targets, not fitting targets);
  - pre-register (docs/PREREG_v0.md) before any new mechanism.

## Questions (answer each concretely)

1. **Physics.** What drives the spatter here, and what is the minimal model that produces its morphology and fields without tuning?
   - Recoil or plume pressure on the melt pool; crown or sheet formation; Rayleigh–Plateau breakup; Marangoni flow.
   - Estimate from repo numbers whether the it15 wall-pressure history (up to and above 338 MPa) and melt geometry can give a 344 m/s rim with no free parameter (e.g. v ~ sqrt(2Δp/ρ_l), impulse per area, liquid mass).
   - Which quantities can be predicted and compared with the measured h(t) as an independent test?
2. **Solver route for the spatter, ranked for this deadline and this machine.** Options include:
   - axisymmetric two-phase VOF / level-set with surface tension and a phase change source: Basilisk, OpenFOAM compressibleInterFoam / interFoam, or ANSYS Fluent VOF;
   - a reduced-order crown/sheet model (Taylor–Culick rim, ballistic sheet driven by the integrated recoil impulse, as in the drop-impact or laser-induced splash literature) plus Lagrangian droplets;
   - SPH;
   - extending PLUTO itself.
   For each give fidelity, setup risk, run time, what it can show by Wednesday, and what it cannot.
3. **Coupling with the plasma, ranked.**
   - One-way: it15 p_wall(r,t) and heat flux → melt.
   - Two-way:
     - the liquid surface or crown as a moving or porous boundary in PLUTO;
     - droplets as Lagrangian parcels with mass, momentum and energy exchange;
     - shading or occlusion in the synthetic camera;
     - droplet thermal emission and scattering in the band-b images.
   - Which of these could actually change the plume's near-wall shape, height and size, given that a rigid crown over-collimated and that the droplet drag estimate is negligible?
   - Check that drag estimate.
4. **The Wednesday deliverable.** What can honestly be produced by 14:00 Wednesday, and which images? Give a concrete hour-by-hour work plan with a fallback if the first solver route fails. Mark clearly which images are a prediction, which use measured inputs, and which are illustrative.
5. **The plan after Wednesday** (1–3 weeks): the full two-way coupled model and its validation against the spatter-top curve and the S4 frames, with PREREG adoption criteria, and the risks.

## Output

- A structured answer with sections 1–5.
- A ranked table of solver routes.
- A ranked table of coupling mechanisms.
- A bottom-line paragraph.
- Cite files as path:line, and be quantitative.
