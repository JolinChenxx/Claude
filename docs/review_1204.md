# Consolidated review 2026-12-04 (astra high, carbon high, Claude) and decision: shock pre-ionisation hypothesis (T065)

Sources:
- docs/analysis_1204_claude.md (Claude), written and committed (f65477ce) before reading the other two;
- docs/analysis_1204_astra.md and docs/analysis_1204_carbon.md (desk PC; condensed summaries, links inside);
- brief: docs/brief_1204.md. An erratum was added after the reviews: two emission-height rows had the clock offset applied the wrong way. carbon found it. The corrected values do not change any reviewer's conclusion.

## 1. Agreement
| Point | Claude | Astra | Carbon | Verdict |
|---|---|---|---|---|
| (a) holds: enhanced air absorption *can* detach the deposition | yes | yes | yes | **Unanimous** |
| The K = 3 σz gain is the wrong morphology (elongated column, light partly above the measured shock, no dark gap); it must not be quoted as a gain | yes | yes | yes ("false positive") | **Unanimous** |
| K = 3 would fail the adoption rule even before the no-spoil checks (σz closer in 5/8 frames, rule ≥ 6/8) | yes | yes | yes | Unanimous |
| Direct VUV photo-ionisation cannot sustain an n_e excess in the hot (2–3.5 eV, ~1e25 m⁻³) contact layer: three-body recombination equilibrates in 10–160 ps | K − 1 ≲ 0.01–0.1 | K − 1 ≲ 0.03–0.08 at 100 µm | K ≈ 1.00; recombination beats the source by about 4 orders of magnitude | **Unanimous, three independent estimates** |
| The uniform K over all shocked air overstates any physical precursor | yes (location and magnitude) | yes (by tens to hundreds of times at 100 µm) | yes (n_e by 1e5–1e7 at 350–630 µm) | Unanimous |
| The bracket's failure falsifies "strong uniform pre-ionisation", not necessarily every local mechanism | yes | yes | partly: see the energy argument below | 2 + qualified |
| Early window (80 ns): at least 32–37 µm of the σz gap is instrumental or metric (R1) | yes | yes | yes, with analytic moments | **Unanimous** |
| Next step: an offline photon and ionisation budget on T060 snapshots, no hydro, before any coupled run | E5 | multi-frequency ray transport | E5 with a blackbody upper bound | **Unanimous** |
| Finish K = 10 under the pre-registered readings; exclude boundary-affected frames (> 610 ns) | yes | yes | yes | Unanimous |
| No K scan between 1 and 3; only a parameter-free physical model may follow | yes | yes | yes (lock recombination and Kirchhoff) | Unanimous |

## 2. Points raised by one reviewer, and my assessment
1. **Carbon's energy argument: the measured shock itself rejects strong detached air absorption.** Putting ~60 µJ of the pulse into a 22–40 µm air column above 100 µm drives a laser-supported detonation at ≳ 10 µm/ns. Fig. 3d shows 1.7–2.9 µm/ns.
   - **Assessment: accepted.** It is confirmed independently by both bracket members: +56% gas energy gives a shock 3× too far at K = 3, and K = 10 is at 1091 µm at plume 80 ns.
   - It means reading (a), as worded, describes a regime the measured shock forbids. This is the strongest single result of the review.
   - It does not exclude a modest lift of the deposition *within* the plume (tens of µm) that leaves the total gas energy nearly unchanged.
2. **Claude's radiative pre-heating channel.** The thin-NEC loss leaves the domain in the model, but VUV above 12 eV is absorbed within 20 µm to 2 mm of air.
   - Neither reviewer addressed it directly. Carbon's thermodynamic bound (a 1–3 eV field cannot push same-temperature gas above Saha) limits it to heating cooler air, which is consistent.
   - **Assessment:** keep it as part (iii) of E5 (energy re-deposition map). Carbon's energy argument caps its possible effect, so this is a low prior.
3. **Astra: decompose the K = 3 band-b light into Cu lines, air lines and continuum.** Carbon also names the N II 500–505 nm lines in band b. This is cheap, decisive about "who is seen", and adopted into E5.
4. **Carbon: a Cu I 510.55 nm metastable-lower-level self-absorption in the cooling near-face vapour as a dark-gap mechanism** (and spatter occlusion).
   - New, Cu-internal, and does not touch the air shock. Our imaging already includes LTE self-absorption, so the open question is a non-LTE metastable overpopulation.
   - Parked until the author's raw frames recalibrate the forward model, as Carbon recommends.
5. **Carbon: adoption-rule blind spots** (four of eight frames at 150–200 ns; |Δσz| blind to the centroid and the dark gap; one 300 ns gain). Astra makes the same point about frame independence.
   - **Assessment:** agreed for *future* PREREGs. Add the centroid height and the face/peak ratio as declared secondary readings. T065 stays on its declared rule.

## 3. Evaluation of the hypothesis
- **Motivation: sound.** E4 showed that only 4–8× the LTE n_e in the shocked air would move the absorption.
- **Mechanism test (T065):** the strong form does detach the absorption, (a), but it drives a laser-supported detonation that the measured shock forbids. Its σz gain comes from an elongated air column, not from the experiment's detached Cu core.
- **Physical magnitude:** three independent estimates agree that Cu-plasma VUV photo-ionisation gives K − 1 of order 0.01–0.1 in the hot layer and absolute n_e ≲ 1e21 m⁻³ in the cooler air. That is 4–6 orders of magnitude short for 1064 nm absorption.
- **Expected outcome:** the shock pre-ionisation route will be excluded at physical magnitude. E5 is the formal, parameter-free closure the supervisor asked for, and it costs hours of post-processing, not a new hydro run.

## 4. Decision (Claude; executed unless the user objects)
1. **T065:** finish K = 10 imaging and diagnostics. Read (b) and (c) as declared and exclude the boundary-affected frames. K = 3 stays reported, not judged.
2. **E5 (pre-register before computing, in PREREG):** an offline diagnostic on T060 snapshots, 20–145 ns solver. Parts:
   - (i) a VUV ray budget with an absolute blackbody upper bound (Y_Cu > 0.5 cells radiate B(T)) and the LTE Kramers + NIST-line emissivity, with N₂/O₂ total and ionisation cross sections from a cited fixed table;
   - (ii) Δn_e from photo-ionisation with three-body and dissociative recombination and O₂ attachment, giving the extra τ₁₀₆₄ in air and K_eff(r, z, t);
   - (iii) the re-deposited VUV heating map;
   - (iv) a band-b source decomposition (Cu lines / air lines / continuum) for K = 3 at plume 80 and 150 ns.
   
   The reading rule uses Carbon's internal gate, with no experiment data:
   - if the extra τ₁₀₆₄ in air stays < 0.05 even at the blackbody bound in 40–100 ns, the shock pre-ionisation hypothesis is **excluded at physical magnitude**;
   - if τ ≥ 0.2, or the bound allows a ≥ 20 µm z_abs rise, a parameter-free coupled model (T066, Carbon's specification) is pre-registered and **shown to the user before it runs**.
   
   Script written in the cloud; run on the workstation as a card.
3. **Instrument (E1′):** waits for the author's raw frames, background frame and d. Future rules judge new physics on 150–300 ns plus morphology (centroid, face/peak), in addition to the declared primary metric.
4. **Wording for the supervisor** (merged from Astra and Carbon): "The idea is well motivated: only 4–8× more electrons would be needed. A strong bracket shows that air absorption can lift the emitting region, but it drives a detonation the measured shock forbids, and its σz gain is an elongated air column, not the observed detached core. A parameter-free photon-budget calculation (E5) will close the question at physical magnitude."
