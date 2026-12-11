# T078 r3 it15 frames and scorecard

- Hydrodynamics reached 800 ns. The strict v3 band-b SA imaging and shock-track chain exited 0. All 29 unique metric and radiance frames match the experimental frame times; the shock track extends to 800 ns.
- Figures follow the it14 layout: S4, T060 matched, T075 it10 fixed, and T078 r3 it15. All simulation rows use 500 um defocus, +28 ns frame alignment, and their own 300 ns gain. T078 imaging provenance: strict Stark, subpix 1, revision `67eb2ec2`. T075 it10's archived imaging metadata does not establish Stark mode or subpixel factor.
- Shock log-RMSE is **0.096** (21 points; limit 0.10). Light-trend log-RMSE is **0.25** at 80–250 ns (T060 matched 0.26), **0.30** at >=150 ns, and **0.28** over all frames. The late signal is higher than experiment: **L730/L300 = 0.201** (experiment 0.107), with **253 ns** decay time over 300–630 ns (experiment 182 ns).
- Saturated pixels at 150/160/180/200/250 ns: **480 / 284 / 84 / 0 / 0**.
- Corrected Picard check: energy mismatch **−6.52%**, source mass change **+14.59%** vs branch parent r3 it14 (PE already included), gate **not met**. `pwall_rel_l2 = 0.4692` and `tau_rel_l2 = 0.04623` measure hydro r3 it14 against its source inputs from r3 it13, not the it15 defect.

The full scorecard is `scorecard_it15.md`. The archived SA metrics, image summary, shock track, and corrected convergence JSON are under `pe2_thin_G0wr_v1x9_r3/it15/`. No raw fields or frame arrays are included.
