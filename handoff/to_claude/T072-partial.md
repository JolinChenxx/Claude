# T072 it6 partial brightness look

![T072 it6 partial frame strip](../../results/figures/frames_T072it6_partial.png)

Partial quick-look imaging was run after saved solver snapshots passed 110 ns. The frame strip is first priority. Frames later than available model coverage are left unavailable; no T072 solver was modified.

- Figure: `results/figures/frames_T072it6_partial.png`
- Unblurred pre-gain radiance comparison: `results/T072/partial_it6_over110ns/radiance_compare_PE_vs_T071it5.csv`
- T072 partial PE camera metrics: `results/T072/partial_it6_over110ns/high_xg4pe_C_G0wr/image_v2r_t28/metrics_b_sa_high.csv` (camera L/L300 is n/a because t=300 ns is not yet available).
- Fixed shared model gain from T071 it5 at 300 ns: 0.0145052815.

Unblurred radiance (spatial sum and peak); ratios are PE / T071 it5:

| plume t (ns) | T071 sum | PE sum | sum ratio | T071 peak | PE peak | peak ratio |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 24657501.834738657 | 31061881.336711712 | 1.25973 | 826403.8845052765 | 635430.8133421595 | 0.768911 |
| 30 | 36058401.10133112 | 43984909.82899312 | 1.21982 | 936373.7361612067 | 879220.5091180243 | 0.938963 |
| 50 | 60067632.017162 | 74569466.24960893 | 1.24143 | 1648194.4979164116 | 1686821.4249370452 | 1.02344 |
| 80 | 60419343.40608534 | 78195275.18010953 | 1.29421 | 723455.0201442811 | 811235.9146192328 | 1.12134 |
| 150 | 35763065.9858258 | 45821420.11647328 | 1.28125 | 300352.01744206337 | 264868.39844054694 | 0.88186 |
| 180 | 35471170.69168599 | 40620791.800843924 | 1.14518 | 477369.28147935023 | 347130.84301823063 | 0.727175 |

Camera metrics at selected times (experiment n_sat / PE n_sat; normalized L unavailable for PE until 300 ns):

| t (ns) | experiment n_sat | PE n_sat | PE L/L300 |
|---:|---:|---:|---:|
| 20 | 0.0 | 0.0 | n/a (300 ns pending) |
| 50 | 68.0 | 822.0 | n/a (300 ns pending) |
| 80 | 29.0 | 940.0 | n/a (300 ns pending) |
| 150 | 17.0 | 660.0 | n/a (300 ns pending) |
| 180 | 0.0 | 522.0 | n/a (300 ns pending) |

This handoff covers the partial stage through solver 110+ ns. A later checkpoint will update the same figure/report when solver snapshots pass ~210 ns.
