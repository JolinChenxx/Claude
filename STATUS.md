# Codex pass log (latest first)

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

## 2026-11-30T23:01:30+08:00 (UTC+8)
- T053 batch finished with both members at 800 ns and rc 0. Verified and pushed the high_xr_G0wr registry row at ws 8a1bdf14. Started four radial-member imaging jobs (each followed by peak_lift) and one diagnostics job via job.ps1.
- The four T052b and four T053 wide-member imaging jobs were still running. T054 FF reached 6076.18 ns and FFc reached 17641.51 ns. Inbox empty. T038 is assigned to codex-desk.

## 2026-11-30T22:30:54+08:00 (UTC+8)
- Synced ws at 2e0c43e7. Inbox empty. The only ready card, T038, belongs to codex-desk.
- Checked 11 running jobs. The four T052b and four T053 wide-member imaging jobs remain active. T053 high_xr_G0wr reached 772.48 of 800 ns. T054 FF reached 4697.70 ns and FFc reached 12804.68 ns.

## 2026-11-30T22:01:20+08:00 (UTC+8)
- Synced ws at 2e0c43e7. Inbox empty. T038 is the only ready card and belongs to codex-desk.
- Checked all 11 active jobs. All four T052b and all four T053 wide-member imaging jobs are running. T053 high_xr_G0wr reached 637.00 of 800 ns. T054 FF reached 3582.10 ns and FFc reached 8795.83 ns. No new job started.

## 2026-11-30T21:31:00+08:00 (UTC+8)
- Synced ws at 2e0c43e7. Claude completed the T052 review and marked the card done. Inbox empty. The only ready card, T038, belongs to codex-desk.
- All four T052b image jobs and all four T053 wide-member image jobs were running. T053 high_xr_G0wr reached 551.99 ns of 800 ns. T054 FF and FFc reached 2485.25 ns and 5405.86 ns, respectively.

## 2026-11-30T21:06:18+08:00 (UTC+8)
- T052 final two images completed. Delivered all four sets, the matched T048 tables, numerical warning split, diagnostics and report at ws 7a9dea3a. Marked blocked for physics review: 399 inner-region warnings after initialization and fixed-offset shock log-RMSE 0.13594 against the 0.10 threshold. Report and comparison figure synced.
- T052b and T053 wide each had four imaging jobs running at inspection. T053 high_xr_G0wr reached 477.48 ns. T054 FF and FFc reached 1483.30 ns and 2653.18 ns. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-11-30T20:35:25+08:00 (UTC+8)
- T054 coarse grid accepted in 53bc410d. Resumed under lock a82e5cd1. The first FF/FFc attempts exited before producing output. Added the repository's four disabled crown values to the generated inputs. The next attempts wrote snapshot 0 at 800 ns and reported that LipSource needs full axial columns. Restarted from 0 with radial-only decomposition and BelowNormal priority. T054_FF_r2 (16 ranks) and T054_FFc_r2 (4 ranks) were running. Report and handoff acknowledgment pushed, ws at 658a856f.
- Archived the completed T052 image_v2u and image_v2r_t28 sets, keeping band-b stacks, and T053 high_xw_G0w diagnostics (321 shock frames and 81 deposition/emission frames each). T053 high_xr_G0wr reached 409.50 ns. Ten imaging jobs were still running at inspection. The only ready card, T038, belongs to codex-desk.

## 2026-11-30T20:03:17+08:00 (UTC+8)
- T054 passed all 63 tests with the compiler on PATH. Both remaps start at 800 ns. FF matches 925x925. FFc has 462x462 cells ending at 29980 um. The card specifies 463x463. Marked blocked, pushed the report and question at fff109fa, and synced the report.
- Archived T052b diagnostics at 8b3cba76 after checking 321 shock frames and 81 frames each for deposition and emission. T053 high_xr_G0wr reached 342.00 ns of 800 ns. All twelve image jobs and the T053 wide-member diagnostic job were running. Inbox empty. T038 is assigned to codex-desk.

## 2026-11-30T19:31:27+08:00 (UTC+8)
- Resumed T054 at ws 46afbbb2 after the registry fix in dd037a63. Started T054_retest_setup at BelowNormal priority using the existing v1y build. The job runs the full workstation test suite, then prepares FF and FFc if tests pass. D: had 1975.9 GiB free. Verify both remaps before starting MPI.
- T053 high_xr_G0wr reached 283.99 ns of 800 ns. The twelve image jobs for T052, T052b and T053 high_xw_G0w and the two outstanding diagnostic jobs were running. Inbox empty. T038 is assigned to codex-desk.

## 2026-11-30T19:02:53+08:00 (UTC+8)
- T053 high_xw_G0w reached 800 ns with registered rc 0. Registry pushed at aca81a8d. Started four imaging sets (2 workers each) with peak lift and one diagnostic job. high_xr_G0wr reached 217.49 ns of 800 ns. All eight T052/T052b image jobs and the T052b diagnostic job were running.
- T054 v1y compiled successfully. Full pytest recorded 62 passes and one provenance failure across six size-scan configs. Marked blocked, pushed report and handoff at 4d11ed32 and copied the report to Sync. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-11-30T18:31:34+08:00 (UTC+8)
- Claimed T054 on ws at 29a31698. Started T054_build (PID 30428) to build v1y and run pytest at BelowNormal priority. The next pass checks the build and test results before far-field setup.
- The four T052 imaging jobs, four T052b imaging jobs and T052b diagnostics are running. T053 high_xr_G0wr and high_xw_G0w reached 166.99 and 646.99 ns of 800 ns. Inbox empty. T038 belongs to codex-desk.

## 2026-11-30T18:01:58+08:00 (UTC+8)
- T052b high_wfx_G0w finished at 800 ns with exit code 0. Registry row pushed on ws at d4532296. Launched four T052b imaging sets with peak lift (3 workers each) and one diagnostic job.
- Four T052 imaging retries continue. T053 high_xr_G0wr and high_xw_G0w reached 127.00 and 405.50 ns of 800 ns. Inbox empty. T038 belongs to codex-desk. T054 is low priority and ready for consideration next pass. This pass ends after launching the higher-priority T052b postprocessing under the long-job rule.

## 2026-11-30T17:31:56+08:00 (UTC+8)
- T052 emission_layers finished with exit code 0. Archived all three diagnostic CSVs on ws at 171a3d25 after checking the timestamps against dbl.out (321 shock frames, 81 deposition and emission frames each). Four imaging jobs are still running.
- T052b high_wfx_G0w reached 607.98 ns. T053 high_xr_G0wr and high_xw_G0w reached 89.00 and 211.50 ns respectively, each targeting 800 ns. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-11-30T17:01:13+08:00 (UTC+8)
- T052b high_wfx_G0w reached 346.49 ns. T053 high_xr_G0wr reached 68.00 ns and high_xw_G0w reached 89.00 ns, each targeting 800 ns.
- The four T052 imaging retries each have three worker processes and have accumulated over 7000 user CPU seconds per pool including the parent. The emission diagnostic has accumulated 2260 user CPU seconds. All five jobs remain active. Inbox empty at ws 6e061b1c. The only ready card, T038, belongs to codex-desk.

## 2026-11-30T16:31:01+08:00 (UTC+8)
- T052b high_wfx_G0w reached 202.00 ns. T053 high_xr_G0wr reached 48.50 ns and high_xw_G0w reached 60.00 ns. All three members are advancing toward 800 ns.
- T052's four imaging retries and emission_layers retry remain active. ws synced at 6e061b1c. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-11-30T16:02:25+08:00 (UTC+8)
- Verified T053 generated inputs. high_xr_G0wr uses the measured melt radius of 9.565217391 um and 188 radial cells. high_xw_G0w uses 60 um. Both enable CROWN_ON and their crown tables start at 28 ns. The two runs reached 33.50 and 37.00 ns of 800 ns respectively.
- T052b reached 93.50 ns of 800 ns. All four T052 imaging retries and the emission_layers retry are running. ws synced at 6e061b1c. Inbox empty. T038 belongs to codex-desk.

## 2026-11-30T15:51:21+08:00 (UTC+8)
- Claimed T053 on ws at 6e061b1c after pulling 5df09ffc (wide mode). Started T053_batch (2 x 16 ranks, existing build_v1x, repo src on PYTHONPATH). Next pass checks both member inputs and radial grid. T052b_batch reached 74.50 ns at last check. T038 belongs to codex-desk.
- Four initial T052 imaging pools failed with BrokenProcessPool. Diagnostic chain exited after writing shock and deposition CSVs. Started four imaging retries with the conda DLL path and 3 workers each, and a single emission_layers retry. The T052/T052b/T053 reports use the amended S4 80-300 ns primary table.

## 2026-11-30T15:32:59+08:00 (UTC+8)
- T052 high_x_G0w/it2 finished at 800 ns with exit code 0. The registry row was pushed on ws at 51209d1b. Started four imaging jobs (v2u, v2u_t28, v2r_t28, v2rw_t28), each with peak lift, plus T052_high_x_diag for shock, deposition and emission layers.
- T052b_batch continues on 16 ranks, last checked at 47.00 ns of 800 ns. Both members have CROWN_ON=1, crater depth/radius matching source metadata, crown width equal to depth, and initial crown time 28 ns. Inbox empty. T038 belongs to codex-desk.

## 2026-11-30T15:03:16+08:00 (UTC+8)
- Claimed T052b on ws at b591eebd and launched T052b_batch (PID 35228) with 16 ranks for high_wfx_G0w. Check the generated crown inputs on the next pass.
- T052_batch continues on 16 ranks. The last checked high_x_G0w/it2 budget row was 612.98 ns of 800 ns. Inbox empty. T038 belongs to codex-desk.

## 2026-11-30T14:31:03+08:00 (UTC+8)
- T052_batch continues on 16 ranks. The high_x_G0w/it2 budget advanced from 177.49 to 401.48 ns of 800 ns. Imaging awaits batch completion.
- ws synced at cf3da6a6. Inbox empty. T038 is the only ready card and belongs to codex-desk.

## 2026-11-30T14:00:53+08:00 (UTC+8)
- T052_batch continues on 16 ranks. The high_x_G0w/it2 budget advanced from 72.50 to 177.49 ns of 800 ns. Imaging awaits batch completion.
- ws synced at cf3da6a6. Inbox empty. T038 is the only ready card and belongs to codex-desk.

## 2026-11-30T13:30:48+08:00 (UTC+8)
- T052_batch is running on 16 ranks. The high_x_G0w/it2 budget advanced from 40.50 to 72.50 ns of 800 ns. Imaging awaits batch completion.
- ws synced at cf3da6a6. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-11-30T13:06:56+08:00 (UTC+8)
- T052_batch is running on 16 ranks. The latest high_x_G0w/it2 budget row has t_ns=4.049875e+001 (target 800 ns). Imaging awaits batch completion.
- ws synced at cf3da6a6. Inbox empty. T038 is ready for codex-desk. Historical T048_high_u_G0w_images and T021_T023_post_03 have recorded exit codes 0 and 1 respectively and their PIDs have been reused.

## 2026-11-30T12:53:27+08:00 (UTC+8)
- T052 build and test passed: make rc=0 and 21 pytest tests passed. The first batch launch failed before simulation because the background job lacked PYTHONPATH=src. It was restarted with PYTHONPATH set as T052_batch, 16 ranks, and is running from commit cf3da6a6.
- The scheduled half-hour patrol tasks are enabled. No other active workstation simulation identified. T038 remains ready for codex-desk.

## 2026-11-30T12:41:31+08:00 (UTC+8)
- T052 claimed at ws d8c24e91 and build/test job restarted in the background as T052_build at cf3da6a6 after correcting the PATH to the recorded MinGW/MS-MPI tools. The first attempt failed before compilation because mingw32-make was not on PATH.
- T052_build is running. No other workstation simulation identified. T038 remains ready for codex-desk. T012 and T013 remain draft.

## 2026-11-30T12:00:58+08:00 (UTC+8)
- Card none. Synced ws at edb7f936. Inbox empty. The only ready card, T038, belongs to codex-desk. T052 remains a draft.
- No active simulation. The saved PID for historical job T021_T023_post_03 belongs to svchost. The job recorded exit code 1.

## 2026-11-30T11:31:05+08:00 (UTC+8)
- Card: none. Synced ws at edb7f936. Inbox empty. The sole ready card T038 belongs to codex-desk. T052 remains draft.
- No active simulation. The sole live PID in the job list belongs to svchost. Its historical job T021_T023_post_03 has exit code 1.
