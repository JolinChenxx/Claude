# Paper figure captions — draft 2 (2026-12-23)

Numbering follows docs/PLAN_1228.md section 4. Files are in `results/PAPER_1228/`. Run names and other internal codes appear only in the "Sources" lines, never on a figure.

| Figure | File | Script |
|---|---|---|
| 1 Framework | `fig1_framework` | `scripts/paper_fig1.py` |
| 2 Plume against experiment | `fig2_plume` | `scripts/paper_fig2.py` |
| 3 Energy and copper paths | `fig3_attribution`, `fig3_attribution_outcomes.csv` | `scripts/paper_attribution.py` |
| 4 Melt pool and spatter fields | `fig4_liquid_fields` | `scripts/paper_fig3.py` |
| 5 Spatter height | `fig5_spatter_height`, `fig5_spatter_height_metrics.csv` | `scripts/paper_fig4.py` |
| S Coupling diagnostics | `figS_coupling` | `scripts/paper_fig5.py` |
| S Plume comparison sheet | `plume_sheet` | `scripts/paper_plume_sheet.py` |

**Time convention, all figures.** Times are on the experiment clock, solver time − 28 ns. The 28 ns offset was fitted to the high-fluence shock radii of Fig. 3d of the experimental paper. Agreement with those radii before 150 ns is therefore not an independent test. Cumulative quantities start at the solver start, 28 ns before the origin of the axis. "Experiment" is Chen et al., Laser Photonics Rev. 2025, 19, 2400388, at 105 J/cm².

**Status of the plume run used in Figs. 2, 4 and 5.** The exchange between target and plume is not converged in this run: the relative wall-pressure residual is 0.457 (limit 0.10) and the absorbed target energy differs by −6.5% between the two models (limit 5%). Heat conduction in the gas was inactive because of a program defect. These figures are to be redrawn when the corrected, coupled run is available. Until then the captions must keep this statement.

---

**Figure 1. Problem and computational framework (schematic, not to scale).**
(a) A 1064 nm pulse of 60 ns full width at half maximum strikes a copper target and produces a melt pool, a plasma plume, a shock wave and molten spatter. The experiment records plume emission with a 10 ns gate and, separately, pump–probe shadowgraphs at 515 nm.
(b) The target model gives the copper vapour and its energy to the plume model and receives the surface pressure and the laser light that reaches the target. The plume state gives the simulated camera images and the pressure on the liquid. The melt history comes from the target model.
(c) Exchange between the plume and the resolved liquid. Only the pressure on the liquid is applied. Heat to the liquid and copper evaporation are evaluated afterwards. The effect of the moving liquid surface on the gas is not included.

Limitations: the liquid returns no mass, energy or shape to the plume. The model is axisymmetric, so detached liquid off the axis is a ring; the spots in panel a are sections through rings.

Sources: drawing only, no data.

---

**Figure 2. Plume and shock wave against the experiment.**
(a) Computed fields, mirrored about the axis. Left: temperature, colours saturated below 10^2.4 K and above 10^4.6 K, with contours of copper mass fraction 0.1, 0.5 and 0.9 (light to dark blue). Right: numerical schlieren, normalised in each frame. Dashed: outermost position along each ray where the pressure is at least 1.3 times ambient.
(b) Published emission frames (top) and simulated camera frames (bottom) on the same 0–255 scale. The simulated frames integrate one emission band over 10 ns with self-absorption, then apply a defocus disk of 218 µm radius. A single gain for the whole series makes the summed signal at 300 ns equal to the experimental one. Values above 255 are clipped.
(c) Shock radius on the axis (model: pressure above 1.2 times ambient) and digitised Fig. 3d. The root-mean-square logarithmic difference is 0.096 for the 21 points inside the computed time, 0.019 for the 15 points from 150 ns on and 0.177 for the 6 earlier ones.
(d) Image widths σx and σz from second moments. (e) Summed camera signal relative to 300 ns.

Limitations:
- The model is saturated up to 180 ns: 756 pixels at level 250 or more at 80 ns and 474 at 150 ns.
- The computed plume is too low: σz is 93, 119 and 144 µm at 80, 300 and 730 ns, against 148, 151 and 108 µm.
- It fades too slowly: the 730/300 ns signal ratio is 0.204 against 0.107, the decay time over 300–630 ns 257 ns against 182 ns.
- The gain uses the 300 ns frame, so absolute brightness is not tested. The defocus was chosen from the 0, 20 and 30 ns frames.
- The position of the target surface in the published frames is not stated; in the simulated frames it is at the bottom edge.
- The experimental levels were recovered by inverting the published colour map.
- The property table has a floor near 200 K that was reached often.
- See also the run status above.

Sources: run T078 r3 it15. Fields `results/T100/it15_snap_*.npz`; frames and metrics `results/T101/C0/`; shock `results/T078/pe2_thin_G0wr_v1x9_r3/it15/shock_track.csv`; experiment `data/exp/frames/high`, `data/exp/metrics_high.csv`, `data/exp/curves/fig3d_shock.csv`.

---

**Figure 3. Where the laser energy and the copper go.**
Each column of panels a–c is one computation. The two shown use the same prescribed copper source and differ in the heat conduction of the gas.
(a) Cumulative incident laser energy, divided into absorption in the target, absorption in the gas and light not absorbed.
(b) Energy supplied to the gas (absorbed laser light plus the net energy carried by copper vapour), divided into radiation, heat to the wall, kinetic energy and gain of internal energy.
(c) Copper in the gas, the cumulative supply from phase explosion and evaporation, and the cumulative recondensation on the target. Evaporation is gross and includes the droplets assumed in the gas run.
(d) Liquid copper above the original surface in the two spatter calculations (solid), the detached part of it (dashed), and the droplets assumed in the gas run (dotted).
(e) Outcomes beside the experiment (vertical line): shock radius at 327 ns, the digitised point nearest 300 ns; image widths at 300 ns; ratio of the camera signal at 730 and 300 ns; decay time over 300–630 ns.

At the end of the computation the run with conduction has absorbed 182.1 µJ in the gas and 28.1 µJ in the target out of 393.6 µJ, and 183.4 µJ was not absorbed. Of the 184.3 µJ supplied to its gas, 35.7 µJ were radiated, 62.4 µJ went to the wall, 9.8 µJ are kinetic and 76.5 µJ internal energy. Without conduction the gas absorbed 176.7 µJ, radiated 45.6 µJ and gave 40.6 µJ to the wall.

Limitations:
- Hatched areas are remainders: total minus archived parts. For the run without conduction the unabsorbed light, the kinetic and internal energy and the vapour energy were not available separately, so its supply line in panel b is the absorbed laser energy only.
- Panels a and b overlap and must not be added: panel b divides the gas share of panel a.
- "Heat to wall" is energy leaving the gas. It is not returned to the target in these runs. The fraction of the radiation that reaches the target was not recorded.
- For the run without conduction the copper in the gas is known only at eleven saved times (dots). Its supply and recondensation histories are missing.
- Panel d combines separate models that describe the same liquid in different ways. Its curves must not be added to each other or to panel c. The droplets (5.43 ng) are an assumed input of the gas run, with a launch speed of 344 m/s taken from the experiment.
- The run with conduction was also built with a newer compiler, so the difference between the columns includes that change.
- The copper source is prescribed in both runs. The response of the target to the changed pressure is not included.
- The run with conduction is too bright early (992 saturated pixels at 150 ns, 800 at 200 ns) and fades too fast (signal ratio 0.005 against 0.107). Correcting the conduction moves the decay from too slow to too fast.

Sources: it15 and C1. `results/SYNC_1223/C1/budget.csv` (C1), `results/SYNC_1223/C1/energy_time_series.csv` (it15 energies), `results/T114/w2/F_L11_mC/w2_budget.json` (it15 copper from saved fields), metrics and shock tracks of both runs, `results/SPATTER_PLATEAU/data/*/` (panel d). The C1 energy parts add up to the total within 0.003 µJ and are drawn without any remainder.

---

**Figure 4. Melt pool and spatter in the liquid model (radial sections).**
(a) Drive X on the finest grid at 202, 302 and 502 ns, same view. Colour of the liquid: speed; outline: liquid fraction 0.5; arrows: velocity; grey: solid; blue background: gas pressure. (b) Enlargement of the rim (dashed boxes in a). (c) Drive F at 302 ns, taller view.

The two drives represent the unconverged exchange between target and plume. X uses the surface pressure that was prescribed to the target model, F the pressure returned by the plume model. Both start from the same melt history. Neither is preferred.

Limitations:
- The gas background is for orientation. The liquid does not act on the gas. The gas times are 199.5, 299.5 and 499.5 ns. White areas have no gas sample.
- Some liquid lies outside the views: one region at 302 ns and three at 502 ns in panel a, 18 in panel c. At 502 ns the highest liquid is at 91 µm and r = 123 µm, outside the view.
- In panel c the samples above z = 112 µm are coarser (0.5 µm). The plotted jet ends at 112 µm; the calculation gives 123.5 µm.
- Detached liquid off the axis is a ring in this model. Break-up into droplets around the axis is not computed.
- See also the run status above.

Sources: `results/T114/trigger-c/vof/X_L13_mC` and `F_L13_mC` (`field_*.npz`), `results/T100/it15_snap_*.npz`.

---

**Figure 5. Spatter height against the experiment.**
(a) Highest point of the liquid still connected to the melt pool. (b) Highest detached liquid of any size, drawn when it lies above the connected liquid; a detached piece below that height is not recorded. (c) Top that a camera would see: highest 2.5 µm pixel row with at least the stated liquid coverage along the line of sight, on the finest grid, every 10 ns. Squares: top of spatter digitised from Fig. 4e1. Colours: drives X and F as in Fig. 4. Line styles: size of the finest cells.
(d) Measures of the highest liquid of any size, connected or detached: rise speed from a straight-line fit, root-mean-square difference from the experimental heights, slope and mean height at late times. Vertical lines: the same measure for the digitised experiment (288 m/s, −3 m/s, 161.5 µm). Filled symbols: finest grid. No symbol: the run does not cover the time window.

Limitations:
- The plateau at 160 µm is not reproduced. On the finest grid the late slope is 155 m/s for X and 348 m/s for F.
- Limited visibility does not explain the plateau: no single coverage threshold makes the visible top stop rising in both drives.
- For F the visible top follows the measured heights better than the highest liquid (difference 11–15 µm for 10–50% coverage, against 52 µm). This depends on turning each ring into droplets by an assumed break-up rule, and the camera threshold is unknown.
- The heights for X still depend on the grid. On the coarsest grid the X curve switches between a high and a low piece.
- The F run at 0.125 µm became unstable at 234 ns. The finest F log ends at 699 ns; the finest X log is complete (772 ns).
- The experimental paper quotes 344 m/s for the rise; the fit to the digitised points gives 288 m/s. Reading uncertainty is about ±3 ns and ±2 µm.
- The gas run that provides the pressure contains assumed droplets launched at 344 m/s, so the speed comparison is not fully independent of the experiment.
- Evaporation of the liquid in the hot plume, the cause proposed by the experimental authors, is not included.
- See also the run status above.

Sources: `results/SPATTER_PLATEAU/data/{X,F}_L13_mC/*.tar.gz` (newest logs), `results/T104/vof/{X_L11_mC,X_mC,F_L11_mC,F_mC_crashed}/crown.log`, `results/SPATTER_PLATEAU/visible_top.csv`, `data/exp/paper/spatter_top_fig4e1_px.csv`. The measures in panel d are those of PREREG PLATEAU-1. The table also lists the earlier registered set (S-v0 A1, older digitisation).

---

**Figure 6. Composite of plume, shock and spatter.** Not redrawn in this round; the data are to be replaced by those of the final run.

---

**Figure S-coupling. Pressure, heat and evaporation at the liquid surface.**
The leading surface is the liquid surface above 0.5 µm and within 10.72 µm (one camera pixel) of the top. Drive X is on the finest grid, drive F on the coarsest.
(a) Mean difference between gas and ambient pressure on the leading surface, and (b) its integral over time from the first sample. At 499.5 ns it is 0.054 Pa s for X and 0.217 Pa s for F.
(c) Depth that the plasma heat could remove (symbols, four heat-flux estimates) and the smallest liquid thickness in the leading set (pale lines).
(d) Copper that would evaporate if all heat under the lower sheath estimate went into evaporation (symbols), and the copper present in the gas (line). At 499.5 ns: 0.507 ng (33%) for X and 1.744 ng (114%) for F.
(e) Detached pieces for drive X on the finest grid: volume-equivalent radius and speed, one point per piece.

Limitations:
- All quantities are evaluated from the finished one-way calculation; none is fed back. The signed pressure in a differs from the load applied to the liquid, which is cut at zero.
- Only eleven gas times are saved, the first at 79.5 ns, so earlier heating is missing. The large first value for F strongly affects its integral.
- The liquid is sampled up to about 2.5 ns after the gas. For X the comparison ends at 499.5 ns.
- Panel d is an upper limit for the stated heat flux, not a transferred mass.
- Pieces in e are rings and are not followed from frame to frame.

Sources: `results/T114/w2/{X_L13_mC,F_L11_mC}/w2_budget.json`, `results/T114/trigger-c/vof/X_L13_mC/pieces_*.dat`.

---

**Figure S-sheet. Plume images of every computation against the experiment.**
Top row: published emission frames. Each further row is one computation, imaged with the same procedure as Fig. 2b: same emission band, 10 ns gate, defocus disk and 0–255 colour scale. The gain of each row follows one rule, equal summed signal at 300 ns, and clipping is the same for all. Nothing is set for an individual row.

Limitations: as Fig. 2b. Because each gain is fixed at 300 ns, the rows compare the change of brightness with time and the shape, not the absolute brightness. The present version contains only the run without gas conduction; the image file of the run with conduction is not yet in the repository.

Sources: `frames_b_sa.npz` of each run; gain it15 0.00363797. The numbers of saturated pixels agree with the archived metrics in every frame.

---

**Figure S-low (proposed). Low fluence (42 J/cm², 0.32 mJ): L-1 diagnostic Picard sequence.**
(a) Axial shock radius for it0, it1 (α = 1/2) and it2 (α = 1/4) compared with digitised Fig. 3d (low); log-RMSE is 0.575, 0.637 and 0.630.
(b) L12 spatter top, with the model OLS rise over 130–440 ns (L-1) in the legend. The digitised Fig. 4d1 points (post hoc OLS 174 m/s) were added after the model results; they are a descriptive overlay only, with no registered score. The gas parcel model retains the high-fluence 344 m/s input. The published ≈190 m/s edge speed has an unspecified fit window and was used only for comparison.
"Accepted" means that a trial satisfied the diagnostic step rule; it does not mean the sequence has converged. For it2, the energy mismatch is +5.87% and the relative wall-pressure residual is 0.436. Details: results/T120/LOW_FLUENCE_SUMMARY_1222.md.
