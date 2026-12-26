# Briefing for independent analysis (2026-12-02): laser-ablation Cu plume, reproduction of Chen et al., Laser Photonics Rev. 2025, 19, 2400388, Fig. S4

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

## 3. Current best model (T048 = T055 on the finer grid) against experiment

| metric | experiment | model |
|---|---|---|
| σz, 80–300 ns | 144–153 µm (flat) | 86–109 µm (rising slowly) |
| mean \|Δσz\|, 80–300 ns | — | 52 µm |
| σz/σx, 80–300 ns | 1.05–1.13 | 0.6–0.8 (wall-hugging) |
| mean \|Δ(σz/σx)\| | — | 0.40 |
| σx, 150 / 300 / 730 ns | 132 / 141 / 110 µm | 141–146 / 137–143 / 124–129 µm |
| L730/L300 | 0.107 | 0.21–0.26 (late decay too slow) |
| shock log-RMSE | — | 0.083–0.092 (good) |
| early brightness (pre-80 ns, de-weighted) | — | L/L300 2.5–2.9× the experiment at 30 ns even with the rim shield |

In the model images, emission is concentrated in a dense, hot layer within about 10–50 µm of the face. In the experiment the bright core floats 100–200 µm above the face.

## 4. Mechanisms tested and their verdicts
1. **Spatter lifting the plume** (supervisor's first hypothesis, early times): excluded.
   - Melt mass is about 12 ng; its kinetic energy is under 3% of the gas energy; it moves at 344 m/s against km/s gas.
   - Opaque occlusion below the spatter top changes nothing before 80 ns.
2. **Near-wall grid refinement:** at most a 20% effect; adopted (G0w).
3. **Rim shield (crater plus crown line-of-sight occlusion):** adopted. It reduces the early brightness excess from 4.6× to 2.5–2.9× at 30 ns.
4. **Detached absorption front (laser-supported absorption wave):** impossible in LTE.
   - The laser is absorbed within 0.5–1.5 µm of the face.
   - The upper plume has α1064 of 0.3–20 /m, against the 5e3–3e4 /m it would need.
5. **Emitter budget:** the early upper plume emission is continuum-dominated.
6. **Ionisation lag (charge-capped tables, Lotz criterion, t_dyn 10/30/100 ns):** excluded. Images change by at most 13% and σz by at most 2 µm.
7. **Time-base offset between S4 and Fig. 3d:** inconclusive, dominated by the face-row uncertainty.
8. **Two-temperature avalanche breakdown (v1m), droplet energy bound (v1j/v1n), vapour momentum (v1p):** earlier variants. None fixed the height.
9. **Crater + crown as rigid reflecting walls (v1x)**:
   - Geometry: crater depth = model melt depth (4.8 µm), crater radius = melt radius (9.6 µm), crown height = the measured spatter-top curve, wall thickness = depth.

   | run | mean \|Δσz\| (µm) | mean \|Δ(σz/σx)\| | shock log-RMSE | verdict |
   |---|---|---|---|---|
   | T048 base (G0w) | 52 | 0.42 | 0.083 | reference |
   | T052 narrow crown, G0w | 31 | 0.27 | 0.136 | 8/8 frames closer; fails only the shock (front about 11% too far) |
   | T052b, same with a measured waveform | 34 (ref 47) | 0.32 (ref 0.38) | 0.270 | fails late σx (+17%) and the shock |
   | T053 narrow crown, G0wr (ref T055) | 19 | 0.25 | 0.265 | 8/8 closer; fails σx at 300/500 ns (+16/+11%) and the shock |
   | T053 wide crown (R = 60 µm) | 50 | 0.42 | 0.082 | no effect |

   - The wall result is not converged on G0w: it grows stronger with radial resolution.
   - Frames: with the narrow crown the bright core visibly lifts off the face at 150–300 ns, closer to the experiment.
   - After about 500 ns, σz overshoots the experiment.
10. **Crown sheet physics** (the analysis behind T056):
    - Spreading the melt volume (1.4e-15 m³) as a sheet over the measured spatter height gives a thickness of 3–4.6 µm up to 90 ns, 1 µm at 130 ns and 0.3 µm at 300 ns.
    - The capillary breakup time sqrt(ρδ³/σ) falls below the sheet age at about 122 ns (plume clock). After that the crown is a droplet cloud.
    - Droplet drag is negligible: the droplets' projected area is 0.3–12% of the plume cross-section.
11. **T056, on G0wr, reference T055:** see section 5.

## 5. T056 results
- **T056b, crater only:** crater depth 4.8 µm, radius 9.6 µm, at full depth from t = 0; no crown.

  | metric | T056b | T055 (no walls) | experiment |
  |---|---|---|---|
  | mean \|Δσz\|, 80–300 ns | 38 µm | 53 µm | — |
  | mean \|Δ(σz/σx)\| | 0.32 | 0.40 | — |
  | frames closer (σz and σz/σx) | 8/8 | — | — |
  | σz at 80 / 150 / 300 ns | 96 / 104 / 124 µm | 86 / 87 / 109 µm | 148 / 144 / 151 µm |
  | σx change against T055 | +3 to +9% (pass) | — | — |
  | L730/L300 | +0.002 against T055 (pass) | — | — |
  | shock log-RMSE | 0.105 (fails the 0.10 limit by 0.005) | 0.092 | — |
  | R(800 ns) | 786 µm | 714 µm | — |
  | emission z90 at 80 / 110 / 150 / 170 ns | 166 / 184 / 219 / 237 µm | 138 / 133 / 143 / 168 µm | — |

- **T056a, crown removed at the capillary breakup time** (122 ns plume clock; crater kept):
  - Shock (log-RMSE 0.265, R(800 ns) 925 µm) and emission z90 (213 / 254 / 292 / 312 µm at 80–170 ns) are identical to the permanent crown (T053) to within 1 µm.
  - So the lift and the shock acceleration are fixed before about 120 ns, while the crown is only 5–7 µm high (a 10–12 µm wall including the crater).
  - The late crown is irrelevant. Images are pending but are expected to equal T053.
- **Implication so far:**
  - The early wall height trades plume lift against shock acceleration.
  - The crater alone gives about 60–70% of the lift for a fraction of the shock change.
  - A full-depth crater at t = 0 is an upper bound; the real crater forms during the pulse.

## 6. Long-time shock (side request; done)
- Peak shock speed about 5 km/s.
- M = 1.1 at about 3 µs (R ≈ 1.7 mm).
- Δp/p0 = 1% at about 27 µs (10 mm). This last time is resolution-limited.
- The front positions match Fig. 3d to 1 µs.

## 7. Resources and constraints
- **Workstation:** 76 cores. A G0wr run to 800 ns takes about 8 h at 16 ranks; its imaging takes about 6–8 h per run. Several runs can go in parallel.
- **Cloud:** 4 cores, for smoke tests only.
- **Rules:**
  - No tuning to the result and no cosmetic image processing.
  - Every new mechanism is pre-registered with a quantitative adoption rule before its first result.
  - Parameters must come from the literature or the registry.

## 8. What we ask from you
Independently:
1. **Diagnose.** Which physics or modelling gaps most plausibly explain the remaining discrepancies? These are:
   - the plume height and wall-hugging deficit in 80–300 ns;
   - the late brightness decay that is too slow (L730/L300 0.21–0.26 against 0.11);
   - the early brightness excess;
   - and, for wall models, the shock that becomes too fast.

   Rank the candidates and give order-of-magnitude arguments.
2. **Plan.** Give a prioritised follow-up path of concrete, falsifiable tests (each should be a single run or a small set). For each test give:
   - what is changed;
   - the expected signature if the hypothesis is right;
   - the cost in workstation runs;
   - a pre-registrable adoption criterion.

   Prefer physics with literature-fixed parameters. Point out anything in our methodology you think is wrong or risky, including the imaging forward model and the metric choice.
3. **Assess T056.** Interpret the T056 result and say what it implies.
