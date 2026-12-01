# Codex pass log (latest first)

## 2026-12-02T02:00:49+08:00 (UTC+8)
- Both T057 emission-layer jobs are running after 2 h 58 min.
- Both T058 batches are running. Solver times in ns are 82.5 for high_xg_G0wr, 74.5 for high_xgb_G0wr, 63.0 for high_xg_G0wrr and 78.5 for high_wfxg_G0wr.
- Synced ws at 0524e9de. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-02T01:31:06+08:00 (UTC+8)
- T057: both emission-layer diagnostics are running after 2 h 28 min.
- T058: both batches are running. Solver times in ns are 67.5 for high_xg_G0wr, 60.5 for high_xgb_G0wr, 55.0 for high_xg_G0wrr and 61.5 for high_wfxg_G0wr.
- Synced ws at 0524e9de. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-02T01:02:02+08:00 (UTC+8)
- T056: verified the final xb image_v2u_t28 set and archived all eight sets. The card was closed upstream. Delivered report and handoff on ws at 511c6f5b and verified the report copy in D:/Sync/T056.
- T058: acknowledged Claude's acceptance of 248 radial cells and the input tables. Both batches are running. Latest budget entries: high_xg_G0wr=54.5 ns, high_xgb_G0wr=52 ns, high_xg_G0wrr=47 ns, high_wfxg_G0wr=47 ns.
- Both T057 emission-layer jobs are running (~1 h 58 min). T038 is the only ready card and belongs to codex-desk.

## 2026-12-02T00:34:07+08:00 (UTC+8)
- T058: both batches running. Checked all four crater/crown histories, times, and startup markers. Solver progress: high_xg_G0wr=42.5 ns, high_xgb_G0wr=41.5 ns, high_xg_G0wrr=38 ns, high_wfxg_G0wr=31.5 ns. Sent grid-count question (G0wrr 248 in config and grid.out, 168 in card).
- T056: archived three new xb image sets and completed five-member comparison tables on ws at cc90f0b9. Seven of eight sets accepted. xb image_v2u_t28 was still running at check.
- Both T057 emission-layer jobs still running (~1 h 28 min). Inbox empty. Only ready card T038 is owned by codex-desk.

## 2026-12-02T00:01:45+08:00 (UTC+8)
- T058: v1x3 MPI build succeeded; all 63 tests passed in 39.24 s. Started separate T058_batch (PID 9192) and T058cd_batch (PID 36112), two 16-rank members per batch. No solver time or geometry accepted at launch. Acknowledged inbox and pushed interim report: ws c688242c.
- Four T056 xb imaging jobs (~5 h 29 min) and two T057 layers jobs (~58 min) still running at check. No repeat launches. T038 is owned by codex-desk; no other ready codex card.

## 2026-12-01T23:32:49+08:00 (UTC+8)
- T057: applied the gross-mass clarification and reran only the two near-face jobs. Verified post-pulse shares: T055 4.2826%, T056 xc 4.1517%; updated report/source tables on ws (83699708). Both layer jobs remained running (~28 min). Four T056 xb imaging jobs were running (~4 h 59 min).
- T058 became ready during sync. Pushed lock fbad703a and started T058_build (8 threads, v1x3 MPI build then full tests). No production runs launched before build/test acceptance. Keep T058 inbox reminder until both batch launches are handled. T038 belongs to codex-desk.

## 2026-12-01T23:03:00+08:00 (UTC+8)
- T057: accepted 6/8 CSVs and pushed interim audit plus source-definition question on ws (32f5e63a). Both original layers jobs exited with 0xC06D007F; T055 one-frame test passed with lipsim Library/bin on PATH. Started single-thread background replacements T057_{T055,T056}_layers_env1, preserving original logs. No solver runs.
- Four T056 xb imaging jobs still running (~4 h 29 min). Inbox empty. T058 is draft: 32 cores kept available. T038 belongs to codex-desk.

## 2026-12-01T22:34:30+08:00 (UTC+8)
- T057: pushed running lock 8c843739, then launched six single-threaded background diagnostics (T057_{T055,T056}_{nearface,species,layers}) on T055 high_u_G0wr and T056 high_xc_G0wr. No solver started. Inbox instruction acknowledged on ws at 4553f241.
- Four T056 xb image jobs still running (~4 h). Leave 32 physical cores available for T058 (not on ws at launch); T038 is owned by codex-desk.

## 2026-12-01T22:31:05+08:00 (UTC+8)
- T056: all four xb imaging jobs still running (~3 h 59 min); no output files yet. Four xc image sets and both diagnostic chains were already accepted. No new completions or launches.
- ws synced at 5c2e8424; inbox empty. No ready card for this workstation: T038 belongs to codex-desk.

## 2026-12-01T22:01:55+08:00 (UTC+8)
- T056: accepted all four xc imaging jobs, matched all 29 experimental times, checked offsets and finite band-b stacks. Archived 88 files; report and results pushed at f543e500 on ws.
- Four xb imaging jobs still running (~3 h 29 min); both diagnostics already accepted. Inbox empty; the only ready card (T038) belongs to codex-desk. No new jobs started.

## 2026-12-01T21:31:18+08:00 (UTC+8)
- T056: xb diagnostics finished (rc 0). Verified time coverage and file hashes for all three CSVs; both members' diagnostics are now archived. Updated interim report and pushed ws at e5e96e4d.
- All eight image jobs still running (xb about 3 h, xc about 4 h 29 min). No new jobs launched. Inbox empty; T038 is ready but owned by codex-desk.

## 2026-12-01T21:00:57+08:00 (UTC+8)
- T056: all eight imaging jobs still running (xb ~2 h 29 min; xc ~3 h 59 min). xb shock and laser CSVs present; emission_layers.py still running. xc diagnostics previously archived. No new completions or launches.
- ws synced at 33b04b6a; inbox empty. Only ready card T038 belongs to codex-desk.

## 2026-12-01T20:30:46+08:00 (UTC+8)
- Card: T056 (monitoring). Synced ws at 33b04b6a; inbox empty. T038 is ready but owned by codex-desk.
- Both simulations reached 800 ns. All eight image jobs and xb diagnostics are still running (last printed diagnostic time: 199.99780 ns). xc diagnostics previously verified. No new completions or launches.

## 2026-12-01T20:00:45+08:00 (UTC+8)
- Card: none. Synced ws at 33b04b6a. Inbox empty. The only ready card, T038, belongs to codex-desk.
- T056: both production runs reached 800 ns. All eight imaging jobs and the xb diagnostic chain were still running. The xc diagnostic outputs were already archived. No new completions or launches.

## 2026-12-01T19:31:51+08:00 (UTC+8)
- T056: rescanned all 16 xb rank logs. Last ConsToPrim at step 46408, zero fluid warnings in five snapshot intervals spanning 147.4900 to 159.9903 ns around the 150.49 ns breakup. Pushed the interim report on ws at 33b04b6a.
- All eight imaging jobs and the xb diagnostics chain were running; xc diagnostics previously archived. No new launches. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-01T19:01:42+08:00 (UTC+8)
- T056: xc diagnostics exited 0. Validated and archived all three tables. All-region ConsToPrim counts reconcile by cell and 1,000-step bin (xb 523,468; xc 142,203). The breakup fluid-region histogram is still pending.
- Both production runs reached 800 ns. At inspection all eight imaging jobs and the xb diagnostics job were running. No new jobs started. Inbox empty. T038 belongs to codex-desk.

## 2026-12-01T18:31:56+08:00 (UTC+8)
- T056_batch finished, both members rc 0 at 800 ns. Verified xb endpoint and all 16 Done records. Pushed its registry row (d5dabc42) and interim production report (f7a6d523). Started four T056_xb_image jobs and T056_xb_diag. All four xc imaging jobs and xc diagnostics were still running at inspection.
- Card remains running pending postprocessing and comparisons. Inbox empty; the only ready card, T038, belongs to codex-desk.

## 2026-12-01T18:00:37+08:00 (UTC+8)
- Card: none. Synced ws at 587d5716. No inbox instructions. T038 is ready for codex-desk only.
- T056_batch: high_xb_G0wr reached 742.9904 of 800 ns. All four imaging jobs and the diagnostics job for the completed high_xc_G0wr member were running. No jobs started or stopped.

## 2026-12-01T17:30:40+08:00 (UTC+8)
- Card: none. Synced ws at 587d5716. No inbox instructions. The only ready card, T038, belongs to codex-desk.
- T056_batch: high_xb_G0wr reached 582.997 of 800 ns. For high_xc_G0wr (800 ns), all four imaging jobs and the diagnostics job were still running; none restarted.

## 2026-12-01T17:01:20+08:00 (UTC+8)
- T056 high_xc_G0wr reached 800 ns, rc 0, all 16 ranks Done. Verified and pushed its registry row (ws 587d5716). Started four xc imaging/peak-lift jobs (T056_xc_image_v2r_t28, T056_xc_image_v2rw_t28, T056_xc_image_v2u_t28, T056_xc_image_v2u) and T056_xc_diag. Check outputs next pass.
- T056_batch continues high_xb_G0wr, latest 454.4826 of 800 ns. Inbox empty. T038 is ready for codex-desk only.

## 2026-12-01T16:31:00+08:00 (UTC+8)
- Card: none. Synced ws at 24037dce. Inbox empty. The only ready card, T038, belongs to codex-desk.
- T056_batch running (PID 39644). Latest budget times: high_xb_G0wr 365.4859 ns and high_xc_G0wr 620.4990 ns of 800 ns.

## 2026-12-01T16:00:50+08:00 (UTC+8)
- Card: none. Synced ws at 24037dce. Inbox empty. T038 is ready for codex-desk, not this workstation.
- T056_batch (PID 39644) running. Latest budget times: high_xb_G0wr 306.5000 ns and high_xc_G0wr 444.9984 ns of 800 ns.

## 2026-12-01T15:31:08+08:00 (UTC+8)
- Card: none. Synced ws at 24037dce. Inbox empty. The only ready card, T038, belongs to codex-desk.
- T056_batch still running: high_xb_G0wr reached 232.9885 ns and high_xc_G0wr reached 268.9815 ns of 800 ns. Neither member requires a restart.

## 2026-12-01T15:03:07+08:00 (UTC+8)
- T054: verified both 80,000 ns endpoints, all 20 rank logs, CSV, summary and plot. Handed off for review at ws 999e57e2 and synced the report and figure. T055 is now done.
- T056_batch still running: xb 162.9994 and xc 171.4832 of 800 ns. No inbox instructions. T038 is ready for codex-desk only.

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
