# Consolidated review of the three independent analyses (2026-12-01 23:xx UTC+8)

Sources:
- docs/analysis_1202_opus.md (Claude; written before reading the other two)
- docs/analysis_1202_astra.md (gpt-6.2-astra, high)
- docs/analysis_1202_carbon.md (gemini-4-carbon, high)

The briefing given to all three was docs/brief_1202.md.

## 1. Where the three agree
| Point | Claude | Astra | Carbon | Verdict |
|---|---|---|---|---|
| The plume lift and the extra shock come from **early confinement**. Imposing the full crater depth from t = 0 is unphysical; the crater should **grow with time** | P1 | Test 2 | Test 2a | **Unanimous: the top physics test** |
| **Audit where the detected light comes from** (height, species, line against continuum) before adding physics | P2 | Test 1 | — | Agreed (Carbon's test 1 is an optics audit of the same kind) |
| σz cannot tell detachment from elongation, so add **detachment metrics** (z10/z50/z90, skewness, peak-to-base) | §D | §D | §D | **Unanimous: report them** (secondary, pre-registered as reported metrics) |
| Radiation transport (FLD / multigroup) instead of thin NEC | P3 (rank 1) | Test 4, partly | Test 5 (rank 4) | Agreed as a later item; the ranking differs |
| Late decay (L730/L300): diagnose the dominant late emitter first | §A3 | Test 1 | Test 4a | Agreed: post-process first |
| T056: lift and shock are locked in before about 120 ns; the late crown is passive | §C | §C | §C | Unanimous |

## 2. Points raised by only one analysis, checked here
1. **Carbon: "half-Gaussian clipping at z = 0 after blur" produces σz/σx ≈ 0.603**, matching T055's 0.608.
   - Checked in src/lipsim/image/run.py and camera.py. The model image exists only above the face (object space), so occlusion comes before the defocus blur, which is the physically right order. The blur is a uniform disk of radius 218 µm (RMS about 109 µm per axis).
   - However, the S4 frame is only 81 × 84 px at 10.7 µm/px, and the face is about 140 µm above the bottom edge. So the lower half of a near-face source's blur is cut by the frame edge, in model and experiment alike.
   - Conclusion: this is not a procedural error. It explains why a near-face source gives σz/σx ≈ 0.6, and it confirms that the gap is physical (the model's light sits too low).
   - **Carbon's optics test 1 (re-ordering the occlusion) is therefore dropped.** Its Cu specular-reflection part is kept as a low-priority imaging bracket.
2. **Carbon: "1D hot-foot".**
   - The superheated melt (about 25–30 µJ) stays at the face in the 1D target model and keeps evaporating after the pulse, which pins a Cu I layer at 10–50 µm.
   - In reality recoil pressure expels the melt radially within about R_m/u_m ≈ 28 ns.
   - Plausible and cheap to check: measure the post-pulse evaporated mass flux and the near-face emission share in T055. If they are significant, test melt-enthalpy advection, i.e. a quench of the source.
3. **Carbon: viscosity / boundary layer, and 3D RT/KH mixing.**
   - These are real but expensive. A 3D run is out of scope for now. Physical viscosity matters for wall convergence.
   - Deferred until the growing crater is tested.
4. **Astra: shock diagnostics need angular positions and a closed source budget** (to tell redirected momentum from injected energy).
   - Adopted as part of the reporting for the next card: R(θ) at 0/45/90° and the cumulative injected mass, energy and axial momentum.
5. **Astra: the crater-only fractions.** The crater keeps 37–51% of the crown's z90 lift, 44% of the |Δσz| reduction, 53% of the aspect-ratio error reduction and only 34% of the extra shock displacement.
   - Adopted: this corrects my "60–70%" wording; the trade-off still favours the crater.
6. **Carbon: the fixed Δ = 28 ns penalises waveform changes** (T052b).
   - Noted. The rule stays as declared; best-offset values will be reported alongside.

## 3. Consolidated plan (proposed; awaiting the user's decision)

### Tonight, if approved

| # | Item | Cost | Decision use |
|---|---|---|---|
| N1 | **Light and source audit on T055 and T056b** (no new solver runs). Vertical profiles at 30/80/150/300/730 ns: z10/z50/z90, skewness, peak height; layer × species × line/continuum split; post-pulse evaporated mass flux and its share of the near-face emitters (the "hot foot" check); radiative-flux budget of the near-face layer (σT⁴ against the NEC loss against the laser). | Workstation: post-processing only, about 2–4 h | Chooses between B1 (hot-foot quench), B2 (radiation transport) and B3 (late physics) |
| N2 | **Growing crater, v1x3:** the crater depth D(t) and radius R(t) follow the 1D target model's own melt history, with no free parameter. N2a: crater only. N2b: crater plus a nascent rim, removed at breakup. G0wr, reference T055, current adoption rule, plus the reported detachment metrics, R(θ) and the source budget. | Code and cloud smoke tonight (about 3 h of my time), then 2 G0wr runs (about 8 h) plus imaging (about 7 h), in parallel. Results by about 18:00 tomorrow | First-order test; all three analyses rank it first |

### Later, conditional on N1 and N2
- **B1, hot-foot quench:** melt-enthalpy advection out of the face (piston flow, literature σ and ρ_l). If N1 shows post-pulse evaporation feeds the near-face layer.
- **B2, radiation transport:** grey or multigroup FLD from the existing opacity tables. If N1 shows the near-face layer's radiative flux is first order.
- **B3, late decay:** CuO / condensation / mixing, chosen by the N1 late-emitter audit.
- **B4, Cu specular-reflection imaging bracket:** imaging only, low priority.

### Methodology changes, to be pre-registered before N2's results
- Report the detachment metrics (z10/z50/z90, skewness, peak height relative to the face-row bracket) as secondary metrics. The adoption rule itself is unchanged.
- Report the best-offset shock RMSE and signed residuals next to the +28 ns value.
