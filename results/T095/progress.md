# T095 progress

- WSL2 Ubuntu-24.04 is running with 64 vCPU and about 196 GiB available; kernel `5.10.16.3-microsoft-standard-WSL2`.
- Basilisk tarball SHA-256: `ab82d30e2825e9632580b7870e6be390fab656962a1667ccc0baac27d36261a5`. GCC 13.2.0; qcc-built executable uses `qcc -O2 -Wall -fopenmp crown.c -o crown -lm`. Source SHA-256: `3f0dcbe4cb37c938621216b95c4471de075d189ab77584dad8e67f8636055cf6`.
- WSL-built smoke gates (OMP=1, level 10, 100 ns): A PASS (`max |V_up|=0`, `max |V_fix|=0`); B PASS (`max |V_up|=0`, `V_liq(99 ns)=1284.91`); C PASS (`V_up=300.366`, `M_ej=2.40292`, both equal to reference at recorded precision).
- Sequential F_L11 60 ns scaling completed: OMP 1 = 62.946 s / 57.19 ns/min; 8 = 58.484 s / 61.55 ns/min; 16 = 88.376 s / 40.73 ns/min; 32 = 137.881 s / 26.11 ns/min. Best: 8 threads.
- X_L13 and F_L13 launched at 2026-12-15 20:19:50 +08, OMP=8, `CROWN_FIELDS=2`, maxlevel 13, mode A, 800 ns; PIDs 1201 and 1202. At 20:21:45 both were at 23 ns; linear initial estimate is about 65 minutes remaining, provisional.
