# Briefing for independent analysis (2026-12-03): laser-ablation Cu plume, reproduction of Chen et al., Laser Photonics Rev. 2025, 19, 2400388, Fig. S4

You are asked for an independent expert analysis. All the information you need is below; you cannot run code or open files. Please be quantitative where you can, and say clearly what you are unsure of.

## 1. Target and data
- **Experiment:** Cu target in air at 1 atm, 293 K. Nd ns laser, 1064 nm, E = 0.4 mJ ("high fluence"), FWHM 60 ns, Gaussian, peak at 54.7 ns on the solver clock, spot diameter D_beam 22 µm.
- **Fig. S4:** time-resolved side-view images of the plume emission in band b (510 ± 12 nm, mostly Cu I lines plus continuum), gated frames from 0 to 740 ns.
  - Image metrics: L (total brightness), σx (horizontal RMS width), σz (vertical RMS width about the centroid), centroid height, and σz/σx.
  - Experimental values for 80–300 ns: σz 144–153 µm, roughly flat; σx 131 → 141 µm; σz/σx 1.05–1.13. The bright core is detached from the face: it sits roughly 100–200 µm high, with a dark gap near the surface.
  - Late time: σx 110 µm at 730 ns; L(730)/L(300) = 0.107.
- **Fig. 3d:** shock-front position on the axis against time, to 800 ns (21 points).
- **Fig. 4e1** (shadowgraphy of molten Cu spatter): the spatter top is at about 5–7 µm until 90 ns, 22 µm at 130 ns, 52 µm at 180 ns, 82 µm at 300 ns, 110 µm at 440 ns and 160 µm from 480 ns on. It rises at about 344 m/s.
- **Clock:** a single offset Δ = 28 ns maps the solver clock to the experiment and plume clock, fixed from the Fig. 3d shock. The paper's author confirmed one clock.
- **Author's statements:** the S4 frames before 80 ns may be unstable. The research target is the plume's wall-hugging shape and its height. The 150 ns+ morphology is considered good.

## 2. Model (no free parameters are tuned; every mechanism is pre-registered with an adoption rule before results)
- **Hydro:** PLUTO, 2D axisymmetric, LTE, tabulated Cu–air EOS and opacities (ionisation ladder to Cu IX, T up to 3e5 K), HLLC, thermal conduction.
- **Laser:** absorbed by inverse bremsstrahlung plus photo-ionisation along each column (alpha1064 table). The rest reaches the target model.
- **Target coupling:**
  - A 1D thermal target model with phase change, coupled by Picard iteration to the gas.
  - Evaporation is a Knight Knudsen layer with gas back pressure; recondensation is Hertz–Knudsen.
  - The source enters as a boundary mass and energy source on the face cells.
- **Droplets (v1r):** melt-depth-sized droplets (radius about 4 µm) are launched at the measured spatter speed. They evaporate by gas heat transfer, are drag-free, and carry a mass of order 1e-12 kg.
- **Radiation loss:** optically thin NEC with a limiter.
- **Grids:**
  - G0w: Δz 0.25 µm in the first 20 µm, Δr 2.5 µm up to 150 µm, domain 1.2 × 1.5 mm.
  - G0wr: as G0w with Δr 0.5 µm up to 30 µm.
  - The base model is converged on both grids: shock −3%, shape ≤ 10%.
- **Synthetic imaging (forward model):**
  - LTE emission in band b (Cu I/II, N, O, Ar lines plus Kramers continuum over all charges) with self-absorption along the line of sight. Abel-projected side view.
  - Defocus blur from the S4 calibration (500 µm), knife-edge occlusion, camera gain set at 150 ns.
  - Rim shield: the crater and crown occlude the line of sight. It is adopted.
  - The face row is uncertain by about ±80 µm in absolute height, so σz and σz/σx are the robust metrics.
- **Adoption rule (current):**
  - Primary window 80–300 ns: σz and σz/σx closer to the experiment, on average and in at least 2/3 of the frames.
  - No spoiling: σx at ≥ 150 ns within ±10% of the reference run, L730/L300 not worse by more than 0.05, and shock log-RMSE ≤ 0.10 against Fig. 3d.

## 3. What happened since the last review (2026-12-02), in order
1. **Light and source audit (T057, post-processing):**
   - Post-pulse evaporation is 4.3% of the gross evaporated mass, so the "hot foot" is negligible.
   - The near-face layer (z < 10 µm, T 37–108 kK) loses only 1–5% of its deposited laser power by thin NEC. Its blackbody bound is 4–24×, so the layer is emission-limited, not trapped. Line emission of Cu III+ is missing from the model (no line data).
   - Band b at 80–150 ns is 57% Cu II, 15–26% Cu I and 10–22% continuum; at 730 ns it is 90% Cu I.
2. **Radiation upper bound (T059 UB-a):** each Cu-rich column radiates at the blackbody limit 2σ(T⁴ − T_amb⁴) when that exceeds the thin loss.
   - Primary window: |Δσz| 52.6 → 44.8 µm (−15%), |Δ(σz/σx)| 0.396 → 0.384 (−3%). The pre-declared viability bar was −25%; missed.
   - σx +15% at 150 ns; L730/L300 0.208 → 0.260; shock log-RMSE 0.171. All three no-spoil checks fail.
   - Band-b brightness falls 20–160×, and the plume fades quickly after 150 ns.
   - UB-b (half the extra loss deposited into the dense cold layer below) has finished solving; its images are pending.
   - **Reading so far:** radiation is not the main lever.
3. **Wall conservation defect found and fixed:**
   - The earlier wall implementation (v1x–v1x3: solid cells reset to mirror states once per step) lost 24–43% of the evaporated Cu by 45 ns. So all earlier wall results (crown, crater, growing crater T058) were biased.
   - **v1x4 (conservative walls):**
     - PLUTO internal-boundary cells with exact mirrored face states after reconstruction (any wall thickness);
     - adiabatic, Cu-tight walls for conduction and diffusion;
     - gas swept by a growing wall is handed to the fluid cell above;
     - the growing ring is at least one cell wide.
   - Cu closure: −0.03% in smoke and −0.07% at 800 ns in production. An independent code review found no blocking defect.
4. **Growing crater with conservative walls (T060 xg4, G0wr):**
   - The crater depth D(t) and radius R(t) follow the 1D target model's melt history, with no free parameter. The walls are a ring R ≤ r < R + max(D, Δr), z < D(t), on a flat face; there is no crown.

| metric (80–300 ns unless stated) | experiment | T055 no walls | T058a growing crater, leaky walls | **T060 growing crater, conservative** |
|---|---|---|---|---|
| σz at 80 / 150 / 200 / 300 ns (µm) | 148 / 144 / 148 / 151 | 86 / 87 / 97 / 109 | 92 / 97 / 109 / 122 | **94 / 105 / 114 / 128** |
| σz/σx at 80 / 150 / 200 / 300 ns | 1.13 / 1.09 / 1.05 / 1.07 | 0.59 / 0.62 / 0.70 / 0.79 | 0.63 / 0.69 / 0.79 / 0.88 | **0.65 / 0.76 / 0.81 / 0.91** |
| σx at 150 / 300 ns (µm) | 132 / 141 | 141 / 137 | 140 / 138 | **138 / 140** |
| mean \|Δσz\| (µm) | — | 52.6 | 41.2 | **35.8** |
| mean \|Δ(σz/σx)\| | — | 0.396 | 0.316 | **0.281** |
| frames closer than T055 (σz, σz/σx) | — | — | 8/8, 8/8 | **8/8, 8/8** |
| L730/L300 | 0.107 | 0.208 | 0.144 | **0.160** |
| shock log-RMSE (limit 0.10) | — | 0.092 | 0.077 | **0.082** |
| emission z10/z50/z90 at plume 80 ns (µm, unblurred) | — | 19/65/138 | — | **16/100/162** |
| same at 150 ns | — | 25/87/143 | — | **27/119/206** |
| same at 170 ns | — | 31/93/168 | — | **28/119/233** |

   - **It passes every pre-declared criterion.** Adoption is conditional on the radial-convergence member (G0wrr), which runs now.
   - Earlier static-crater result (leaky walls, T056b): |Δσz| 38.1, σx up to +10%, shock 0.105. The conservative static crater and the static crown are running or imaging now.
   - **Also running:** growing crater + crown removed at breakup, and growing crater + measured laser waveform.
5. **Remaining gap:**
   - The model σz is still 20–54 µm short (94–128 µm against 144–153 µm). σz/σx is 0.65–0.91 against 1.05–1.13.
   - The experimental σz is flat at 144–153 µm from 80 to 300 ns while the model's grows from 94 to 128 µm.
   - In the experiment the bright core is detached (dark gap near the face); in the model the light still starts at the face (z10 ≈ 16–28 µm).
   - Late decay: 0.160 against 0.107.

## 4. Questions for you (independent analysis)
1. Given these results, what is the most likely physical cause of the remaining σz / aspect gap and the missing near-face dark gap? Rank the candidates with order-of-magnitude reasoning. Examples, not limits:
   - 3D or turbulent mixing;
   - real melt-rim and crown geometry beyond a growing crater (the crown/spatter is measured in Fig. 4e1);
   - missing Cu III+ line emission;
   - laser absorption-front physics;
   - the imaging forward model (defocus, specular reflection of the plume in the molten Cu surface, gate width);
   - target-model melt depth and radius.
2. Is the growing crater adoption, if the G0wrr member agrees, physically defensible? What would you check before trusting it?
3. Propose the next 2–4 tests, ranked. Each should be falsifiable, pre-registrable and of known cost, with its expected signature. Say which existing runs they build on. The workstation has 64 cores; a G0wr run takes 6–8 h at 16 ranks plus about 2 h of imaging.
4. Any methodology risks you see in the adoption rule or in the way the results were obtained.
Please answer in Chinese, about 1–2 pages, quantitative where possible.
