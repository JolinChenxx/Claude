# 23 December night runs

S1, S2 and S0 are running after clearance under 1223-N and 1223-O. See G3.md for the raw and adjudicated results.

## W-off admission

D: free before launch is 1670004563968 bytes (about 1.67 TB). The 60 ns control is budgeted at 0.3 GB from C1's snapshot sizes and cadence. Budget 3.3 GB for each possible 800 ns W member including wall ledgers, or 6.6 GB for the pair.

W uses GCC 16.2.0, PVTE, MPI and conduction. The first build did not resolve mod_defs.h under MSYS make. The successful build used C1's explicit VPATH list in the isolated build directory, the same warning flags and MSMPI import library, and the branch Winsock link flag. Staged project source hashes match f7a530dd. ParabolicRHS stores xmm0 in the object and linked executable. C1W_build_inputs.json records the binary, object, source and input hashes. All copies matched C1 before changing only tstop to 60 ns. W-off has no wall, sync, knots or gas-bin switch.

## W-off launch

The first folder, D:/sim_runs/SYNC_1223/C1W_off, is preserved. A PowerShell replacement expanded the tstop line incorrectly and PLUTO exited 1 before producing solver outputs. The replacement launch uses a checked byte-level edit in a new folder. MPI runs with an explicit working directory.

| Task | Output folder | MPI PID | Solver rank PIDs | Launch and projected finish (UTC+8) |
|---|---|---:|---|---|
| SYNC_1223_C1W_off_60 | D:/sim_runs/SYNC_1223/C1W_off_60 | 59052 | 31524, 38588, 38872, 39800, 42396, 42776, 43248, 44392, 49528, 50848, 68428, 70860, 71744, 72584, 79740, 80160 | 23:08:23, projected 23:12 based on C1 initial progress |

The three prelaunch samples peaked at 0.50% host CPU.

## W-off progress

At 23:21 UTC+8, W-off matched all 81 available budget data rows and 17 binary dumps through 39.99998 ns. The terminal comparison is pending. Both staged W variants match the ten C1 input hashes, with the registered side-table SHA-256 and alpha values 0.698 and 0.823. Neither variant has started.

## 0.0125 ns diagnostic and held production tasks

The 60 ns diagnostic is running from 2026-12-23T23:26:28.1486117+08:00 UTC+8 under SYNC_1223_G3_0125_TDM51, using verified 83b49f23 TDM 5.1, mode live, 16x1, knight_settle 1, wall_heat 0 and 4,801 table rows. Output is D:/sim_runs/SYNC_1223/G3_0125_TDM51. MPI PID 81516, server PID 27856, rank PIDs 6556, 16292, 17516, 23024, 30980, 38640, 53200, 58648, 77356, 78972, 79004, 79168, 79476, 79656, 80420, 81428. At admission D: had 1669491367936 bytes free. Estimated output 0.45 GB. Host samples were 12.269977, 13.09589, 12.314764 percent, projecting 27.15839% including the diagnostic. This run is informational. The 0.025/0.0125 ns measures follow when its terminal output is available.

The S1, S2 and S0 one-shot tasks are registered and have never started. Their input hashes, build identities and planned folders are in G3_0125_and_S_prep.json. Launch-intent folders are staged under D:/sim_runs/SYNC_1223/pending_production. Run directories are left vacant because the frozen launcher creates them and refuses existing ones. Estimated output allowance is 3.3 GB per member. Awaiting 1223-O on ws.

## Production release under 1223-O

Review 1223-O on ws accepts the S1/S2 aliases in the existing 60 ns G3 runs after verifying the live launch settings. The recorded raw mode and ending failures remain unchanged. With the registered 1223-N ending adjudications, conditions 1–4 clear production. This clearance is for ledger readiness. The 800 ns refinement verdict is pending.

D: had 1,669,386,461,184 bytes free before S1/S2 admission. Estimated 3.3 GB each. Three CPU samples of 39.29%, 38.86% and 37.31% projected a peak of 67.42% with the two solver/server allocations. S0 remains registered and awaits the W-pair admission so W retains its priority.

| Task | Output | MPI PID | Server PID | Launch and estimated finish (UTC+8) |
|---|---|---:|---:|---|
| SYNC_1223_S1_TDM51 | D:/sim_runs/SYNC_1223/S1_TDM51 | 80460 | 26708 | 2026-12-23T23:28:15, projected 2026-12-24T20:00:17 |
| SYNC_1223_S2_TDM51 | D:/sim_runs/SYNC_1223/S2_TDM51 | 79840 | 69932 | 2026-12-23T23:28:20, projected 2026-12-24T20:35:52 |

The estimates extrapolate the respective G3 average rates of 38.96 and 37.87 ns/h. Full rank PID sets are in S1_S2_launch_1223.json.

## W-off terminal verdict and W production pair

W-off stopped normally at 60 ns with all 16 ranks done. It matched C1 byte-for-byte on the header and 121 pre-clipping budget records through 59.99857 ns, all 22,560 transmission records before 60 ns across 16 ranks, and all 24 common binary fields through 57.49952 ns. PLUTO used ordinal 24 for the clipped 60 ns endpoint in W-off and for the 59.99857 ns output in C1. That ordinal is outside the common binary comparison. W_preflight.json records counts, endpoints, each input and side-table hash, and the two registered alpha values.

Both W members started with build f7a530dd under the one-shot tasks below. D: had 1,669,097,873,408 bytes free for the estimated 6.6 GB pair. The host CPU samples were 34%, 35% and 33%. The admission reservation including all visible PLUTO and LAMMPS ranks, sync servers and the W pair was 85.94%. S0 waits for capacity after that admission.

| Task | Output | MPI PID | Start UTC+8 | Rough finish UTC+8 |
|---|---|---:|---|---|
| SYNC_1223_C1W_lo | D:/sim_runs/SYNC_1223/C1W_lo | 39752 | Dec 23 23:55:18 | Dec 24 10:10 |
| SYNC_1223_C1W_hi | D:/sim_runs/SYNC_1223/C1W_hi | 58728 | Dec 23 23:55:20 | Dec 24 10:10 |

The estimates use W-off's 60 ns in about 46 minutes and will change with solver rate. W_pair_launched.json records the full rank PID sets.

## S0 attribution launch

S0 started Dec 24 at 00:13:03 UTC+8 under task SYNC_1223_S0_TDM51, with MPI PID 75672, server PID 76380, and output D:/sim_runs/SYNC_1223/S0_TDM51. S0_launched.json records 16 rank PIDs. It uses 661e6a21 TDM 5.1, 0.05 ns, and the registered inputs, to 800 ns. The initial projected finish is Dec 24 at 21:40 UTC+8, extrapolating the 37.3 ns/h short-control rate. S0 contributes to attribution only.

D: had 1,668,795,932,672 bytes free against 3.3 GB estimated output. Whole-machine CPU sampling across both processor groups peaked at 48.17% immediately before launch. Adding 18 logical CPUs for solver and server projected 62.23%. W had already been admitted.


## Current member checkpoint

2026-12-24 03:05:30 +08:00 UTC+8. Latest budget rows: S1 119.996 ns (Running), S2 106.494 ns (Running), S0 74.498 ns (Running), C1W_lo 276.484 ns (Running), C1W_hi 268.489 ns (Running). Whole-machine CPU samples 73.142691, 72.751522, 73.123595, 73.034783, 72.67151, 72.289072%, peak 73.142691%, projected with one 16-rank member 87.2%. D: free 1549.2 GB. S3 one-shot Task Scheduler task started under SYNC_1223_S3_TDM51 at 2026-12-24T03:05:24.2196963+08:00, output D:\sim_runs\SYNC_1223\S3_TDM51, 0.0125 ns interval, 800 ns target. S4 remains unstarted pending a free slot under the 90% cap. Git pull/push currently fails at GitHub TLS handshake.


## 03:18 UTC+8 update

2026-12-24 03:23:52 +08:00 UTC+8. Running budget solver times: S1 149.0 ns, S2 127.496 ns, S0 78.499 ns, C1W_lo 399.482 ns, C1W_hi 389.490 ns, S3 29.999 ns. S3 has advanced under Task Scheduler task SYNC_1223_S3_TDM51 with the registered 83b49f23 executable and inputs. Its initial observed rate is about 150 ns/h, giving a rough 800 ns finish estimate near 08:39 UTC+8 if sustained. S4 is not launched. Whole-machine samples reached 85.36%; projecting 18 logical CPUs for the S4 solver/server gives 99.4%, above the 90% ceiling. I registered the S4 capacity-queue task, but it exited with Task Scheduler result 1 before creating a queue log; no S4 solver started. All five original members remain running.


## 03:42 UTC+8 checkpoint

2026-12-24 03:43:29 +08:00 UTC+8. The five pre-existing members remain Running. Latest solver times are S1 282.996 ns, S2 226.998 ns, S0 88.998 ns, C1W_lo 673.986 ns and C1W_hi 654.993 ns. S3 is Running at 40.499 ns under SYNC_1223_S3_TDM51. S4 is Running at 26.999 ns under SYNC_1223_S4_TDM51 (MPI PID 41268), launched after the queue observed a projected 114/128 logical CPUs, below the 115.2/128 ceiling. S4 output remains on D:. Whole-host CPU samples after both starts were 71.92% and 84.58%. S4 queue task is now Ready after launching the solver. E1 23 ns smoke has not started and awaits a 16-rank slot after S4.

## E1 workstation checkpoint

2026-12-24 05:00:27 UTC+8. E1a 16-rank smoke completed at 23 ns with solver/server rc 0, 460/460 intervals, orderly valid-client close and identical journals. Independent score has only the intended registered-end-time failure. E1-off control is already running once under `SYNC_S1` at 24.49978 ns; it is not a duplicate. S4 is running at 54.99949 ns. C1W_lo and C1W_hi are complete at 800 ns. Whole-machine CPU sample was 32%. Build/test details and hashes are in `results/SYNC_1223/E1_smoke.md`.

## S1/S2 full pair and checkpoint score

Checked 2026-12-24 05:45 UTC+8. Both ended at 800 ns. Pair scoring uses the registered 2126881a scorer. Its source is unchanged. The workstation NumPy L2 routine crashes at 4096-element vector length and above, so the output records the process-local Frobenius-norm compatibility calculation and the direct CLI crash.

| Solver horizon | pwall L2 / 0.10 | trans RMS / 0.05 | ring impulse / 0.10 | vapour max / 0.10 (gas, target signed) | gas absorption / 0.05 signed |
|---:|---:|---:|---:|---:|---:|
| 60 ns | 0.182663 FAIL | 0.012466 PASS | 0.063511 PASS | 0.031819 PASS (+3.182%, +1.075%) | +3.129% PASS |
| 200 ns | 0.206817 FAIL | 0.015570 PASS | 0.018277 PASS | 0.101712 FAIL (-8.523%, -10.171%) | +1.427% PASS |
| 400 ns | 0.207047 FAIL | 0.011018 PASS | 0.019229 PASS | 0.108271 FAIL (-9.200%, -10.827%) | +1.427% PASS |
| 800 ns | 0.207050 FAIL | 0.007791 PASS | 0.019310 PASS | 0.092525 PASS (-9.252%, -9.252%) | +1.427% PASS |

S1's individual 800 ns DROP metrics fail at 0.081698 (limit 0.05) and 0.244205 (limit 0.05). The raw `WinError 10054` close text is adjudicated by 1223-N. S1 and S2 each have 16 ranks done, PLUTO rc 0 and one acknowledged FINAL, so the close item passes. Full itemization and runtime provenance are in `results/SYNC_1223/S1_S2_pair.json` and `S1_S2_pair_method.md`. No S1r launch has occurred.

## Current postprocessing and E1 preflight

Checked 2026-12-24 06:37 UTC+8. C1W_lo, C1W_hi, S1 and S2 each have the full 29-frame `frames_b_sa.npz`, high-band metrics and shock track ready. Their image jobs processed all 154 solver snapshots. W files, budgets, exterior heat splits and ledger residuals are recorded in `W_paper_exports.md`.

E1-off reached 60 ns and its 122-row `budget.csv` matches corrected G3_050 byte for byte. S1r's proposed `pluto.ini` differs from S1 in exactly two entries, `DROP_M` and `DROP_A0`, using the requested new values. The S1r run is held behind E1 qualification.

The 457c75cc e1-records commit is fetched and checked against 98099384. Changed paths are `docs/E1_RUNS.md`, `scripts/e1_retained.py`, `src/lipsim/target/e1_server.py`, `src/lipsim/target/e1_target.py`, `tests/test_e1_server.py` and `tests/test_e1_target.py`. No path under `pluto/` changed, so the E1 executable remains 051e2c75... . The new Windows target/server tests are still running in `D:\sim_tools\E1_records_src` with the E1 Python environment activated. No new-target 23 ns smoke or E1 60 ns member has started. The previous serial/16-rank smoke comparison is numerical, not byte-identical. Full differences are being recorded in `E1_smoke.md`.

Latest active solver budgets: S0 437.9803 ns, S3 107.4918 ns, S4 84.4992 ns, E1-off 60 ns. S1, S2, C1W_lo and C1W_hi ended at 800 ns. Host CPU sample was 41%.


## 2026-12-24 07:08 UTC+8 update

The registered 2126881a S1/S2 pair score is updated in `S1_S2_pair.json` and detailed in `S1_S2_pair_method.md`. The exact run fails the pair wall-pressure limit and S1's independent DROP checks. C1W_lo, C1W_hi, S1 and S2 full `frames_b_sa.npz` exports and S1/S2 shock tracks are present in the repository.

The new-target 23 ns E1 smoke matches the first 16-rank smoke byte for byte. The E1 serial/16-rank budget preflight does not meet its 1e-9 relative threshold, so E1a/b/c were not launched. Current budget endpoints are S0 `607.9803 ns`, S3 `211.4883 ns`, and S4 `106.9996 ns`. They remain running and untouched. CPU socket readings are 58% and 100%, averaging 79%.

The registered S1r replacement values are `DROP_M=5.87881e-12 kg` and `DROP_A0=4.15808e-06 m`, versus S1's archived values `5.434793325e-12 kg` and `5.501596089e-06 m`. These are the only two planned `pluto.ini` scalar overrides. No S1r run folder has been created and no S1r member has been launched.

## 2026-12-24 08:27 UTC+8 continuation

S0 and S3 have ended at 800 ns. S3 ended with PLUTO rc 0 and server rc 0. S4 remains running at 501.488 ns. E1b/E1c/E1a are running at 45.000/43.499/44.000 ns under Task Scheduler. Whole-machine CPU samples were 29.55%, 28.58%, and 28.96%. No current budget contains NaN or Inf tokens.

The E1 queue was tested in no-launch mode, then launched E1b, E1c and E1a in the required order. Its first live pass had an operational duplicate-check bug after E1b. It preserved E1b, logged the failure, was corrected, retested against the existing E1b manifest, and then launched E1c and E1a. The queue log is `D:\sim_runs\E1\queue_1224.log`.

S4W engineering preflight: a new W executable was built from clean `f7a530dd` source with the same TDM GCC 5.1 compiler (SHA-256 `9f2de2efbadbea1f2a17e140e7c5c1dd8c97438b72c8042e62ee2c2592a85d24`), flags and MS-MPI import library as the S members. W executable SHA-256 is `d6cb0f8d4bf98b8b051d1c04c16ea2620d8a62d0c1304ff57f02218f03ceee92`; `parabolic_update.o` SHA-256 `99304cd7035422640e5e7d45fe60d3e16a28cd4d7bb6381478b02714b235cb6d` matches S4. The 30 ns live W-off member ended at 30 ns with solver rc 0/server rc 0. All budget records before 30 ns and all 12 common `data.*.dbl` snapshots before the clipped endpoint match S4 exactly. The final 30 ns budget record and dump are excluded as registered clipped endpoints. S4 source feedback is buffered until S4 ends, so exact feedback-array comparison remains pending.

The `wall_air.bin` tables were built from S4's exact `opt.bin` and `eos.bin`. Both endpoints reproduce parent tables with maximum relative error 0.0 and share SHA-256 `69e9233ef5eb5252163535de4fd67f224423968aad39f45afdf8ffc9f763e311`. The new Task Scheduler queue `SYNC_1223_S4W_S1r_queue` is tested and waits for S4's terminal feedback arrays before running the full prefix validator. If it passes, the queue admits S4W-lo, S4W-hi, then S1r, checking whole-machine load before each start. S1r's staged `pluto.ini` differs from S1 in exactly `DROP_M` and `DROP_A0`, set to `5.87881e-12 kg` and `4.15808e-06 m`. Staging hashes are in `D:\sim_runs\SYNC_1223\S1r_archive_manifest.json`.

## 2026-12-24 11:04 UTC+8 continuation

S4r/S4W/S3r/S3W DROP rebuild queue is held. The old `SYNC_1223_S4W_S1r_queue` Task Scheduler task is Disabled. No S4W-lo/hi, S4r, S3r, or S3W run folder exists, and no corresponding solver process was found. S4W-off/live30 already matches S4 budget records and common dumps before the clipped endpoint. The feedback-array comparison remains pending, so no W member is admitted.

S1r is running at solver 118.994 ns of 800 ns at 11:03 UTC+8. E1a/b/c each reached 60 ns and are terminal. Their manifest codes are Pluto/server 0/2, 0/0, and 0/0 respectively. S0 and S3 are terminal at 800 ns with Pluto/server 0/0. Their C0 imaging jobs are not running and no export files are present under `results/SYNC_1223/S0/` or `S3/`. The whole-machine `_Total` sample was 23%; per-socket WMI readings were 1% and 100%.

## 2026-12-24 11:57 UTC+8 launch update

S4r and S3r are running from one-shot Task Scheduler tasks `SYNC_1223_S4r_retry2_TDM51` and `SYNC_1223_S3r_retry2_TDM51`, in `D:\sim_runs\SYNC_1223\S4r_retry2_TDM51` and `S3r_retry2_TDM51`. Both use build 83b49f23, 16 ranks, `knight_settle=1`, wall heat off, and the scorer-rebuilt values `DROP_M=5.4504582014974125e-12 kg` and `DROP_A0=4.539518230337442e-06 m`. MPI command uses `-affinity_auto -affinity_layout sequential:p`; sampled rank threads are assigned to processor group 0. Initial budget times are 18.989 ns and 18.458 ns. Host total CPU was 21.1% with socket readings 3%/100%.

S4 W-off preflight passes. Feedback arrays match the S4 prefix exactly, all 12 common dumps match bytewise, and the lo/hi side tables reproduce their parent tables with zero relative error. The clipped W-off terminal dump at 30.0 ns shares an index with S4's unmatched 29.99913 ns snapshot. Initial launch attempts failed before solver start because Git was absent from the Task Scheduler PATH. Their partial folders were retained. The runner now adds MinGit to PATH.

## 2026-12-24 14:06 UTC+8 continuation

The sync-wall W-off check is running in `D:\sim_runs\SYNC_1223\S4W_off_syncwall_30_retry4` and has reached 29.499 ns in `budget.csv`; its independent prefix/dump verdict is still pending. It uses executable SHA-256 `1cbfffe66c55cdd3e7993c2681ea06fce9971baa9243346b293a5d09cdcbd1bf` and `parabolic_update.o` SHA-256 `99304cd7035422640e5e7d45fe60d3e16a28cd4d7bb6381478b02714b235cb6d`.

Per the updated instruction, S4W-lo and S4W-hi were launched concurrently with the W-off check through one-shot Task Scheduler tasks `SYNC_1223_S4W_lo_syncwall_1350b` and `SYNC_1223_S4W_hi_syncwall_1350b`. Output folders are `D:\sim_runs\SYNC_1223\S4W_lo_syncwall_1350b` and `D:\sim_runs\SYNC_1223\S4W_hi_syncwall_1350b`. Both have active target-server and PLUTO processes. They use S4 rebuilt DROP values, side-table SHA-256 `69e9233ef5eb5252163535de4fd67f224423968aad39f45afdf8ffc9f763e311`, and wall-jump alphas 0.698 and 0.823. CPU samples remained below 25% during launch. A prior launch attempt failed before solver start because it referenced a missing launcher path. Those failed folders and logs are retained.

## 2026-12-24 14:41 UTC+8 affinity and W-off check

The W-off run reached its 30 ns terminal record and ended with PLUTO/server return codes 0/0. Its scorer has one raw failing item, `server complete`, caused by WinError 10054. The journal, feedback, ledger and conservation checks pass. The W-off rank PIDs had already exited, so no live affinity change was possible for that run.

S4W-lo and S4W-hi were pinned live with `SetThreadGroupAffinity`. S4W-lo uses processor group 0, cores 16-31. S4W-hi uses processor group 1, cores 16-31. These assignments are disjoint from each other and exclude the imaging workers. The 30-second CPU-time table is in `results/SYNC_1223/S4W_affinity.md`. CPU-time gains ranged from 19.12 to 27.38 seconds per rank during the verification window.

Latest approximate rates are S4r 34.5 ns/h at 91.0 ns, S3r 36.6 ns/h at 99.0 ns, S4W-lo 56.9 ns/h at 41.5 ns, and S4W-hi 58.1 ns/h at 42.0 ns. The W members remain active. The 60 ns heat comparison is pending until both W budgets reach 60 ns.

## 2026-12-24 14:44 UTC+8 follow-up

S1r completed at 800 ns with PLUTO/server return codes 0/0. The independent score retains the raw WinError 10054 `server complete` FAIL, while `check_close.py live` passes with 16,000 advances, 16,001 served rows and exactly one acknowledged FINAL at 800 ns. E1_60ns.md records the raw member and pair results. E1a is FAIL from lag_defect 0.013174608412105713 > 0.01 and server code 2. E1b and E1c pass individually. Pair limits fail for E1a/E1b and E1b/E1c as listed in the report.
