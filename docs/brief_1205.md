# Review brief 2026-12-05: is the Fig. S4 reproduction good enough to stop?

**Project:** reproduce, by simulation, Fig. S4 (SI) of Chen et al., *Laser Photonics Rev.* 2025, 19, 2400388. The figure shows band-b (510 ± 12 nm) side-view emission of the Cu plume from 1064 nm ns-laser ablation at high fluence, 29 frames from 0 to 740 ns. Repository: branch `ws`. All decisions are in docs/DECISIONS.md; every mechanism was pre-registered in docs/PREREG_v0.md.

**Rules that bind:**
- no tuning to the comparison data; physics only;
- a PREREG before every new mechanism;
- low fluence is reference only.

**New fact (user, 2026-12-05):** the authors' raw S4 images cannot be found. Nothing beyond the published figure is coming: no raw frames, no background frame, no face row, no lens–target distance d. The user asks: if the work is already good, pause.

## 1. Adopted model and imaging chain
- **Model:** PLUTO 2D axisymmetric LTE hydro (v1rs + v1u) plus a growing crater with conservative walls (T060 high_xg4_G0wr). Domain 1200 × 1500 µm, 800 ns.
- **Convergence:** the G0wrr member (T061) agrees within 2.5% in σz.
- **Imaging:** v2r, a forward model of band-b radiance with self-absorption, Stark broadening and a rim shield. Then a defocus disk R = 218 µm (500 µm defocus) and one gain set at 300 ns.
- **Clock:** solver time = plume time + 28 ns (+28 ns offset, pre-registered from Fig. 3d).

## 2. Model against experiment (band b, self-absorbed, primary rim)

| t (ns) | σx exp/model (µm) | σz exp/model (µm) | zc exp/model (µm) | L/L(300) exp/model |
|---|---|---|---|---|
| 30 | 117 / 134 | 146 / 80 | 326 / 122 | 1.00 / 1.51 |
| 80 | 131 / 144 | 148 / 94 | 364 / 147 | 1.26 / 1.80 |
| 150 | 132 / 138 | 144 / 105 | 351 / 166 | 1.29 / 1.49 |
| 200 | 141 / 141 | 148 / 114 | 378 / 182 | 1.40 / 1.27 |
| 300 | 141 / 140 | 151 / 128 | 392 / 217 | 1.00 / 1.00 |
| 400 | 145 / 141 | 148 / 132 | 399 / 232 | 0.54 / 0.63 |
| 500 | 145 / 135 | 152 / 141 | 412 / 259 | 0.37 / 0.41 |
| 630 | 131 / 129 | 131 / 142 | 410 / 281 | 0.19 / 0.25 |
| 730 | 110 / 121 | 108 / 143 | 434 / 292 | 0.11 / 0.16 |

**Summary:**
- σx after 150 ns: median −1.6%, range −7 to +10%.
- Brightness trend L(t)/L(300): log-RMSE 0.23 after 150 ns, 0.28 over all frames.
- Shock against Fig. 3d (21 points to 800 ns): log-RMSE 0.082, against a limit of 0.10.
- σz is too small early: by 50–65 µm at 30–80 ns, 25–40 µm at 150–300 ns, and converged by about 450 ns. Late, σz is too large: 143 against 108 µm at 730 ns.
- Primary-window score, 8 frames 80–300 ns: mean |Δσz| 35.8 µm, mean |Δ(σz/σx)| 0.28. The model's aspect ratio is 0.65–0.91; the experiment's is 1.05–1.13.
- Absolute heights (zc, peak lift) carry a face-row uncertainty of about ±80 µm. The face row is not given; it was transferred from the figure, bracket rows 60.4–69.3. So the ~180 µm zc offset is only partly real. σz and σx are the robust metrics.
- Morphology: the experiment shows a detached, round bright core with a darker band near the face. The model is brightest at the face (no dark gap).

## 3. What has been tested (all pre-registered)
Adopted along the way:
- v1rs (radiation + source physics);
- v1u (extended charge ladder);
- the rim shield;
- the growing crater, which pulls the early plume off the wall and is the first mechanism to move toward the experiment.

Rejected or excluded:
- phase-explosion source (withdrawn);
- rigid melt crowns (over-collimate; rejected);
- ionisation lag (v2n; tens of % aloft, not ×5–10);
- radiation transport / thin-loss redistribution (T059; excluded as the main cause);
- sunk crater (withdrawn: geometry artefact);
- shock pre-ionisation:
  - T065 bracket at K = 3/10: absorption detaches, but the shock is ruined and the light forms an air column;
  - E5 parameter-free VUV budget: τ_extra ≤ 6e-3 at the blackbody bound, excluded;
- Cu I non-LTE lower-level self-absorption (E6 Phase A, statistical-weight upper bound): peak lift unchanged, face/peak +2–6% (wrong way), σz worse; excluded.

## 4. Instrument
**R1 (review_1204):** with the stated optics (NA ~0.4, 500 µm defocus) any emission confined inside the measured shock gives at most σz ≈ 110–116 µm at 80 ns. That is 32–37 µm of the 54 µm gap.

**E1′ (declared 2026-12-03):** the PSF may be constrained only by experiment-internal or instrument information:
1. the vertical edge response of the experimental frames at the occluding face, 150–740 ns;
2. σx at 730 ns;
3. author instrument data. This is now known to be unavailable.

Items 1–2 need no author data and have not been done.

## 5. Questions for each reviewer (independent, about one page)
1. Given the data that will ever exist, is the reproduction good enough to stop: for a thesis chapter, or the SI-level claim "the model reproduces the S4 plume size and decay"? What exactly can be claimed, and with which caveats?
2. Is any remaining step cheap, decisive and possible with the available data? For example E1′ items 1–2, an experiment-internal PSF and face-row calibration. Or is it diminishing returns? Rank, with time cost.
3. Is the early σz and morphology gap more likely instrumental, missing physics, or a mix? Do the exclusions so far leave any plausible physical candidate that does not break the shock?
4. Risks in reporting: overclaiming, the adoption rule, the selection effect of many mechanisms tried, and the face-row uncertainty.
5. Recommendation: pause now / do X first, then pause / continue with Y.
