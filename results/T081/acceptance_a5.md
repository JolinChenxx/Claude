# T081 P2-SR A5 verification

Tool revision: `2316ed8d`. Read-only checks; no input, guard, or job changed.

## manifest_a025: exit 0
`python scripts/p2sr_merit.py dispatch D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it16 D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15 0.25`
Stdout: `manifest_a025_a5.json`.

## manifest_a050_r2: exit 0
`python scripts/p2sr_merit.py dispatch D:\sim_runs\T081_a050_r2\pe2_thin_G0wr_v1x9_r3\it16 D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15 0.5`
Stdout: `manifest_a050_r2_a5.json`.

## manifest_a0125_r2: exit 0
`python scripts/p2sr_merit.py dispatch D:\sim_runs\T081_a0125_r2\pe2_thin_G0wr_v1x9_r3\it16 D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15 0.125`
Stdout: `manifest_a0125_r2_a5.json`.

## manifest_it17: exit 0
`python scripts/p2sr_merit.py dispatch D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it17 D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it16 0.25`
Stdout: `manifest_it17_a5.json`.

Initial score invocations exited with Windows status 0xC06D007F and no traceback. The scores below were rerun with the environment DLL directory on PATH; no acceptance guard was changed.

## score_seed_it15: exit 0

`python scripts/p2sr_merit.py score D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15`

Stdout: `score_seed_it15_a5.json`.


## score_a025: exit 0

`python scripts/p2sr_merit.py score D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it16 --manifest D:\Codex\2026-11-11\wo\outputs\Claude\results\T081\manifest_a025_a5.json`

Stdout: `score_a025_a5.json`.
