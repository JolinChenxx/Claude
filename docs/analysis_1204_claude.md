# Independent analysis: Claude (commander), 2026-12-04 ~19:30 UTC+8, written before reading astra and carbon
Brief: docs/brief_1204.md. Numbers below are recomputed from the archived files (metrics_b_sa_high, emission_layers, shock_track, laser_deposition).

## 1. What the bracket shows
- **(a) holds.** K = 10 puts the absorption 600+ µm above the face at 50–60 ns (T060: 3 µm). The mechanism "absorption in the shocked air" is reachable at K ≤ 10, which E4 had predicted (ne_req/ne 3.8–7.9).
- **The σz gain at K = 3 is not the experiment's morphology.** At plume 80 ns (solver 108 ns) the unblurred band-b emission on axis has z50/z90 = 190/284 µm (T060 100/162 µm). [Corrected after the review: the first version quoted solver 52 ns, 271/468 against 52/82 µm; see the brief_1204 erratum.] The upper part of the light comes from laser-heated material above the measured shock (232 µm), and at plume 150 ns z90 is 551 µm against a measured 351 µm. The model's own shock is already at 737 µm at plume 80 ns. At 150–200 ns the image is a vertical column (σz/σx 1.37–1.42 against 1.05–1.10), so the ratio metric overshoots by as much as T060 undershoots. Even on the primary metric alone K = 3 passes only 5/8 frames for σz (6/8 needed). It would fail the adoption rule before any no-spoil check.
- **The no-spoil failures are a direct consequence, not a side effect.** The energy absorbed in the gas at 85 ns is +56% (K = 3) and +71% (K = 10). Deposited 300–700 µm up, it drives a laser-supported wave in air: shock log-RMSE 0.93 (9× the limit), L730/L300 0.230.
- **Consistency with R1.** K = 3 reaches σz 135 µm at 80 ns only by putting emission outside the measured shock. That confirms R1 from the other side: with the stated optics, the 80 ns σz cannot be matched by light inside the measured shock. The early-window gap stays partly instrumental. The hypothesis should be judged on 150–300 ns, on morphology (detached round core, dark gap) and on the shock, not on σz(80).

## 2. Physics of the hypothesis (order of magnitude)
1. **Photo-ionisation cannot sustain an n_e excess in the shocked air.** The bracket multiplies the LTE n_e at T ≈ 2–3 eV and n_e ≈ 1e25 m⁻³.
   - At these densities three-body recombination and impact ionisation restore Saha balance in τ ≈ 1/(α₃ n_e²) ≈ 30–160 ps.
   - Blackbody photon flux above 15.6 eV from a 2–3 eV (up to ~6 eV near the face) Cu plasma: ~3e26 to ~1e29 m⁻² s⁻¹. N₂ continuum absorption (σ ≈ 2.5e-21 m²) takes it out within ~20 µm at 1 atm, and in less in compressed air.
   - The resulting source S ≲ 5e33 m⁻³ s⁻¹ gives an excess Δn_e ≈ S τ ≲ 1e23 m⁻³, about 1% of LTE. So K_eff − 1 ≲ 0.01–0.1 for pure photo-ionisation.
   - **A physical "VUV photo-ionisation" model in the n_e-multiplier form of PREREG (c) is therefore expected to give a null result.** I record this before any such model is written.
2. **What could raise absorption in the shocked air physically:**
   - **(i) Radiative pre-heating, energy rather than ionisation.** The model's thin NEC sends all radiation to infinity. But VUV above 12 eV is absorbed in 20 µm (N₂, > 15.6 eV) to about 0.03–2 mm (O₂ band, 12.1–15.6 eV) of air. A few % of the laser power re-deposited in a 20–100 µm shocked layer is 1e8–1e9 J/m³ over 50 ns. That is comparable to or above the layer's internal energy (~1e8 J/m³), and the Saha n_e rises steeply with T: K = 3 corresponds to T 2.5 → ~3.0 eV at fixed density.
     - This mechanism has no free parameter: source from the model's own emissivity, sink from tabulated photo-absorption cross sections, energy conserved. It was never tested. T059 deposited the extra loss into the dense layer below, not into the air above.
   - **(ii) Two-temperature heating (T_e > T_h) under the laser.** The electron–heavy equilibration time is ~0.3 ns. At the LTE absorption rate the steady excess is ΔT_e/T ~ 0.1–0.2, with positive feedback (α ∝ n_e² ∝ exp(−χ/kT_e)). This is the classic ignition of a laser-supported absorption wave. It is plausible as a trigger, but it needs a 2T model, a large development.
3. **A uniform K over all shocked air out to about 1 mm overstates any of these.** Both (i) and (ii) act within ~10–100 µm of the Cu contact. The bracket's K acts at the shock front 300–700 µm away, where the laser meets the air first. That is why it shields the plume and makes the absorption wave run up the beam. So the bracket is a fair test of reachability, (a). It is not a fair test of the physical hypothesis's magnitude or location. Its failure on the shock does not falsify the hypothesis; it falsifies "strong uniform pre-ionisation".

## 3. Recommendation, ranked
1. **Finish T065 formally.** Read (b) and (c) on K = 10 as declared. Expected: (b) "not excluded" if σz rises, and (c) fails on the shock, so no automatic VUV model. Report K = 3 and K = 10 as the bracket: the mechanism can detach absorption, but the strong uniform form wrecks the shock.
2. **E5, a cheap decisive diagnostic (post-processing on T060 fields, no hydro; pre-register before computing).** For each snapshot during 30–145 ns compute:
   - VUV emission above 12.1 eV and above 15.6 eV from the computed Cu plasma (LTE emissivity from the opacity tables, Planck-limited);
   - its transport into the air with tabulated N₂/O₂ photo-absorption (simple ray or escape-probability scheme);
   - the resulting heating-rate and photo-ionisation-rate maps.
   
   Readings:
   - (α) the energy re-deposited within 100 µm of the Cu contact, against the energy needed to lift T so that n_e reaches E4's ne_req;
   - (β) the photo-ionisation K_eff with recombination.
   
   If (α) ≥ 1 in 40–80 ns, pre-register model v1z "VUV re-absorption in air", which redirects the thin loss into air by the same transport, conserves energy and has no free parameter. If (α) < 0.1 and K_eff < 1.5, the shock pre-ionisation hypothesis is excluded at the physical magnitude.
   - Cost: a script (~1 day) plus hours of single-core post-processing.
3. **E1′ (instrument).** Wait for the author's raw frames, background frame and d; R1 says 80–150 ns is partly instrument-limited whatever the physics.
4. **The 2T model only if E5 is null and the supervisor still wants the absorption-front route.** It costs several days of development.

## 4. Methodology risks
- **Reading K = 3 at all:** keep it "reported, not judged". Its σz number must not be quoted to the supervisor as a gain: it comes with a shock 3× too fast and a vertical-column morphology.
- **K = 10 boundary outflow:** this is benign for 80–300 ns. Exclude 610–740 ns frames from any verdict (done).
- **Selection risk:** with many mechanisms tried, a K that happens to fit σz would be tuning. Do not scan K between 1 and 3. The only acceptable follow-up is a parameter-free physical model (E5 → v1z).
- **Adoption rule:** the ≥ 2/3 frame criterion did its job here (it catches the overshoot). Keep it.
