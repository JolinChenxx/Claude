# T077 it13 frames-first update

The primary it13 solver completed at 800 ns (MPI/driver return code 0). v3 image completed successfully with 29 high-series metric rows; the fixed comparison figures use 300 ns self-normalized gain. No it14 launched. The it13b image is not yet run.

## Picard/convergence readout

| member | rc | t (ns) | abs-energy mismatch (%) | source-mass change (%) | pwall_rel_l2 | tau/trans_rel_l2 | M_pe PLUTO (kg) | E_gas_abs/E_inc | gate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| it12 primary | 0 | 800.0 | 65.37 | -83.95 | 0.74294 | 0.061404 | 5.33997e-13 | 0.264166 | FAIL |
| it12b hedge | 0 | 800.0 | -46.86 | -28.8 | 0.74294 | 0.10763 | 2.69263e-12 | 0.577255 | FAIL |
| it13 primary | 0 | 800.0 | -50.87 | 238.6 | 0.75268 | 0.074919 | 1.99166e-12 | 0.598542 | FAIL |
| it13b hedge | 0 | 800.0 | 13.28 | -58.31 | 0.53298 | 0.066098 | 9.79469e-13 | 0.38623 | FAIL |

Read these as recorded by each convergence JSON; no thresholds or solver decisions were changed. The it13 primary values fail the gate: absorption mismatch about 50.9%, source mass change about 238.6%, and `pwall_rel_l2=0.753`. it13b remains a distinct hedge record and was not advanced by this handoff.

## Scorecard

See `results/P1/scorecard_T077_it13.md`: 21-point shock log-RMSE is 0.157, above the 0.10 reference limit; L trend log-RMSE is 0.39 (>=150 ns) / 0.37 (all frames); L730/L300=0.249. This report is an output handoff, not authorization for another iteration.

## Artifacts

- Figures: `results/figures/frames_T077it13_early.png`, `frames_T077it13_late.png`.
- Image metrics, summary, self-absorbed frames, shock track and convergence JSON are under `results/T077/pe2_thin_G0wr/it13/`.
- T060 shock track was regenerated from the completed run; it and the it13 metrics support the scorecard.
- A/B imaging remains in progress separately under `D:/sim_runs/T077_imaging_ab/`.
