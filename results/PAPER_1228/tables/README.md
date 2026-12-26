# Supplementary comparisons

Run `python scripts/paper_comparison_tables.py` from the repository root with the paper plotting environment. The script reads archived outputs only. Use `--fields PATH` to point to a copy of the main pressure directory. Paths below are relative to the repository unless a drive is given. Blank cells indicate inapplicable quantities. Zeros are retained.

Times are experimental delays in ns unless marked as solver time. The published comparison adds 28 ns to the measured delay to sample the calculation. Lengths are in µm. Archive keys identify the sources and join rows across files. S4r is the main case and S5r uses the finer exchange interval.

## 1. [Cases and measurements](cases.csv)

The 14 conducting cases follow `scripts/paper_si_tables.py`. The prescribed cases use a stored target history. The stepwise cases exchange data at the listed interval. The wall temperature jump uses the indicated accommodation coefficient α. The original parcel inputs precede the rebuild. The 0.0125, 0.00625 and 0.003125 ns families share the inputs rebuilt from the original 0.00625 ns calculation, including their wall variants. See the SYNC-1 and SW entries in `docs/PREREG_v0.md` and the launch records in `results/SYNC_1223/`. In the earlier prescribed comparator (it15), a temperature-input defect effectively suppressed bulk gas conduction. Wall heat transfer remained active. The builds also differed.

For each conducting case use `results/SYNC_1223/<case>/` and the files below. For it15 the budget and shock track are in `results/T078/pe2_thin_G0wr_v1x9_r3/it15/` and the image metrics are in `results/T101/C0/`.

- **Shock.** Linearly interpolate `shock_track.csv` (`R_axis_um`) in time at the high-fluence markers in `data/exp/curves/fig3d_shock.csv`. Each marker has equal weight, including both 25.2 ns measurements. The 21 covered markers split at 150 ns in the gap between 124.7 and 175.1 ns. Six are early and 15 late. The 839.7 and 936.7 ns markers lie beyond the calculation. There is no extrapolation. For each group, `log_rms` is the root mean square of ln(predicted/measured) and `rms` is the root mean square of the radius difference in µm. The radius column uses the actual 327.4 ns marker. The band in Fig. 2c spans the minimum and maximum of the 14 tracks at the main output times.
- **Images.** Use `metrics_b_sa_high.csv` and `data/exp/metrics_high.csv`. Widths are square roots of the 300 ns axial and lateral variances. Ratios use processed, masked sums L at the two named delays. `pixels_ge250_200` counts pixels at level 250 or higher at 200 ns. Decay time is minus the reciprocal of the least-squares slope of ln L versus delay over 300–630 ns inclusive, using positive sums.
- **Brightness error.** Divide each series by its own 300 ns value. Take the RMS natural logarithm of the model-to-measurement ratio of these normalized values. The same 26 nonreference delays have positive sums in every series. They are 0, 20, 30, 50, 60, 70, 80, 150, 160, 180, 200, 250, 260, 310, 330, 350, 360, 400, 420, 450, 500, 510, 530, 580, 610 and 630 ns. A zero signal is a nondetection and is excluded from logarithms.
- **Budgets.** Use the 800 ns solver row of `budget.csv`. The gas, target and escape percentages use incident laser energy as denominator. Energies are in µJ. Source is energy entering with copper, internal and kinetic gains subtract the initial row, and radiation and wall terms are losses. Copper masses are in ng. Gross evaporation equals net source plus recondensation minus phase explosion. Gas copper is the inventory. Airborne prescribed droplets are a separate inventory.

## 2. [Clock sensitivity](clock.csv)

For each integer offset from 0 through 40 ns, sample the same main shock track at delay plus offset. Use the same markers, weights, split and errors as in Table 1. The inherited 28 ns offset is unchanged throughout the other tables.

## 3. [Pressure criteria](front.csv) and [marker positions](front_positions.csv)

The source is `D:/sim_runs/SYNC_1223/S4r_retry2_TDM51/run/` with `grid.out`, `dbl.out` and all 321 `data.*.dbl` snapshots from 0 to 800 ns solver time. The reader is `src/lipsim/io/pluto.py`. Following `scripts/shock_track.py`, use the first radial column of pressure and the median of the far-corner 5 × 5 cells for ambient pressure in each snapshot.

For each fixed pressure ratio, select the outermost axial cell strictly above threshold, including disconnected regions. The center method returns its center. The linear method interpolates pressure between this cell and its next outward neighbor to locate the crossing. With no qualifying cell the position is missing. The linear result also requires an outward neighbor. Interpolate positions in time only after the spatial calculation. All ten combinations cover all 21 markers. The 1.2 center track reproduces the archived positions to within 10⁻⁷ µm, including the pattern of missing early samples.

**Loss of the outer front at 2.0 times ambient.** At 756.1 ns, the last covered delay, only the first axial cell exceeds that threshold in both bracketing snapshots. The rule returns 0.125 µm at the center and 0.178 µm after interpolation. These positions describe near-wall pressure. They dominate the large errors at 2.0 and remain in the scores. `wall_only` marks a delay with only that cell qualifying in either bracketing field. `n_wall_only` counts those markers.

## 4. [Instantaneous band power](band_power.csv)

Use `results/PAPER_1228/emission_by_temperature.csv` and `emission_by_temperature_S5.csv` from `scripts/emission_by_temperature.py`. For each of the eight decomposed conducting cases and it15, select the samples nearest 200 and 330 ns. The table gives their actual delays. For each threshold, sum the temperature-bin fractions separately for T ≥ threshold and T < threshold, then multiply each sum by that sample’s `P_total_W_sr`. These are instantaneous optically thin powers per steradian in the 510 ± 12 nm band, before gating and image processing. Fig. 3d displays mW/sr on separate linear scales. The CSV uses W/sr.

Loss is first minus second. A negative loss means an increase. The hot contribution to net loss is 100 times hot loss divided by the sum of hot and cool losses. It can exceed 100% when cool gas brightens. At 8000 K the eight conducting cases span 115.26–125.23%.

## 5. [Spatter fits](spatter.csv) and [visible heights](visible_top.csv)

Read `crown.log` inside `results/SP1_1225/{S4r,S5r}_{L11,L12}_mC.tar.gz`. L11 and L12 have 0.25 and 0.125 µm cells. Subtract 28 ns from log times. The geometric top `H_um` is the highest liquid with fraction above 0.5, connected or detached. The measured visible edge comes from `data/exp/paper/spatter_top_fig4e1_px.csv`.

Fit straight lines with an intercept over 130–446 ns and 474–642 ns, inclusive. Slopes are in m/s. The late mean is arithmetic. Native model fits use all 1 ns samples. Matched fits linearly interpolate heights to the measurement delays, retaining both 369 ns markers. The measured row gives the fit on its own 12 rise and four late samples. RMS differences use the 17 measured positions in 90–645 ns. Slopes describe an envelope and do not track individual drops.

Use `results/SP1_1225/visible_top.csv` for L12 and `visible_top_L11.csv` for L11. Select the drops projection at 2.5 µm per pixel and coverage fractions 0.05, 0.10, 0.25 and 0.50. Each height is the saved median `H_vis_um` at the indicated delay. Average the 17 medians in the late window, including zeros. These are projected heights and are separate from the geometric fits.

## Check against the review

The overlapping quantities agree at the precision printed in `results/DIAG_1226/referee/Part-1-referee.md` and `Part-2-editor.md`. The complete pressure scan extends the two saved-field checks in the review. The visible-height table also includes the coarse grid. The review files were used for cross-checking only.
