# Consolidated review 2026-12-03 (astra high, carbon high, Claude) and decision

Sources:
- docs/analysis_1203_opus.md (Claude), written before reading the other two;
- docs/analysis_1203_astra.md and docs/analysis_1203_carbon.md (desk PC; condensed summaries, links inside);
- brief: docs/brief_1203.md.

## 1. Agreement
| Point | Claude | Astra | Carbon | Verdict |
|---|---|---|---|---|
| Adopt T060 as the effective rim model if G0wrr agrees | yes | yes | yes, as a reduced nozzle model | **Unanimous**, conditional on T061 G0wrr |
| T058a (leaky walls) must not be used quantitatively | yes | yes | yes | Unanimous |
| The 80 ns shortfall cannot come from the crown (spatter 5–7 µm until 90 ns) | partly (curtain occlusion ranked first) | yes | yes | **2 against 1: the curtain is downgraded to a ≥130 ns bracket** |
| The forward model is a first-order systematic for σz and the dark gap | P1/P2, risk 4 | test 1 | test 1 plus an analytic ceiling | **Unanimous** |
| An absorption-front rise (LSC/LSDW, pre-ionisation) is the physics route to a dark gap | rank 2 | rank 1, with rim deflection | rank 1 | Agreed: test by diagnostic first |
| Add secondary metrics: the 80–300 ns σz increment, the absolute error at 80 ns, near-face contrast or trough depth | — | yes | yes | Adopted as reported metrics (PREREG below) |
| The hand-over or the one-cell wall width could inject pseudo-momentum: compare axial momentum and near-wall flux on G0wr and G0wrr | — | yes | yes | Adopted into the T061 report |
| A ring on a flat face is not a sunk crater (knife edge at z = D) | — | partly | yes, test 3 | Adopted: T063 |

## 2. New fact checked after the reviews (R1, scripts/sigma_reach.py; PREREG "R1" declared before computing)
- **Matched vertical window.** The model frame has every row above the face. The experimental crops have 12 rows below the face (row 68).
  - Recomputing the experimental σz on the rows at and above the face lowers it by only 3–7 µm at 80–300 ns (148 → 145 at 80 ns, 151 → 146 at 300 ns). With the extreme bracket row 60.4 it falls by 12–17 µm.
  - **The window difference is not first-order** at the transferred row.
- **Reachability: Carbon's ceiling claim is confirmed and sharpened.** Through the production blur (uniform disk, R = 218 µm), the hard cut at the face, the 81 × 84 frame and the same frame_metrics, place any emission inside the measured Fig. 3d shock (plume clock = experiment clock):

  | plume clock | shock R (µm) | experiment σz | best single region inside the shock | most extreme two-layer split (face + shock top) |
  |---|---|---|---|---|
  | 80 ns | 232 | 148 | 111 | 116 |
  | 150 ns | 351 | 144 | 124 | 149 |
  | 200 ns | 400 | 148 | 133 | 165 |
  | 300 ns | 491 | 151 | 156 | — |

  - **At 80 ns no emission confined inside the shock can reach the experimental σz with this imaging model.** At 150–200 ns only a strongly bimodal face-plus-top split reaches it, which is not the detached single core seen in the experiment.
  - A near-face dark gap of up to 100 µm, cut from the model frames, raises σz by only 2–6 µm.
  - **Reading:** the early part of the primary window (80–200 ns) carries an instrumental or metric component that hydro physics cannot close. One or more of the following is off for S4: the PSF form (uniform disk against core + halo, possibly anisotropic), the defocus value, the vertical scale or crop, the 8-bit rendering of the published frames, or the clock.
  - This agrees with the author's caution about early frames. It does not change any verdict; the rule stays as declared.

## 3. Decision (Claude; executed today unless the user objects)
1. **T060 adoption:** wait for T061 high_xg4_G0wrr, under the declared rule. Its report adds the axial-momentum and near-wall Cu-flux comparison on G0wr and G0wrr.
2. **E1, instrument model (cloud, first):**
   - Pre-register an S4 PSF calibration from the 0/20/30 ns frames only, plus the shock-consistency bound above. Candidates: uniform disk, Gaussian core + halo, anisotropic disk.
   - Choose the form that reproduces the early experimental σx, σz and below-face fraction, then apply it unchanged to all runs.
   - The adoption rule is judged under both the current and the calibrated PSF, and both are reported. No retroactive change.
3. **E2, T063 sunk growing crater (workstation, 1 G0wr run):**
   - Solid for all r ≥ R(t), z < D(t), conservative via the v1x4 hand-over; the side-view knife edge at z = D(t).
   - Tests the coordinate-lift artefact Carbon raised. If σz falls by more than 8 µm against T060, T060's gain was partly a lift artefact.
   - Pre-registered below.
4. **E3, secondary metrics on every existing and pending set** (post-processing): the 80–300 ns σz increment, the absolute error at 80 ns, the near-face trough depth (minimum below the peak over the peak), and the species split by height (Cu I / Cu II / continuum). Reported, not judged.
5. **E4, absorption-front diagnostic on T060 xg4 snapshots:** ne(z) and α1064(z) above the face, and the pre-ionisation an LSC wave would need. If it is within 10× of the model's ne, pre-register a pre-ionisation bracket.
6. **Dropped or deferred:**
   - the spatter-curtain occlusion as an 80 ns explanation (kept as a ≥130 ns bracket inside E1);
   - full radiation transport (UB-a falsified it as the main lever; UB-b only reported);
   - 3D (later, for the late decay);
   - CNT condensation (after the shape).
