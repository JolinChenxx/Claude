# Paper figure captions — draft 6 (2026-12-26)

Numbering follows docs/PLAN_1228.md section 4. Files are in `results/PAPER_1228/`. Run names and other internal codes appear only in the "Sources" lines, never on a figure.

| Figure | File | Script |
|---|---|---|
| 1 Framework | `fig1_framework` | `scripts/paper_fig1.py` |
| 2 Plume against experiment | `fig2_plume_S4r` (earlier run: `fig2_plume`) | `scripts/paper_fig2.py` |
| 3 Energy and copper paths | `fig3_attribution_S4W`, `fig3_attribution_S4W_outcomes.csv` (earlier run sets: `fig3_attribution`, `fig3_attribution_S4r`) | `scripts/paper_attribution.py` |
| 4 Melt pool and spatter fields | `fig4_liquid_fields_S4r` (earlier: `fig4_liquid_fields`) | `scripts/paper_fig3.py` |
| 5 Spatter height | `fig5_spatter_height_S4r`, `fig5_spatter_height_S4r_metrics.csv` (earlier: `fig5_spatter_height`) | `scripts/paper_fig4.py` |
| 6 Composite | `fig6_composite_S4r` | `scripts/hero_v7.py --set s4r` |
| S Coupling diagnostics | `figS_coupling` | `scripts/paper_fig5.py` |
| S Plume comparison sheet | `plume_sheet_S5` (earlier run sets: `plume_sheet`, `plume_sheet_S4r`, `plume_sheet_S3W`, `plume_sheet_S4W`) | `scripts/paper_plume_sheet.py` |
| Table S-interval Time-step comparison | in this file | `results/SYNC_1223/S*_pair.*` |

**Time convention, all figures.** Times are on the experiment clock, solver time − 28 ns. The 28 ns offset was fitted to all 23 high-fluence shock radii of Fig. 3d of the experimental paper, with earlier versions of the model, and then kept. Agreement with these radii is agreement under that calibration; the radii before 150 ns depend most on the offset. Cumulative quantities start at the solver start, 28 ns before the origin of the axis. "Experiment" is Chen et al., Laser Photonics Rev. 2025, 19, 2400388, at 105 J/cm².

**Status of the plume runs.** Fig. 2 uses the run in which target and plume advance together at intervals of 0.00625 ns, with heat conduction in the gas. Against the run at 0.0125 ns, wall pressure differs by 0.099 (limit 0.10), transmission by 0.004 (0.05), ring impulse by 0.013 (0.10), vapour mass by 0.060 (0.10) and gas absorption by 0.019 (0.05). All five pass, wall pressure without margin. Against the finer run at 0.003125 ns the wall pressure differs by 0.127 and fails its limit; the other four pass (0.004, 0.017, 0.077, 0.027). A time-converged two-way calculation is therefore not claimed, and no extrapolated limit is given. Figs. 4 and 5 use the surface pressure and melt history of the same run and of the finer one. Fig. S-coupling still uses an earlier run with a prescribed source, in which the exchange is not converged (relative wall-pressure residual 0.457, limit 0.10; absorbed target energy −6.5%, limit 5%) and heat conduction in the gas was inactive because of a program defect.

---

**Figure 1. Problem and computational framework (schematic, not to scale).**
(a) A 1064 nm pulse of 60 ns full width at half maximum strikes a copper target and produces a melt pool, a plasma plume, a shock wave and molten spatter. The experiment records plume emission with a 10 ns gate and, separately, pump–probe shadowgraphs at 515 nm.
(b) The target model gives the copper vapour and its energy to the plume model and receives the surface pressure and the laser light that reaches the target. In the stepwise runs the target advances at a fixed interval (main run 0.00625 ns, finest 0.003125 ns). The plume requests target states as needed and returns averages over completed gas steps; empty intervals reuse the preceding averages without repeating mass transfer; in the runs with a prescribed source the exchange was iterated over whole runs. The plume state gives the simulated camera images and the pressure on the liquid. The melt history comes from the target model.
(c) Exchange between the plume and the resolved liquid. Only the pressure on the liquid is applied. Heat to the liquid and copper evaporation are evaluated afterwards. The effect of the moving liquid surface on the gas is not included.

Limitations: heat from the gas to the wall is not returned to the target. The liquid returns no mass, energy or shape to the plume. The model is axisymmetric, so detached liquid off the axis is a ring; the spots in panel a are sections through rings.

Sources: drawing only, no data.

---

**Figure 2. Plume and shock wave against the experiment.**
(a) Computed fields, mirrored about the axis. Left: temperature, colours saturated below 10^2.4 K and above 10^4.6 K, with contours of copper mass fraction 0.1, 0.5 and 0.9 (light to dark blue). Right: numerical schlieren, normalised in each frame. Dashed: outermost position along each ray where the pressure is at least 1.3 times ambient.
(b) Published emission frames (top) and simulated camera frames (bottom) on the same 0–255 scale. The simulated frames integrate one emission band over 10 ns with self-absorption, then apply a defocus disk of 218 µm radius. A single gain for the whole series makes the summed signal at 300 ns equal to the experimental one. Values above 255 are clipped.
(c) Shock radius on the axis (model: pressure above 1.2 times ambient) and digitised Fig. 3d. The root-mean-square logarithmic difference is 0.094 for the 21 points inside the computed time, 0.018 for the 15 points from 150 ns on and 0.173 for the 6 earlier ones.
(d) Image widths σx and σz from second moments. (e) Summed camera signal relative to 300 ns.

Limitations:
- The model is too bright early: 1194, 962 and 944 pixels at level 250 or more at 80, 150 and 200 ns, against 29, 17 and 0 in the experiment.
- The computed plume is too low until about 500 ns: σz is 102, 117 and 117 µm at 80, 300 and 730 ns, against 148, 151 and 108 µm.
- It fades too fast between 200 and 450 ns. The decay time over 300–630 ns is 154 ns against 182 ns, the 730/300 ns signal ratio 0.072 against 0.107.
- Late brightness is not converged with the time step. Between intervals of 0.0125 and 0.00625 ns the unscaled camera signal differs by at most 4.3% up to 150 ns, by 19 to 24% at 250 to 450 ns and by 32% at 730 ns; between 0.00625 and 0.003125 ns by at most 18% up to 630 ns (at 330 ns) and by 29% at 730 ns.
- The gain uses the 300 ns frame, so absolute brightness is not tested. The defocus was chosen from the 0, 20 and 30 ns frames.
- The position of the target surface in the published frames is not stated; in the simulated frames it is at the bottom edge.
- The experimental levels were recovered by inverting the published colour map.
- The property table has a floor near 200 K that was reached often.
- See also the run status above.

Sources: run S4r, fields `S4r_snap_*.npz`, frames, metrics and shock track in `results/SYNC_1223/S4r/`; experiment `data/exp/frames/high`, `data/exp/metrics_high.csv`, `data/exp/curves/fig3d_shock.csv`.

---

**Figure 3. Where the laser energy and the copper go, and what each physical process changes.**
Each column of panels a–c is one computation. "Prescribed": the copper source was computed beforehand by the target model. "Stepwise": target and plume advance together and exchange pressure, transmitted light and copper; the target interval is 0.05 ns (1/8: 0.00625 ns). The 1/8 runs use droplet mass and size recalculated from a first run at the same interval; the 0.05 ns run uses the earlier droplet values. "Cond.": heat conduction in the gas is active. "Jump": temperature jump of the molecular air at the wall, for two accommodation coefficients (low 0.698, high 0.823); all columns except the first include conduction.
(a) Cumulative incident laser energy, divided into absorption in the target, absorption in the gas and light not absorbed.
(b) Energy supplied to the gas (absorbed laser light plus the net energy carried by copper vapour), divided into radiation, heat to the wall, kinetic energy and gain of internal energy.
(c) Copper in the gas, the cumulative supply from phase explosion and evaporation, and the cumulative recondensation on the target. Evaporation is gross.
(d) Liquid copper in the two spatter calculations of Fig. 5 with 0.125 µm cells, driven by the stepwise runs at 0.00625 and 0.003125 ns. Solid: liquid above the original surface. Dashed: liquid detached from the pool. Dotted: droplets still airborne in the gas run at 0.00625 ns.
(e) Outcomes beside the experiment (vertical line): shock radius at 327 ns, the digitised point nearest 300 ns; image widths at 300 ns; ratio of the camera signal at 730 and 300 ns; decay time over 300–630 ns.

| At 800 ns solver time | Prescribed, no cond. | Prescribed, cond. | Prescribed, jump, low / high | Stepwise 0.05 ns | Stepwise 0.00625 ns | Stepwise 0.00625 ns, jump, low / high |
|---|---|---|---|---|---|---|
| Absorbed in gas (µJ of 393.6) | 176.7 | 182.1 | 182.1 / 182.1 | 193.5 | 181.7 | 181.7 / 181.7 |
| Absorbed in target (µJ) | 28.9 | 28.1 | 28.1 / 28.1 | 27.5 | 30.5 | 30.5 / 30.5 |
| Radiated (µJ) | 45.6 | 35.7 | 35.4 / 35.1 | 38.2 | 35.5 | 34.3 / 34.7 |
| Heat to wall (µJ) | 40.6 | 62.4 | 59.3 / 58.8 | 71.4 | 64.9 | 62.3 / 63.3 |
| Phase explosion (ng) | 1.23 | 1.23 | 1.23 / 1.23 | 0.95 | 1.33 | 1.33 / 1.33 |
| Evaporation (ng) | 0.64 | 0.64 | 0.64 / 0.64 | 0.35 | 0.40 | 0.40 / 0.40 |
| Copper left in gas (ng) | 1.46 | 1.43 | 1.45 / 1.47 | 0.86 | 1.36 | 1.33 / 1.34 |

What the figure supports: gas conduction shortens the late glow (decay time 257 to 111 ns, experiment 182 ns); with the prescribed source the wall jump lengthens it again (160 and 132 ns), with stepwise coupling it shortens it (154 to 132 and 122 ns), so no statement on the effect of the jump on the late glow is made. Across the five computed intervals, gross evaporation including droplets is 34–46% lower than in the prescribed-source run with conduction. The size of this difference with an energy-conserving interface is unknown. The mass from phase explosion still grows with every finer interval, so no statement on its change by the coupling is made.

Limitations:
- Panel b accounts for the laser light absorbed in the gas plus the net energy of the copper source, on the energy reference of the gas. Panels a and b overlap and must not be added. On a common reference the interface supplies excess energy (Table S-interface).
- The numbers depend on the copper data. With two other data sets, target and plume recomputed together at 0.00625 ns, the gas absorbs 42.6 and 48.8% of the incident energy (46.2% here), the target 6.5 and 8.6% (7.7%), and phase explosion supplies 1.03 and 1.57 ng (1.33 ng). In both, gas absorption and the unabsorbed light each exceed target absorption and heat to the wall exceeds radiation; which of the first two is larger changes. This is a spread of two data sets, not an error bound (SI, sensitivity to the copper data).
- "Heat to wall" is energy leaving the gas. It is not returned to the target in these runs.
- The wall jump covers molecular air only. The two coefficients are a sensitivity range, not an error bar; the correction has no grid limit of its own and no kinetic benchmark.
- The stepwise result is not shown to converge with the coupling interval: the run shown passes all limits against the next coarser interval, without margin, but fails the wall-pressure limit against the next finer one (0.127 against 0.10; Table S-interval). The droplet radius rebuilt from the first run at 0.00625 ns was 17.5% smaller than its input; the run shown repeats it with the rebuilt values. With the wall temperature jump the same comparison gives a wall-pressure difference of 0.100 (high coefficient, pass) and 0.102 (low coefficient, fail against 0.10), and 0.127 and 0.126 against the next finer interval, so these runs serve attribution only.
- The interface that delivers the phase-explosion copper leaves part of its energy out of the balance (8.7 µJ in the first column's run, 10.2 µJ in the stepwise run at 0.00625 ns); a corrected interface did not pass its own time-step test and is not used.
- Panel d combines separate models that describe the same liquid in different ways. Its curves must not be added to each other or to panel c. The droplets (5.45 ng prescribed, 5.44 ng airborne at 800 ns solver time) are an assumed input of the gas run, with a launch speed of 344 m/s taken from the experiment.
- The prescribed-source runs with conduction were built with GCC 16.2, the first column and the stepwise runs with GCC 5.1.
- All runs are too bright before 200 ns, the corrected ones more than the first (saturated pixels at 200 ns: 0 in the experiment and the first column, 944 in the 0.00625 ns stepwise run). The cause is not known.

Sources: it15, C1, C1W-lo, C1W-hi, S1, S4r, S4W-lo, S4W-hi (`fig3_attribution_S4W`); further intervals in Table S-interval: `results/SYNC_1223/<run>/budget.csv`, `metrics_b_sa_high.csv`, `shock_track.csv`; it15: see SOURCES in `scripts/paper_runs.py`; panel d (`--sp1`): `results/SP1_1225/{S4r,S5r}_L12_mC.tar.gz` and the S4r budget.

---

**Figure 3b (number open). Heat conduction in the gas and the fading of the plume.**
(a) Gas temperature without (top) and with (bottom) heat conduction in the gas; both runs use the same prescribed copper source. The panels are mirrored about the axis. Line: 8000 K. Colours are saturated above 16 000 K.
(b, c) Gas volume above 5000 K and above 8000 K at the exported times. The third run adds step coupling between target and plume at 0.00625 ns.
(d) Share of the band emission that comes from gas above 8000 K, optically thin, from the same fields.
(e) Summed camera signal relative to 300 ns.
With conduction the volume above 5000 K stays within 5% up to 330 ns, but the part above 8000 K falls from about 21 to 6 ×10⁶ µm³ between 200 and 330 ns and is gone at 500 ns. The camera signal falls faster in the same interval. In the optically thin diagnostic, conduction makes the emission from gas above 8000 K decline earlier. In the runs with conduction this gas gives 91 to 93% of the band emission at 200 ns. In the eight runs with conduction that have this decomposition, the drop of the emission above 8000 K accounts for the whole net decrease between about 200 and 330 ns, while the emission of cooler gas grows. The decomposition cannot separate cooling from expansion and changes in composition. At 500 ns it gives none, against 70% without conduction. The threshold was chosen for display; with 7000 K the share of the decrease is 103 to 106%, with 10 000 K 58.9 to 96.5%.

Limitations: panel d neglects self-absorption. In the run of the bottom row, at 330 ns the optically thin emission is 0.35 of its 200 ns value, the self-absorbed radiance before defocus and gain 0.29, and the processed camera signal of panel e 0.33. The run without conduction is not a physical alternative; conduction was inactive because of a program defect. The two runs also differ in the compiler, with differences of the order of rounding. The conduction model has no contribution from chemical reactions, which would strengthen conduction. Agreement of the run without conduction with the experiment in panel e must not be read as support for it.

Sources: `scripts/paper_hotcore.py`; fields of it15 (`results/T100`), C1 and S4r (`results/SYNC_1223`); volumes in `fig_hotcore_volumes.csv`; emission by temperature in `emission_by_temperature.csv` and `emission_by_temperature_S5.csv`.

---

**Figure 4. Melt pool and spatter in the liquid model (radial sections).**
Liquid driven by the surface pressure and the melt history of the plume run of Fig. 2, cells of 0.125 µm. (a) 202, 302 and 502 ns, same view. Colour of the liquid: speed; outline: liquid fraction 0.5; arrows: velocity; grey: solid; blue background: gas pressure of the same plume run. (b) Enlargement of the rim (dashed boxes in a). (c) Centres of all detached pieces at the three times; the area of a symbol grows with the square of the volume-equivalent radius.

Limitations:
- The liquid does not act on the gas; the gas background is for orientation. The gas times are 199.5, 299.5 and 499.5 ns. White areas near the axis are at or below 0.1 MPa or have no gas sample.
- Some liquid lies outside the views of panel a: one region at 302 ns and seven at 502 ns. At 502 ns the highest detached-piece centroid is at z = 86.5 µm and r = 104.5 µm (panel c). The highest cell with liquid fraction above 0.5 is at 77.9 µm.
- Detached liquid off the axis is a ring in this model. Break-up into droplets around the axis is not computed.
- The heights are not converged with the grid (Fig. 5).

Sources: `fig4_liquid_fields_S4r`: `results/SP1_1225/S4r_L12_mC_fields`, `S4r_L12_mC.tar.gz`, `S4r_crater.txt`, `results/SYNC_1223/S4r/S4r_snap_*.npz` (PREREG SP-1). Earlier version with drives X and F: `fig4_liquid_fields`.

---

**Figure 5. Spatter height against the experiment.**
(a) Highest point of the liquid still connected to the melt pool. (b) Highest detached liquid of any size, one point per 1 ns, drawn when it lies above the connected liquid; pale: coarser grid. The record alternates between separate pieces, which gives parallel branches. (c) Projected visible top under the assumed breakup and pixel-coverage rules: median over 20 random azimuthal breakups of the highest 2.5 µm pixel row with at least the stated liquid coverage (5, 10, 25 or 50%) along the line of sight, cells of 0.125 µm, every 10 ns. Squares: top of spatter digitised from Fig. 4e1. Colours: plume runs with coupling intervals of 0.00625 ns (the run of Fig. 2) and 0.003125 ns, each with its own surface pressure and melt history. Line styles: size of the finest cells.
(d) Measures of the highest liquid of any size, connected or detached: rise speed from a straight-line fit, root-mean-square difference from the experimental heights, slope and mean height at late times. Vertical lines: the same measure for the digitised experiment (288 m/s, −3 m/s, 161.5 µm). Filled symbols: finest grid completed by both runs.

| Highest liquid | 0.00625 ns, 0.25 µm | 0.00625 ns, 0.125 µm | 0.003125 ns, 0.25 µm | 0.003125 ns, 0.125 µm | Experiment |
|---|---|---|---|---|---|
| Rise speed, 130–446 ns (m/s) | 132 | 155 | 121 | 161 | 288 |
| RMS difference, 90–645 ns (µm) | 51.7 | 44.9 | 56.7 | 44.2 | – |
| Slope, 474–642 ns (m/s) | 131 | 87 | 74 | 88 | −3 |
| Mean height, 474–642 ns (µm) | 72 | 85 | 66 | 88 | 161.5 |

At 0.125 µm, the four measures differ by 1–4% between the two complete plume forcings. Refining the liquid grid from 0.25 to 0.125 µm changes them by 13–34% within each forcing. The grid change therefore produces the larger observed sensitivity for these measures. Neither comparison establishes an uncertainty bound.

Limitations:
- The plateau at 160 µm is not reproduced. The computed top is about half as high and still rises at 87 and 88 m/s at late times.
- The heights are not converged with the grid. A grid of 0.0625 µm is running and is shown only if both runs complete.
- The two plume runs are not a bracket: their wall pressure differs by 0.127, above the limit of 0.10 (Table S-interval), and neither is preferred by agreement with the experiment.
- For the earlier prescribed-source run the two drives of its unconverged exchange gave 183 and 482 m/s on a 0.0625 µm grid (`fig5_spatter_height`).
- The experimental paper quotes 344 m/s for the rise; the fit to the digitised points gives 288 m/s. Reading uncertainty is about ±3 ns and ±2 µm.
- The plume run contains assumed droplets launched at 344 m/s, so the speed comparison is not fully independent of the experiment.
- The visible top depends on turning each ring into droplets by an assumed break-up rule, and the camera threshold is unknown.
- Evaporation of the liquid in the hot plume, the cause proposed by the experimental authors, is not included.

Sources: `fig5_spatter_height_S4r`: `results/SP1_1225/{S4r,S5r}_{L11,L12}_mC.tar.gz`, `visible_top.csv`, `data/exp/paper/spatter_top_fig4e1_px.csv`. Measures: PREREG PLATEAU-1; run rules: PREREG SP-1. Earlier version with drives X and F: `fig5_spatter_height`; its caption is in the history of this file (f25de08a).

---

**Figure 6. Composite of plume, shock wave and spatter.**
All panels use one plume run, that of Fig. 2, and the liquid calculation of Fig. 4 driven by it (cells of 0.125 µm). (a) Plume at 199.5 ns. Left: temperature. Right: numerical schlieren with gas streamlines. Dashed green: shock front; white: copper mass fraction 0.5. (b) Melt pool and liquid crown at 202 ns. Left: temperature, with the melting isotherm dashed. Right: gas pressure, liquid speed and velocity arrows. Panels a and b combine gas fields at 199.5 ns with liquid geometry and target temperature at 202 ns, the nearest output times. (c) Illustrative three-dimensional reconstruction of the ejected liquid at 152, 202 and 302 ns. (d) Temperature and schlieren at four times, as in (a). (e) Shock radius on the axis and (f) highest liquid of any size, one point per 1 ns, against the experiment.

Limitations:
- The azimuthal shape in (c) is not computed. The liquid model is axisymmetric; waves, fingers and drop positions around the axis are prescribed with a fixed seed. Neighbouring pieces of the computed section are joined by a thin band, which adds 22.5, 9.5 and 27.8% to the liquid volume shown at 152, 202 and 302 ns.
- The liquid does not act on the gas, in any panel.
- Below the original surface the colours in (b) show the temperature of the target model at the original radius and depth, laid over the liquid geometry of the same time. The target model does not follow the displaced liquid. Ejected liquid has no computed temperature and is drawn in copper colour.
- Below the lowest gas cell (about 4 µm under the original surface at 202 ns) the values of that cell are extended downwards for display.
- The cold region near the axis in (a) is expanding copper-rich gas. The property table ends at 200 K and the model has no condensation in the gas, so this temperature is not a validated value.
- The shock radius before 150 ns is not an independent test, and the spatter plateau is not reproduced (Figs. 2 and 5).

Sources: `fig6_composite_S4r`: `scripts/hero_v7.py --set s4r`; `results/SYNC_1223/S4r/S4r_snap_*.npz`, `shock_track.csv`; `results/SP1_1225/S4r_L12_mC*`, `S4r_crater.txt`, `S4r_target_fields.npz` (temperature from a byte-exact replay of the recorded exchange). Earlier version with the prescribed-source run: `results/FIGURE_PACKAGE_1222/01_overview_v7_*`.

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

**Figure S-sheet. Plume images of the computations against the experiment, distributed over several sheets.**
Top row: published emission frames. Each further row is one computation, imaged with the same procedure as Fig. 2b: same emission band, 10 ns gate, defocus disk and 0–255 colour scale. The gain of each row follows one rule, equal summed signal at 300 ns, and clipping is the same for all. Nothing is set for an individual row.

Limitations: as Fig. 2b. Because each gain is fixed at 300 ns, the rows compare the change of brightness with time and the shape, not the absolute brightness. Row names as in Fig. 3.

Sources: `frames_b_sa.npz` of each run. `plume_sheet_S5`: gains 0.00364 (it15), 0.00545 (S4r), 0.00614 (S5r), 0.00549 (S5W-lo), 0.00472 (S5W-hi). `plume_sheet`: 0.00364 (it15), 0.00533, 0.00398, 0.00525 (C1, C1W-lo, C1W-hi), 0.00488, 0.00479, 0.00544 (S1, S2, S4). The numbers of saturated pixels agree with the archived metrics in every frame.

---

**Table S-interval. Change of the stepwise result with the coupling interval, 800 ns solver time.**

| Difference (limit) | 0.05 / 0.025 ns | 0.025 / 0.0125 ns | 0.0125 / 0.00625 ns | 0.00625 / 0.003125 ns |
|---|---|---|---|---|
| Wall pressure, relative L2 (0.10) | 0.207, fail | 0.187, fail | 0.099, pass | 0.127, fail |
| Laser transmission, absolute rms (0.05) | 0.008 | 0.007 | 0.004 | 0.004 |
| Ring impulse, area-weighted relative L1 (0.10) | 0.019 | 0.027 | 0.013 | 0.017 |
| Copper vapour (0.10) | 0.093 | 0.120, fail | 0.060 | 0.077 |
| Laser energy absorbed in gas (0.05) | 0.014 | 0.030 | 0.019 | 0.027 |

The limits were fixed before any of these runs. Mass and energy balances close within 1% in all runs. The registered time-refinement test for the two-way calculation did not pass: the wall-pressure comparison between the two finest intervals exceeded the predeclared limit. Transmission (0.004), ring-integrated impulse (0.017), copper vapour (0.077) and absorbed laser energy (0.027) satisfied their respective limits, but these aggregate agreements do not establish convergence of the wall-pressure field. We therefore do not claim a time-converged two-way prediction from this pair; the finer run is reported as a diagnostic result. The differences do not fall steadily, so no order of convergence and no extrapolated value is given. On the registered 0.5 ns bins, 76% of the squared pressure difference of the finest pair lies within 3 µm of the axis and 84% between 72 and 172 ns (experiment clock); the lagged pressure that the target uses gives the same shares on these bins, and 75% and 66% on the 0.00625 ns steps of the target; a 10 ns running mean remains at 0.117, above the limit; smoothing does not rescue the comparison, but this does not identify the cause. The mass from phase explosion rises with every refinement (0.95, 1.07, 1.24, 1.33, 1.44 ng). The columns from 0.0125 ns on use the rebuilt droplet values; the pair 0.025 / 0.0125 ns uses the earlier ones. The closing files of the finest run's target model were cut off by a time limit and rebuilt by replaying its recorded exchange, with every reply identical to the record. The raw close check remains FAIL because the launcher killed the target server before its closing files were written. Exact journal replay reconstructed the target outputs used for the interval comparison, the interface ledger and the forcing of the liquid model from this run. The plume fields and camera images come from the original gas calculation. Non-empty exchanges up to 800 ns solver time: 47 955 at 0.00625 ns and 61 074 at 0.003125 ns, with 92 240 and 93 112 gas steps.

Sources: `results/SYNC_1223/S2_S3_pair.json` (first two columns), `S3r_S4r_pair.json`, `S4r_S5r_pair.json`, `wall_pressure_pairs_1225.md`; rule in PREREG_v0, "SYNC-1, finer pair S3/S4".

---

**Figure S-low (proposed). Low fluence (42 J/cm², 0.32 mJ): L-1 diagnostic Picard sequence.**
(a) Axial shock radius for it0, it1 (α = 1/2) and it2 (α = 1/4) compared with digitised Fig. 3d (low); log-RMSE is 0.575, 0.637 and 0.630.
(b) L12 spatter top, with the model OLS rise over 130–440 ns (L-1) in the legend. The digitised Fig. 4d1 points (post hoc OLS 174 m/s) were added after the model results; they are a descriptive overlay only, with no registered score. The gas parcel model retains the high-fluence 344 m/s input. The published ≈190 m/s edge speed has an unspecified fit window and was used only for comparison.
"Accepted" means that a trial satisfied the diagnostic step rule; it does not mean the sequence has converged. For it2, the energy mismatch is +5.87% and the relative wall-pressure residual is 0.436. Details: results/T120/LOW_FLUENCE_SUMMARY_1222.md.
