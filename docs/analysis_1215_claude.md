# Panel 1215: Claude's independent view (written before reading the other two panellists)

## 1. Physics: what drives the spatter, and the minimal model

**Driver.** The plume's pressure on the melt pool: recoil plus the confined plume. Pressure is uneven across the pool, so the melt flows outward. At the solid edge of the pool (R_melt ≈ 9.6 µm in it15) the flow turns upward into a crown, the paper's "milk crown". The crown sheet thins, breaks by capillary instability, and then flies as a cloud of droplets (the "mushroom cloud").

**Order-of-magnitude checks (repo numbers):**
- **Speed scale (Bernoulli):** v ≈ sqrt(2Δp/ρ_l), with ρ_l 8000 kg/m³ (data/params/registry.yaml:56).
  - 100 MPa gives 158 m/s; 300 MPa gives 274 m/s; 338 MPa (the PE block) gives 291 m/s.
  - The measured rim speed is 344 m/s at high fluence and 190 m/s at low fluence, the same order.
  - So a pressure-driven melt-flow model with it15's p_wall(r,t) should give the right speed without any free parameter. That is a real prediction test.
- **Timing:** 98.5% of ∫p_wall² dt comes after 30 ns (results/T081/pwall_defect_split.md). The pressure that pushes the melt is the sustained plume pressure, not the early ablation spike. This is consistent with the crown staying at 5–7 µm until about 90 ns and then rising.
- **Liquid budget:**
  - The it15 pool holds about 13 ng: π R² D = π (9.57 µm)² × 5.82 µm × 8000 kg/m³.
  - The current droplet scalar is 5.4 ng and the vapour 1.7 ng.
  - A VOF model gives the ejected fraction directly, and it replaces the assumed removal efficiency (2000 µm³/mJ, taken from a 532 nm / 6 ns experiment).
- **Dimensionless numbers** (μ_l ≈ 4 mPa·s, L = 5 µm, v = 300 m/s):
  - Re ≈ 3000 and We ≈ 2800: an inertial splash regime;
  - capillary breakup is expected, as the earlier 110–130 ns estimate said.
- **Marangoni stress** (|dσ/dT| ≈ 0.2 mN/m/K, ΔT ~ 2000 K over 10 µm) is about 0.04 MPa, negligible against the 10–300 MPa pressure. Leave it out.

**Minimal model with no tuning:**
- axisymmetric two-phase incompressible VOF (liquid Cu plus a light gas) with surface tension;
- the plume pressure applied at the interface as a surface force:
  - at first, the it15 face p_wall(r,t);
  - better, the PLUTO pressure field sampled at the interface position, so the crown feels the plume as it rises;
- the initial pool from the it15 melt geometry: per-ring melt depth, or the growing D(t), R(t) as a moving solid boundary;
- the solid as a no-slip wall;
- temperature as an advected field initialised from the target model, with evaporative cooling of the sheet as an option.

**Predicted and compared, not fitted:**
- the crown/spatter-top height h(t), against Fig. 4e1 (344 m/s, plateau about 160 µm after 480 ns);
- the breakup time;
- the ejected mass, against the current 5.4 ng assumption and a future crater measurement;
- the droplet size distribution.

## 2. Solver route (ranked for Wednesday 14:00 and this machine)

| # | Route | Fidelity | Setup risk | Run time | What it shows by Wednesday | What it cannot do |
|---|---|---|---|---|---|---|
| 1 | **Basilisk axisymmetric VOF** (two-phase, tension, adaptive mesh; the standard tool for crown splashes) | High: interface, breakup, droplets | Medium: needs Linux (WSL or the cloud container) and a download (user approval); recoil-force code is about 150 lines | Minutes to hours (adaptive to about 0.05 µm; capillary dt ≈ 0.5 ns, CFL dt ≈ 0.1 ns) | Crown morphology, u, p, T, VOF at 50–800 ns; h(t) vs measured | No compressibility or phase change in the liquid; axisymmetric (no 3D fingering) |
| 2 | ANSYS Fluent VOF (if licensed: no download) | High | Medium–high: driving it from journals and UDFs | Hours | Same as #1 | Licensing unknown; hard to script reproducibly |
| 3 | Reduced-order crown model in Python: radial thin-film melt flow driven by p_wall(r,t), rim deflected at R_melt into a ballistic sheet, Taylor–Culick rim, Rayleigh–Plateau breakup into Lagrangian droplets | Medium: no breakup detail | Low: no install; can be written and tested in the cloud today | Seconds | A crown profile h(r,t), a sheet/droplet cloud, h(t) vs measured | Not "CFD-looking"; morphology is idealised |
| 4 | OpenFOAM compressibleInterFoam | High | High (WSL/Docker, downloads, slow to set up) | Hours | — | Not by Wednesday |
| 5 | Extending PLUTO to a liquid phase | — | Very high | — | — | Not by Wednesday |

**Recommendation:**
- Run #1 as the main route.
- Run #3 in parallel as the fallback and as a cross-check. It is cheap, and it shares the same input and output pipeline.
- Use Fluent only if it turns out to be licensed and the user does not approve the download.

## 3. Coupling with the plasma (ranked)

| # | Mechanism | Direction | Can it change the near-wall plume shape? | When |
|---|---|---|---|---|
| 1 | Plume pressure → melt flow → crown | plasma → spatter | — (one-way) | **By Wednesday** |
| 2 | Crown as a **moving, finite-momentum (porous / immersed) boundary** in PLUTO: the computed crown surface replaces the earlier rigid, permanent wall at the measured h(t) | spatter → plasma | **Yes.** The rigid crown already moved the early wall-hugging plume the right way, but over-collimated (T052/T053). A computed crown that is thin, short-lived and partly breaks up is the physical version of that test, and the most promising route to the supervisor's point 2 | After Wednesday (PREREG) |
| 3 | Synthetic-camera shading of the liquid and droplets, plus Planck emission and Mie scattering from hot droplets (Cu near T_b, about 2800 K) | spatter → images | Changes the image bottom and brightness at 150–500 ns (the earlier opaque-below-h test: centroid +5–42 µm, L −11–49%, PREREG_v0.md:324) | Shading partly by Wednesday, as an illustrative overlay; full version after |
| 4 | Droplets as Lagrangian parcels with momentum and energy exchange | two-way | Momentum: small (projected area 1e-10 to 4e-9 m² vs 3e-8 m² of plume; re-checked with VOF droplet sizes). Energy/mass: evaporation already in v1r | After, as a check |
| 5 | Ejected-mass feedback to the vapour source: the VOF ejected mass replaces DROP_M | spatter → plasma | Indirect | After |

**Drag check:** 5.4 ng of 5.5 µm drops is about 970 drops, with a total projected area of about 9e-8 m² (π a² per drop). That is comparable to the plume cross-section, not negligible as the earlier estimate said. The earlier estimate used a different size range. The VOF size distribution decides this; flag it for review.

## 4. Wednesday deliverable, with honest labels

**Images:**
1. **Spatter morphology** (VOF interface, r–z, mirrored, at the S4 times; a revolved 3D rendering of the crown), plus **h(t) vs Fig. 4e1**.
   - Label: *one-way prediction from the it15 plume pressure; no fitting*.
2. **Spatter fields** (|u|, p, T, liquid fraction, and the droplet size histogram).
3. **Combined spatter + plume:**
   - (a) it15 PLUTO fields (T, n_e or ρ, Cu fraction) with the spatter interface overlaid at the same physical time;
   - (b) the it15 synthetic band-b frames with the spatter silhouette and shading, next to the S4 frames;
   - (c) a composite in the style of paper Fig. 4.
   - Label: *one-way: the plume is not yet changed by the spatter*.

**Timeline (Beijing time):**

| When | Work |
|---|---|
| Mon 23:00–Tue 02:00 | Panel; inventory; user approval for the Basilisk download |
| Tue 02:00–10:00 (cloud) | Write the Basilisk case and the reduced-order model; test on a coarse grid in the cloud container; write the PREREG entry for the spatter model; astra reviews the case |
| Tue (workstation) | Extract the it15 p_wall(r,t), PLUTO p(r,z,t) snapshots, melt history and target T |
| Tue 10:00–20:00 | Production VOF runs on the workstation (WSL or native MinGW build of qcc; Basilisk compiles to C): 2–3 resolution levels + the reduced-order run |
| Tue 20:00–Wed 08:00 | Rendering scripts; combined images; frames first |
| Wed 08:00–12:00 | Checks and a short report |
| Wed 14:00 | Deliver |

**Fallback:** if Basilisk cannot be built by Tuesday noon, deliver the reduced-order crown + droplet model (#3) for all three image types, labelled as reduced-order.

## 5. After Wednesday (1–3 weeks)

1. A PREREG for the coupled model, M-spatter v1:
   - the VOF crown exported as a time-dependent immersed boundary with finite momentum exchange (porosity from the VOF liquid fraction), not a rigid wall;
   - droplets from the VOF breakup as parcels.
   Adoption rule: the existing primary-window rule (σz and σz/σx closer in ≥ 2/3 of the 80–300 ns frames) plus no spoiling (shock ≤ 0.10, L730/L300 not worse by more than 0.05), plus h(t) within ±25% of Fig. 4e1 as an independent check.
2. Two-way Picard: the plume pressure changes as the crown confines it, which changes the crown. It is cheap in Basilisk.
3. Low fluence (0.32 mJ) as a blind test: 190 m/s.
4. Fix the 1213-A items (zeros_fallback, PE burst first-cell dependence) before any adoption.

**Main risks:**
- the PE burst's numerical component also feeds p_wall;
- axisymmetry exaggerates the coherence of the crown;
- the drag and shading may matter more than the November estimate said.

## Bottom line

Spatter can be simulated directly, and the physics is favourable: the it15 plume pressure gives the right melt speed scale, about 300 m/s against the measured 344 m/s, with no free parameter. That turns the measured spatter-top curve into an independent prediction test. For Wednesday the honest deliverable is one-way:
- a VOF crown and droplet simulation driven by the it15 plume pressure (Basilisk, with a reduced-order fallback);
- its fields;
- overlays on the it15 plume fields and synthetic images.

The supervisor's point 2, a better near-wall plume shape, needs the two-way step: the computed crown as a finite-momentum moving boundary, plus droplet shading and emission. That comes after a PREREG, in 1–2 weeks.
