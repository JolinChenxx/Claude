# Independent analysis: Claude (commander), 2026-12-05 ~21:40 UTC+8, written before reading astra and carbon
Brief: docs/brief_1205.md.

## 1. Good enough to stop? Mostly yes, with a precise claim
**Reproduced, and robust to the unknown face row:**
- the shock trajectory (log-RMSE 0.082 against Fig. 3d, 21 points to 800 ns);
- the lateral plume size after 150 ns (σx −7 to +10%, median −2%);
- the brightness decay L(t)/L(300) after 150 ns (log-RMSE 0.23; the 300→630 ns decay is within ~30%);
- the vertical size from ~400 to 630 ns (σz within 10%).

These use no tuned parameter. Every model change passed a pre-registered rule.

**Not reproduced:**
- The early vertical extent. σz is short by 50–65 µm at 30–80 ns and 25–40 µm at 150–300 ns, so the aspect ratio is 0.65–0.91 against 1.05–1.13.
- The detached round core with the near-face dark band.
- Late (≥ 700 ns), σz is too large by about 35 µm. The experiment dims there into noise (8-bit frames, L730/L300 ≈ 0.1), so its σz is the least reliable.

**Defensible claim:** "A parameter-free LTE hydro + forward-imaging model reproduces the shock, the lateral size and the decay of the S4 plume. It under-predicts the early vertical extent. At least 60% of the 80 ns gap is incompatible with any emission confined inside the measured shock under the stated optics (R1), so it is at least partly instrumental. Two candidate physical mechanisms for the remainder, shock pre-ionisation and Cu I non-LTE self-absorption, are excluded quantitatively."

Absolute heights (zc, peak lift) must not be claimed: the face row is uncertain by about ±80 µm.

## 2. Remaining cheap, decisive steps, ranked
1. **E1′ items 1–2: an experiment-internal PSF check (cloud only, ~1 day, no workstation).**
   - Blur is applied after transfer to the stored radiance stacks, so a new PSF needs no re-imaging. Only camera.blur and the metrics are re-run on existing frames_b_sa.npz.
   - Constrain the PSF wings only by (1) the vertical edge response of the experimental frames at the occluding face, 150–740 ns, and (2) σx(730 ns), exactly as declared on 2026-12-03. Then re-score σz in the primary window.
   - **Value:** it turns "partly instrumental" into a number.
   - **Risks:**
     - 8-bit PNG frames with possible compression may not resolve faint wings. If so, declare the instrument unresolved, as E1′ already allows.
     - It must not be steered by σz. The declaration forbids that.
2. **A final summary report** for the supervisor: what is claimed, what is excluded, the caveats. Half a day, cloud.
3. **Not worth it now:**
   - a two-temperature model (several days). Carbon's energy argument already caps any strong detached absorption, so its prior is low;
   - a non-LTE collisional-radiative Phase B: the bound was null;
   - more crater or crown variants: diminishing returns.

## 3. Instrumental or physics?
- A mix, with the instrument the larger proven part (R1: 32–37 of 54 µm at 80 ns).
- **Physical candidates left that do not break the shock:**
  - spatter or droplet occlusion of the near-face view. This is morphological and instrument-like; it could create the dark band, but needs spatter data we do not have;
  - two-temperature heating in the contact layer, ruled out at large magnitude by energy.
- None of these can be tested decisively with the published data alone.

## 4. Reporting risks
- **Selection effect:** many mechanisms were tried. Mitigation: every one was pre-registered, and all verdicts are reported, including the failures. Only three model changes were adopted, each by a declared rule; the growing crater has a convergence member.
- **Adoption rule:** the 8 primary frames are clustered (four at 150–200 ns), and |Δσz| is blind to centroid and morphology. Report per-frame tables, not only the score.
- **No quoting** of bracket members (K = 3) or bounds (E6: L730/L300 0.099) as improvements.
- **The clock offset (+28 ns)** was pre-registered from Fig. 3d. State it.

## 5. Recommendation
Do E1′ (1–2) in the cloud (~1 day), then write the final report, then **pause**. If E1′ finds the frames cannot constrain the wings, pause right after the report.
