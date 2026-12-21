# 1221-N · Paper figures 2–5 at 5baeb97d

**Corrections required before publication.** I checked the PNGs and PDFs against the scripts, source arrays, logs and [plan v2](../../docs/PAPER_FIGURE_PLAN.md#L36). The numerical checks below identify what to retain when correcting the figures.

### Fig. 2

- **Restore the missing temperature scale and identify the overlays.** [The bar](../../scripts/paper_fig2.py#L72) starts at 175.5 mm on a 175 mm page. Both outputs lose it entirely. Put it inside the page and mark both saturated ends of log₁₀(T/K), 2.4–4.6. Identify the left Cu mass-fraction contours (0.1, 0.5, 0.9), right per-frame normalised numerical schlieren and dashed outermost ≥1.3 p_amb ray proxy **on both halves** ([implementation](../../scripts/hero_figure.py#L155)). The axial shock in (c) uses a different definition.
- **Show the data included in the shock score.** [The 700 µm ceiling](../../scripts/paper_fig2.py#L110) cuts off the model after ≈634.5 ns and hides three scored observations (688.6, 738.9, 756.1 ns). The log-RMSE **0.09624 on 21/23** is correct. Show all 23 with bounds at least 950 ns × 850 µm, ending the model at 772 ns, or show all 21 supported points and identify the two later ones explicitly. Keep the annotation clear of the data.
- **Define the camera threshold and provenance.** In (b) write “T101 pixels ≥250/255”. The [registered count](../../src/lipsim/pipeline/metrics.py#L21) reproduces exactly at 552, 756, 474, 0, 0, 0. Counting only 255 gives 536, 740, 436, 0, 0, 0. Keep the reconstruction and gain. State that 0/20/30 ns informed defocus and that (d) uses S4 frame measurements and masked 8-bit L. Identify it15 as an unconverged one-way reference and disclose the old table warning in the caption or linked methods.

### Fig. 3

- **Correct the blanket 0.125 µm label and add the missing F warning** to [the figure](../../scripts/paper_fig3.py#L133) and [caption notes](fig3.notes.md). F at 302 ns uses 0.5 µm samples at z ≥112 µm. Its raster top at f > 0.5 is 111.84 µm versus native H_any 123.53 µm. The tall view misses the tip through undersampling. Give the 0.125 µm near spacing and distinguish the nearest-cell 0.0625 µm display raster.
- **State the crop consequence.** At X 502 ns the highest visible liquid centre is only 39.59 µm. The full sampled top is 91.22 µm near r = 122.8 µm. Retain the actual times and offsets in the notes. Define +1/+3/+18 as connected regions wholly outside the view within each export, independent of native piece counts. Label the shared X pool and illustrative shifted absolute pressure. The planned face-drive panel (d) remains absent.

### Fig. 4ab

- **Replace “Experiment values exist only for the rise speed”.** Use “Vertical references apply only to rise speed (digitised OLS 293.3 m/s, published 344 m/s). RMSE uses Fig. 4e1 heights. Plateau residual is mean H_any over 480–640 ns minus 160 µm.” Keep [all eight n/a entries](../../scripts/paper_fig4.py#L26). The F L12 and archived F L13 curves end at 234 and 344 ns. State that late X heights remain grid-sensitive. The [L11 flicker](../T104/NOTES.md#L41) is present in the log.

### Fig. 5

- **(a) Separate the two axis encodings in the key.** Dots on the curves mark signed mean pressure, pale unmarked lines the integral. Move the F value clear of the upper border. The signed trapezoids are correct at **0.05441175 / 0.21690683 Pa·s** (X L13 / F L11). Mark the common comparison in (a–c) at gas 499.493 ns, VOF 502 ns, from gas 79.498 ns. Only F continues to gas 759.497 ns.
- **(b) Restore the sensitivity and time-specific thickness comparison.** Keep `K_up_gen`, `S_lo_gen`, `S_up_gen` and add `S_up_norad_gen` (X/F 0.02475/0.07903 µm at comparison). Identify the common 4.73 MJ/kg assumption. Replace the [full-width V/A lines](../../scripts/paper_fig5.py#L60) with comparison-time markers or plot the two row histories. Minimum and highest-piece proxies coincide at comparison (0.08110/0.14508 µm respectively for X/F), but vary with time. Omit the initial zero on log axes and state it explicitly instead of drawing from a fictitious 10⁻⁵ µm. Earlier heating and individual fragment removal remain unresolved.
- **(c) Align the inventory and capacity horizons.** The common it15 inventory agrees exactly on overlapping X/F rows. Append the F-file gas sample at 759.497 ns (1.46523 ng) or end all curves at the common comparison. Mark 0.5073 and 1.7438 ng versus 1.52759 ng (33% and 114%) there. F's last point is 1.8574 ng. Call these energy-limited capacities.
- **(d) Correct “piece mean speed” to “magnitude of piece-mean velocity”.** [The code](../../spatter/crown.c#L509) volume-averages components within each piece before taking the norm. Equal weight per pool = 0 piece and counts 26/29/37/32/31 are correct.

**All four PDFs.** Enforce the plan's 6 pt minimum for ordinary text. Overrides shrink labels to 4.8–5.8 pt, and the Fig. 4 footnote extends below the PDF page. Keep experiment squares black per §0 and distinguish the three frame-derived series in 2(d) unambiguously. Include data or revision provenance in the captions.
