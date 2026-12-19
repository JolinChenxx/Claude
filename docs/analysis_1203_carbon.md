# Independent analysis: gemini-4-carbon high (desk PC), 2026-12-03 07:12 UTC+8. Condensed faithful summary
Thread: https://app.t3.codes/threads/3df5c583-38c1-4eb0-9e12-1f3bf05e6821/mcp%3Alaunch%3A803eff24eef2d5037add543bb7694397d92e264571f8c339ba7751927cea2159 (brief: docs/brief_1203.md)

## 1. Causes of the remaining gap
- **Causality:** the shortfall is largest at 80 ns (54 µm) and halves by 300 ns (23 µm). 95.7% of the evaporation happens during the pulse, and the spatter is only 5–7 µm high before 90 ns. So the experiment's tall, detached plume at 80 ns, with a flat σz, cannot come from the late crown. It must come from the pulse-time deposition height or near-wall cooling, combined with the forward model.
- **Forward-model ceiling (important claim):**
  - Assume a detached, uniform emitting column at 120–315 µm (true σz 56 µm) at 80 ns. Convolved with the 218 µm uniform disk (109 µm RMS), it gives only √(56² + 109²) ≈ 122.5 µm < 148 µm.
  - **With the current imaging operator a single hydro mechanism may be unable to reach 148 µm.**
  - Knife-edge clipping of a point source at the face gives σz = √(1/4 − 16/(9π²)) R = 0.264 R = 57.6 µm (σz/σx 0.53). At a height of 65 µm it gives 74.9 µm, at 100 µm 84.0 µm, matching the synthetic 86/94 µm.
  - A uniform 218 µm disk PSF also cannot show a 100 µm dark gap: at z = 0 the chord brightness is still 72.5% of the peak for a core at 150 µm.
  - Since the experiment shows both a clear dark gap and σx(730) = 110 µm, the real PSF is more likely an ICCD "sharp core + wide halo".

### Ranked candidates
1. **Absorption-front rise plus near-wall quench (Δσz +20–35 µm, creates the dark gap).**
   - The peak intensity of 1.7–3.3 GW/cm² exceeds the LSDW / plasma-shielding threshold in air (~1 GW/cm²).
   - VUV pre-ionisation of the shocked air and non-LTE electron avalanche would lift the absorption to 150–250 µm in the second half of the pulse. The focal cone sets a natural cap: z_R ≈ 357/M² µm, while the parallel-column ray trace has z_R = ∞.
   - Cold-wall conduction would quench the near-wall Cu II.
   - This would explain the flat σz(t) without changing the blast energy.
2. **Forward-model bias (Δσz +15–30 µm, controls dark-gap visibility):**
   - the knife-edge compression of the uniform disk;
   - an ICCD core–halo PSF;
   - grazing reflection on the flat solid Cu face (R ≈ 0.7–0.9 at 510 nm; a virtual image at −z0);
   - the face-row offset within ±80 µm.
   - The gate blur is negligible (< 0.4 µm).
3. **A real recoil-pressure keyhole crater** (Δσz +10–20 µm, mainly ≥ 130 ns).
   - P_rec ~ 200–470 MPa and v_piston ~ 150–200 m/s give D/R ~ 1–2 (D ~ 12–25 µm) within 60 ns. That is far deeper than the 1D melt depth.
   - It cannot alone explain the 80 ns detachment.
4. **EUV transport (Cu III+) and 3D mixing (|Δσz| ≲ 5–12 µm, possibly negative).**
   - The Cu III+ escape route is falsified by UB-a. UB-b reabsorption could help by 5–10 µm.
   - 3D Widnall breakup would shorten σz by 5–15 µm, but 3D entrainment is the best candidate for the late decay toward 0.107.

## 2. Is the T060 adoption defensible?
- Defensible as a parameter-free reduced nozzle model if G0wrr converges, but not as final target physics. Check:
  1. The 1D melt depth is not a gas-cavity depth. The evaporation recession is only 0.6–2 µm; treating the whole melt as a cavity assumes instantaneous expulsion while discarding the expelled liquid ("no crown"). Check D(t) and R(t), and whether D freezes monotonically.
  2. A **ring on a flat face** is not a sunk crater. In a real crater every r ≥ R would be solid below D(t), and the side-view knife edge would sit at z = D(t), not z = 0. Check how much collimation survives once the +D coordinate lift is removed.
  3. Hand-over pseudo-momentum and the grid-dependent wall width max(D, Δr): compare the near-wall peak T and axial momentum flux on G0wr and G0wrr, and against the conservative static crater at 80 ns.
  4. Adiabatic walls may lock hot plasma in the crater and exaggerate the hot-nozzle effect and the near-wall Cu II light.

## 3. Next tests
1. **Forward-imaging and spectral decoupling audit** (no hydro; T060 + UB-b; 2–4 h):
   - face row at −80/0/+80 µm;
   - Fresnel reflection on the solid face from the Cu n, k at 510 nm and the lens aperture;
   - a core + halo PSF constrained to the same calibration (σx(730) = 110 µm);
   - a Cu II-masked image (Cu I + continuum only);
   - finish UB-b.
   - Falsification: if masking Cu II lifts z10 from about 20 to > 70 µm, the missing dark gap is near-wall Cu II. If PSF/face/reflection move σz(80–150) by ≥ 15–25 µm, imaging is about half the residual. If everything moves < 8 µm, the imaging explanation is falsified.
2. **Focused-beam cone + VUV pre-ionisation / non-LTE breakdown absorption** (2a), and 2a plus isothermal conducting walls (2b). Two G0wr runs.
   - Signature: absorption peak at 120–240 µm late in the pulse; Cu II < 25%; z10 > 70 µm; σz(80) of 120–145 µm; σz(300) − σz(80) ≤ 15 µm; shock ≤ 0.10.
   - Falsified if Δσz(80) < +10 µm or the shock fails.
3. **True sunk recoil crater:**
   - solid for all r ≥ R(t) below D(t), with the knife edge at z = D(t);
   - a Semak–Matsunawa piston D(t) driven by the local gas pressure;
   - a volume-conserving rim broken into the measured spatter.
   - One G0wr run. If the sunk crater lowers σz by > 8 µm against T060, T060 had a coordinate-lift artefact.
4. **3D 90° sector** (only after 1–2): checks Widnall breakup (σz −5–15 µm) and late entrainment (L730/L300 ≤ 0.12).

## 4. Methodology risks
1. **σz is only robust to the ±80 µm face row far from the boundary.** With face-hugging light, moving the cut row changes the one-sided clipping: a 15–25 µm bias, the size of the whole T055 → T060 gain.
2. **The PSF dominates the variance (60–75%).** The ±10% σx tolerance is ±25% in true width. The mean |Δσz| does not penalise a wrong slope dσz/dt or a missing dark gap. Add a slope constraint and a near-face contrast metric, such as I(z < 50 µm)/I_max.
3. **Greedy sequential adoption is path-dependent;** testing many crater variants in parallel risks selection bias.
4. **Clock and bit depth:** Δ = 28 ns is transferred from shadowgraphy to the ICCD without a delay calibration (typically 15–35 ns). If the S4 metrics come from 8-bit false-colour figures, saturation can inflate σz by 10–20% and floor clipping can lower L730/L300.

Uncertain to the reviewer: how the 218 µm blur was calibrated; whether S4 is raw grey or published pseudo-colour; the lens NA and the distance to the target edge; the D(t) and R(t) values.
