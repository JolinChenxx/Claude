# T081 round-1 dispatch and image handoff

- Time: 2026-12-12 07:27 +08:00
- Parent: `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it16`
- Runtime: v1x9 executable `D:\sim_tools\pluto_lip\build_v1x9\mpi\pluto.exe`; 16 MPI ranks each; `G0wr`, `thin`, `tstop=800 ns`, analysis cadence 0.5 ns.

## Dispatch gate and launches

| Trial | Alpha | Run directory | Dispatch | Manifest | Job |
|---|---:|---|---|---|---|
| `it17_a050` | 0.5 | `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it17_a050\it17` | PASS; max transmission error `1.11e-16`, max pwall error `1.19e-7 Pa` | `results/T081/manifest_it17_a050_a7.json` | `T081_it17_a050`, 16 ranks, running |
| `it17_a0125` | 0.125 | `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it17_a0125\it17` | PASS; max transmission error `1.11e-16`, max pwall error `5.96e-8 Pa` | `results/T081/manifest_it17_a0125_a7.json` | `T081_it17_a0125`, 16 ranks, running |

Both dispatches used the exact it16 run as seed. No alpha=1/16 trial was prepared or launched. The launch records/jobs were started through `scripts/win/job.ps1`; each wrapper runs the solver, merges surftrans, and on successful completion writes a run-local convergence record and one results registry row for subsequent A7 scoring. The remaining 32 physical cores are left free for the planned Stage 0 task.

### Source preparation note

A fresh direct invocation of the target builder in the current lipsim Python process terminated with Windows status `0xC06D007F` (same delay-load/LAPACK environment fault previously observed around `numpy.polynomial.legendre.leggauss(8)`). No solver was launched from those failed attempts. To avoid changing or working around the tool, I reused the already-generated source bundles from the earlier path-construction attempt, copied their input bytes into the new intended run directories, and independently reran the A7 dispatch gate on those exact destination files. Both gates passed; manifests bind the copied NPZ, source binary, deployed binary, and `pluto.ini` hashes. The earlier misplaced artifacts were left intact.

## Completed imaging handoff — frames first

The three pending strict-v3 images (29 metric frames each) are complete. Figures and scorecard:

- `results/figures/frames_T081_round1_early.png`
- `results/figures/frames_T081_round1_late.png`
- `results/T081/scorecard_round1_images.md`

The scorecard records the it15 reference plus `a050_r2`, `a0125_r2`, and the previous `it17`. Caveats already recorded there: the reference has no shock CSV (`n/a`), and image revision fields for new rows are `unknown`.

## Next actions

- On completion of each new run: verify rc=0 / terminal 800 ns, score with A7 and its manifest, then strict v3 imaging with the it15 reference row, figures first, scorecard and handoff.
- Do not dispatch alpha=1/16. Do not start/analyse Stage 0 until separately directed.