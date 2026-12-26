# Independent analysis: gemini-4-carbon high (desk PC), 2026-12-04 18:17 UTC+8. Condensed faithful summary
Thread: https://app.t3.codes/threads/3df5c583-38c1-4eb0-9e12-1f3bf05e6821/mcp%3Alaunch%3Abb941142b61cf52a5088d764ec2cb6cf85ad5f941df3a914ebec788acdec6a00 (brief: docs/brief_1204.md; carbon found the clock-sign error in two rows, see the erratum there).

**Headline:**
- Cu-plasma VUV can make only a thin electron halo in the shocked air (n_e ~ 1e19–1e21 m⁻³). It cannot move the main 1064 nm absorption off the face.
- More importantly, **the measured Fig. 3d shock rules out, on energy grounds, any substantial detached absorption in air at z > 100 µm during the pulse peak.**
- The K = 3 σz gain is a false positive from the wrong mechanism.
- At 80 ns at least 32–37 µm of the σz gap is instrumental or metric.

## 1. Physics
- Blackbody fluxes as in the brief: above 12.1 eV, 9.5e23 / 9.5e26 / 1.2e28 m⁻² s⁻¹ at 1/2/3 eV; above 15.6 eV, 4.6e22 / 2.5e26 / 5.9e27. The VUV power is 50–200 W against a 6.3 kW laser peak, so the energy is available.
- **Absorption lengths at 1 atm:**
  - hard VUV (≥ 15.6 eV, 22–26 Mb): 17 µm, and 2–10 µm in the shocked layer;
  - O₂ window (12.7–15.6 eV): 30–300 µm (shocked: 5–70 µm);
  - only the Zheleznyak window at 12.1–12.65 eV reaches 1.9 mm (shocked: 300–600 µm), and it carries ≲ 5–10% of the VUV.
- **Hot contact layer (≲ 30 µm, 2–3.5 eV, LTE n_e 0.6–1.5e25):**
  - Three-body recombination at the E4 requirement is about 4e36 m⁻³ s⁻¹, against a maximum photo-ionisation source of ≲ 6e32. So **K_phys ≈ 1.00**.
  - There is also a thermodynamic bound: a 1–3 eV radiation field cannot pump same-temperature dense gas above its own Saha ionisation.
- **Cooler outer shocked air (100–1000 µm), with dilution, attenuation, dissociative recombination and O₂ attachment:**
  - n_e,VUV ≈ 1–2e21 at 100 µm, 2–3e20 at 300 µm and ≲ 1e18–3e19 at 1 mm.
  - That is 4–6 orders of magnitude below the ~5e25 needed for significant IB, so τ₁₀₆₄ < 1e-4.
  - Avalanche is impossible: Joule heating is about 6 eV/ns against inelastic losses of about 1e3 eV/ns.
- **Electron heat-front or fast-electron precursor:** the Spitzer diffusion length is 4–5 µm in 50 ns, already in PLUTO; there is no 100 µm precursor.
- **The uniform K overstates n_e by 1e5–1e7 at 350–630 µm (κ by 1e10–1e14):** once air is laser-heated to 2–3 eV, its own LTE n_e is multiplied again.

## 2. What K = 3 shows; the energy argument
- The σz gain comes from a laser-heated air column (band b holds strong N II 500–505 nm lines plus continuum), not a detached round Cu core.
- Per frame, K = 3 errs more than T060 at 150/160/180 ns, which gives 5/8. Its σz/σx is 1.37–1.42 and there is no dark gap. L730/L300 0.230 exceeds the 0.210 limit.
- **Raizer LSD wave:** D = [2(γ²−1)I/ρ₀]^{1/3} ≈ 23–29 µm/ns, or 12–20 µm/ns with lateral losses. That explains the shock running to 350–737 µm. The column then quenches by radial rarefaction (r₀/c_s ~ 2 ns), so z_abs falls back to 9–42 µm by 70–80 ns.
- **Energy dead-end for the hypothesis itself:** any mechanism that satisfies (a) puts ~3 kW × 20 ns ≈ 60 µJ into a 22–40 µm air column. That gives p ~ 1e3 atm and v_s ~ 10 µm/ns, against the measured 1.7–2.9 µm/ns (post-shock 35–100 atm).
  - In the real experiment the strong radial rarefaction of an 11 µm beam raises the LSD maintenance threshold to ≳ 5–15 GW/cm², which is why no air detonation occurs.
  - **So the Fig. 3d shock rejects the "strong detached absorption in shocked air" picture that reading (a) describes, on energy conservation.**

## 3. R1
- Analytic moments for the cut disk:
  - a point at the face gives σx = R/2 = 109 µm, which matches the 730 ns experiment, and σz = 0.264 R = 57.6 µm;
  - a full disk at 232 µm gives σz 109 µm;
  - the extreme two-point split (28% at 0, 72% at 232 µm) gives 115.8 µm, the same as R1.
- At 80 ns, 32–37 µm of the 54 µm gap (60–69%) cannot be closed by any flow that conserves the shock position.
- Candidates: wide outer wings of the NA 0.4 optics at 500 µm defocus (the wings drop below threshold in the dim 730 ns frame), LUT inversion and peak saturation, or the face row / grazing specular reflection from the polished Cu front edge (60–95% at 70–89°).
- Keep T065 on its pre-registered 80–300 ns rule. Judge new physics models mainly on 150–300 ns and on morphology (centroid lift, face/peak ratio) until the forward model is recalibrated. K = 3 fails there too.

## 4. Next steps
1. **E5: offline VUV ray and ionisation-balance diagnostic on T060 snapshots (20–100 ns), about 0.5 h, no hydro.**
   - Compute Δn_e(r, z, t) and the extra τ₁₀₆₄ in air.
   - Optionally use an absolute upper bound: Y_Cu > 0.5 surfaces as ideal blackbodies B_g(T).
   - If τ₁₀₆₄,air ≪ 0.05 even then, this is a first-principles proof that Cu-VUV cannot move the absorption.
2. **Only if a coupled run is wanted for the record: T066, a zero-parameter multigroup VUV model, 32–48 ranks, about 8–12 h.**
   - Source j_g = κ_g B_g with Kirchhoff and Cu self-absorption.
   - Six groups split at the NO / O₂ / O, N / N₂ thresholds, with three sub-groups in the 12.07–13.62 eV O₂ window.
   - Cross sections from Fennelly & Torr 1992 and Verner 1996: total absorption for transport, branching for ionisation (N₂ is pure absorption at 12.7–15.58 eV).
   - Transport by axisymmetric S₆/S₈ short characteristics; no diffusion, no escape factor.
   - n_e advected with an implicit source: photo-ionisation, three-body and dissociative recombination toward n_e,LTE, O₂ attachment. No pressure mask, no 145 ns switch.
   - Gates:
     - ① internal, before any comparison with experiment: in the pulse, τ₁₀₆₄ in air ≥ 0.2, or z_abs rises ≥ 20 µm over T060. If not, the hypothesis is falsified and no imaging is run.
     - ② if ① passes, the standard adoption and no-spoil rules apply, plus an off-face axial brightness peak at 150–300 ns.
3. **When the author's data arrive:** recalibrate the PSF (optics wings, front-edge grazing reflection), the face row and the gain. If the dark gap is still missing at 150–300 ns, pre-register Cu-internal mechanisms that do not speed up the air shock:
   - Cu I 510.55 nm self-absorption from the 1.39 eV metastable 4s² ²D₅/₂ lower level in the cooling near-face vapour stem;
   - occlusion of the bottom view by the measured spatter layer.

## 5. Risks
- **Hidden interpolation tuning:** after K = 3, it is tempting to pick model approximations that favour high ionisation. Lock three-body recombination and Kirchhoff self-absorption into the model to prevent this.
- **Communication:** keep the motivation (E4: only 4–8× n_e needed) separate from the test result (the uniform bracket shows an LSD-wave energy contradiction; the physical VUV calculation closes the question). Do not report K = 3 or (a) as "partly effective".
- **Boundary outflow:** the K = 10 shock, and late L730/L300 at > 620 ns, are contaminated. Cite only the < 600 ns shock failure.
- **The adoption rule:** the 8 frames are clustered (four at 150–200 ns), the |Δσz| metric is blind to the centroid and the dark gap, and the single 300 ns gain couples early saturation to late quantisation.
- **Clock-sign check:** found the plume/solver sign error in two brief rows (confirmed by Claude; corrected).
