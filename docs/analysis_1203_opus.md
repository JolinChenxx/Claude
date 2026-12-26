# Independent analysis (Claude), 2026-12-03 03:4x, written before reading the desk-PC analyses (brief: docs/brief_1203.md)

## 1. Remaining gap: ranked causes

### 1.1 What σz actually measures here
- The S4 blur is a uniform disk of radius 218 µm, about 109 µm RMS per axis. The frame ends about 140 µm below the face, so the lower part of every blurred source is cut by the frame edge and by occlusion.
- So the measured σz is not an intrinsic width. It mainly measures **how far above the face the light sits**:
  - light near the face is clipped from below, which lowers σz;
  - light 100–200 µm up keeps both tails, which raises σz.
- The experimental σz is flat at about 148 µm from 80 to 300 ns while the plume grows. That says the light sits high and away from the face from 80 ns on, which is the visible "dark gap".
- The model's σz rises from 94 to 128 µm because its light slowly leaves the face (z10 stays at 16–28 µm).
- **So the remaining gap is mostly "too much band-b light within about 0–50 µm of the face", not "plume too short".** T060 already moved z50 up by 35–50 µm; what remains is the bottom tail.

### 1.2 Candidates, ranked
1. **Occlusion of the near-face plume by the molten spatter curtain (imaging, first order).**
   - Fig. 4e1 measures the spatter top at 22 µm at 130 ns, 52 µm at 180 ns and 82 µm at 300 ns. In side view, an opaque liquid/droplet sheet rising around the rim hides the part of the plume inside it and behind it.
   - The current rim shield occludes only by the crater ring, which is 5 µm high. The crown hydro walls were rejected because they spoil the shock and σx.
   - Occlusion alone acts only on the image, not on the hydrodynamics, so it cannot spoil the shock. It removes exactly the near-face light the experiment lacks, and its height grows in time as the dark gap does.
   - Order of magnitude: removing the light below 50–80 µm (about 20–30% of band-b power in T055 at 150–300 ns, from the T057 layer split) shifts the centroid up by about 30 µm and cuts the clipped lower tail. Expect σz to rise by 10–25 µm.
   - Uncertainty: the curtain radius and opacity. Bracket the radius from the melt radius to twice it, and take the opacity as fully opaque or as a droplet-sheet transmission.
2. **Laser-supported absorption front in the vapour/air above the face (physics, first order early, uncertain).**
   - At about 1.75 GW/cm² with Cu vapour seeding, a laser-supported combustion wave is plausible. It would move the hot, luminous region up at km/s: 100–200 µm in 50–80 ns, which is the right height.
   - The model absorbs 97% within 10 µm (T049). The air above stays weakly ionised in LTE with no radiative preheating.
   - This is the physical route to a real dark gap. But it needs either non-LTE or photo-preionisation physics: costly and with risk of tuning.
3. **Real crater depth and radius larger than the 1D target model gives.**
   - The 1D model has no lateral melt flow. Recoil expulsion deepens and widens the crater, and T060 shows that collimation scales with early wall height.
   - Testable without tuning only if a measured crater profile exists. Ask the author for the post-shot crater depth and diameter.
4. **Missing Cu III+ line emission.** It would add light where it is hottest, at the near face early. Wrong direction for the dark gap; low.
5. **3D / turbulent mixing.** It affects the late decay and σx more than σz at 80–300 ns. Low for this gap.
6. **Specular reflection in the molten surface.** The mirror image would appear below the face row. The observed dark gap near the face argues against a strong reflection. Low.

### 1.3 Late decay (0.160 against 0.107)
- Better than T055 (0.208), but still too slow. Band b is 90% Cu I at 730 ns.
- Candidates are as before: Cu condensation (classical nucleation theory) or cooling by mixing. Second priority after the shape.

## 2. Is the T060 adoption defensible?
- **Yes, if the G0wrr member agrees.** The geometry comes from the model's own melt history, the walls are now conservative, and every pre-declared check passes with margin (shock 0.082, σx ±5%).
- Before trusting it, check:
  1. **Hydro against occlusion.** Compare xg4 with T055 on the unmasked image set (image_v2u_t28) as well as the rim-shield set. If the gain survives without the rim shield, it is hydrodynamic and not an occlusion artefact.
  2. **Sensitivity to the ring width,** max(D, Δr): G0wrr halves Δr, so it partly tests this.
  3. **The measured waveform member** (T061 wfxg4) should keep the sign of the gain.
  4. **The Cu residual of the static crown** (−0.29% at 200 ns): within the rule, but it should be understood before any crown result is used.

## 3. Next tests, ranked

| # | Test | Change | Expected signature if right | Cost | Rule |
|---|---|---|---|---|---|
| P1 | Spatter-curtain occlusion (imaging only) | Opaque annulus at r_c ≤ r ≤ r_c + 5 µm with height h(t) from Fig. 4e1, applied as an occluder in the forward model. r_c bracket: R_melt, 1.5 R_melt, 2 R_melt. Applied to T060 xg4 and to T055 (control) | σz +10–25 µm, z10 of the visible light above 50 µm after 180 ns, σx unchanged; the shock is untouched by construction | Imaging only: 3 radii × 2 runs × about 1–2 h at 16 workers | Pre-register as a forward-model completeness item. Adopt only if all three radii move the primary window the same way (bracket, not fit) |
| P2 | Hydro/occlusion split for T060 | Metrics on the existing unmasked sets | Primary-window gain ≥ 50% of the rim-shield gain | Post-processing, minutes | Diagnostic |
| P3 | Absorption-front diagnostic | On xg4 snapshots at 30–110 ns, the ne(z) needed for α1064 ≳ 1/(50 µm) against the model's ne in the shocked air; the photo-ionisation rate a 50–100 kK face layer would need | Decides whether an LSC wave is energetically and ionisationally possible. If the required ne is within ~10× of the model's, go to a pre-registered preionisation bracket | Cloud, about 2 h | Diagnostic only |
| P4 | Cu condensation (classical nucleation theory) for the late decay | Nucleation and growth sink below the saturation curve, registry σ_Cu and p_sat | L730/L300 toward 0.107; no change before 200 ns | Code about 1 day; 1 run | Current rule, on top of the adopted geometry |

The order is P2 (free) → P1 (cheap and decisive for the dark gap) → P3 → P4.

## 4. Methodology risks
1. **Forking paths.** Many mechanisms are now tested against the same 8 frames. Keep the pre-registration strict, and judge P1 as a bracket, not a fit.
2. **Coupling of the rim-shield occlusion and the hydro gain.** The rim shield was adopted on a different geometry. Report both the masked and unmasked sets for every run.
3. **Wall-model history:** all wall verdicts before v1x4 are void and must not be quoted as evidence.
4. **The flat experimental σz may be partly instrumental** (blur plus frame clipping). Check that σz is sensitive to source height in the forward model by moving a synthetic point source up and down, so it is clear which σz values are reachable at all.

## Addendum (03:5x): P2 done on the existing sets
- Mean |Δσz| / |Δ(σz/σx)|, T055 → T060 xg4:
  - rim shield +28 ns: 52.6 → 35.8 / 0.396 → 0.281;
  - wide rim +28 ns: 51.7 → 35.6 / 0.397 → 0.286;
  - unmasked, zero offset: 56.8 → 41.6 / 0.423 → 0.321.
- Without any rim occlusion, the σz gain is 15.2 against 16.8 µm with it. **About 90% of the gain is hydrodynamic**, not an occlusion artefact.
