# SP-1 input and L10 checks

Reviewed against SP-1 Amendment 1 in 8d04f116. S4r uses S4r_retry2_TDM51. S5r uses its original run snapshots and completed/S5r_TDM51_0020 target outputs.

| Check | S4r | S5r |
|---|---:|---:|
| Native pressure times exactly match dbl.out | 321, 0–800 ns | 321, 0–800 ns |
| Far-corner pressure at initialization (Pa) | 101325 | 101325 |
| Far-corner median pressure (Pa) | 101325 | 101327.2 |
| Crater and melt history | 2001 rows, 0–800 ns at 0.4 ns | 2001 rows, 0–800 ns at 0.4 ns |
| Face drive binary | 3201 samples, 0–800 ns at 0.25 ns | 3201 samples, 0–800 ns at 0.25 ns |
| Gas binary | 321 samples, 0–800 ns at 2.5 ns | 321 samples, 0–800 ns at 2.5 ns |
| Axis impulse before → after (Pa·s) | 60.741910 → 60.845507 | 62.841410 → 62.895087 |
| Axis relative change | +0.170552% | +0.085416% |
| All-ring relative L1 change | 0.099531% | 0.110550% |
| Largest single-ring relative change | 0.387601% | 0.385338% |

The face drive integrates trapezoidal excess pressure, max(pwall_used − 101325 Pa, 0), before and after resampling. The all-ring relative L1 change is the sum of absolute per-ring impulse changes divided by the sum of native per-ring impulses. The exporter converts PLUTO pressure to Pa with a factor of 10^6.

Each crater table comes from the member's melt_history.csv, with D and R converted to µm. The gas build's crater hash matches the corresponding CROWN_CRATER file. Both readers use piecewise-linear D and R in ns, holding the endpoints, and use the same 0.5 µm minimum radial mask width. The loaded 2001 rows are below the 8192-row cap. See inputs_sha256.txt for the reverified hashes, including crown_mc.

| L10 gate | End ns | Exit | Nonfinite logged values | u.x warnings | Invalid early / peak / mean | Far-field early / peak / mean |
|---|---:|---:|---|---:|---|---|
| S4r A | 100 | 0 | None | 0 | n/a | n/a |
| S4r C | 100 | 0 | None | 0 | 0% / 0% / 0% | 0% / 0% / 0% |
| S5r A | 100 | 0 | None | 0 | n/a | n/a |
| S5r C | 100 | 0 | None | 0 | 0% / 0% / 0% | 0% / 0% / 0% |

Early means are time-weighted through 50 ns. Full gate means cover valid samples at 41.9–99.9 ns for S4r and 42.9–99.9 ns for S5r. Negative sentinels were excluded. The 50–99.9 ns means are also zero. The solver emitted no nonfinite diagnostics and does not print a per-step residual trace at normal verbosity. The production 50–800 ns exclusion check remains pending.

## Per-ring impulse

Values are in Pa·s, in ascending radius order.

| Ring index | S4r native | S4r resampled | S5r native | S5r resampled |
|---:|---:|---:|---:|---:|
| 0 | 60.741910464 | 60.845507002 | 62.841409960 | 62.895086573 |
| 1 | 59.220662199 | 59.175358862 | 61.286671340 | 61.404441612 |
| 2 | 54.256595103 | 54.204475883 | 56.013336110 | 55.985984308 |
| 3 | 46.314262027 | 46.370521969 | 47.452724130 | 47.470604676 |
| 4 | 37.655314426 | 37.655862632 | 38.314403156 | 38.281438124 |
| 5 | 28.568841373 | 28.533069472 | 28.764132207 | 28.653293188 |
| 6 | 20.040904799 | 20.014947958 | 20.104683292 | 20.097220393 |
| 7 | 10.080140822 | 10.078315365 | 10.187760693 | 10.188815595 |
| 8 | 5.118227944 | 5.115769970 | 5.107853059 | 5.107711451 |
| 9 | 4.247259429 | 4.245922275 | 4.299284380 | 4.297683867 |
| 10 | 0.382449635 | 0.382425484 | 0.373184838 | 0.373265549 |
| 11 | 0.217298466 | 0.216456215 | 0.215603624 | 0.215416634 |
| 12 | 0.105319819 | 0.105099946 | 0.100633106 | 0.100737069 |
| 13 | 0.115432371 | 0.115520058 | 0.108621776 | 0.108482895 |
| 14 | 0.106061822 | 0.106079415 | 0.100176556 | 0.100135965 |
| 15 | 0.103630005 | 0.103660060 | 0.096896544 | 0.096886139 |
| 16 | 0.102786182 | 0.102766617 | 0.095945148 | 0.095902175 |
| 17 | 0.102038853 | 0.102063426 | 0.095645615 | 0.095581055 |
| 18 | 0.101259166 | 0.101284178 | 0.095366786 | 0.095322724 |
| 19 | 0.100458806 | 0.100446043 | 0.094888071 | 0.094859523 |
| 20 | 0.099557418 | 0.099576628 | 0.094102264 | 0.094085288 |
| 21 | 0.098486613 | 0.098503477 | 0.093042766 | 0.092999886 |
| 22 | 0.097185609 | 0.097198499 | 0.091538710 | 0.091535066 |
| 23 | 0.095607676 | 0.095612375 | 0.089837525 | 0.089807004 |

## Production launch

On 2026-12-25 at 08:18:51 UTC+8, Task Scheduler task SP1_1225_production started mode C to 800 ns with OMP_NUM_THREADS=8, CROWN_FIELDS=2 and CROWN_POOLGEOM=2.

| Member | WSL PID |
|---|---:|
| S4r_L11_mC | 14 |
| S4r_L12_mC | 17 |
| S5r_L11_mC | 20 |
| S5r_L12_mC | 23 |

First crown row for all four: `0 0 0 0 0 0 0 -0 0 0 0`. The scheduled task stays open and waits for its four WSL solver processes.
