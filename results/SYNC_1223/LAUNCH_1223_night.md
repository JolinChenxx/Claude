# 23 December night runs

S1, S2 and S0 are held. Both G1 endings pass the registered rule. Both G3 endings also pass, and the frozen G3 scorer fails the S1/S2 manifest labels against its required live mode. See G3.md for the raw and adjudicated results.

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
