# T075 it10 band-b free-bound probe — frames first

![Early frames, experiment / T060 old / T075 it10 fixed / bfprobe](../../results/figures/frames_T075it10_bfprobe_early.png)

![Late frames, experiment / T060 old / T075 it10 fixed / bfprobe](../../results/figures/frames_T075it10_bfprobe_late.png)

The probe is diagnostic only; it uses the completed T075 it10 solver data and does not change the physical model. All three image sets contain 29 metric frames and compare the band-b SA channel at +28 ns with each series normalized to its own 300 ns gain.

## Requested L/L300 and saturation counts

`L/L300` uses the `L` column of `metrics_b_sa_high.csv`, normalized by that member's own `L` at 300 ns.

| Member | t (ns) | L/L300 | n_sat |
|---|---:|---:|---:|
| T060 old | 50 | 1.67456 | 730 |
| T060 old | 80 | 1.78163 | 682 |
| T060 old | 150 | 1.46581 | 0 |
| T060 old | 180 | 1.33689 | 0 |
| T075 it10 fixed | 50 | 1.80123 | 996 |
| T075 it10 fixed | 80 | 2.12954 | 1188 |
| T075 it10 fixed | 150 | 1.94885 | 820 |
| T075 it10 fixed | 180 | 1.91482 | 732 |
| T075 it10 bfprobe | 50 | 1.79084 | 990 |
| T075 it10 bfprobe | 80 | 2.11983 | 1180 |
| T075 it10 bfprobe | 150 | 1.93874 | 810 |
| T075 it10 bfprobe | 180 | 1.90368 | 720 |

The full L, L300, L/L300, and n_sat table is [it10_bfprobe_metrics_table.csv](../../results/T075/it10_bfprobe_metrics_table.csv). The three-member scorecard is [scorecard_T075it10_bfprobe.md](../../results/P1/scorecard_T075it10_bfprobe.md).

## Run and image provenance

- Probe job `T075_it10_bfprobe` exited 0; output: `results/T075/it10_bfprobe/`.
- Fixed-imaging comparison: `results/T075/it10/image_v3r_t28/` (29 rows); T060 comparison: `results/T069/T060_xg4/image_v3r_t28/` (29 rows).
- Scorecard shock metric for both T075 image variants reuses the same T075 it10 hydro `shock_track.csv`; T060 uses its own shock track.
- Probe and fixed image outputs are close but not identical; see exact metrics in the CSV and scorecard rather than interpreting the small differences as model changes.
