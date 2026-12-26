# data/atomic/vuv: frozen VUV photo-absorption / photo-ionisation cross sections for E5

Downloaded 2026-12-05 (user approval in chat). Files under src/ are unmodified; they are read as data only.

| file | source | SHA-256 |
|---|---|---|
| src/ephoto_xn2.dat | https://raw.githubusercontent.com/NCAR/GLOW/master/data/ephoto_xn2.dat (Fennelly & Torr 1992 bins) | `05dc33d5a3123c740319363e08687c3cc83351708d3904fcc9fd04f60c0c16ae` |
| src/ephoto_xo2.dat | https://raw.githubusercontent.com/NCAR/GLOW/master/data/ephoto_xo2.dat (Fennelly & Torr 1992 bins) | `9d803731e45ce7906d60d190681968c21fdb0ae9564c24fe98cfac58cd1b1eb2` |
| src/ephoto_xo.dat | https://raw.githubusercontent.com/NCAR/GLOW/master/data/ephoto_xo.dat (Fennelly & Torr 1992 bins) | `476fbefed85c5f7fd73b8dbf7d22070a3269a69e42d6318582367a16542015b9` |
| src/phfit2.f | https://www.pa.uky.edu/~verner/dima/photo/phfit2.f (Verner et al. 1996; Verner & Yakovlev 1995) | `8df982535a4a2b952e33ca2ffb6d81600e156d7373fbf547a0c0170c1cecc296` |
| xsec.tsv | built by scripts/build_vuv_xsec.py | `a886c675a8c2acbfe846bd1382ad04dc17adf800b03f80bb2427d2df7c76cd77` |

Use: N2, O2, O from GLOW (TotAbs for transport, TotIon for ionisation; N2 is pure absorption at 12.7-15.58 eV).
N, N+, O+, Ar from the Verner fits (all shells; absorption = ionisation).
Frozen before the first E5 run: no change after any E5 result (PREREG_v0 'E5').
