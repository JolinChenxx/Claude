# T120 mode C production launch

F modes A/C and X modes A/C each passed the corrected 100 ns L10 smoke. Production launched F first, then X. Each uses the same it0 pressure window, native ring mask and X melt history. F applies the measured projected feedback. The X face-drive array is identically zero while its gas branch remains enabled.

| Drive | Level | Linux PID | Latest solver ns | H_any (um) | H_conn (um) |
|---|---|---:|---:|---:|---:|
| F | L11 | 49209 | 210 | 33.125 | 0.375 |
| F | L12 | 49218 | 91 | 10.3125 | 8.8125 |
| X | L11 | 49245 | 526 | 0 | 0 |
| X | L12 | 49254 | 234 | 0 | 0 |

Raw unsmoothed curves and forcing ledgers accompany the launch records. On the available above-face samples after solver 50 ns, F L11 invalid and far fractions are zero. F L12 has an invalid sample mean of 1.80%, a peak of 5.45%, and zero far fraction. X has no above-face area in the observed window, so these fractions are undefined. The registered 50-800 ns exclusion check remains open. No rise fit is reported on this launch snapshot.
