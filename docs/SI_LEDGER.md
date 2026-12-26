# SI tables: energy and copper ledgers at 800 ns solver time

Written by `scripts/paper_si_tables.py`; do not edit by hand. All runs include heat conduction in the gas. Run names are internal.

**Table S-energy (µJ).** Incident laser energy 393.6 µJ in every run.

| Run | Coupling interval | Wall jump | Absorbed in gas | Absorbed in target | Not absorbed | With copper source | Radiated | Heat to wall | Internal gain | Kinetic gain | Laser balance error (% of incident) | Gas balance error (% of absorbed) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | prescribed | - | 182.1 | 28.1 | 183.4 | 2.2 | 35.7 | 62.4 | 76.5 | 9.8 | -0.0000 | 0.0015 |
| C1W_lo | prescribed | low | 182.1 | 28.1 | 183.4 | 2.1 | 35.4 | 59.3 | 79.5 | 10.1 | 0.0000 | 0.0017 |
| C1W_hi | prescribed | high | 182.1 | 28.1 | 183.4 | 2.2 | 35.1 | 58.8 | 80.3 | 10.2 | -0.0000 | 0.0016 |
| S1 | 0.05 ns | - | 193.5 | 27.5 | 172.7 | 0.7 | 38.2 | 71.4 | 75.0 | 9.6 | -0.0000 | 0.0007 |
| S2 | 0.025 ns | - | 190.7 | 28.3 | 174.5 | 1.4 | 37.1 | 68.2 | 77.3 | 9.6 | 0.0000 | 0.0007 |
| S3r | 0.0125 ns | - | 185.2 | 29.7 | 178.7 | 2.4 | 36.1 | 68.6 | 73.4 | 9.5 | -0.0000 | 0.0007 |
| S3W_lo | 0.0125 ns | low | 185.3 | 29.7 | 178.6 | 2.3 | 35.3 | 65.7 | 76.8 | 9.8 | -0.0000 | 0.0007 |
| S3W_hi | 0.0125 ns | high | 185.4 | 29.7 | 178.5 | 2.2 | 35.6 | 64.8 | 77.6 | 9.7 | -0.0000 | 0.0006 |
| S4r | 0.00625 ns | - | 181.7 | 30.5 | 181.4 | 3.0 | 35.5 | 64.9 | 74.8 | 9.6 | 0.0000 | 0.0007 |
| S4W_lo | 0.00625 ns | low | 181.7 | 30.5 | 181.4 | 2.9 | 34.3 | 62.3 | 78.3 | 9.7 | 0.0000 | 0.0006 |
| S4W_hi | 0.00625 ns | high | 181.7 | 30.5 | 181.4 | 2.9 | 34.7 | 63.3 | 76.7 | 9.9 | -0.0000 | 0.0006 |
| S5r | 0.003125 ns | - | 176.9 | 31.5 | 185.2 | 3.7 | 34.0 | 62.2 | 74.9 | 9.5 | -0.0000 | 0.0009 |
| S5W_lo | 0.003125 ns | low | 176.9 | 31.5 | 185.2 | 3.6 | 33.4 | 60.8 | 76.6 | 9.7 | -0.0000 | 0.0007 |
| S5W_hi | 0.003125 ns | high | 177.0 | 31.5 | 185.1 | 3.6 | 34.7 | 61.6 | 74.7 | 9.6 | -0.0000 | 0.0008 |

**Table S-copper (ng).** Evaporation is gross.

| Run | Coupling interval | Wall jump | Phase explosion | Evaporation | Recondensed | Copper in gas | Gas copper minus source (%) |
|---|---|---|---|---|---|---|---|
| C1 | prescribed | - | 1.228 | 0.639 | 0.442 | 1.425 | -0.0011 |
| C1W_lo | prescribed | low | 1.228 | 0.640 | 0.421 | 1.446 | -0.0011 |
| C1W_hi | prescribed | high | 1.228 | 0.639 | 0.401 | 1.466 | -0.0010 |
| S1 | 0.05 ns | - | 0.947 | 0.348 | 0.436 | 0.858 | -0.0014 |
| S2 | 0.025 ns | - | 1.075 | 0.351 | 0.379 | 1.047 | -0.0011 |
| S3r | 0.0125 ns | - | 1.241 | 0.377 | 0.445 | 1.173 | -0.0009 |
| S3W_lo | 0.0125 ns | low | 1.242 | 0.377 | 0.387 | 1.232 | -0.0008 |
| S3W_hi | 0.0125 ns | high | 1.237 | 0.377 | 0.401 | 1.214 | -0.0008 |
| S4r | 0.00625 ns | - | 1.327 | 0.397 | 0.362 | 1.361 | -0.0007 |
| S4W_lo | 0.00625 ns | low | 1.329 | 0.397 | 0.391 | 1.334 | -0.0007 |
| S4W_hi | 0.00625 ns | high | 1.330 | 0.397 | 0.386 | 1.340 | -0.0007 |
| S5r | 0.003125 ns | - | 1.445 | 0.422 | 0.352 | 1.514 | -0.0006 |
| S5W_lo | 0.003125 ns | low | 1.444 | 0.422 | 0.350 | 1.516 | -0.0006 |
| S5W_hi | 0.003125 ns | high | 1.442 | 0.421 | 0.333 | 1.529 | -0.0006 |
