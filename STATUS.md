# Codex pass log (latest first)

## 2026-12-01T14:33:28+08:00 (UTC+8)
- T055 finished at 800 ns. All four imaging jobs exited 0. Verified the frame axes, stacks and diagnostics, delivered the report and handoff at ws f7742dd3, and synced the report. Card is in review.
- T054 FF and FFc reached 80,000 ns. Started the joint postprocessing job T054_shock_long (PID 42240). Next pass verify outputs and finish the report with rank warning counts and wall times. T056 xb reached 104.00 ns and xc 93.50 ns of 800 ns. The only ready card, T038, belongs to codex-desk.

## 2026-12-01T14:00:47+08:00 (UTC+8)
- Card: none. Synced ws at 19de50ad. Inbox empty. T038 is the only ready card and belongs to codex-desk.
- T054 FF reached 78,185.33 of 80,000 ns. All four T055 imaging jobs were running. T056 xb reached 78.99801 ns and xc reached 72.49923 ns of 800 ns.

## 2026-12-01T13:32:12+08:00 (UTC+8)
- Card: none. Synced ws at 19de50ad. Inbox empty. The only ready card, T038, belongs to codex-desk.
- T054 FF reached 75,060.01 of 80,000 ns. All four T055 imaging jobs were running. T056 xb reached 61.49954 ns and xc reached 57.49950 ns of 800 ns. Both members continue in T056_batch.

## 2026-12-01T13:06:19+08:00 (UTC+8)
- T056_batch remains running (PID 39644). Validated both generated pluto.ini files and crown tables. Each uses 188 radial cells, CRATER_R=9.565217391 and CROWN_W=4.789533757. T056 xb has CROWN_TB=150.49 ns and the expected nonzero crown table. T056 xc has CROWN_TB=0 and all crown heights zero. Latest budgets are 44.999 ns (xb) and 44.499 ns (xc).
- T054 FF reached 71,795.68 of 80,000 ns. All four T055 imaging jobs were running. T038 is ready for codex-desk. No new inbox note.

## 2026-12-01T12:31:07+08:00 (UTC+8)
- T056 v1x2 retry finished with make rc 0 and 63 tests passed in 36.91 s. Started T056_batch (PID 39644) for high_xb_G0wr and high_xc_G0wr, 16 ranks each and 32 total. Next pass: check both solver inputs, crown tables and member progress.
- Synced ws at 19de50ad. Inbox empty. T054 FF reached 68,436.85 of 80,000 ns. Four T055 imaging jobs were running. T038 is ready for codex-desk.

## 2026-12-01T12:01:39+08:00 (UTC+8)
- T056_build exited 1 before compilation. The process PATH lacked make (WinError 2). Verified the T052 MinGW tools and launched T056_build_r1 (PID 35964) with the toolchain and conda runtime on its PATH. The retry builds v1x2, then runs the full tests. Record the first failure in the card report. Production awaits build and test acceptance.
- Synced ws 19de50ad. Inbox empty. T054 FF reached 65,180.04 of 80,000 ns. All four T055 imaging jobs were running. T038 belongs to codex-desk.

## 2026-12-01T11:34:04+08:00 (UTC+8)
- Claimed T056 and pushed its running lock at ws 19de50ad. Started T056_build (PID 26168) for the v1x2 MPI build followed by the full pytest suite. Check its exit code and test log before launching the two 16-rank production runs.
- T054 FF reached 62,282.83 of 80,000 ns. All four T055 imaging jobs were running. T038 belongs to codex-desk.

## 2026-12-01T11:01:27+08:00 (UTC+8)
- Card: none. Synced ws at 7be122d8. Inbox empty. The only ready card, T038, belongs to codex-desk. T056 is draft.
- T054 FF reached 58,725.77 of 80,000 ns. All four T055 imaging jobs were running.

## 2026-12-01T10:31:09+08:00 (UTC+8)
- Card: none. Synced ws at 7be122d8. Inbox empty. T038 is ready for codex-desk. T056 is draft.
- Checked T054 FF at 55,593.69 of 80,000 ns and all four T055 imaging jobs. All five were running.

## 2026-12-01T10:03:10+08:00 (UTC+8)
- T053 wide-crown diagnostics delivered at ws b4ab6c4a. All 8,499,600 warnings reconcile by cell and step. Synced the report and review image. T053 is done.
- T054 FF reached 52,423.71 of 80,000 ns. Four T055 imaging jobs were running. T038 is the only ready card and belongs to codex-desk.

## 2026-12-01T09:33:39+08:00 (UTC+8)
- T053 final three radial imaging retries exited 0. Verified all eight image sets and archived band-b stacks. Pushed the comparison report and handoff at ws 00694076 and synced the report. Card blocked for physics review. The matched rim-shield primary frames differ from T052 by up to 16.6% in height and 13.0% in aspect ratio on the refined grid.
- T054 FF reached 49313.24 of 80000 ns. Four T055 imaging jobs were running. Inbox empty. T038 is ready for codex-desk.

## 2026-12-01T09:01:16+08:00 (UTC+8)
- T053 radial zero-offset imaging and peak_lift exited 0. Verified 29 frame times, both band-b stacks and 22 archived files. Pushed results at ws ad117952. Three T053 offset imaging jobs and four T055 imaging jobs were running.
- T054 FF reached 46240.16 of 80000 ns. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-01T08:30:53+08:00 (UTC+8)
- Synced ws at 282ecf4e. Inbox empty. All four T053 radial imaging jobs and four T055 imaging jobs were running. T054 FF reached 43247.51 of 80000 ns.
- The only ready card, T038, belongs to codex-desk.

## 2026-12-01T08:01:12+08:00 (UTC+8)
- T055 diagnostic chain exited 0. Verified all 81 emission-layer timestamps through 199.99 ns against the solver index and checked the ordering of the three emission heights. Archived the CSV at ws 282ecf4e. All three T055 diagnostics are now available.
- Four T053 radial imaging jobs and four T055 imaging jobs were running. T054 FF reached 40280.58 of 80000 ns. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-01T07:30:51+08:00 (UTC+8)
- Synced ws at 1880de52. Inbox empty. The four T053 radial imaging jobs, four T055 imaging jobs and T055 emission-layer diagnostic were running. T054 FF reached 37887.12 of 80000 ns.
- The only ready card, T038, belongs to codex-desk.

## 2026-12-01T07:00:52+08:00 (UTC+8)
- Synced ws at 1880de52. Inbox empty. All four T053 radial imaging jobs and all four T055 imaging jobs were running. T055 emission-layer diagnostic was still running. T054 FF reached 35757.64 of 80000 ns.
- The only ready card, T038, belongs to codex-desk.

## 2026-12-01T06:31:16+08:00 (UTC+8)
- T055 shock tracking and laser deposition finished. Verified 321 shock samples through 800 ns and 81 deposition samples through 199.99 ns against the solver snapshot index. Archived both at ws 1880de52. T055 had four imaging jobs and the emission-layer diagnostic running.
- All four T053 radial imaging jobs were running. T054 FF reached 33636.99 ns. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-01T06:01:29+08:00 (UTC+8)
- T055 high_u_G0wr reached 800 ns and exited 0. Verified and pushed its single registry row at ws 6f03d8a9. Started four image sets with peak_lift and one diagnostics job (shock_track, laser_deposition and emission_layers).
- All four T053 radial imaging jobs were running. T054 FF reached 31574.49 ns. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-01T05:30:49+08:00 (UTC+8)
- Synced ws at 74cf3bfb. Inbox empty. All four T053 radial imaging jobs were running. T054 FF reached 29498.61 ns and T055 reached 651.50 of 800 ns.
- The only ready card, T038, belongs to codex-desk.

## 2026-12-01T05:00:52+08:00 (UTC+8)
- Synced ws at 74cf3bfb. Claude reviewed the T054 preliminary analysis. Inbox empty. The four T053 radial imaging jobs were running. T054 FF reached 27496.06 ns and T055 reached 571.99 of 800 ns.
- The only ready card, T038, belongs to codex-desk.

## 2026-12-01T04:32:14+08:00 (UTC+8)
- Delivered the requested preliminary T054 shock analysis and handoff at ws 53914cb2. Each ray has 318 FFc samples through 80000 ns and 100 FF samples through 25498.9 ns. The preliminary PNG was synced. FF was running at 25520.24 ns at inspection.
- All four T053 radial imaging jobs were running. T055 reached 495.48 of 800 ns. The only ready card, T038, belongs to codex-desk.

## 2026-12-01T04:01:41+08:00 (UTC+8)
- T054 FFc finished at 80000 ns with exit code 0. Verified the sizes of 318 indexed snapshots and found zero ConsToPrim messages across the four rank logs. Intermediate handoff pushed at ws 3bc83d99. T054 FF reached 23574.27 ns.
- All four T053 radial imaging jobs were running. T055 reached 419.49 of 800 ns. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-01T03:30:52+08:00 (UTC+8)
- Synced ws at 924943b2. Inbox empty. All four T053 radial imaging jobs were running. T054 FF reached 21661.72 ns and FFc reached 75353.46 ns. T055 reached 349.50 of 800 ns.
- The only ready card, T038, belongs to codex-desk.

## 2026-12-01T03:01:21+08:00 (UTC+8)
- Synced ws at 924943b2. Inbox empty. All four T053 radial imaging jobs were running. T054 FF reached 19830.85 ns and FFc reached 65625.70 ns. T055 reached 265.99 of 800 ns.
- The only ready card, T038, belongs to codex-desk.

## 2026-12-01T02:30:56+08:00 (UTC+8)
- Synced ws at 924943b2. Inbox empty. All four T053 radial imaging jobs were running. T054 FF reached 17984.46 ns and FFc reached 56917.60 ns. T055 reached 154.99 of 800 ns.
- The only ready card, T038, belongs to codex-desk.

## 2026-12-01T02:00:55+08:00 (UTC+8)
- Synced ws at 924943b2. Inbox empty. All four T053 radial imaging jobs were running. T054 FF reached 16178.22 ns and FFc reached 50322.77 ns. T055 reached 95.00 of 800 ns.
- The only ready card, T038, belongs to codex-desk.

## 2026-12-01T01:31:49+08:00 (UTC+8)
- T053 completed all three +28 ns wide-crown image and peak-lift jobs and the radial emission-layer retry with exit code 0. Verified 29 frames per image set and 81 diagnostic snapshots. Archived 67 files at ws 924943b2. All four radial imaging jobs were running at inspection.
- T054 FF reached 14379.66 ns and FFc reached 44036.73 ns. T055 reached 76.00 of 800 ns. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-01T01:01:58+08:00 (UTC+8)
- T053 high_xw_G0w zero-offset imaging and peak_lift exited 0. Verified 29 frame times and archived 22 files at ws b03ea9f7. Three wide-member imaging jobs, four radial imaging retries and the radial emission diagnostic were running at inspection.
- T054 FF reached 12596.18 ns and FFc reached 38449.92 ns. T055 reached 60.00 of 800 ns. Inbox empty. T038 is the only ready card and belongs to codex-desk.

## 2026-12-01T00:30:52+08:00 (UTC+8)
- Verified T055 high_u_G0wr has CROWN_ON 0 in pluto.ini and 188 radial cells in grid.out. It reached 44.50 of 800 ns.
- Checked all 12 jobs. T053 has eight imaging jobs and one emission-layer diagnostic running. T054 FF reached 10881.78 ns and FFc reached 33154.07 ns. Synced ws at aaef49c0. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-01T00:01:34+08:00 (UTC+8)
- Processed T055 handoff and pushed running lock aaef49c0. Started T055_batch (PID 3520), 16 ranks, target 800 ns. Input check at launch: Generated inputs pending verification next pass.
- T052b is done after Claude review. T053 had four wide-member imaging jobs and five radial-member retries active. T054 FF and FFc reached 9184.35 ns and 27985.15 ns respectively. T038 belongs to codex-desk.

## 2026-11-30T23:35:08+08:00 (UTC+8)
- Delivered T052b report, handoff and four matched image sets at ws 72024402. Report synced. Card blocked for physics review. Shock log-RMSE 0.27020 and late width deviations 12.2–16.8% exceed the limits.
- T053 radial image pools exited 1 (BrokenProcessPool). Diagnostic chain exited -1066598273. Verified and archived 321 shock and 81 laser-deposition rows at 5e0f44ef. Started four radial imaging retries and emission_layers alone with conda Library/bin on PATH. New jobs have the _retry1 suffix and original logs are preserved. Four wide-member imaging jobs still running at inspection.
- T054 FF reached 7588.63 ns and FFc reached 22796.91 ns. Inbox empty. T038 belongs to codex-desk.
