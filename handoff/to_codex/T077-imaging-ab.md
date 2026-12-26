# Imaging A/B (astra 1210-G follow-ups). Run on the FIRST cores freed by a finished solver, ≤16 workers.
Code on ws: `numerics.stark_match` (default now "strict": Stark widths only for the 3 registry Cu I transitions, |dλ| ≤ 5 pm, Cu I only; "legacy" reproduces the old wavelength-only match, which gave Cu I widths to 8 Cu II/III lines) and `numerics.subpix` (1 or 4).
Re-image with v3_rim_kz, frames 80/150/160/180/200/250/300 ns only, for **T060 (T069/T060_xg4), T075 it10 and T077 it12b**, in three variants:
  A. legacy, subpix 1 (= archived; check that it reproduces the archive);
  B. strict, subpix 1;
  C. strict, subpix 4.
Report the pre-gain L_radiance/L_radiance(300), the camera L/L300 and n_sat per frame, plus the 80–250 ns log-RMSE vs experiment, for each member and variant. Write results/T077/imaging_ab.md and a handoff. Frames are not needed.
