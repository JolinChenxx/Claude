# T081 P2-SR A6 verification

Tool revision: `b1c1ad88`. Retroactive checks only; no solver or input changed.

## manifest_a025: exit 0

`python scripts/p2sr_merit.py dispatch D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it16 D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15 0.25`

Stdout: `manifest_a025_a6.json`.

## manifest_a050_r2: exit 0

`python scripts/p2sr_merit.py dispatch D:\sim_runs\T081_a050_r2\pe2_thin_G0wr_v1x9_r3\it16 D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15 0.5`

Stdout: `manifest_a050_r2_a6.json`.

## manifest_a0125_r2: exit 0

`python scripts/p2sr_merit.py dispatch D:\sim_runs\T081_a0125_r2\pe2_thin_G0wr_v1x9_r3\it16 D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15 0.125`

Stdout: `manifest_a0125_r2_a6.json`.

## manifest_it17: exit 0

`python scripts/p2sr_merit.py dispatch D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it17 D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it16 0.25`

Stdout: `manifest_it17_a6.json`.

## score_seed_it15: exit 0

`python scripts/p2sr_merit.py score D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15`

Stdout: `score_seed_it15_a6.json`.

## score_a025: exit 0

`python scripts/p2sr_merit.py score D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it16 --manifest D:\Codex\2026-11-11\wo\outputs\Claude\results\T081\manifest_a025_a6.json`

Stdout: `score_a025_a6.json`.

## pytest: exit 0

`python -m pytest -q tests/test_merge_surftrans_guard.py tests/test_p2sr_stage0.py`

```text
........                                                                 [100%]
8 passed in 1.09s

```
