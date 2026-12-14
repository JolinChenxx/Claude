# T092: Basilisk VOF toolchain on the workstation via MSYS2 (owner: codex) — status: ready
Spatter v0, VOF route (panel 1215). **Deadline:** the Wednesday 12-16 14:00 Beijing deliverable.
- **Authorization:** the user authorized downloads and installs on the workstation (2026-12-14). No elevation, no reboot, no WSL.
- **Priority:** T091 first if it is still running; T092 can run in parallel because it uses no cores of note.

## Why MSYS2
- Basilisk (http://basilisk.fr) needs a POSIX C environment: mmap, sigaction, popen.
- Native MinGW (the ANSYS gcc 5.1) cannot compile it. Claude tested the `qcc -source` output: it fails on sigaction and mmap.
- The MSYS2 **msys** environment provides POSIX through msys-2.0.dll. Claude built and ran the case on Linux in the cloud: qcc builds and the case runs.

## Steps

1. **Install MSYS2** without admin rights, preferably the self-extracting archive into `D:\sim_tools\msys64`:
   - Source: https://github.com/msys2/msys2-installer/releases, the latest `msys2-base-x86_64-*.sfx.exe`.
   - Record the file name, size and SHA-256.
   - First run: `D:\sim_tools\msys64\usr\bin\bash.exe -lc "pacman -Syu --noconfirm"`. Repeat until it reports nothing to do.
   - Then: `pacman -S --noconfirm gcc make gawk tar gzip diffutils`. These are the **msys** packages, not mingw-w64.
   - Record `gcc --version`.

2. **Basilisk**, inside the MSYS2 bash (`bash -lc`):
   - Download http://basilisk.fr/basilisk/basilisk.tar.gz to `D:\sim_tools\basilisk_dl\`. The SHA-256 Claude saw on 2026-12-14 was `ab82d30e2825e9632580b7870e6be390fab656962a1667ccc0baac27d36261a5` (10,709,950 bytes). If it differs, note it and continue: upstream updates the tarball.
   - Then:
     ```
     cd basilisk/src && ln -s config.gcc config && export BASILISK=$PWD PATH=$PWD:$PATH && make -k qcc
     ```
     Only the `qcc` target is needed. Errors in grid/opencl or bview are expected and harmless. Check that `./qcc --version` (or `./qcc -h`) runs.
   - If `make` fails on `qcc`, report the exact error and try `cygwin`-style flags (`config.gcc` with `-D_GNU_SOURCE`). Stop after two attempts.

3. **Compile the spatter case** (repo `spatter/crown.c`, ws at or after the commit that brings this card):
   ```
   mkdir -p /d/sim_runs/T092 && cd /d/sim_runs/T092 && cp <repo>/spatter/crown.c . && qcc -O2 -Wall -fopenmp crown.c -o crown -lm
   ```
   If OpenMP fails under msys gcc, compile without `-fopenmp` and say so.

4. **Smoke test** (about 1–2 min on a few threads):
   - Use the synthetic drive and melt files committed with this card: `spatter/test/drive_test.bin`, `spatter/test/melt_test.csv`.
   - Command: `OMP_NUM_THREADS=4 ./crown drive_test.bin melt_test.csv 9 100 A`
   - Compare the last line of `crown.log` with `spatter/test/crown_ref_L9_100ns.log`, which is Claude's Linux run. V_up_um3 and M_ej_ng must agree within 2%; adaptive meshes can differ in the last digits.
   - Commit `crown.log` as `results/T092/smoke_crown.log`.

5. **Thread scaling.** Same smoke case at level 10 to 100 ns with OMP_NUM_THREADS = 4, 8, 16 and 32. Report the wall times.

6. **Write `handoff/to_claude/T092.md`** with:
   - the versions, paths and SHA-256 values;
   - the smoke comparison;
   - the scaling table;
   - any deviation.

   Commit and push.

## Not allowed
- Editing spatter/crown.c physics. Engineering-only compile fixes are allowed if listed in the report.
- WSL or anything needing admin rights or a reboot.
