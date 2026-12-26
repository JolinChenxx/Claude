# T095: native Linux on the workstation via WSL2, for Basilisk VOF (owner: codex) — status: ready
**User authorization (2026-12-15):** full permission to download and install any program needed for this on the workstation, explicitly including WSL / a Linux environment.

**Why:** under MSYS2 the VOF build has three problems that never occur on Linux:
- OpenMP is ineffective (about 10% CPU at 4 threads);
- the memory index crashes (virtual.h / range.h aborts);
- the Poisson solve diverges at 195 ns in F_L12.

Linux (cloud) runs the same cases cleanly. A WSL2 Ubuntu gives a native Linux toolchain and working OpenMP on the 64 cores.

## Steps
0. **Safety check before any change that may need a reboot.**
   - List running jobs: PLUTO / mpiexec / crown processes, with their run directories.
   - Expected: only superseded T094 members (the original and corrected batches) are running. They may be stopped if a reboot is needed (standing authority: superseded runs, data kept).
   - If anything else is running, report it and wait.
1. **Install WSL2 + Ubuntu.**
   - Check admin rights, then run `wsl --status`.
   - If WSL is not enabled: `wsl --install -d Ubuntu-24.04 --no-launch` (elevated). If Windows asks for a reboot, do it.
   - After the reboot, re-open the Codex session.
   - Record the WSL version, kernel, distro and the vCPU and memory visible inside WSL (`nproc`, `free -g`).
   - If WSL limits memory or cores, write `%UserProfile%\.wslconfig` with `processors=64`, `memory=200GB`, then run `wsl --shutdown`.
2. **Inside Ubuntu:**
   ```
   sudo apt-get update
   sudo apt-get install -y build-essential gawk
   ```
   Then download http://basilisk.fr/basilisk/basilisk.tar.gz into ~/basilisk_dl, and record its SHA-256. Then:
   ```
   cd basilisk/src && ln -s config.gcc config && export BASILISK=$PWD PATH=$PWD:$PATH && make -k qcc
   ```
   Keep the **default** memory index (virtual.h); do not patch tree.h.
3. **Build:** `qcc -O2 -Wall -fopenmp crown.c -o crown -lm`, using the repo's spatter/crown.c, read via /mnt/d/... or a clone inside WSL.
4. **Gates.** Run T092 gates (a), (b), (c) at OMP=1. (c) must match `spatter/test/crown_ref_L10_100ns.log`.
5. **Benchmark.** F_L11 (drive_F, 0.25 µm) to 200 ns with OMP_NUM_THREADS = 1, 4, 8 and 16. Report the wall time for each.
6. **Proof run.** F_L12 (0.125 µm, 800 ns, CROWN_FIELDS=2) with the best thread count, under `D:\sim_runs\T095\F_L12` (= /mnt/d/...). It must pass 195 ns without Poisson warnings. If the run is I/O-bound on /mnt/d, run in the WSL home directory and copy the results back.
7. **Handoffs:**
   - `handoff/to_claude/T095.md` with versions, hashes, gate values and the scaling table;
   - a second handoff when F_L12 finishes.

## Not allowed
- Physics edits.
- Deleting data.
- Stopping anything that is not a superseded T094 member without asking.
