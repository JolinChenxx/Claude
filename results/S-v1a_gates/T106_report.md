# T106 report

## Workstation load

Snapshot at 2026-12-17 19:18 +08:00, before either T106 build.

| Environment | Sample | Busy CPU equivalents |
|---|---|---|
| Windows host | Windows processor counter reported 91% busy | About 69.2 on the requested 76-core scale. Windows enumerated 64 physical cores and 128 logical processors, so 76 is a reporting denominator. |
| WSL | Two one-second interval samples from vmstat both reported 50% busy | About 32 of 64 visible CPUs |

WSL's four leading CPU consumers were the continuing T103 VOF members: X_L13 (PID 1201), F_L13 (1202), X_L13_mC (6980), and F_L13_mC (6982). Each averaged approximately eight CPU equivalents since launch. They were observed through process statistics.

## Builds and run setup

- Executor: Codex, 2026-12-17 (UTC+8). Load snapshot and start lock: `31cc8ff4`.
- Both builds used `scripts/build_pluto.py --platform windows --mpi --eos pvte --tc --jobs 8`, the production MinGW GCC 5.1.0/MS-MPI toolchain, and the archived T078 r3 it15 `definitions.h` (SHA-256 `d5fa5e45744958b76d4c00dba7ecba607b6facc32408147f0836c0ed28635849`).
- Both supplied `--extra-obj lip_tables.o lip_physics.o lip_glue.o`. B added `wall_move.o` and compiled its repository `update_stage.c`.
- Engineering setup: source snapshots were extracted using Windows tar after MSYS tar interpreted the drive letter as a remote host. MSYS make could not resolve the Windows VPATH. Both successful builds used the native ANSYS-bundled mingw32-make and applied the same GNU-compatible MS-MPI import archive through MAKEFLAGS. No repository build code or physics files were edited.

| Build | Source commit for pluto/lip | Executable SHA-256 | Provenance |
|---|---|---|---|
| A | `9b13635442d3235737590efafba2293cd1a55e8c` | `b3450c97bc870ff554a5dc8a8de93fa9707281ab302edb6b1a718fd4b18ab46a` | [A](T106/build_A_provenance.json) |
| B | `7373da388fc581c410024d0469e91a9bc9f1aa61` | `2ebb6cf8ddcdbea7f79508babdd2d3bef844714a0a246630731d56b40a4e01f4` | [B](T106/build_B_provenance.json) |

Each pair ran concurrently from t = 0 with its own directory. The it15 input used `tstop 20`, `dbl 20 -1 single_file`, and `log 1` for every step. All other settings came from the archived production input. Each run received crater.txt, crown.txt, eos.bin, opt.bin and target_source.bin from the local T078 r3 it15 archive. No run directory contained wall.bin.

## Acceptance criteria

| Decomposition | 20 ns fields, A vs B | Final step, A / B | Step/time/dt records | PLUTO wall time, A / B |
|---|---|---|---|---|
| 16 x 1 | Bitwise identical | 288 / 288 | 288 of 288 identical | 34 s / 33 s |
| 8 x 1 | Bitwise identical | 288 / 288 | 288 of 288 identical | 64 s / 64 s |

**Result: pass for gate 2.1 disabled-path field regression.** All four MPI jobs exited 0. Each 20 ns file contained 4,060,800 bytes across ten variables and had SHA-256 `1a8d06119afc5a78434c7b0f618a332279e04806ef797aed9056f4fa0306fa53`. The final output index records matched. The rank-zero logs recorded every step (0 through 287). The dt comparison uses the stock PLUTO log precision of five significant digits. The rank-zero logs also confirmed 16 or 8 ranks and full axial columns on rank zero.

The four rank-zero logs, output indexes and build provenance files are in [T106](T106/). The raw fields and full run directories are under `D:\sim_runs\T106-{A,B}{16,8}`. All four T103/L13 VOF processes were still active at the read-only post-run check.
