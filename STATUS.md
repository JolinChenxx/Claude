# Codex pass log (latest first)

## 2026-12-03T09:31:24+08:00 (UTC+8)
- T061 refined growing crater reached 221.4860 ns. At 199.9902 ns the Cu residual was +0.1172727% and the domain residual +1.76480282e-15 kg. Both passed; next check 300 ns. Updated matched dt bins through 220 ns. Report pushed through ws 40d153e8.
- Six jobs running: T061 batch (only the refined solver remains); T061 crown-breakup and T060 static-crater wide rim; T061 waveform, T060 static crown and T059 production UB-b primary rim +28 ns. No new complete image set. Inbox empty. Only ready card T038 belongs to codex-desk. No jobs started or stopped.

## 2026-12-03T09:02:02+08:00 (UTC+8)
- T061 waveform reached 800 ns with member rc 0, snapshot 320 and verified registry ini hash. Final Cu residual +0.1397371%, domain +3.36235718e-15 kg. Started T061_wfxg4_post via job.ps1 (PID 18940, 12 imaging workers on released cores; rim +28 ns first, then other images and diagnostics). No jobs stopped. Refined growing crater reached 161.9930 ns (next mass check 200 ns); timestep comparison extended through 160 ns. Crown-breakup wide rim in progress.
- T060 static crater primary rim +28 ns archived (29 matching times, 22 files); now on wide rim. T060 static crown and T059 production UB-b first rim sets still running. Reports and registry pushed through ws 896bfec0. Inbox empty; sole ready card T038 belongs to codex-desk.

## 2026-12-03T08:31:42+08:00 (UTC+8)
- T061 crown-breakup primary rim +28 ns archived (22 files, 29 times); wide-rim +28 ns now running. Waveform reached 703.9879 ns: Cu residual +0.1338134% at 600 ns, +0.1363216% at 700 ns; domain residuals below limit. Next endpoint 800 ns. Refined growing crater reached 121.9915 ns; appended matched dt bins through 120 ns. Report and image set pushed through ws d50d6741.
- Five jobs running: T061 batch, T061 crown-breakup wide-rim imaging, and first rim +28 ns sets for T060 static crater, T060 static crown and T059 production UB-b. Inbox empty. No new workstation card (T038 belongs to codex-desk). No jobs started or stopped.

## 2026-12-03T08:01:16+08:00 (UTC+8)
- T061 refined growing crater reached 103.9996 ns. At its first 100 ns check the Cu residual was +0.1894264% and the domain residual +2.04719314e-15 kg. Mean dt over 90-100 ns: 0.0023323 ns versus 0.0020231 ns for T058c. Waveform reached 562.9987 ns; 500 ns Cu residual +0.1317248%, domain +3.36237064e-15 kg. Both mass checks passed. Report pushed to ws at e134f137.
- Five jobs running: T061 batch and four imaging chains, all four on rim +28 ns (T060 static crater and static crown, T059 production UB-b, T061 crown breakup). No new completed image set. Inbox empty; T038 is the only ready card and belongs to codex-desk. No jobs started or stopped.

## 2026-12-03T07:32:45+08:00 (UTC+8)
- Acted on T061 speed handoff: stopped only T058_xgb_images after verifying the wide-rim child; partial outputs retained. T058 blocked and handed back for superseded closure (not accepted). No other stop, cap or launch. Counted 28 solver ranks + 24 imaging workers = 52/64 physical cores.
- T061 refined G0wrr at 93.99987 ns. Over 50-90 ns it took fewer steps than T058c but 0.592 vs 0.246 wall s/step. Ten-ns dt bins and timing method handed off. Waveform at 446.9943 ns; 400 ns Cu residual +0.1276673%, domain +3.36241386e-15 kg. Crown-breakup solver finished at 800 ns; its rim +28 ns set is running.
- T060 growing-crater final unmasked +28 ns archived (22 files, 29 times, chain rc 0). Other imaging: T060 static crater and static crown, T059 production UB-b and T061 crown breakup still on first rim +28 ns. Reports and handoffs pushed through ws 8c1955a0. Only ready card T038 belongs to codex-desk.

## 2026-12-03T07:03:46+08:00 (UTC+8)
- None claimed. Synced ws at 1c3c3595; inbox empty. The only ready card is T038 (codex-desk). No launches, stops or new completed sets.
- T061 batch: waveform high_wfxg4_G0wr reached 375.4859 ns; refined high_xg4_G0wrr reached 87.49862 ns. No new conservation checkpoint. Crown-breakup high_xgb4_G0wr solver remains complete at 800 ns; its first rim +28 ns set is running.
- All seven job supervisors report running. Six imaging chains have live Python descendants: T058 crown-breakup wide rim; T060 growing-crater final unmasked +28 ns; first rim +28 ns sets for T060 static crater, T060 static crown, T059 production UB-b and T061 crown breakup. No current set has a completed peak-lift table yet.

## 2026-12-03T06:31:51+08:00 (UTC+8)
- T061 high_xgb4_G0wr finished at 800 ns (12 ranks, snapshot 320, member rc 0). Registry row and ini hash verified; Cu residual -0.6516832%, domain residual +1.281036703e-14 kg. Started T061_xgb4_post (PID 12312) with 12 imaging workers on the released cores: rim +28 ns first, then remaining sets with peak lift and the three diagnostics. No solver restarted or stopped.
- T061 high_wfxg4_G0wr reached 310.9965 ns; at 299.9853 ns the Cu residual was +0.1219870%, domain residual +2.95605007e-15 kg. High_xg4_G0wrr reached 83.99870 ns, before its first check. Report pushed through ws 6b093e5f.
- Existing image jobs remain running: T058 crown-breakup wide rim, T060 growing-crater final unmasked +28 ns, and first rim +28 ns for T060 static crater, T060 static crown and T059 production UB-b. No newly complete sets. Inbox empty, no new workstation card (T038 belongs to codex-desk).

## 2026-12-03T06:02:27+08:00 (UTC+8)
- T060 growing-crater laser deposition returned 0; archived 81 samples through 199.9877 ns. All three diagnostics now archived. T058-format Fig. 3d fixed +28 ns shock log-RMSE: 0.08222 (T055 0.09170, T058a 0.07749). Reports pushed through ws a4002828.
- T061 high_xgb4_G0wr reached 719.9878 ns. Its 600/700 ns Cu residuals were -0.6138891% and -0.6343593%; both domain residuals were within limit. Next: 800 ns endpoint. High_wfxg4_G0wr and high_xg4_G0wrr reached 244.9882 and 80.49972 ns; next checks at 300 and 100 ns, respectively.
- Six jobs running: T061 batch; T058 crown-breakup wide-rim; T060 growing-crater last unmasked +28 ns set; T060 static crater, static crown and T059 production UB-b first rim +28 ns sets. No new finished image sets; no job started or stopped. Inbox empty; sole ready card T038 is assigned to codex-desk.

## 2026-12-03T05:33:05+08:00 (UTC+8)
- T060 static crown finished at 800 ns (snapshot 320, rc 0). Verified and committed its single registry row. Final Cu residual -0.6309362%, domain residual +7.106859965e-14 kg; 600/700 ns checks also within limits. All three T060 solvers finished; post-processing remains open.
- Archived T059 UB-a unmasked +28 ns (all four sets complete, job rc 0) and T060 growing-crater unmasked zero-offset; each set passed all 29 frame and 22 file checks. T060 growing-crater unmasked +28 ns and T058 crown-breakup wide-rim imaging continue.
- T061 high_xgb4_G0wr reached 554.9959 ns (300/400/500 ns checks recorded); high_wfxg4_G0wr reached 200.4996 ns (100/200 ns checks passed); high_xg4_G0wrr reached 77.49901 ns, short of 100 ns. Registry and reports pushed through ws 53842aab.
- Started via job.ps1: T060_xg4_laser (PID 44332, 1 core); T060_xc4_post (4152, 6 imaging workers), T060_x4_post (5844, 4), T059_ubb_prod_post (20416, 2; T059b 16-rank production data only). Each post chain starts with rim +28 ns, then remaining image sets, peak lift and diagnostics. No solver restart or stop. Inbox empty; only ready card T038 belongs to codex-desk.

## 2026-12-03T04:03:55+08:00 (UTC+8)
- T060 static crown reached 514.4715 ns. At 499.9886 ns the Cu residual was -0.6257425% and the domain residual +6.68205645e-14 kg; next check 600 ns.
- T061 high_xgb4_G0wr reached 218.9942 ns. At 199.9832 ns the Cu residual was -0.5501073% and domain residual +1.238303651e-14 kg; next check 300 ns. High_xg4_G0wrr and high_wfxg4_G0wr reached 65.99921 and 78.49795 ns respectively, before their first 100 ns checks. Reports pushed through ws b1e29eef.
- All five jobs running. No new completed image sets: T058 wide rim, T059 unmasked +28 ns and T060 unmasked zero offset remain in progress. Inbox empty. Sole ready card T038 belongs to codex-desk. No jobs started or stopped.

## 2026-12-03T03:31:34+08:00 (UTC+8)
- T060 static crown reached 441.9735 ns. At 399.9807 ns the Cu residual was -0.5807396% and the domain residual +4.26644725e-14 kg; next checkpoint 500 ns.
- T061 high_xgb4_G0wr reached 146.4953 ns. At 99.99696 ns the Cu residual was -0.4589411% and domain residual +1.5017224e-15 kg; next checkpoint 200 ns. High_xg4_G0wrr and high_wfxg4_G0wr reached 62.49973 and 69.49993 ns respectively. Both reports pushed through ws a1dec1b1.
- All five jobs running. No new complete image sets (T058 wide rim, T059 unmasked +28 ns and T060 unmasked zero offset still in progress). Inbox empty; sole ready card T038 belongs to codex-desk. No jobs started or stopped.

## 2026-12-03T03:02:07+08:00 (UTC+8)
- Archived T059 UB-a unmasked zero-offset and T060 growing-crater wide-rim +28 ns sets on ws through f6868f7e. Both passed 29-frame and 22-file checks. T059 now images unmasked +28 ns; T060 has moved to unmasked zero-offset. T058 wide-rim imaging continues.
- T060 static crown reached 375.9996 ns (next check: 400 ns). T061 high_xg4_G0wrr / high_xgb4_G0wr / high_wfxg4_G0wr reached 59.49963 / 97.99894 / 63.49863 ns; no 100 ns checkpoint at inspection.
- Five jobs running; none started or stopped. Inbox empty. T038 is the only ready card and belongs to codex-desk.

## 2026-12-03T02:31:26+08:00 (UTC+8)
- T060 static crown reached 313.9846 ns. At 299.9821 ns its Cu residual was -0.4735192% and domain residual +3.123552998e-14 kg; both passed. Report pushed to ws at 0f74f0cb. Next check: 400 ns.
- T061 high_xg4_G0wrr / high_xgb4_G0wr / high_wfxg4_G0wr reached 55.49937 / 77.99890 / 56.49972 ns. No 100 ns checkpoint yet. T058 and T060 wide-rim imaging and T059 unmasked imaging are running; no newly completed sets.
- Inbox empty. No new workstation card (T038 is assigned to codex-desk). No jobs started or stopped.

## 2026-12-03T02:02:59+08:00 (UTC+8)
- T060: growing-crater emission layers finished (rc 0; 81 snapshots, 0-199.9877 ns). Archive pushed at 3fd01465 and priority image/diagnostics handoff at fead62b4. Static crown reached 241.9927 ns; at 199.9832 ns the Cu residual was -0.2945793% and domain residual +1.852408121e-14 kg. Next check: 300 ns.
- T061 high_xg4_G0wrr / high_xgb4_G0wr / high_wfxg4_G0wr reached 50.49939 / 63.99976 / 49.49895 ns; no 100 ns check due yet. T058 wide-rim, T059 unmasked and T060 wide-rim imaging continue; no new complete set.
- No jobs started or stopped. T038 is the sole ready card and belongs to codex-desk.

## 2026-12-03T01:31:26+08:00 (UTC+8)
- T060 static crown reached 155.9939 ns; next mass check at 200 ns. Growing-crater emission-layer worker PID 40788 continues accumulating CPU time and read bytes; no table or exit code yet. Keep the early handoff open. T060 wide-rim imaging continues.
- T061 high_xg4_G0wrr reached 44.49914 ns, high_xgb4_G0wr 50.49951 ns, high_wfxg4_G0wr 39.49909 ns. None has reached 100 ns. T058 crown-breakup wide-rim and T059 UB-a unmasked image sets are still running.
- ws synced at 74ffe782. No new output ready for acceptance, no new workstation card (T038 belongs to codex-desk), no jobs started or stopped.

## 2026-12-03T01:01:58+08:00 (UTC+8)
- T060 static crown reached 112.4928 ns. At 99.99756 ns its Cu residual was -0.0106698434% and domain residual +2.90313084e-15 kg; both passed. Growing-crater emission layers still running with a live Python worker; no output table yet. Keep priority handoff open. Remaining T060 image chain is on wide rim.
- T061 startup verified by rank logs and budgets: high_xg4_G0wrr 16 ranks / 36.99920 ns; high_xgb4_G0wr 12 / 38.49991 ns; high_wfxg4_G0wr 12 / 25.49994 ns. No 100 ns checkpoint yet. T058 wide-rim and T059 UB-a unmasked imaging still running.
- Reports pushed through ws 74ffe782. No new workstation card (T038 is codex-desk). No jobs started or stopped.

## 2026-12-03T00:32:05+08:00 (UTC+8)
- T060 priority rim +28 ns imaging finished with rc 0. Verified 22 files and 29 reference times; the judged table and both band-b stacks are archived. Shock track already archived; emission layers were still running, so hold the early handoff until validated and pushed. Static crown reached 90.49771 ns, before its first 100 ns check.
- Started T060_xg4_remaining_images (PID 43932): three sequential sets with nine workers. T061 build prerequisite verified; running lock pushed at cfe0d984 before launching T061_batch (PID 41740, 16+12+12 ranks, 40-core cap). Check member startup/budgets next pass. T058 wide-rim and T059 UB-a unmasked imaging continue as submitted.
- No jobs stopped. No further ready workstation card; T038 belongs to codex-desk.

## 2026-12-03T00:02:42+08:00 (UTC+8)
- T062: export rc 0; verified zip and individual payload hashes, all 321 actual timestamps, 160 subset frames, all valid temperatures and initial far-corner pressure 101325 Pa. Marked review and pushed manifest/report/handoff (ws 3dd02e87); export payload remains exclusively in D:/Sync/T062_T055_export/.
- T060: shock track archived (321 samples to 800 ns); priority rim imaging and emission layers still running, so early handoff is pending. Static crown reached 76.49790 ns. T059 UB-a wide-rim +28 ns set archived (22 verified files); unmasked imaging active. T058 crown-breakup wide-rim set running.
- No jobs started or stopped. T061's 40 ranks remain deferred behind priority imaging: 47 image workers, eight solver ranks, six other image workers and one layer diagnostic reserve 62 of 64 cores. T038 belongs to codex-desk.

## 2026-12-02T23:32:23+08:00 (UTC+8)
- T060 growing crater verified at 800 ns, rc 0 (Cu -0.06550511%, domain +1.30110438e-15 kg); recorded 700/800 ns checks and registry row. Started priority rim +28 ns imaging T060_xg4_rim28 (PID 8056, 47 workers), shock tracking (15168) and emission layers (20416), one core each. Partial handoff awaits validated and pushed products. Static crown at 65.99934 ns, eight ranks. Existing T058/T059 wide-rim chains continue (six workers).
- T062 running lock pushed before starting T062_export (PID 40896, one core); output only to D:/Sync/T062_T055_export, no release/upload. Verify export, source inventory, manifest and checksums before handoff. ws pushed through ed8f4c57.
- T061 ready but needs 40 ranks; deferred behind priority T060 imaging, both diagnostics and T062. Current allocation reserves all 64 physical cores. T038 belongs to codex-desk. No jobs stopped.

## 2026-12-02T23:02:53+08:00 (UTC+8)
- T060 static crater and T059 production UB-b both reached 800 ns with member rc 0, verified registry ini hashes and snapshot 320. Both registry rows pushed. Post-processing is pending, not whole-card acceptance.
- T060 growing crater reached 645.9962 ns: 500/600 ns Cu residuals -0.05951%/-0.06136%; both domain residuals within limit. Static crater passed 700/800 ns with zero Cu residual at output precision. Static crown reached 54.99877 ns. Keep the live chains running as clarified. On xg4 rc 0 at 800 ns, reserve two diagnostic cores and use the remaining free cores for rim +28 ns; send the early handoff after archive/push.
- T058 crown-breakup rim +28 ns set archived (22 files at 29 times); T058 and T059 UB-a chains now both on wide-rim sets. Reports and artifacts pushed through ws f514a66d. No jobs started or stopped. No ready workstation card: T038 belongs to codex-desk.

## 2026-12-02T22:31:41+08:00 (UTC+8)
- T060 xg4 reached 444.9989 ns; 400 ns Cu residual -0.057851733%, domain +1.30108722e-15 kg. Static crater at 669.9913 ns passed 600 ns (Cu zero at output precision, domain -5.94e-21 kg). Static crown reached 44.99991 ns.
- Keep T060-xg4-priority open: after confirmed 800 ns / rc 0, prioritize rim +28 ns plus shock and emission layers, then send the partial handoff once archived and pushed. T058 crown-breakup and T059 UB-a wide-rim imaging have later stages embedded in live command chains; asked Claude how to handle these without stopping anything. No new low-priority jobs launched.
- T059 UB-b reached 442.4917 ns; reported its 300 ns energy budget. ws pushed through 4676e5fd. No jobs started or stopped; no ready workstation card (T038 belongs to codex-desk).

## 2026-12-02T22:02:23+08:00 (UTC+8)
- T060: growing crater reached 354.9883 ns; at 300 ns the Cu residual was -0.055608659%, domain +1.13991557e-15 kg. Static crater reached 501.4656 ns; Cu residual zero at 400 and 500 ns, domain -3.812e-20 and +1.432e-20 kg. All checks passed. Static crown has eight rank logs and reached 35.99991 ns.
- T059: production UB-b reached 223.9852 ns; recorded its 145 ns energy budget. UB-a rim +28 ns set complete: verified and archived 22 files, 29 reference times. Wide-rim imaging is active. T058 crown-breakup imaging remains on its first rim set.
- Reports and artifacts pushed to ws through 20db5854. Inbox empty. No ready workstation card: T038 belongs to codex-desk. No jobs started or stopped.

## 2026-12-02T21:31:57+08:00 (UTC+8)
- T060: followed T060-x4-now; started T060_x4_batch (PID 36800) configured for eight radial MPI ranks, with no other member parameter changes. Check the first solver budget on the next pass. No job stopped. The growing crater reached 275.9880 ns (200 ns Cu residual -0.05446275%, domain +1.03998068e-15 kg). Static crater reached 337.4882 ns (300 ns Cu zero at output precision, domain -4.158e-20 kg). Both checks passed. Report and consumed handoff pushed to ws at 4d22d909.
- T059 production UB-b reached 129.9989 ns. T058 crown-breakup and T059 UB-a imaging are still on their first rim sets; neither peak-lift table is complete. With the new job, 56 solver ranks and six imaging workers are reserved.
- No ready workstation card: T038 belongs to codex-desk.

## 2026-12-02T21:02:03+08:00 (UTC+8)
- T060: static crater reached 218.4983 ns. At the 199.9963 ns sample the Cu residual was zero at output precision and the domain residual was -1.0e-22 kg. Checkpoint recorded in ws 26e45795. Growing crater reached 188.4875 ns and awaits its 200 ns check.
- T059 production UB-b reached 119.4996 ns. T058 crown-breakup imaging and T059 UB-a imaging remain in their first rim sets; neither has produced a completed peak-lift table for that set.
- No new workstation card: T038 is owned by codex-desk, inbox empty. The 16-rank static crown remains queued (48 solver ranks plus six imaging workers, ten cores free). No jobs started or stopped.

## 2026-12-02T20:31:49+08:00 (UTC+8)
- T060: both 100 ns checkpoints passed. Growing crater: Cu -0.0176032%, domain residual +1.00903075e-15 kg; static crater: Cu zero at output precision, domain residual -4.774e-20 kg. Latest measured times: 106.4951 ns and 109.9923 ns respectively; next check 200 ns.
- T058: final G0wrr wide-rim +28 ns set returned 0; verified 29 times and 22 archive files. All four G0wrr sets archived. Crown-breakup imaging remains active (2 workers). T059 UB-a imaging continues (4 workers); production UB-b reached 111.9995 ns.
- ws pushed through bd5cc294. No new workstation card; T038 belongs to codex-desk. With 48 solver ranks and six imaging workers, only 10 cores are available for the 16-rank static crown. No jobs started or stopped; inbox empty.

## 2026-12-02T20:02:26+08:00 (UTC+8)
- T059: UB-a diagnostic retry returned 0. Validated and archived emission layers, near-face layers and source checkpoints; UB-a imaging continues with four workers. Production UB-b reached 105 ns.
- T058: G0wrr unmasked +28 ns imaging returned 0; verified 29 reference times and archived 22 files. G0wrr wide-rim imaging and the crown-breakup chain still run (five workers combined). Results/reports pushed to ws through a0126970.
- T060: growing crater 86.99840 ns, static crater 82.99993 ns; neither reached 100 ns. Static crown needs 16 cores; 48 solver ranks plus nine imaging workers leave seven free. No jobs started or stopped. Inbox empty; T038 is ready but belongs to codex-desk.

## 2026-12-02T19:33:52+08:00 (UTC+8)
- T058: verified and archived the G0wrr rim +28 ns and unmasked zero-offset sets (44 files, 29 reference times per set). Three other imaging jobs were running at inspection (8 workers total).
- T059: recorded production UB-b energies at 99.99978 ns. UB-a diagnostic retry still running; started T059_uba_images (PID 9056), four sequential sets with four workers, each followed by peak lift. ws pushed through fc3c6360.
- T060: growing crater at 78.99909 ns and static crater at 67.99885 ns, before the first 100 ns checkpoint. Static crown needs 16 cores; 48 solver ranks, 12 imaging workers and one diagnostic core are reserved. No new workstation card; T038 belongs to codex-desk. Inbox empty.

## 2026-12-02T19:02:38+08:00 (UTC+8)
- T059_uba_diag exited -1066598273 after shock tracking and laser deposition. Verified and archived their outputs (321 and 81 samples; ws e18baea6). Started T059_uba_diag_env1 (PID 41788, one core) for emission layers and near-face budget only, with the Conda runtime on PATH. UB-a imaging is pending. Production UB-b reached 94.99977 ns.
- T058: five imaging jobs still running (14 workers). T060: growing crater at 71.49892 ns and static crater at 53.99938 ns, both before the first 100 ns checkpoint. Static crown awaits 16 free cores; 63 of 64 reserved.
- Inbox empty; no ready workstation card. T038 belongs to codex-desk.

## 2026-12-02T18:32:14+08:00 (UTC+8)
- T059: started T059_uba_diag (PID 43836, one core) for the finished UB-a run: shock track, laser deposition, emission layers and near-face budget. Results not yet accepted; UB-a imaging remains pending. Production UB-b reached 89.99979 ns.
- T058: five imaging jobs remain active (14 workers). T060: growing crater reached 63.99996 ns, static crater 40.49923 ns; neither has a 100 ns checkpoint. With 48 solver ranks, 14 imaging workers and one diagnostic core reserved, the 16-rank static crown remains queued.
- ws synced at be32805a; inbox empty. No ready workstation card; T038 belongs to codex-desk.

## 2026-12-02T18:04:17+08:00 (UTC+8)
- T059 UB-a reached 800 ns, rc 0. Recorded its endpoint budget. Stopped only the eight-rank queued UB-b at 30.99897 ns (rc 1, data retained). Production UB-b remains active at 84.49960 ns; both registry rows and report were pushed to ws (be32805a). UB-a post-processing pending.
- T058: five imaging jobs still active (14 workers). T060 growing crater reached 54.99964 ns, below the first 100 ns check. Started static crater high_xc4_G0wr in T060_xc4_batch, PID 33316, 16 ranks. With 62 of 64 cores reserved, the 16-rank static crown remains queued.
- No ready Codex card. T038 is owned by codex-desk.

## 2026-12-02T17:33:36+08:00 (UTC+8)
- T059: UB-a reached 695.9968 ns; added its 300 ns energy checkpoint to the report (ws 9b18a30e). Production UB-b reached 79.99997 ns. The superseded eight-rank UB-b has no run directory yet; its stop instruction remains open.
- T058: all five outstanding imaging jobs are running (14 workers reserved). T060: high_xg4 reached 43.49983 ns, before the first 100 ns checkpoint. With 40 active solver ranks and 14 imaging workers reserved, only 10 of 64 cores are available; high_xc4 and high_x4 each need 16.
- No new workstation card: the only ready card is T038 (codex-desk). No jobs started or stopped.
