# T114 M2 tier-2 assets

Input snapshot taken 2026-12-19 around 07:09 UTC+8 on 109C. The WSL solvers were running (state `Rl`); times are the last complete `crown.log` rows, on the solver clock.

| Mode C run | WSL PID | Last solver time | Status |
|---|---:|---:|---|
| X_L13_mC | 6980 | 420 ns | Running |
| F_L13_mC | 6982 | 245 ns | Running; has not passed the F_L12_mC divergence at 262 ns |

X uses the available T104 panel times (150, 210, 330 ns on the experiment clock; VOF snapshots 180, 240, 360 ns). The 500 and 760 ns panels are not yet available and are not filled from earlier frames. The F panel is an unchanged copy of T104's F_L11_mC composite. The F L12 trace ends at its original divergence and the L13 traces end at the snapshot; there is no extrapolation.

The X composite uses `scripts/composite_4e2.py`, T101 C0 band-b emission and C0 extra frames, and the T100 shock snapshots. The ladder and metrics use the T104 height and spatter scripts. No solver or rendering parameters were changed. The first Task Scheduler attempt failed to load a Windows DLL in Matplotlib; the retry prepended the existing Conda environment's DLL directory to the job-local PATH.

Task Scheduler wrapper PID 71880; X renderer PID 35520; exit 0. Projected host use at admission was 42.84 of 128 logical CPUs (33.5%). No solvers were launched, stopped, or restarted. T112 dryX_mC_G (MPI PID 69836) remains below 84.10 ns; its latest budget row is 83.99967 ns.

L11/L12 data come from T104's `X_L11_mC`, `X_mC`, `F_L11_mC`, and `F_mC_crashed` directories. L13 crown/ledger inputs were frozen from WSL `~/runs/T095/{X,F}_L13_mC` for this delivery.

### 2026-12-19 14:04 +08:00 status

Both WSL mode C runs are live. Latest crown.log solver samples are 454 ns for X_L13_mC (PID 6980) and 260 ns for F_L13_mC (PID 6982). The mode C logs provide sampled times without wall epochs or solver step numbers. F_L13_mC is below the 262 ns refresh trigger.

### 2026-12-19 15:04 +08:00 status

WSL X_L13_mC (PID 6980) and F_L13_mC (PID 6982) remain live. Latest complete crown.log samples are 460 ns and 262 ns, respectively. F is at the threshold and has yet to pass it. Trigger (a) remains pending.

### 2026-12-19 15:18:15 +08:00 trigger (a) complete

Published the [refresh of items 2–4](trigger-a/COMPLETED.md) after F_L13_mC passed 262 ns. At snapshot X/F were live at 461/263 ns (WSL PIDs 6980/6982). The refreshed F panel uses F_L13_mC. T114 remains open.

### 2026-12-20 12:00:41 +08:00 trigger (b)

Published the [separate noon refresh of items 2–4](trigger-b/COMPLETED.md). Both original workers were live at 568 ns (X) and 314 ns (F) on the solver clock. The F panel uses F_L13_mC. T114 remains open.
