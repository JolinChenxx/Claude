# T083: it15 ? it15_eps diagnostic

## Status
- `D:\sim_runs\T083\it15_eps` reached 800 ns (budget terminal row 800.0000 ns; 16 rank output). The A7 diagnostic dispatch manifest is present at `results/T083/manifest_eps.json` (alpha 0.0009765625; diagnostic=true).
- A7 score was attempted with that manifest but **did not produce a score record**. Exact exception: `FileNotFoundError: [Errno 2] No such file or directory: 'D:\sim_runs\T083\it15_eps\convergence_check.json'`. The wrapper/registry convergence record is missing; no substitute record was fabricated. See stdout/stderr capture `results/T083/it15_eps_a7_score.json` (the file contains the traceback, not a score).
- `p2sr_stage0.py` completed in the activated `lipsim` environment. A2: **no trigger**; common support 0.9994; trigger ratio 0.075. Stage-0 output: `results/T083/stage0_it15_eps.json`.

## Empirical map gain/correlation
Computed on common target axes using the A7 projection and quadrature definitions (annulus-area ? trapezoid-time); early `t < 30 ns`, late `t >= 30 ns`. Gain `g = ||F_eps-F_15||_W / ||x_eps-x_15||_W`; correlation is the weighted cosine of those two differences. The final column, additionally requested, is `||F_eps-F_15||_W / ||F_15-x_15||_W` per field/window.

| Field | Window | g | correlation | `||?F||/||F15-x15||` |
|---|---|---:|---:|---:|
| trans | all | 1230.8476 | -0.08912 | 1.20200 |
| trans | early | 92.8329 | -0.37275 | 0.09066 |
| trans | late | 1231.7279 | -0.08914 | 1.20286 |
| pwall | all | 367.6463 | -0.38333 | 0.35903 |
| pwall | early | 141.0377 | -0.74393 | 0.13773 |
| pwall | late | 368.2777 | -0.38307 | 0.35965 |

Full-precision values and component norms are in `results/T083/it15_eps_gain.json`. The very large all/late gains reflect the tiny epsilon source perturbation denominator; they are reported as measured, not clipped or interpreted as convergence.

## T087 restart comparison status
At this check, `restart40` had reached 60 ns, while `restart20` was still running at 58.99989 ns. As requested, no restart-equivalence conclusion is reported until both legs reach 60 ns; reference `ref60` is complete. No job was stopped or modified.
