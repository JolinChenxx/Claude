# Briefing for independent analysis (2026-12-04): laser-ablation Cu plume, reproduction of Chen et al., Laser Photonics Rev. 2025, 19, 2400388, Fig. S4

You are asked for an independent expert analysis. All the information you need is below; you cannot run code or open files. Please be quantitative where you can, and say clearly what you are unsure of. This is the third review in the series (earlier: 12-02 and 12-03); what changed since 12-03 is in §3.

## 1. Target and data
- **Experiment:** Cu target in air at 1 atm, 293 K. Nd ns laser, 1064 nm, E = 0.4 mJ ("high fluence"), FWHM 60 ns, Gaussian, peak at 54.7 ns on the solver clock, spot diameter 22 µm. Peak intensity 1.7–3.3 GW/cm².
- **Fig. S4:** time-resolved side-view images of the plume emission in band b (510 ± 12 nm), gated frames 0–740 ns (29 frames). Metrics per frame: L (total brightness), σx (horizontal RMS width), σz (vertical RMS width about the centroid), σz/σx.
  - Experiment, 80–300 ns: σz 144–153 µm, flat; σx 131 → 141 µm; σz/σx 1.05–1.13. The bright core is a round blob detached from the face (dark gap near the surface). Late: σx 110 µm at 730 ns; L730/L300 = 0.107.
- **Fig. 3d:** shock-front position on the axis against time, 21 points to 800 ns: about 232 µm at plume-clock 80 ns, 351 at 150, 400 at 200, 491 at 300 ns.
- **Fig. 4e1** (shadowgraphy): molten-Cu spatter top 5–7 µm until 90 ns, 82 µm at 300 ns, 160 µm from 480 ns.
- **Clock:** one offset Δ = 28 ns maps solver to plume clock (from Fig. 3d; author confirmed one clock).
- **Instrument (confirmed 12-03 by the author):** cooled CCD (Bitran BU-55, not an ICCD), NA 0.4, focus on the camera-side front edge of the sample, so the plume is defocused; our production PSF is a uniform geometric disk R = 218 µm (d = 500 µm). S4 is the published pseudo-colour figure; our frames are a LUT inversion to 8 bit. Raw frames, the probe background frame (face line) and d are requested from the author (expected in a few days).

## 2. Model (no free parameter is tuned; each mechanism is pre-registered with a reading rule before results)
- PLUTO 2D axisymmetric, LTE, tabulated Cu–air EOS and opacities (to Cu IX, 3e5 K), HLLC, thermal conduction. Domain 1.2 mm (r) × 1.5 mm (z), open outer boundaries. Grid G0wr (0.25 µm axial cells in the first 20 µm, 0.5 µm radial cells to 30 µm); converged against G0wrr.
- Laser: inverse bremsstrahlung + photo-ionisation along each column; the remainder reaches a 1D thermal target model (phase change, Knight layer, Hertz–Knudsen recondensation), Picard-coupled.
- Droplets (v1r), optically thin NEC radiation with a limiter.
- **Adopted since 12-03 17:00: growing crater (T060 xg4).** Conservative internal walls (v1x4) whose depth D(t) and radius R(t) follow the target model's melt history; no free parameter. Radial convergence member agrees (|Δσz| 36.9 vs 35.8 µm).
- Synthetic imaging: LTE band-b emission (Cu I/II, N, O, Ar lines + continuum) with self-absorption, Abel side view, rim shield, defocus disk R = 218 µm, image cut at the face row, one 8-bit gain per series fixed at 300 ns.
- **Adoption rule:** primary window 80–300 ns, σz and σz/σx closer to experiment on average and in ≥ 2/3 of the 8 frames. No-spoil: σx at ≥ 150 ns within ±10%, L730/L300 not worse by more than 0.05, shock log-RMSE ≤ 0.10 against Fig. 3d.

## 3. What happened since 12-03
1. **Growing crater adopted** (T060 xg4): σz 94/105/114/128 µm at 80/150/200/300 ns; |Δσz| 35.8 µm (T055 52.6); |Δ(σz/σx)| 0.281; shock 0.082; L730/L300 0.160. All conservative variants (static crater, static crown, crater + crown, measured waveform) give the same 16–20 µm gain but each fails σx or the shock. Radiation (blackbody upper bounds UB-a/UB-b) was excluded as the main cause.
2. **R1 reachability (forward-model ceiling, computed 12-03):** with the production PSF, the face cut and the same metric, *any* emission confined inside the measured Fig. 3d shock gives at most σz ≈ 111–116 µm at plume 80 ns (experiment 148), 124–149 at 150 ns, 133–165 at 200 ns, 156 at 300 ns. So the early primary window has an instrument or metric component that hydrodynamics inside the measured shock cannot close.
3. **E4 diagnostic (T064):** in T060 the plume stays optically thin at 1064 nm (τ ≤ 1.03), so the laser deposits at the face. The electron density needed to move absorption into the shocked air just above the Cu contact (rising 50 → 150 µm over 37–75 ns, T ≈ 2–3.5 eV, LTE ne ≈ 0.6–1.5e25 m⁻³) is only 3.8–7.9× the LTE value; the pre-declared trigger was < 10×. So a pre-ionisation bracket was pre-registered.
4. **Pre-ionisation bracket (T065, v1y), the hypothesis under review: "the shock-compressed air ahead of the plume is pre-ionised (e.g. by VUV from the Cu plasma), so the laser is absorbed in a detached front; this lifts and broadens the emitting region and creates the dark gap."**
   - Implementation: while the pulse is on (t < t_peak + 1.5 FWHM ≈ 145 ns), in every cell with air fraction > 0.5 and p > 1.2 p_amb ("shocked air"), n_e is multiplied by K, so the 1064 nm IB absorption scales by K². Absorbed energy is heat. After the pulse, LTE. K = 10 (declared ceiling) and K = 3 (dose response). K is a bracket, never adopted.
   - Pre-declared readings: **(a)** for K = 10 the power-weighted absorption height z_abs exceeds 100 µm at some time in 50–80 ns, else excluded; **(b)** if (a) holds but σz(80) rises < 10 µm or |Δσz| does not improve, excluded as a cause of the σz gap; **(c)** if (a) holds, |Δσz| and |Δ(σz/σx)| improve and the no-spoil checks pass, a physical VUV photo-ionisation model is pre-registered separately (that model, not K, would be the candidate).
   - **Results so far** (K = 3 complete; K = 10 solver complete, images due in ~12 h):

| quantity | experiment | T060 (adopted) | T065 K = 3 | T065 K = 10 |
|---|---|---|---|---|
| z_abs at solver 50 / 60 / 70 / 80 ns (µm) | — | 2.9 / 3.0 / 3.2 / 3.3 | 350 / 150 / 16 / 9 | 632 / 592 / 369 / 42 |
| E_gas_abs at 85 ns (J) | — | 1.50e-4 | 2.35e-4 | 2.57e-4 |
| σz at 80/150/160/180/200/250/260/300 ns (µm) | 148/144/145/147/148/153/153/151 | 94/105/107/111/114/121/123/128 | 135/185/185/188/181/161/157/150 | pending |
| σz/σx at the same frames | 1.13/1.09/1.10/1.08/1.05/1.07/1.08/1.07 | 0.65/0.76/0.77/0.79/0.81/0.86/0.87/0.91 | 0.99/1.42/1.41/1.42/1.37/1.18/1.14/1.08 | pending |
| σx at the same frames (µm) | 131/132/132/136/141/142/142/141 | 144/138/139/141/141/140/140/140 | 136/131/131/133/132/137/138/139 | pending |
| mean \|Δσz\| / mean \|Δ(σz/σx)\| | — | 35.8 / 0.281 | 22.7 / 0.201 | pending |
| frames closer than T060 (σz, σz/σx) | — | — | 5/8, 6/8 (rule needs ≥ 6/8 for each) | pending |
| shock log-RMSE (≤ 0.10); axial R at solver 100/300/800 ns (µm) | — | 0.082; 226/476/786 | **0.929**; 737/988/1205 | pending; axial 1475 µm at 800 ns |
| L730/L300 (≤ 0.160 + 0.05) | 0.107 | 0.160 | **0.230** | pending |
| band-b emission z10/z50/z90 on axis, solver 108 ns (plume 80) (µm, unblurred) [corrected, see erratum] | — | 16/100/162 | 31/190/284 | pending |
| same, solver 178 ns (plume 150) [corrected] | — | 27/119/206 | 60/221/551 | pending |
| Cu conservation | — | −0.07% | −0.10% | −0.09% (domain mass leaves through the open boundary after the shock reaches it at ~620 ns) |

   - Images (by eye): K = 3 at 20–30 ns shows a second bright blob high above the plume (absorption in the shocked air). At 150–200 ns the K = 3 emission is a tall vertical column (σz/σx ≈ 1.4), not the experiment's round detached blob. From 300 ns on K = 3 looks like T060 and like the experiment. The dark gap near the face is still not reproduced (the image is cut at the face row and the brightest part stays at the bottom).
   - Reading (a) holds for K = 10 (z_abs 632 µm at 50 ns). K = 3 is reported, not judged. With K = 3 already failing the shock by 9× the limit and K = 10 more energetic, (c) is very likely to fail on the shock.

## 4. Context from the user
The supervisor reviewed the results today: the current model performance (crown, growing crater, etc.) is considered very good, and the shock-induced pre-ionisation idea is considered a good one. The supervisor wants this line completed to verify the hypothesis. Supervisor's standing rules: no tuning to the comparison data, physics only, every new mechanism pre-registered before it is run.

## 5. Questions for you (independent analysis)
1. **Physics of the hypothesis.** Is pre-ionisation of shock-compressed air by the Cu plasma (VUV photo-ionisation, or electron heat-front / precursor ionisation) physically plausible here at 1–3 GW/cm², 1064 nm, 1 atm air? Estimate, to an order of magnitude: the VUV photon flux from a ~1–3 eV, ~50–100 µm Cu plasma; the absorption length of VUV (≥ 12.1 eV for O₂, ≥ 15.6 eV for N₂) in 1 atm and in shock-compressed air; and the resulting n_e enhancement factor as a function of distance from the plasma. Does a spatially uniform K over all shocked air out to ~1 mm overstate it, and by how much?
2. **What do the K = 3 results really show?** The σz gain comes with a shock 3× too fast and band-b light from 200–500 µm above the face. Is the σz gain from the right physics (a detached Cu emitting core) or from emission of laser-heated air far above the plume? How should a reader weigh (a) holding against the shock failure? Is the bracket a fair test of the hypothesis, or does its form (uniform K in all shocked air, for the whole pulse) make it fail for reasons unrelated to the hypothesis?
3. **Reconcile with R1.** R1 says no emission inside the measured shock can reach σz 148 µm at 80 ns. K = 3 reaches 135 µm only because its shock is far outside the measured one. Does that make the early-window σz gap fundamentally instrumental (PSF, LUT inversion, face row), and so should the hypothesis be judged mainly on 150–300 ns and on morphology (detachment, dark gap)?
4. **Next steps, ranked.** If a physical VUV photo-ionisation model is to be pre-registered, specify it: source term (from the computed Cu plasma emission, which spectral range, which opacity), photo-ionisation cross sections of N₂/O₂, transport (escape-factor, diffusion, or ray), recombination, no free parameter. Give its expected signature and a falsifiable reading rule that does *not* tune anything to the shock or to σz. Alternatively, propose a cheaper decisive test. The workstation has 76 cores; a G0wr run takes ~8–20 h at 16 ranks plus 4–12 h of imaging.
5. Any methodology risks you see (e.g. reading K = 3 at all, the boundary outflow at K = 10, the adoption rule's ≥ 2/3 criterion, the use of bracket results in communication with the supervisor).

Please answer in Chinese, about 1–2 pages, quantitative where possible.

## Erratum (added 2026-12-04 ~18:40 UTC+8, after both reviews were in)
The two emission-height rows were first sent with the clock offset applied in the wrong direction: solver 52 and 122 ns were labelled as plume 80 and 150 ns. The correct mapping is solver = plume + 28 ns (image_v2r_t28 selects snapshots at frame time + 28 ns; T060 shock 244 µm at solver 108 ns against Fig. 3d 232 µm at plume 80 ns). carbon flagged this. The rows above are corrected. As first sent they read: solver 52 ns, T060 7/52/82 and K=3 12/271/468; solver 122 ns, T060 21/106/174 and K=3 56/224/337. The qualitative reading is unchanged. At plume 80 ns the K=3 z90 (284 µm) is above the measured shock (232 µm) while z50 (190 µm) is inside; at plume 150 ns z90 is 551 µm against a measured 351 µm. The K=3 shock is at 737 µm at plume 80 ns, and K=10's at 1091 µm.
