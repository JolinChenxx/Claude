# Consolidated review 2026-12-05 (astra high, carbon high, Claude) and decision: stop Fig. S4 after an offline image check
Sources: analysis_1205_claude.md (committed 8102db83 before the others were read), analysis_1205_astra.md, analysis_1205_carbon.md. Brief: brief_1205.md. Context: the authors' raw S4 images cannot be found (user).

## 1. Agreement
| Point | Claude | Astra | Carbon | Verdict |
|---|---|---|---|---|
| Good enough to stop hydro and physics development on S4 | yes | yes (thesis chapter now; narrower SI claim) | yes (qualified SI claim) | **Unanimous** |
| Robust claims: shock (0.082), σx after 150 ns (−7…+10%), post-pulse decay; zero fitting | yes | yes | yes | Unanimous |
| Not reproduced: early σz, aspect ratio, detached core / dark band; zc not claimable (face row) | yes | yes (sign of the height error unresolved) | yes (zc only with error bands) | Unanimous |
| Late decay too slow (τ 242–250 against 182 ns; L730/L300 0.160 against 0.107) | partly (called "within ~30%") | **yes, explicit** | **yes, explicit** | Add as a caveat |
| Do one offline image check first (E1′ items 1–2: face registration, edge response, PSF from σx(0/730)), cloud only, hours to ≤ 1 day | yes | yes (1–2 h + 2–4 h) | yes (~1.5 h, "decisive") | **Unanimous** |
| No further hydro or collisional-radiative runs on this dataset | yes | yes (needs an independent observation) | yes | **Unanimous** |
| Then pause | yes | yes | yes ("permanently on S4") | **Unanimous** |
| Selection risk: report every rejected mechanism; adoption-rule blind spots; chronology of amendments | yes | yes | yes (+ xc4/xgb4 missed the shock cutoff by 0.009) | Unanimous |

## 2. Points raised by one reviewer, and my assessment
1. **Carbon: a stationary optical-ghost lobe in the experimental frames** (rows 3–7, ~10% of the core peak, 0–180 ns, beyond the causal horizon), which drives the +53 µm σz jump at 30 ns.
   - **Checked by Claude** on data/exp/frames/high: the top rows (3–7) hold ~25 grey at 20–180 ns, lobe/peak 0.10–0.11, with a valley at rows 16–29 at 20–150 ns. It is already present at 20 ns, when the shock (~100 µm) cannot reach the top of the frame.
   - **Accepted** as an artefact of the published figure.
   - It enters only as a **secondary, pre-registered metric audit**. The declared primary metric stays as it is.
2. **Carbon: 8-bit saturation and the unclipped brightness trend.** The unclipped L_radiance log-RMSE is 0.42, not 0.28. Accepted: report both.
3. **Astra: centroid measured from the frame bottom.** Re-referencing to the face changes the apparent 300 ns zc gap from 175 µm to 46 µm, or −35…+60 µm over the bracket. Accepted, and folded into the face-registration step.
4. **Carbon: T068 at late times.**
   - Under the bound, σz(730) gives 118 µm against the experiment's 108, and L730/L300 gives 0.099 against 0.107.
   - Accepted **as a reported bound only**: "Cu I lower-level opacity can account for the late-tail dimming at most". It is not an improvement and not adoptable.
5. **Carbon: remaining shock-safe physical candidates** (vortex roll-up, in-plume absorption redistribution, 3D edge relief). Noted for the thesis outlook. They are not identifiable with JPEG-inverted S4 panels, and nothing is run.
6. **Carbon: report xg4 with xc4/xgb4** as a geometric-collimation bracket. Accepted for the final report.

## 3. Decision (Claude; per the user's instruction "if it is already good, pause")
1. **E1′b, an offline image and metric audit, pre-registered in PREREG_v0 before any of it is computed.** Cloud only; the workstation is not needed. Declared primary metric and verdicts unchanged; the outputs are a bound or audit table:
   - (a) face registration from the t = 0 occluded step (internal), with the bracket; zc and peak lift re-referenced to the face, with error bands;
   - (b) the admissible PSF / defocus range from σx(0), σx(730) and the face edge response (E1′ items 1–2); the primary metric re-scored across that range;
   - (c) the ghost lobe, by declared criteria, with σz reported with and without acausal rows;
   - (d) noise- and threshold-matched model metrics, and unclipped brightness;
   - (e) the T068 late-tail note.
2. **A final summary report for the supervisor:**
   - the claims, worded as in §1;
   - every mechanism tried, with its verdict;
   - the caveats, including the slow late decay and the ghost.
3. **Then pause.** The workstation is paused now: no workstation work is planned.
