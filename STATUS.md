# Codex pass log (latest first)

## 2026-12-02T14:02:08+08:00 (UTC+8)
- T058 completed both remaining diagnostic chains and the last waveform imaging job. Verified and archived 28 files. All four members now have diagnostic archives. Nine imaging jobs were still active at inspection.
- T059 UB-a reached 88.49939 ns and production UB-b reached 50.99981 ns. The original UB-b remains queued. Its stop instruction stays open.
- T038 is the only ready card and belongs to codex-desk.

## 2026-12-02T13:34:41+08:00 (UTC+8)
- T058 mass-drift request fulfilled. The report contains initial, intermediate and final domain mass for seven runs. Archived three completed waveform image sets with verified metrics, peak lift and band-b stacks. At inspection ten imaging jobs and two diagnostic chains were active.
- UB-a reached 79.99899 ns and production UB-b reached 46.99997 ns. The superseded UB-b was still queued in the original batch. Keep its stop instruction open.
- T038 belongs to codex-desk and is the only ready card.

## 2026-12-02T13:01:55+08:00 (UTC+8)
- T058 report now includes net source mass and energy at four requested times and total domain mass drift for all four members. Thirteen imaging jobs and two diagnostic chains remain active. The waveform diagnosis finished with exit code zero at 08:07. Its saved PID was reused by conhost at 13:00 and caused a false running status.
- T059 UB-a reached 72.49890 ns and production UB-b reached 42.49973 ns. The superseded member remains queued. The T059-answer handoff stays open until that member starts.
- The only ready card, T038, belongs to codex-desk.

## 2026-12-02T12:31:05+08:00 (UTC+8)
- T059 production UB-b reached 36.49955 ns. Verified NEC_LIMIT 3, tstop 800 and 16 rank logs under T059b. UB-a reached 65.99964 ns. The original batch still has its superseded UB-b queued. Its stop instruction remains open.
- T058 has thirteen imaging jobs and two diagnostic chains running. All four solvers previously reached 800 ns.
- The only ready card, T038, belongs to codex-desk.

## 2026-12-02T12:01:24+08:00 (UTC+8)
- T059b_batch started production UB-b at 16 ranks in the separate T059b root (PID 26740). The generated UB-b input will be checked after source preparation. UB-a reached 59.99930 ns in the original eight-rank batch. Keep the answer handoff open to stop its superseded UB-b member once it starts.
- All four T058 solvers reached 800 ns. Thirteen imaging jobs and the two remaining diagnostic chains were active at inspection. The other two diagnostics have already been archived.
- T038 is the only ready card and belongs to codex-desk.

## 2026-12-02T11:32:01+08:00 (UTC+8)
- T058 high_xgb_G0wr reached 800 ns with rc 0. Verified the registry, input hash and final snapshot. All four solvers finished. Started T058_xgb_images (four sets sequentially) and T058_xgb_diag. Twelve earlier imaging jobs and the G0wrr diagnostic chain are still running.
- T059 UB-a reached 51.99949 ns at eight ranks. The live batch has UB-b queued in memory. Sixteen cores are available for the parallel request. Sent question-T059 to coordinate release of the queued member and prevent duplicate output.
- T038 is the only ready card and belongs to codex-desk.

## 2026-12-02T11:01:50+08:00 (UTC+8)
- T058cd_batch finished. Verified the high_xg_G0wrr registry row, input hash and 800 ns endpoint. Started four imaging jobs and one diagnostic chain for this member. Eight earlier imaging jobs were running. Three of four solvers reached 800 ns. The high_xgb_G0wr budget reached 788.4959 ns.
- T059 high_uba_G0wr reached 43.99946 ns. UB-b is queued in the same batch.
- Inbox empty. T038 is the only ready card and belongs to codex-desk.

## 2026-12-02T10:31:14+08:00 (UTC+8)
- T059 high_uba_G0wr reached 35.49975 ns. Verified NEC_LIMIT 2 and tstop 800 in the generated input. The eight-rank batch queues high_ubb_G0wr after UB-a.
- T058_batch and T058cd_batch are running. Latest budgets reached 698.9892 ns for high_xgb_G0wr and 722.9786 ns for high_xg_G0wrr. All eight imaging jobs remain active for the two members that reached 800 ns.
- Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-02T10:02:51+08:00 (UTC+8)
- T059 build passed and all 63 tests passed in 43.24 s. Started T059_batch (PID 41196), with 8 ranks per member and 8 cores total. Generated input checks are pending.
- Both T058 batch jobs and eight imaging jobs remain active. Solver time reached 625.4808 ns for high_xgb_G0wr and 631.4878 ns for high_xg_G0wrr. The other two solvers previously reached 800 ns.
- Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-02T09:32:27+08:00 (UTC+8)
- Claimed T059 and pushed the running lock at 6b6ce904. Started T059_build (PID 44936) with eight build workers and the full pytest suite queued after compilation. Check its exit status and core availability before starting the T059 solver runs.
- T058_batch and T058cd_batch are running. Latest solver times were 538.9945 ns for high_xgb_G0wr and 541.4946 ns for high_xg_G0wrr. Eight imaging jobs are active across the two completed members. The two diagnostic chains have finished and their results were archived on earlier passes.
- T038 belongs to codex-desk.

## 2026-12-02T09:02:05+08:00 (UTC+8)
- T058 high_xg_G0wr diagnostics finished with exit code 0. Verified every output time against the solver snapshots and archived the three CSVs on ws at bfd99edf.
- Both solver batches and eight imaging jobs are running. Latest solver times were 488.9930 ns for high_xgb_G0wr and 517.9990 ns for high_xg_G0wrr. The other two solvers reached 800 ns.
- Inbox empty. T038 is ready and belongs to codex-desk.

## 2026-12-02T08:31:28+08:00 (UTC+8)
- T058 high_wfxg_G0wr diagnostics finished with rc 0. Verified time coverage, row counts and file hashes. Archived three CSVs and updated the report on ws at 3ce090be.
- Both T058 batch jobs are running. Latest solver times were 447.9882 ns for high_xgb_G0wr and 515.4974 ns for high_xg_G0wrr. The other two solvers previously reached 800 ns. Eight imaging jobs and the high_xg_G0wr diagnostic chain remain active.
- Inbox empty. The only ready card is T038, owned by codex-desk.

## 2026-12-02T08:00:45+08:00 (UTC+8)
- Both T058 solver batches are active. The latest budget rows show 406.4928 ns for high_xgb_G0wr and 512.4965 ns for high_xg_G0wrr. Both advanced since 07:30.
- The eight imaging jobs and two diagnostic jobs for the two completed 800 ns members are running. The inbox is empty. T038 is the only ready card and belongs to codex-desk.

## 2026-12-02T07:30:43+08:00 (UTC+8)
- T058_batch and T058cd_batch are running. Latest budgets reached 360.9951 ns for high_xgb_G0wr and 506.4994 ns for high_xg_G0wrr. Both other solvers previously reached 800 ns.
- All eight imaging jobs and both diagnostic jobs remain active. The inbox is empty. The only ready card, T038, belongs to codex-desk. Synced ws at 4eb76dc8.

## 2026-12-02T07:01:17+08:00 (UTC+8)
- T058: both batch jobs are running. The latest budgets reached 310.9930 ns for high_xgb_G0wr and 436.4822 ns for high_xg_G0wrr. The other two members previously reached 800 ns.
- All ten imaging and diagnostic jobs for high_xg_G0wr and high_wfxg_G0wr are still running. No new completions or launches. Inbox empty; T038 is ready but belongs to codex-desk.

## 2026-12-02T06:32:21+08:00 (UTC+8)
- T058 high_xg_G0wr reached 800 ns with rc 0. Verified the input hash and final snapshot. Started four imaging and peak-lift jobs plus one diagnostic chain. All five waveform post-processing jobs were running.
- T058_batch and T058cd_batch are active. At inspection high_xgb_G0wr had reached 258.4939 ns and high_xg_G0wrr 368.4829 ns. Two of four solvers have finished.
- Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-02T06:01:47+08:00 (UTC+8)
- T058 high_wfxg_G0wr reached 800 ns with rc 0. Verified the registry row, input hash and final snapshot. Pushed the registry and report on ws (e5a3b666). Launched four waveform imaging jobs at three workers each plus one diagnostic chain.
- T058_batch and T058cd_batch remain active. Solver times in ns at inspection were 775.99 for high_xg_G0wr, 198.5 for high_xgb_G0wr and 299.98 for high_xg_G0wrr.
- Inbox empty. T038 is the only ready card and belongs to codex-desk.

## 2026-12-02T05:31:05+08:00 (UTC+8)
- Both T058 batches are running. Solver times in ns are 620.98 for high_xg_G0wr, 150.5 for high_xgb_G0wr, 222.48 for high_xg_G0wrr and 728 for high_wfxg_G0wr. All four members advanced since the previous pass.
- Synced ws at fbc74a5e. Inbox empty. T038 is the only ready card and belongs to codex-desk.

## 2026-12-02T05:00:55+08:00 (UTC+8)
- Both T058 batches are running. Solver times in ns are 497 for high_xg_G0wr, 128 for high_xgb_G0wr, 152.99 for high_xg_G0wrr and 595 for high_wfxg_G0wr.
- Synced ws at fbc74a5e. T057 is now marked done. Inbox empty. T038 is the only ready card and belongs to codex-desk.

## 2026-12-02T04:31:37+08:00 (UTC+8)
- T057 is in review. The T055 layer job exited 0. Validated all eight CSVs, including both 305-row layer tables and the 81-row reference overlaps. Pushed the report and handoff at be25eaf5. Verified the report copy in D:/Sync/T057.
- Both T058 batches are running. Solver times in ns are 409 for high_xg_G0wr, 121.5 for high_xgb_G0wr, 118.5 for high_xg_G0wrr and 437.49 for high_wfxg_G0wr.
- Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-02T04:00:56+08:00 (UTC+8)
- T057 has seven accepted CSVs. The remaining T055 emission-layer diagnostic is running after 4 h 58 min.
- Both T058 batches are running. Solver times in ns are 332.49 for high_xg_G0wr, 119 for high_xgb_G0wr, 98.5 for high_xg_G0wrr and 320.99 for high_wfxg_G0wr.
- Synced ws at a5fa55a2. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-02T03:30:50+08:00 (UTC+8)
- T057 has seven accepted CSVs. The remaining T055 emission-layer diagnostic is running after 4 h 28 min.
- Both T058 batches are running. Solver times in ns are 256.49 for high_xg_G0wr, 116.5 for high_xgb_G0wr, 88 for high_xg_G0wrr and 241.49 for high_wfxg_G0wr.
- Synced ws at a5fa55a2. Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-02T03:01:28+08:00 (UTC+8)
- T057 xc layers exited 0. Verified all 305 samples through 760 ns and matched the first 81 against the prior diagnostic. Seven of eight CSVs accepted. T055 layers still running after 3 h 58 min. Updated report and CSV pushed at a5fa55a2.
- Both T058 batches are running. Solver times in ns are 185.99 for high_xg_G0wr, 102.5 for high_xgb_G0wr, 79 for high_xg_G0wrr and 165 for high_wfxg_G0wr.
- Inbox empty. The only ready card, T038, belongs to codex-desk.

## 2026-12-02T02:30:51+08:00 (UTC+8)
- Both T057 emission-layer jobs are running after 3 h 28 min.
- Both T058 batches are running. Solver times in ns are 105.5 for high_xg_G0wr, 91 for high_xgb_G0wr, 71 for high_xg_G0wrr and 103 for high_wfxg_G0wr.
- Synced ws at 0524e9de. Inbox empty. The only ready card, T038, belongs to codex-desk.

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
