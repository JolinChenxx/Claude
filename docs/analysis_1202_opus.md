# Independent analysis (Claude), 2026-12-01 22:30, written before reading the desk-PC analyses

## A. Diagnosis, ranked

### 1. Energy is stuck in a hot, dense near-face layer (the most likely common root of wall-hugging, early brightness excess and part of the slow late decay)
- **Evidence:**
  - The laser is absorbed within 0.5–1.5 µm of the face (T049).
  - Emission comes from the near-face 10–50 µm.
  - The upper plume has α1064 of 0.3–20 /m.
  - The early continuum is too bright by 2.5–2.9× even with the rim shield.
- **What is missing in the model:**
  - The model has no radiative transfer in the hydro, only an optically thin NEC loss with a limiter.
  - A layer at tens of kK with ne ≳ 1e19 cm^-3 is optically thick in the EUV/VUV. Its σT⁴ exceeds the laser intensity (1.75 GW/cm²) once T ≳ 40 kK.
  - So in reality this layer (i) is capped by radiative loss, and (ii) deposits that energy in the vapour/air above within micrometres to tens of micrometres by photo-ionisation.
  - The second effect raises ne above the layer. IB α1064 ∝ ne² T^-1/2, and ne ≈ 3e18 cm^-3 gives α ~ 1e4 /m. The absorption front would then climb (a radiation-supported absorption wave), which detaches the hot, luminous region from the face.
- **Why the LTE "no detached front" test (T049) does not exclude this:** it used the model's own ne, which never sees radiative preheating.
- **Order of magnitude:** the preheating needs only about 1–10% of the near-face radiative flux to ionise the 100 µm column of 1-atm-compressed gas above it. The ionisation energy of about 1e18 cm^-3 × 15 eV ≈ 2.4 J/cm³ over 100 µm × 1e-5 cm² is about 0.24 µJ, against a pulse of 400 µJ. Energetically it is cheap.
- **Caveat:** an earlier VUV estimate (scripts/vuv_estimate.py) called EUV preionisation negligible. It must be redone with the actual near-face T and ne of T055.

### 2. Early collimation geometry: a real crater that grows in time
- **T056 shows** the lift and the shock acceleration are set before about 120 ns, by a wall only 5–12 µm high.
- **The model imposes the full final melt depth (4.8 µm) at t = 0.** The real melt and crater depth grows during the pulse (melting starts after some ns; the peak is at about 55 ns solver).
- **Consequence:** early collimation is overestimated in exactly the phase that sets the shock. A crater depth D(t) and radius R(t) taken from the 1D target model's own melt history has no free parameter. It should keep part of the lift and reduce the shock excess. T056b only fails the shock by 0.005, so this is the cheapest candidate to pass.

### 3. Late brightness decay too slow (L730/L300 0.21–0.26 against 0.107)
- Band b is Cu I dominated, with upper levels at 3.8 eV. L ∝ n_Cu exp(−3.8 eV/kT): a 10% higher T at 6000 K raises L by about 2×.
- So a modest under-cooling late explains the factor of 2. The candidates are:
  - (a) Radiative cooling is underestimated. The NEC limiter and the thin approximation miss optically thick line cooling to cold boundaries, but those errors go both ways.
  - (b) Cu vapour condensation into clusters or nanoparticles at T ≲ 3–4 kK removes emitters. The paper is about NP self-deposition, so this is plausible.
  - (c) Mixing and cooling with air. 2D axisymmetric laminar flow underestimates turbulent mixing at the contact surface.
- (a) is coupled to point 1. (b) needs classical nucleation theory with literature parameters (σ_Cu, p_sat). (c) has no clean parameter-free model.

### 4. The imaging forward model and metric risks (not physics, but able to bias every verdict)
- **The experimental σz is flat at about 145 µm from 30 ns to 500 ns**, while the shock radius grows from 0.1 to 0.6 mm.
  - A flat σz that is insensitive to plume growth smells of an instrumental floor. Candidates are vertical blur or anisotropic defocus, the gate integration time, and a specular reflection of the plume in the polished or molten Cu surface, which is near-unity Fresnel reflection at grazing view.
  - The model with the same calibrated PSF gives σz 86–109 µm, so the floor is not the PSF as modelled.
  - **Test:** add the specular image (Cu reflectivity at 510 nm from the literature) to the forward model, with occlusion by the target edge, and see whether σz, the centroid and the "dark gap" change. This is imaging only and costs no solver run.
- **The face-row uncertainty (±80 µm)** makes the "detached core at 100–200 µm" partly uncertain. At 30 ns the experimental centroid of about 197 µm lies above the Fig. 3d shock (about 100 µm). That is impossible for emitting gas, so the absolute S4 heights early on cannot be trusted. The σz/σx metric is fine, but statements about the dark gap should be avoided.

### 5. Shock too fast with walls
- This is mechanism 2 (full-depth crater and rigid early wall). In 2D a rigid reflecting wall also removes the lateral escape of the near-wall vapour, whereas a liquid rim deforms and absorbs momentum.
- A time-dependent crater is the first-order fix.

## B. Plan (prioritised; each item falsifiable and pre-registrable)

| # | Test | Change | Expected signature if right | Cost | Adoption |
|---|---|---|---|---|---|
| P1 | Growing crater (v1x3) | D(t), R(t) from the target model's melt history (area-mean contiguous liquid depth and molten radius per output time); crown as now but on the growing rim, removed at breakup (T056a showed the late crown is irrelevant, so keep the breakup); G0wr | Shock log-RMSE ≤ 0.10 while keeping more than half of T056b's σz gain | Code ~2 h; 1 run (8 h) + imaging (7 h) | Current PREREG rule against T055 |
| P1b | Same with crater only (no crown) | — | The bracket | 1 run | Same |
| P2 | Near-face radiative-flux diagnostic | Post-process T055 snapshots: σT⁴ of the hot layer against the NEC-limited loss; the EUV mean free path above it; the energy needed to raise ne to 3e18 cm^-3 over the column | Decides whether radiative transfer is first order. If the preheat flux is ≥ 10× the ionisation demand, go to P3 | Cloud, 1–2 h | Diagnostic only |
| P3 | Flux-limited grey (or 3-group) radiation diffusion coupled to the hydro | Planck/Rosseland means from the existing opacity tables; energy-conserving, no new parameters (the flux-limiter choice declared, e.g. Levermore–Pomraning) | Absorption front z_τ=1 > 20 µm by 30–60 ns; near-face T drops; early L/L300 falls; σz rises; detached core | Implementation 1–2 days; runs as usual | Rule against T055, plus an energy-budget check |
| P4 | Imaging: specular reflection and an anisotropic-floor check | Forward model adds the mirror image (R(510 nm) from the literature, Fresnel at grazing incidence), with target-edge occlusion | If it is an instrumental floor, the model σz rises toward 145 µm without solver changes | Imaging only, 2 sets × 6–8 h | Declared as a forward-model completeness fix, bracketed by R_min/R_max |
| P5 | Late Cu condensation (classical nucleation theory) | Nucleation plus growth sink of Cu atoms below the saturation curve; σ_Cu and p_sat from the registry | Faster L decay after 300 ns; little change before 200 ns | Code ~1 day; 1 run | L730/L300 toward 0.107 without spoiling the other checks |

**Order:** P1 and P2 tonight (cheap and decisive). P4 runs in parallel on the existing T055/T056b runs. P3 only if P2 says yes. P5 after that.

## C. Interpretation of T056
- **T056a = T053:** the late crown is irrelevant. All the effect is early, while the wall is 5–12 µm high.
- **T056b:** the crater alone gives about 60–70% of the lift and much less shock. The shock excess scales with the early wall height. Hence P1: make the early wall height physical (growing with the melt) instead of imposing the final depth from t = 0.
- **Even the best wall run reaches only σz 118–140 µm against 145–153 µm.** Walls alone probably cannot close the gap without spoiling the shock, so a second mechanism (P3 or P4) is likely needed.

## D. Methodology risks
1. A single hard threshold (shock 0.10) decides between near-identical runs (0.105 against 0.092). The rule should stay as declared, but each verdict should also report the best-offset value and the distance to the threshold.
2. The absolute S4 heights early on are inconsistent with the Fig. 3d shock (centroid above the shock). Use only relative metrics early.
3. Wall results are not radially converged on G0w. Use G0wr for any wall physics.
4. Several mechanisms have been tested one at a time. A combination (for example P1 + P3) may be needed. Pre-register combinations as such and do not stack adopted pieces silently.
