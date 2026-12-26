# Independent interface recheck, 26 December 2026

Recomputed from archived run files and the frozen parameter values. No solver was run. The comparison values below are from [interface.md](interface.md), [ledger_check.txt](ledger_check.txt), and [spatial.txt](spatial.txt).

## S4r at 800 ns

| Quantity | Recomputed (µJ) | Report (µJ) |
|---|---:|---:|
| Signed conductive heat within modeled annuli | 40.812211 | 40.81221 |
| Signed conductive heat outside modeled annuli | 24.125751 | 24.12575 |
| Total signed conductive heat | 64.937962 | 64.93796 |
| PE surplus, hot-liquid enthalpy carried by ejected mass | 5.022236 | 5.022236 |
| PE surplus, gas thermal cost above hot liquid less Watson latent heat | 5.223855 | 5.223855 |
| Total PE surplus | 10.246091 | 10.246091 |

Decoded 128,001 feedback records including FINAL from `D:/sim_runs/SYNC_1223/S4r_retry2_TDM51/source/sync_journal.bin`. Summed the signed conductive heat field with fractional overlaps in squared radius across gas columns. The last target ring is centered at 27.5 µm, with a 28.097826 µm outer edge inferred from the spacing in `target_source.npz`. A literal 27.5 µm cutoff instead gives **40.738063 µJ inside and 24.199899 µJ outside**. The total matches `run/budget.csv` at 800 ns under either cutoff.

Formed the ejected masses by differencing `Mpe_cum` and multiplying by the target annulus areas. The sum is 1.326652111 ng. Used the receiving archive's pure-Cu `run/lip_tables/eos.bin` and log-interpolated its internal energy at each donor row's end temperature and saturation density. Adding flow work RT gives 4.586452 µJ of native gas thermal energy. The cumulative PE kinetic energy is 0.940458 µJ on each side. Applied `sync.h_shift_J_per_kg` from `source_meta.json` to the ejected mass once. The shift and the boiling anchor give 1.387101 MJ/kg of liquid enthalpy at boiling. Integrating that enthalpy plus liquid sensible heat to each donor temperature gives 5.022236 µJ. Re-evaluating the Watson expression on those masses gives 1.225368 µJ of target latent debit. The integrated gas thermal cost above hot liquid is 6.449223 µJ, leaving 5.223855 µJ after the latent debit.

## Matched exchange intervals at 60 ns solver time

Each cell lists **old G3 / E1**. Read the exact 60 ns row of `run/budget.csv` in the three `D:/sim_runs/SYNC_1223/G3_*_TDM51` directories and `D:/sim_runs/E1/E1{a,b,c}_60`. Used `E_gas_abs`, `E_targ_abs`, `M_pe`, and `M_src + M_recondensed − M_pe` for gross Knight mass before parcel launch. Read the 60 ns snapshot selected by `dbl.out`. The axial shock radius is the center of the outermost axis cell whose pressure exceeds 1.2 times the far-corner 5 × 5 median, using cell faces from `grid.out`.

| Interval (ns), pair | Gas absorption (µJ) | Target absorption (µJ) | PE (ng) | Gross Knight (ng) | Axial shock radius (µm) |
|---|---:|---:|---:|---:|---:|
| 0.0125, G3 / E1c | 81.448949 / 101.791407 | 17.209169 / 16.061327 | 0.221386 / 0.278860 | 0.00923035 / 0.01623919 | 135.089 / 147.483 |
| 0.025, G3 / E1b | 85.335326 / 107.888168 | 16.362048 / 14.786067 | 0.230800 / 0.301626 | 0.01184626 / 0.01714327 | 137.395 / 150.237 |
| 0.050, G3 / E1a | 88.004592 / 111.491683 | 15.689420 / 13.879797 | 0.231604 / 0.313688 | 0.01876399 / 0.02119692 | 137.395 / 150.237 |

All values and pairwise differences agree at report precision, including the failed E1a member's diagnostic values. The report's wall split applies to the modeled annular support.
