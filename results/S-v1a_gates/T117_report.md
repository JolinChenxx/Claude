# T117 final common-build requalification

Frozen from commit `cce6d7c054ab8034f2e50d12b2abb42c888aadb7`, pluto/lip tree `f773e50349bbc69cda0268d81175d20db6ec8fdf`.

| Build | Compiler task PID | Binary SHA-256 |
|---|---:|---|
| mpi | 45620 | `54e173b5a31ddf0f7eba5899d6a8acacf9bca79205df13f453471027999925d6` |
| serial | 42696 | `e04892027601d3dc0444b09266cd0496e6319872ee59a9914e9bc7456586d941` |

The two builds use the clean Windows MPI and serial makefiles and compatibility sources staged from T116. Source files were extracted directly from the frozen Git tree. Both builds completed before the first solver launch.

## X launch and first miss

Task Scheduler `PlasmaPlume-T117-X` launched dump 33 to 90 ns as MPI PID 70180, decomposition 16×1, projected host load 60.13/128 logical CPUs. The launch used the frozen MPI SHA above with `LIP_RKL_RATE_AUDIT=1`. The rate and face audit rows are present from step 46106. At the check the latest completed wall epoch was 82.546136652050748 ns, step 46133, frame 83. Frames 85 and 86 remain pending. T115 X MPI PID 58132 remained live. Raw files are under `D:/sim_runs/T117/X_restart_90`.

| Source-free fixture | MPI PID | Result |
|---|---:|---|
| Radial 2×1 | 10248 | Exit 0. Opposite ranks own the flagged solids at (0.484375, 0.328125) and (0.515625, 0.328125) µm, with records in both RK stages and both sweeps. |
| Axial 1×2 | 45756 | Exit 1. Opposite ranks reached both RK stages and sweeps at the flagged solids (0.328125, 0.484375) and (0.328125, 0.515625) µm. Both then aborted through the full-z-column guard in LipSource. |

The guard runs before the source-off path even with SRC_ON=0. Both axial owners flushed “LipSource: run with -dec N 1 (full z columns per rank).” The production site audit records center primitives and flags. The shared topology is established, but the post-mirror scratch vectors and active flux/timestep identity remain unverified. Raw fixture logs and outcomes are in `D:/sim_runs/T117/shared_{radial,axial}`. The ordered 1219-I §4 requalification checks were stopped at this first miss. Both X runs continue, and no 800 ns run was launched.
