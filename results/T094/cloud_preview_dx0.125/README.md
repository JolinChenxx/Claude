# S-v0 convergence member dx = 0.125 µm (cloud, Linux build, 2 threads)
F finished at 800 ns; X was still running (347 ns) at 07:03 Beijing.

Highest liquid H (µm, max over ±5 ns), experiment clock:

| | 80 | 130 | 150 | 200 | 300 | 440 | 500 | 640 | 730 |
|---|---|---|---|---|---|---|---|---|---|
| F 0.25 | 9 | 31 | 42 | 68 | 114 | 167 | 189 | 242 | 275 |
| F 0.125 | 11 | 37 | 50 | 76 | 113 | 167 | 190 | 240 | 270 |
| X 0.25 | 9 | 15 | 17 | 23 | 35 | 51 | 57 | 74 | 86 |
| X 0.125 | 10 | 17 | 19 | 25 | 34 | … | | | |

**At 800 ns, F 0.125 against F 0.25:**
- H: 282.4 against 280.6 µm;
- M_above: 10.49 against 10.42 ng;
- crater: 11.19 against 11.13 µm;
- M_det: 9.46 against 8.14 ng (+16%).

**Reading** (PREREG rule: > 10% = not converged):
- From 300 ns on, H is converged within 2%. So are M_above and the crater depth.
- Early H (130–200 ns) differs by 11–19%: not converged.
- Detached mass differs by 16%: not converged.
