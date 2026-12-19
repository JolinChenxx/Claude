# Independent analysis: gemini-4-carbon high (desk PC), 2026-12-05 ~22:08 UTC+8. Condensed faithful summary
Thread: https://app.t3.codes/threads/3df5c583-38c1-4eb0-9e12-1f3bf05e6821/mcp%3A292e4a1a-caa7-42c9-a4d7-7a529a98a82b. Brief at 8102db83; it did not read analysis_1205_claude.md. Numbers are its own, recomputed from the archived files; several are prototypes, not yet checked by Claude.

## 1. Claims
**T060 is good enough to stop hydro and physics development,** for a thesis chapter and for a *qualified* SI claim. Not "reproduces the S4 plume size and decay" without qualification.

**Supported:** with zero fitting, the model gives
- the Fig. 3d shock (0.082, n = 21, +28 ns);
- σx after 150 ns (median −1.6%, −6.7 to +9.6%);
- the overall post-pulse decay within ~25% (8-bit L/L300 log-RMSE 0.23 after 150 ns).

Pre-ionisation (E5) and thin radiative redistribution (T059) are falsified.

**Caveats missing or soft in the brief:**
1. **Early 8-bit clipping:**
   - with the gain at 300 ns, 594–906 model pixels saturate at 20–80 ns, and S4 itself saturates at 50–160 ns;
   - the unclipped linear L_radiance/L_radiance(300) has an all-frame log-RMSE of **0.421**, not 0.281 (2.19 against 1.00 at 30 ns).
2. **Late decay ~37% too slow:** P1_tau over 300–630 ns is 249.7 ns against 182.2 ± 9.5 ns, which gives L730/L300 0.160 against 0.107.
3. **The T061 convergence check reaches only 580 ns** (Δσz −2.9 to +3.2%; no 610–740 ns frames).
4. **Morphology and data:** the model is wall-bright (face/peak 0.90 → 0.55 over 80–300 ns). The S4 frames are inversions of JPEG-compressed jet pseudo-colour, not linear counts.

## 2. Cheap offline steps (~2.5–3 h, prototyped on archived files)
1. **E1′ items 1–2 plus a causal/window/noise-matched metric audit (~1.5 h, decisive):**
   - σx(0) = 107.8 and σx(730) = 110.3 µm, with noise truncation, pin the defocus disk to **R = 205–225 µm (d = 470–515 µm)**. That validates R = 218 µm without author data.
   - The t = 0 occluded step (results/surface/surface_rows.csv) gives an internal surface estimate, lower50_row = **70.3** (10–50% edge blur 62 µm). This is tighter than the transferred 68.0 (bracket 60.4–69.3).
   - **Noise-matched model metric** (experiment threshold > 7 counts, noise 2.97, at 730 ns): σz(730) 143.1 → **130.6 µm**.
2. **Forward jet-LUT + JPEG round trip on the T060 frames** (~1 h) bounds the dark-blue wing distortion (lut_dist_p95 15–20) and the integer-noise flips. The noise flips make the experimental σz jump 152 → 127 → 144 → 108 → 135 µm over 500–610 ns.
3. **Report T068 (E6 bound) at late times** (0.5 h, no code). At 730 ns, where 90% of the light is Cu I, the bound gives σz 143.1 → 117.9 µm (102.2 noise-matched; experiment 108.0) and L730/L300 0.160 → 0.099 (experiment 0.107). This bounds the late-tail error without Phase B.

## 3. Instrument against physics
**~70–80% of the σz deficit is instrumental or metric; the missing near-face dark band (80–300 ns) is genuine missing physics.**
- **Claimed artefact in data/exp/frames/high:** a stationary secondary lobe at rows 3–7, column ~35.
  - Height and shape: z ≈ 650–695 µm above row 68, 6 px off axis, σx ≈ 111 µm.
  - Brightness: 8.8–10.8% of the core peak over 0–180 ns, separated from the plume by a dark valley at rows 16–29. It is absent at low fluence.
  - At 30/80 ns it lies 350/236 µm above the causal horizon R_shock + R_psf. That makes it a likely ~9% optical ghost.
  - At 20 ns the valley stays below the 3σ mask. At 30 ns it bridges (mask 2243 → 3611 px), causing the **+53 µm σz jump** to 145.8 µm.
  - Zeroing acausal rows (z > R_shock + 218 µm) plus R1 face cropping (row ≤ 68) cuts the 80–300 ns mean |Δσz| from **35.8 to 13.3 µm**. R1 alone gives 31.6; a ghost-immune 15%-of-peak core metric gives 7.4.
- **The remaining physical gap is real:** the S4 core is at z ≈ 195–220 µm at 80–150 ns (face/peak ≈ 0.20), whereas T060 has z50 100–119 µm (blurred face/peak 0.90 → 0.73).
  - Shock-safe candidates: (i) starting-vortex roll-up and rim shear entrainment (damped by adiabatic walls on a 2D grid); (ii) modest in-plume (20–60 µm) redistribution of early absorption via nanoclusters; (iii) 3D pressure relief at the d ≈ 500 µm sample edge.
  - None is identifiable against JPEG-inverted S4.

## 4. Reporting risks
- **Sequential selection across 201 runs.** PREREG prevents parameter fitting, not adaptive branching against the same figure. Static crater xc4 (shock 0.109) and crater + crown xgb4 (0.109) missed the cutoff by 0.009, while xg4 (0.082) passed. Report xg4 as an effective geometric-collimation bracket, alongside xc4/xgb4.
- The adoption-rule blind spots, and the chronology of window and normalisation amendments, must be stated.
- **Face row and clock** (±45–80 µm; S4–3d t0 skew δ = 0–28 ns) are not identifiable. Report zc only with error bands.

## 5. Recommendation
Do steps 1–3 (~2.5–3 h, post-processing only) to add one instrument and metric-hygiene table plus the T068 late-tail note. Then **pause permanently on Fig. S4**. No further hydro or collisional-radiative runs on this dataset.
