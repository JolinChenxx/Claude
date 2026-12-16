# T095 progress

- WSL2 Ubuntu-24.04 is running with 64 vCPU and about 196 GiB available; kernel `5.10.16.3-microsoft-standard-WSL2`.
- Basilisk tarball SHA-256: `ab82d30e2825e9632580b7870e6be390fab656962a1667ccc0baac27d36261a5`. GCC 13.2.0; qcc-built executable uses `qcc -O2 -Wall -fopenmp crown.c -o crown -lm`. Source SHA-256: `3f0dcbe4cb37c938621216b95c4471de075d189ab77584dad8e67f8636055cf6`.
- WSL-built smoke gates (OMP=1, level 10, 100 ns): A PASS (`max |V_up|=0`, `max |V_fix|=0`); B PASS (`max |V_up|=0`, `V_liq(99 ns)=1284.91`); C PASS (`V_up=300.366`, `M_ej=2.40292`, both equal to reference at recorded precision).
- Sequential F_L11 60 ns scaling completed: OMP 1 = 62.946 s / 57.19 ns/min; 8 = 58.484 s / 61.55 ns/min; 16 = 88.376 s / 40.73 ns/min; 32 = 137.881 s / 26.11 ns/min. Best: 8 threads.
- X_L13 and F_L13 launched at 2026-12-15 20:19:50 +08, OMP=8, `CROWN_FIELDS=2`, maxlevel 13, mode A, 800 ns; PIDs 1201 and 1202. At 20:21:45 both were at 23 ns; linear initial estimate is about 65 minutes remaining, provisional.

## T098 partial launch — 2026-12-16 08:48:52 +08:00 (Asia/Shanghai)

- crown_as5 built successfully from spatter/crown.c with qcc -O2 -Wall -fopenmp -DALPHA_SOLID=1e-5 crown.c -o crown_as5 -lm.
- The existing synthetic smoke-C fixture with crown_as5 reached 100 ns and gave V_up=300.365 um^3 (reference 300.366). The registered production-input L12 gate is still running at 65 ns with no Poisson warnings; it must reach 100 ns to verify the expected V_up≈286.399 um^3 before the as5 members launch.
- Detached default-build members launched OMP=8, CROWN_FIELDS=2, maxlevel 12, 800 ns, mode A, using the same it15 source/melt_history.csv and X drive as X_L13:
  - X_L12_rg05: PID 3201, ho_gas=0.5, /home/linuxuser/runs/T095/X_L12_rg05; current row 26 0.392004 0 0.00313603 0 0 0 0.0625 62.9853 9.44331e-05 0.
  - X_L12_rg2: PID 3208, ho_gas=2, /home/linuxuser/runs/T095/X_L12_rg2; current row 28 1.29797 0 0.0103837 0 0 0 0.0625 79.6077 0.000195585 0.
- Protected L13 runs remain live and untouched: X row 209 1042.54 23.7812 8.34028 17 12.2812 2.80195 8.59375 1351.05 0.00385139 21.2812 (188 warnings); F row 195 996.342 58.4688 7.97074 37 12.9062 3.53558 7.96875 1327.38 0.00301818 18.7188 (8 warnings).