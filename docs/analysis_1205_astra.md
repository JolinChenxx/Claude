# Independent analysis: gpt-6.2-astra high (desk PC), 2026-12-05 ~21:48 UTC+8. Condensed faithful summary
Thread: https://app.t3.codes/threads/3df5c583-38c1-4eb0-9e12-1f3bf05e6821/mcp%3A8d85d66e-eb55-4720-82aa-d4de329e6eec. Brief: docs/brief_1205.md at 8102db83. It did not read analysis_1205_claude.md.

**Recommendation: complete the pre-registered image check, then pause.** The work supports a thesis chapter on what the model explains and where it fails.
- **Narrower SI claim:** "At high fluence the model captures the lateral width of the band-b emission from 150 ns on and its overall fading after 300 ns. It stays too short early, fades too slowly, and misses the detached bright core."

## 1. Numbers, checked from the metric CSVs
- σx after 150 ns: median −1.6% (−6.7 to +9.6%).
- Mean |Δσz| over the 8 primary frames: 35.8 µm. The sign reverses late: 143 against 108 µm at 730 ns.
- Brightness decay time over 300–630 ns (log-linear fit): **242 ns simulated against 182 ns observed**, so the late decay is too slow.
- Brightness is relative only (one gain at 300 ns).
- Shock log-RMSE 0.082 under the adopted +28 ns clock.

## 2. Remaining work, ranked
1. **Register both images to the target face and measure the edge profiles** (1–2 h). Use the 10/50/90% rows at 150–740 ns and carry the face-row bracket.
   - The stored centroid is measured from the *frame bottom*.
   - At 300 ns, subtracting the ~12 experimental rows below the nominal face changes the apparent zc gap from 175 to **46 µm**. With face rows 60.4–69.3 it is **−35 to +60 µm**, so even the sign of the physical height error is unresolved.
2. **Finish the E1′ optical test** (2–4 h). Keep the PSFs compatible with both the edge profiles and σx(730). Then test whether a source inside the measured shock can reach σz(80). Expect a possibly broad admissible range. Keep 80 ns out of the calibration.

## 3. Instrument against physics
- A substantial imaging or measurement contribution to the 80 ns width gap; the cause of the dark band is still open.
- Shock-confined sources reach 111–116 µm against 148 µm observed, conditional on the sources, clock and processing.
- At 80 ns, 690 model pixels against 29 experimental pixels are ≥ 250/255 (near saturation), which complicates intensity-weighted widths.
- Ejecta occlusion could suppress near-face light without speeding the shock, but S4 alone cannot show it.
- Pre-ionisation fails on the shock; the Cu I opacity bound moves the face contrast the wrong way.

## 4. Reporting risks
- The adoption rule shows *relative* improvement. Four of the 8 frames cluster at 150–200 ns, both metrics depend on the axial width, and successive mechanisms were judged against the same figure.
- Report the rejected mechanisms alongside the adopted one, and the face/peak contrast alongside the widths.
- JPEG-derived intensities and the missing background frame limit inference.

## 5. Stop
Budget about one working day for the two image checks, then close the chapter with the resulting bounds. Further hydro needs an independent observation able to discriminate the mechanism.
