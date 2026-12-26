# Early plume light in the archived high-fluence series

## Conclusion

- **Shown.** All 16 complete, paired camera series have a brighter early shoulder relative to 300 ns than the experiment. At 80 ns the ratio is 3.60–6.22 versus 1.46.
- **Shown.** S4r has 1,194 pixels ≥250 versus 29. Its low-level footprint at 27 is smaller. Its central intensity profile is flatter and its relative bright area depends on level and time.
- **Shown.** At 30 and 200 ns the experiment has no ≥250 pixels. S4r linear totals divided by the respective 300 ns totals are 3.08 and 2.75 versus 1.00 and 1.40.
- **Shown.** At 30 ns the main contributors are continuum and copper ions. At 80 ns Cu II is largest. By 200 ns Cu I supplies 97%. Only 5.5% comes from below 10 µm at 80 ns.
- **Shown.** Both the early signal and the low 300 ns denominator matter. An unchanged scalar cannot account for the temporal ratios, the shape or the loss of the hot emitting region.
- **Inference.** The comparison combines early spectral and spatial discrepancies with rapid fading into the reference frame. Gas conduction amplifies the latter in the controlled archive pair.
- **Open.** The archive cannot uniquely assign errors to the plasma state, spectral transfer, optics or surface energy balance. Absolute experimental radiance and clipped peaks are unidentified.

## 1. What the images establish

![Camera observables](observables.png)

### A. Detector values

All slash pairs in this section are **experiment / S4r**. Frame labels are ns. L₈ is the repository mask sum in background-subtracted gray pixels, P₈ the maximum code. A columns count all pixels ≥ the indicated code before background subtraction. One pixel is 10.72 µm on a side, about 114.9 µm². These are counts, distinct from the morphologically cleaned region strictly above 27. z̄ is centroid height, σz and σx the vertical and horizontal intensity standard deviations, all in µm. These are the pipeline moments after clipping and masking. Frame row 68 is the historical experimental face estimate, row 80 the simulated face. This fixes the display origin only. The unpublished face position makes absolute height uncertain.

| ns | L₈ | P₈ | A27 | A50 | A100 | A200 | A250 | z̄ | σz | σx |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 27910/71428 | 41/99 | 589/768 | 0/702 | 0/0 | 0/0 | 0/0 | 101/96 | 78/63 | 108/112 |
| 20 | 148705/245004 | 176/255 | 1295/1176 | 1129/1110 | 757/1000 | 0/816 | 0/744 | 153/119 | 92/77 | 113/124 |
| 30 | 180121/284980 | 198/255 | 1434/1334 | 1231/1276 | 799/1162 | 0/966 | 0/880 | 197/130 | 146/83 | 117/132 |
| 50† | 221014/349374 | 255/255 | 1744/1622 | 1408/1550 | 855/1420 | 300/1196 | 68/1092 | 221/148 | 145/93 | 120/143 |
| 60† | 234954/372240 | 255/255 | 1880/1742 | 1487/1654 | 885/1506 | 320/1264 | 139/1168 | 235/155 | 145/97 | 122/146 |
| 70† | 234998/385250 | 255/255 | 2071/1824 | 1571/1724 | 883/1558 | 290/1298 | 106/1198 | 239/161 | 145/100 | 126/147 |
| 80† | 225868/392566 | 255/255 | 2075/1896 | 1555/1774 | 823/1588 | 218/1312 | 29/1194 | 235/165 | 148/102 | 130/147 |
| 150† | 231450/385424 | 253/255 | 1959/2100 | 1469/1870 | 885/1560 | 275/1130 | 17/962 | 222/175 | 144/107 | 132/145 |
| 160† | 241812/394066 | 255/255 | 2035/2162 | 1489/1944 | 905/1604 | 303/1152 | 44/972 | 229/179 | 145/108 | 132/146 |
| 180 | 230095/411206 | 229/255 | 2125/2294 | 1550/2056 | 887/1680 | 175/1182 | 0/994 | 235/188 | 147/111 | 136/148 |
| 200 | 250481/416014 | 243/255 | 2392/2396 | 1596/2128 | 907/1684 | 255/1172 | 0/944 | 249/196 | 148/114 | 141/148 |
| 250 | 226738/289990 | 194/234 | 2369/2378 | 1604/1954 | 837/1324 | 0/304 | 0/0 | 258/213 | 152/114 | 142/147 |
| 260 | 219269/259886 | 189/209 | 2430/2330 | 1628/1876 | 800/1194 | 0/76 | 0/0 | 260/216 | 152/115 | 142/148 |
| 300 | 179244/178956 | 155/142 | 2210/2080 | 1431/1526 | 554/668 | 0/0 | 0/0 | 263/220 | 151/117 | 141/149 |

† The published pseudo-colour JPEG was inverted to gray. The ≥250 flag tolerates JPEG error, so it is a censoring warning, not a measured full-well count. Exact 255 counts at 50, 60, 70, 80, 150 and 160 ns are 11, 78, 51, 12, 0 and 7. With a linear pre-clip response the affected sums and peaks are approximate lower bounds, with no finite upper bound from these images. The exact code 253 at 150 ns need not indicate physical saturation. JPEG inversion and background subtraction also introduce error. The earlier closed-loop extraction test estimated 1–4% in totals and about two gray levels RMS. A27 is especially uncertain near the flat colour-map interval. Even at ≥240 there are only 73 experimental pixels at 80 ns. The 0 ns frame is faint.

### B. Linear time history and frame shape

Use the archived radiance after the 218 µm disk and detector crop, before gain, rounding or clipping. The two single S4r columns give its sum and maximum in equivalent digital numbers (DN) at the fixed gain. RΣ divides the full linear model sum or measured mask sum by its own value at 300 ns. RP does the same for the background-subtracted peak. On † rows the experimental terms are lower bounds under clipping, so their model/experiment ratios are upper bounds. Camera mask and linear full-array sums are slightly different even at 300 ns. The unrounded model sum there is 179,244 by construction.

Let q be the 300th-largest background-subtracted pixel within each frame. It is safely below the JPEG warning level in the experiment (maximum q = 202, maximum flagged count 139). It is taken from linear model frames. Rq is q/q(300). RC divides the sum of pixels ≥0.2q, capped individually at q, by that statistic at 300 ns. Aq25/50/75 count pixels ≥0.25/0.50/0.75q. H×W are bounding spans of the half-q pixels in µm. Relative thresholds, moments of these capped weights and ratios cancel an unknown constant gain. These measurements do not reconstruct lost intensities. Their experimental robustness assumes monotone clipping, stable exposure and negligible charge migration below the shoulder.

| ns | S₄ᵣ_linear | peak_DN | RΣ | RP | Rq | RC | Aq25 | Aq50 | Aq75 | H×W_½q |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 71674 | 99 | 0.16/0.40 | 0.26/0.70 | 0.28/0.83 | 0.18/0.43 | 1014/774 | 825/697 | 589/658 | 279×407/236×440 |
| 20 | 396313 | 493 | 0.83/2.21 | 1.15/3.47 | 1.31/4.09 | 0.95/2.36 | 1219/944 | 871/748 | 588/650 | 311×386/257×429 |
| 30 | 551288 | 655 | 1.00/3.08 | 1.29/4.62 | 1.44/5.44 | 1.05/3.27 | 1274/1032 | 875/776 | 543/634 | 322×386/268×429 |
| 50† | 758973 | 834 | 1.23/4.23 | 1.67/5.88 | 1.66/6.90 | 1.24/4.45 | 1370/1180 | 829/840 | 500/608 | 311×386/279×429 |
| 60† | 786139 | 827 | 1.31/4.39 | 1.67/5.83 | 1.70/6.82 | 1.30/4.59 | 1424/1250 | 846/892 | 483/610 | 322×397/300×429 |
| 70† | 752416 | 760 | 1.31/4.20 | 1.66/5.35 | 1.61/6.23 | 1.30/4.39 | 1531/1332 | 883/946 | 510/614 | 332×397/322×429 |
| 80† | 712125 | 695 | 1.26/3.97 | 1.66/4.90 | 1.46/5.67 | 1.25/4.14 | 1614/1380 | 922/1002 | 534/632 | 343×407/332×407 |
| 150† | 491246 | 436 | 1.29/2.74 | 1.65/3.07 | 1.60/3.38 | 1.26/2.81 | 1430/1554 | 892/1126 | 536/778 | 322×407/354×429 |
| 160† | 494975 | 432 | 1.35/2.76 | 1.67/3.05 | 1.66/3.32 | 1.31/2.82 | 1432/1604 | 883/1152 | 536/786 | 311×397/364×429 |
| 180 | 507658 | 430 | 1.28/2.83 | 1.49/3.03 | 1.46/3.25 | 1.27/2.89 | 1591/1688 | 987/1192 | 574/802 | 343×407/375×429 |
| 200 | 492371 | 408 | 1.40/2.75 | 1.59/2.87 | 1.58/3.03 | 1.35/2.79 | 1596/1758 | 928/1242 | 555/824 | 322×407/397×450 |
| 250 | 290130 | 234 | 1.26/1.62 | 1.26/1.65 | 1.28/1.66 | 1.29/1.63 | 1865/1946 | 1088/1322 | 638/804 | 375×418/407×450 |
| 260 | 260030 | 209 | 1.22/1.45 | 1.23/1.47 | 1.24/1.47 | 1.26/1.46 | 1909/1962 | 1091/1330 | 617/818 | 375×429/407×450 |
| 300 | 179244 | 142 | 1.00/1.00 | 1.00/1.00 | 1.00/1.00 | 1.00/1.00 | 2002/1974 | 1099/1328 | 613/828 | 386×429/407×450 |

- At 80 ns clipping hides 44.9% of the simulated linear sum. At 50 ns it hides 54.0%. Matching the 80 ns linear model solely by unobserved charge in 29 flagged experimental pixels would require an average **additional 16,767 DN** per flagged pixel, conditional on the 300 ns scale, the same mask and all other pixels being linear. This is a requirement, not an upper bound. The uncensored 20, 30, 180 and 200 ns discrepancies survive independently.
- **The plateau is too flat.** At 80 ns the 150th/300th pixel ratio is 1.017 in S4r versus 1.224 measured. Both experimental ranks are below 250. The true half-peak area in the experiment is at most about 569 pixels using the measured peak as a lower bound, versus 986 on the linear S4r frame. At 200 ns, with no flagged pixels, it is 697 versus 1,154. At 30 ns it is 786 versus 776. A large saturated region does not imply a comparably large emitting volume.
- **The area depends on the contour.** At 80 ns the model has fewer faint pixels at 27 and at 0.25q, more at 0.75q, and identical half-q width. Using ranks 200, 300 or 500 for the half-shoulder gives S4r/experiment areas 988/776, 1,002/922, 1,098/1,160. At 200 ns these are 1,208/825, 1,242/928, 1,308/1,117. The later area difference is more robust.
- **Height and thickness differ.** At 80 ns the capped-core centroids are 146 and 208 µm for S4r and experiment. The respective 0→80 rises are 51 and 106 µm, independent of any constant face shift. The corresponding capped σz are 92 and 104 µm. The entire-frame σz discrepancy is larger because of faint high light. The historical 60.4–76.05 face-row range alone would place the 80 ns measured full centroid at 154–321 µm. It is a sensitivity interval, not a confidence interval.

![Frame-normalized contours](shape.png)

### C. Common ceiling and fixed relative levels across time

Divide every frame by the series' q at 300 ns, giving x. Count x ≥ 0.5, 1, 1.5 and 1.8. For Rc, sum min(x,1.8) where x ≥ 0.2 and divide by the 300 ns result. Take capped moments with those same weights. This removes the gain and deliberately discards the unknown top in both series. For the experiment the cap is 214.2 DN above background, below the warning level. It distinguishes excess relative brightness from shape normalized separately in each frame.

| ns | Rc | A0.5 | A1 | A1.5 | A1.8 | z̄c | σzc | σxc |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.14/0.42 | 0/676 | 0/0 | 0/0 | 0/0 | 95/95 | 61/62 | 93/110 |
| 20 | 0.94/1.30 | 1013/1086 | 579/954 | 0/846 | 0/788 | 151/120 | 86/77 | 106/125 |
| 30 | 1.06/1.50 | 1095/1250 | 616/1114 | 244/992 | 0/932 | 166/131 | 90/83 | 107/133 |
| 50† | 1.28/1.84 | 1232/1518 | 670/1364 | 373/1236 | 227/1162 | 196/149 | 104/94 | 112/144 |
| 60† | 1.35/1.96 | 1302/1622 | 699/1456 | 391/1318 | 258/1236 | 212/156 | 112/97 | 113/148 |
| 70† | 1.36/2.03 | 1327/1688 | 668/1504 | 348/1346 | 220/1266 | 215/162 | 108/100 | 117/148 |
| 80† | 1.30/2.07 | 1294/1732 | 612/1518 | 283/1354 | 143/1266 | 209/167 | 106/102 | 119/148 |
| 150† | 1.32/2.06 | 1247/1788 | 689/1466 | 358/1210 | 174/1072 | 195/176 | 97/106 | 119/145 |
| 160† | 1.39/2.11 | 1276/1848 | 718/1494 | 392/1230 | 211/1078 | 205/180 | 108/108 | 120/147 |
| 180 | 1.33/2.21 | 1297/1972 | 665/1550 | 282/1264 | 50/1114 | 209/189 | 104/111 | 122/150 |
| 200 | 1.46/2.25 | 1340/2020 | 706/1552 | 341/1252 | 161/1098 | 231/197 | 116/114 | 126/150 |
| 250 | 1.31/1.69 | 1350/1790 | 596/1110 | 86/490 | 0/140 | 239/211 | 120/112 | 125/140 |
| 260 | 1.27/1.51 | 1327/1708 | 539/954 | 37/266 | 0/0 | 242/213 | 122/112 | 124/139 |
| 300 | 1.00/1.00 | 1099/1328 | 304/300 | 0/0 | 0/0 | 242/216 | 115/112 | 121/132 |

At 80 ns Rc is 2.07 versus 1.30, and A1.8 is 1,266 versus 143. A single gain or a correction only to the brightest experimental pixels cannot remove these differences. Even dropping 300 ns from the comparison, q80/q200 is 1.87 versus 0.93 and the uncensored sum ratio 30/200 is 1.12 versus 0.72. The apparent nearly constant early error in clipped L obscures a linear model maximum at 60 ns and a second, Cu I dominated plateau at 150–200 ns. There is no experimental frame between 80 and 150 ns.

## 2. Where the simulated light comes from

![Gated source decomposition](emission.png)

The following are **S4r full 10 ns gates**, not instantaneous temperature histograms. Each native snapshot is inverted from ρ, pressure and copper mass fraction with the archived equation of state. The analysis uses the camera's NIST + Kurucz list, dissolved-level cut, native chords and z overlaps, trace-linear interpolation, LTE source, strict Stark matching and the v3 wavelength grid. Near and far shell contributions are multiplied by the transmission of material in front of them, weighted by the fraction reaching the detector after blur, then integrated with the exact piecewise-linear gate weights. No plasma state was evolved. Summing the independently tallied self-absorbed rays reproduces each archived pre-blur gate to <8×10⁻¹⁵ in sum of absolute pixel differences divided by image sum. This checks the implementation against the archive, not the physics against nature.

SA is self-absorbed. Thin is the camera's line-centre-in-band, integrated optically thin convention. For SA, continuum is continuum alone and each line gets the incremental intensity of line plus continuum minus continuum alone, as in v3. This is an additive accounting convention, not a unique attribution of absorbed photons. SA/thin includes band-edge losses, profile quadrature and weak-line omission as well as absorption. It is not a monochromatic escape probability. No line overlap beyond the code's individual line plus continuum prescription was added.

Summed pixel radiances are in 10⁶ W m⁻² sr⁻¹ summed over pixels after blur and crop, before gain. Species entries are **SA / thin percentages**, with nitrogen, oxygen and argon lines combined as air. Continuum includes all ions. Detailed tables separate the species and ion stages.

| ns | SA | thin | SA/thin | Cu_I | Cu_II | Cu_III | air | continuum |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 30 | 101.18 | 152.24 | 0.665 | 3.6/4.2 | 26.6/36.2 | 13.8/13.9 | 8.8/7.2 | 47.2/38.5 |
| 50 | 139.3 | 225.16 | 0.619 | 4.9/5.7 | 36.2/47.9 | 13.8/12.2 | 9.4/6.9 | 35.8/27.3 |
| 60 | 144.29 | 245.53 | 0.588 | 7.3/8.7 | 41.6/54.2 | 12.5/9.6 | 8.5/5.8 | 30.0/21.7 |
| 70 | 138.1 | 236.38 | 0.584 | 12.4/16.6 | 46.2/55.1 | 11.2/8.0 | 5.9/3.8 | 24.3/16.5 |
| 80 | 130.7 | 219.05 | 0.597 | 22.0/25.9 | 47.9/54.5 | 8.4/6.1 | 4.1/2.7 | 17.7/10.9 |
| 150 | 90.16 | 135.1 | 0.667 | 88.4/91.0 | 7.3/6.1 | 0.0/0.0 | 0.0/0.0 | 4.3/2.9 |
| 160 | 90.85 | 140.43 | 0.647 | 92.3/94.5 | 4.1/3.2 | 0.0/0.0 | 0.0/0.0 | 3.6/2.3 |
| 180 | 93.18 | 151.94 | 0.613 | 96.1/97.4 | 1.3/0.9 | 0.0/0.0 | 0.0/0.0 | 2.6/1.6 |
| 200 | 90.37 | 153.92 | 0.587 | 97.4/98.4 | 0.6/0.4 | 0.0/0.0 | 0.0/0.0 | 2.1/1.2 |
| 300 | 32.9 | 63.3 | 0.52 | 99.2/99.6 | 0.0/0.0 | 0.0/0.0 | 0.0/0.0 | 0.8/0.4 |

SA-weighted medians of T, nₑ (m⁻³), copper mass fraction Y, height z and cylindrical radius r (µm) describe the **emitting cells**, not the blurred image. Last four columns are percentages. The machine-readable bins include thin and SA absolute contributions as well as shares.

| ns | T₅₀_kK | nₑ₅₀/10²⁴ | Y₅₀ | z₅₀ | r₅₀ | z<10 | z<50 | z≥100 | T≥15k |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 30 | 39.2 | 5.793 | 0.91 | 62 | 51 | 24.7 | 42.7 | 17.2 | 98.7 |
| 50 | 33.1 | 3.622 | 0.86 | 88 | 69 | 16.2 | 30.7 | 45.0 | 98.1 |
| 60 | 30.1 | 2.812 | 0.85 | 109 | 76 | 12.5 | 25.3 | 54.1 | 96.9 |
| 70 | 26.6 | 2.269 | 0.87 | 123 | 79 | 9.1 | 21.3 | 62.3 | 94.8 |
| 80 | 23.7 | 1.919 | 0.89 | 135 | 79 | 5.5 | 18.8 | 71.0 | 88.3 |
| 150 | 12.2 | 0.524 | 0.80 | 156 | 86 | 0.8 | 6.8 | 85.5 | 12.9 |
| 160 | 11.5 | 0.476 | 0.80 | 162 | 94 | 0.7 | 5.6 | 87.8 | 8.6 |
| 180 | 10.6 | 0.428 | 0.82 | 180 | 106 | 0.4 | 3.6 | 92.0 | 3.1 |
| 200 | 9.9 | 0.366 | 0.82 | 197 | 121 | 0.3 | 2.6 | 94.5 | 0.7 |
| 300 | 8.0 | 0.093 | 0.69 | 226 | 119 | 0.2 | 2.6 | 94.1 | 0.0 |

- At 30 ns the middle 80% of detected light spans 23–72 kK and 2.9×10²⁴–1.6×10²⁶ m⁻³. At 80 ns it spans 14–36 kK and 0.93–2.60×10²⁴ m⁻³, Y ≈ 0.49–1.00, z ≈ 20–180 µm and r ≈ 18–121 µm. At 200 ns it spans 8.4–12.0 kK and 1.15–7.65×10²³ m⁻³. These are model distributions. No measured T or nₑ is available here.
- The 80 ns ≥250 region itself receives 46.8% Cu II, 22.9% Cu I, 8.6% Cu III and 17.8% continuum before clipping. At 200 ns it receives 97.3% Cu I. At 200 ns the 521.820, 515.324 and 510.555 nm lines supply 43.9%, 39.5% and 14.1% of the whole frame. At 300 ns the same fractions are 47.3%, 36.4% and 15.6%. A uniform error in those line strengths would largely cancel in this interval if transfer stayed linear.
- Between 200 and 300 ns the detected part from ≥8,000 K drops from 84.7 to 17.4 million summed units. Below 8,000 K it rises from 5.7 to 15.5 million. The hotter part therefore accounts for about **117% of the net loss** within this partition. Gate-mean volume ≥8 kK falls from 21.31 to 6.36 million µm³ while volume ≥5 kK grows from 31.91 to 41.70. This locates the fading, without establishing an experimental temperature threshold or a unique cooling mechanism.
- The thin volume decomposition in the earlier outline does not have these detector weights. In particular the default line source in the earlier temperature script depends on the environment. This calculation explicitly selects the C0 list including Cu III.

### Cross-run evidence

S = full gate after blur, before gain in millions as above. A80 and A200 give ≥250 pixels with each run's own gain / the **unchanged it15 gain**. V/T gives volume ≥8 kK in million µm³ / detected median kK at the nearest saved gate midpoint (typically 0.5 ns early). These state comparisons are separate from the exact gate values.

| Run | S30 | S80 | S150 | S200 | S300 | Gain | A80 | A200 | V/T80 | V/T200 | V/T300 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| it15 | 93.03 | 113.01 | 92.46 | 77.93 | 49.27 | 0.003638 | 756/756 | 0/0 | 12.0/27.1 | 26.0/11.7 | 29.9/9.7 |
| C1 | 116.36 | 127.79 | 95.16 | 84.87 | 33.64 | 0.005328 | 1154/896 | 800/102 | 11.6/23.1 | 21.5/9.9 | 9.6/8.1 |
| S4r | 101.18 | 130.70 | 90.16 | 90.37 | 32.90 | 0.005448 | 1194/934 | 944/252 | 11.4/23.7 | 21.3/9.9 | 6.4/8.0 |
| S5r | 96.45 | 127.26 | 87.26 | 80.51 | 29.18 | 0.006142 | 1242/902 | 942/0 | 11.2/23.3 | 19.9/9.7 | 5.3/7.8 |

At 80 ns S4r/it15 before blur is 1.059. After the finite frame and disk it is 1.157, with 78.5% versus 71.9% retained. The gain ratio is 1.498. In a fixed order, starting at it15, changing the image at fixed gain contributes 178 of the extra 438 flagged pixels and changing gain contributes 260. At 200 ns the split is 252 and 692 of 944. This bookkeeping depends on the order because thresholding is nonlinear. It does not explain the 756 pixels already present in it15 at 80 ns. The absolute gain of the experiment is unknown.

C1 versus it15 holds the prescribed source fixed and changes gas conduction and compiler. Its 80 ns pre-blur sum rises only 5.2%, but its 300 ns post-blur sum falls 31.7%. At 200 ns C1 is cooler in the light-weighted median and has less hot volume, yet supplies more detected light. In the step-coupled S3r/S4r/S5r series the 80 ns post-blur sums are 131.0/130.7/127.3 million and the 300 ns sums 38.6/32.9/29.2 million. The fine pair fails the wall-pressure test (0.1269 against 0.10). These are individual runs, not a convergence claim.

## 3. Discriminating checks

### Time, reference and optical response

Gate entries use exact integrals except the two explicitly instantaneous checks. R is linear signal divided by that case's 300 ns value. z80 is linear image centroid in µm. Nominal is [t+28,t+38] on the solver clock. Center and late move the gate 5 ns earlier or later. Short halves the width at fixed midpoint. Zero drops the offset and uses [t,t+10]. Instant and zero_instant use nearest midpoint snapshots.

| Gate | R30 | R80 | R150 | R200 | A250@30 | A250@80 | A250@150 | A250@200 | z80 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| center | 2.55 | 3.92 | 2.61 | 2.68 | 804 | 1176 | 920 | 918 | 146 |
| instant | 3.04 | 3.98 | 2.73 | 2.74 | 880 | 1194 | 960 | 944 | 149 |
| late | 3.58 | 3.95 | 2.88 | 2.79 | 954 | 1202 | 1004 | 964 | 152 |
| nominal | 3.08 | 3.97 | 2.74 | 2.75 | 880 | 1194 | 962 | 944 | 149 |
| short | 3.09 | 3.98 | 2.74 | 2.75 | 884 | 1194 | 964 | 944 | 149 |
| zero | 0.42 | 3.36 | 2.11 | 2.18 | 0 | 996 | 720 | 682 | 129 |
| zero_instant | 0.45 | 3.38 | 2.11 | 2.18 | 0 | 996 | 720 | 684 | 129 |

The offset was set from earlier shock tracks, with about ±5 ns fitting uncertainty plus ignition uncertainty. It was not measured independently. A large shift trades an onset error against later discrepancies. The small shift barely changes the 80 ns count. Rounding to the nearest snapshot has little effect on these baseline checks, but probes below are explicitly instantaneous.

| One change to S4r | ≥250 at 80 / 200 ns | What else changes |
|---|---:|---|
| Published gain and disk | 1194 / 944 | 80 ns linear peak 695 DN, σx/σz 127/95 µm |
| Half gain | 652 / 0 | All linear ratios and relative contours invariant |
| 200 ns reference | 678 / 0 | 80 ns linear peak 353 DN, predicted 300 ns total about 91 thousand against 179 thousand |
| 250 ns reference | 1044 / 586 | 80 ns linear peak 543 DN |
| 310 ns reference | 1298 / 1140 | 80 ns linear peak 840 DN |
| Defocus 250 µm | 752 / 732 | 80 ns peak 2,372 DN, σx/σz 81/67 µm |
| Zero defocus | 432 / 524 | 80 ns peak 32,302 DN, σx/σz 58/61 µm |
| Gaussian of equal uncut per-axis variance, σ = 109 µm | 1012 / 784 | 80 ns peak/q rises from 1.02 to 1.40, A½q falls from 1,002 to 770, linear sum rises 3% |
| Redirect 10% into a Gaussian halo of σ = 10 pixels | 1190 / 918 | 80 ns linear σz increases by 3 µm |
| Fully redistribute overflow along each column | 1630 / 1046 | Extreme conserved spill gives 80 ns σz about 252 µm |

The three defocus distances and three filter bands are registered scenarios. The rest are diagnostic stress tests or one-sided removal bounds, not estimates of instrument parameters. Gains are recomputed once per optical series at 300 ns unless the change explicitly concerns gain. The column test distributes excess uniformly among unsaturated sites within the column, an intentionally extensive spill. Real blooming, anti-bloom drains or tone processing need not follow it. The high-defocus scenario was selected using the first three experimental frames. These frames are not independent validation of that blur.

### Source and transfer sensitivities

Each row changes one image calculation at fixed saved fields. F is detected linear sum relative to baseline at the **same** time. R divides the variant by its own 300 ns sum. A250 uses the same 300 ns rule. A½q is shape only. Instantaneous results at the nearest saved midpoints are compared to the corresponding instantaneous baseline b.

| Probe | F30 | F80 | F150 | F200 | F300 | R30 | R80 | R150 | R200 | A250@80/200 | A½q@80 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| b | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 3.04 | 3.98 | 2.73 | 2.74 | 1194/944 | 1002 |
| thin | 1.50 | 1.67 | 1.50 | 1.70 | 1.92 | 2.37 | 3.46 | 2.12 | 2.43 | 1082/808 | 940 |
| opacity2 | 0.86 | 0.84 | 0.89 | 0.83 | 0.78 | 3.35 | 4.29 | 3.13 | 2.92 | 1240/1014 | 996 |
| T90 | 0.86 | 0.84 | 0.87 | 0.67 | 0.49 | 5.40 | 6.90 | 4.89 | 3.77 | 1440/1248 | 994 |
| ne50 | 0.67 | 0.89 | 0.93 | 0.87 | 0.82 | 2.49 | 4.34 | 3.08 | 2.90 | 1238/1008 | 982 |
| a | 0.30 | 0.29 | 0.49 | 0.53 | 0.52 | 1.76 | 2.26 | 2.60 | 2.81 | 750/978 | 922 |
| c | 1.55 | 1.45 | 0.71 | 0.58 | 0.53 | 8.85 | 10.83 | 3.64 | 3.01 | 1638/1060 | 1046 |
| nist | 0.77 | 0.75 | 0.98 | 1.00 | 1.00 | 2.35 | 2.97 | 2.67 | 2.74 | 978/940 | 936 |
| doppler | 0.98 | 0.82 | 0.17 | 0.06 | 0.06 | 46.82 | 51.55 | 7.31 | 2.63 | 1946/882 | 1090 |
| noAir | 0.91 | 0.96 | 1.00 | 1.00 | 1.00 | 2.78 | 3.82 | 2.73 | 2.74 | 1168/944 | 988 |
| noCont | 0.52 | 0.82 | 0.96 | 0.98 | 0.99 | 1.61 | 3.30 | 2.63 | 2.71 | 1090/926 | 1000 |
| noCuII | 0.74 | 0.52 | 0.93 | 0.99 | 1.00 | 2.24 | 2.08 | 2.53 | 2.73 | 684/934 | 864 |
| noCuIII | 0.86 | 0.91 | 1.00 | 1.00 | 1.00 | 2.62 | 3.64 | 2.73 | 2.74 | 1134/944 | 974 |
| screen10 | 0.75 | 0.94 | 0.99 | 1.00 | 1.00 | 2.28 | 3.76 | 2.71 | 2.74 | 1186/942 | 1048 |
| screen50 | 0.55 | 0.81 | 0.93 | 0.97 | 0.97 | 1.72 | 3.30 | 2.60 | 2.75 | 1138/950 | 1120 |

- **opacity2** doubles all extinction at fixed emissivity (source function halved). It is a deliberately non-equilibrium absorption stress test. **T90** reduces the lookup temperature 10% at fixed density and Y, recomputing LTE populations and widths without rebalancing pressure or energy. **ne50** halves electron density and ion density only in the continuum product and halves the Stark widths while keeping line populations fixed. It isolates the explicit density dependence and is not a charge-balanced ionisation solution.
- **a, b, c** are 510–520, 498–522 and 480–520 nm top hats. **nist** changes the line list only, retaining the same population tables. **doppler** removes the three configured Stark widths. Its huge normalized effect is driven by collapse of the 300 ns reference. It is an extreme bound on the importance of line profiles, not a plausible uncertainty interval.
- **noAir, noCont, noCuII, noCuIII** remove additive contributions. In particular noCont still contains the continuum's effect on line transfer. **screen10/50** completely suppress the first one/five detector rows before blur (10.72/53.6 µm). Native-cell height shares above are more exact depth cuts. The screens are generous overestimates of a narrow opaque rim. No combinations were optimized.

### Candidate-by-candidate assessment

| Candidate | Expected magnitude, timing and spatial signature | Status from this archive |
|---|---|---|
| Too high a gas temperature | Extra hot continuum and high stages during the pulse can raise peaks and central area. Moving through the neutral-line maximum shifts the shoulder in time and can reverse the response. | **Open.** T90 lowers raw 80 ns by 16% but 300 ns by 51%, increasing R80. The cooler C1 outshines it15 at 80 and 200 ns. A uniformly too-hot gas is not established. |
| Excess ionisation or electron density | Stronger continuum in the dense low layer, altered ion/neutral balance and broader opaque Cu I lines. Effects should change as nₑ falls. | **Open.** ne50 cuts raw 30/80 ns by 33/11%, yet R80 increases. Even removal of the entire incremental Cu II component leaves 684 flagged pixels at 80 ns and 934 at 200 ns. The explicit density terms alone are insufficient. |
| Wrong emitting volume, distribution or residence time | At fixed emissivity an optically thin volume error multiplies total. A larger projected source should also widen contours, while line-of-sight depth alone need not. | **Supported as a projected shape and temporal error.** At 30 ns half-q area is smaller and at 200 ns 34% larger. The reference loses hot material quickly. Physical volume versus emissivity, edge geometry and depth remain degenerate. |
| Missing opacity | Preferentially dims long bright paths and can flatten, hollow or shift a core. A gray screen constant in time cancels in ratios. | **Simple global error disfavoured.** SA already removes about 40% at 80 and 48% at 300 ns relative to thin. Doubling extinction moves R80 upward and changes A½q by <1%. A selective cold foreground, velocity gradients and line overlap remain open. |
| Model line list, broadening and continuum | Missing or excess Cu II/III and continuum affect the pulse. Cu I escape and the 522 nm edge control later contrast. | **Strong sensitivity, no identified data error.** NIST alone cuts raw 80 ns 25% and barely changes 200 ns. No continuum still leaves 1,090 at 80 ns. The earlier T075 parent-ion correction changed normalized light by ≤1%. Width uncertainty matters strongly for the denominator. |
| Local thermal equilibrium | A lag during heating or recombination can redistribute light between continuum, ions and neutrals and shift it from the wall or delay Cu I. The sign depends on rates and which levels depart. | **Open.** A previous T045 capped-ionisation bracket moved L/L300 by ≤13% and σz by ≤2 µm. It did not solve level kinetics for S4r. Current LTE line shares give discriminatory times, not independent populations. |
| Laser absorption in gas | Too much deposited energy should also drive a stronger shock. Excessive localization preferentially brightens the low layer during the pulse, followed by advected emission. | **Localization shown, error open.** Weighting archived qlas cell-volume fractions by increments of absorbed energy through 150 solver ns gives ≈94.9% below 10 µm, 98.6% below 50 µm and 98.6% at Y≥0.9. By label 80 midpoint 180.3 of 181.7 µJ is absorbed, but only 5.5% of light originates below 10 µm. Strong detached air heating was incompatible with earlier shock tests. Small redistribution remains possible. |
| Energy surplus at interface | Can raise vapor enthalpy or mass near the wall during ablation, altering shielding, subsequent core size, ion balance and shock. A proportional light response is not guaranteed. | **Defect established, optical effect unresolved.** S4r adds 10.2 µJ from phase explosion plus 1.0 µJ from evaporation on a common reference, about 6.2% of gas absorption. Across S3r→S5r the first surplus rises 9.5→11.2 µJ as raw 80 ns light falls slightly. The conserving trial failed step qualification. Subtracting energy from an archived temperature would not be a controlled test. |
| Prescribed droplets | Evaporation cools locally, occultation removes basal light and moves the centroid up, scattering can spread light. Effects follow launch and growth. | **Excluded as a direct cause before launch**, solver 84.7 ns or label 56.7 ns at gate start, with partial overlap at 50 ns. At 80 ns midpoint the front is 9.6 µm, evaporated mass 2.29 pg. Even a full-width first-row screen removes 5.8% and lifts the centroid 3.7 µm. Total 800 ns latent cost ≈0.033 µJ. S4/S4r differ by <1% in post-blur sums at 80 and 200 ns. Real size distribution and optical effects remain open. |
| Gain reference | Uniformly scales all linear pixels. A dim reference produces high counts across early frames with a nonlinear expansion of thresholded area. | **Supported amplifier, excluded alone.** The common-gain split and Rq, Rc, q80/q200 show both effects. The camera rule alone gives no absolute radiometry. |
| Gate and 28 ns offset | Moves a steep leading edge, clips or smooths brief maxima, and shifts centroid by plume motion during the shift. | **Onset sensitive, insufficient across the window.** ±5 ns moves the 80 ns centroid about 3 µm, and even zero offset leaves 996 flagged pixels. Offset uncertainty also affects early shock interpretation. |
| Saturation, transfer curve and blooming | Clipping flattens and hides peaks and sums. Conservative blooming can grow a high-code column and vertical extent. Charge loss or nonlinear mapping can instead attenuate peaks. | **Clipping shown, insufficient alone.** The common sub-ceiling comparison and unflagged frames persist. Simple spill increases flagged area. Unknown response, compression, varying exposure and charge drainage cannot be recovered from the JPEG. |
| Blur, edge and face position | Spreads photons, reduces peak, increases widths and can increase saturated area if many codes are above full scale. The edge preferentially loses early low light. | **Supported shape sensitivity, insufficient tested alone.** The equal-variance Gaussian changes flatness substantially. The disk-radius tests cannot simultaneously eliminate the excess. Face shift changes absolute z, not rise or thickness. Historical edge brackets can account for much of σz. |
| Actual filter throughput | Reweights hot ionic lines versus the three neutral lines. A selective band can change early light without much effect on the later same-species ratio. | **Important and open.** R80 ranges 2.26–10.83 over the three declared bands, R200 only 2.74–3.01. None removes both discrepancies. Actual transmission, detector response and angle dependence are unavailable. |
| Scattered light, reflections and faint background | An additive halo tends to raise measured total and height, while redistribution can lower peaks and broaden wings. Optical ghosts may lie beyond the shock plus the nominal blur. | **High faint signal seen, origin open.** At 80 ns 6.1% of measured masked signal lies above the S4r end-of-gate shock plus 218 µm and one pixel, using row 68. Omitting it reduces σz from 148 to 112 µm and centroid from 235 to 210 µm. At 30 ns it is 7.3%. This is a conditional diagnostic, not a correction. A 10% diffuse halo barely moves A250. The earlier fixed-position ghost test was inconclusive. |

The shock is a partial constraint, not an independent calorimeter. At label 80 ns the S4r **gate start** radius is about 251 µm versus roughly 232 µm on the interpolated measured track. There is no evidence here for an order-of-magnitude excess in deposited energy. Gas cooling uses escaping radiation without reabsorption while camera transfer includes self-absorption. Varying imaging opacity does not test feedback on the gas.

## 4. Two discriminating tests, neither run

1. **Simultaneous calibrated, attenuated side images and spatially resolved spectra** at 30, 80, 150, 200 and 300 ns, with two known attenuations, trigger trace, dark/edge and point-source controls and measured filter × detector throughput. Record absolute radiance, continuum slope, Cu I/II and air ratios, line widths and reversal, axial and lateral profiles, and the shock on the same clock. **Cost estimate** 0 simulation core-hours, 2–8 CPU core-hours to reduce a small series and integrate measured spectra through the response, excluding instrument access and acquisition. If attenuation-normalized frames disagree, investigate saturation or gain. If the timing trace or measured optical convolution removes the discrepancy, it identifies a comparison effect. A halo in the reference target or a tail correlated with droplets would separate ghosts from plasma. Agreement of spectra but disagreement in projected extent points to volume or optics. Excess calculated ionic ratios, continuum slope or electron broadening suggests a state error. Incompatible excitation and ionisation temperatures or delayed neutral emission suggest kinetics. Self-reversal or inconsistent branching ratios suggest opacity. Disagreement confined to particular transitions or removed by a measured passband points to line or filter data. These signatures are not individually unique.
2. **A matched energy-conserving interface comparison through the end of the 300 ns gate**, only after the revised interface passes its existing short step test. Hold the laser, gas closure, droplets, mesh and camera fixed. Compare against archived S4r and S5r at their own intervals, record absorbed power versus height, mass, shock and detected contributions before normalization. **Cost estimate** roughly 80–100 core-hours per 800 ns member at the archived throughput (16 ranks × about 5 hours, plus target service and imaging). Budget 160–200 core-hours for two new members as a conservative full-run allowance, excluding development or repeated failed qualification. A 338 ns stop may save less than linear time scaling because the pulse is expensive. If the surplus matters, a repeatable change should appear first in source enthalpy and near-face emission, then in the Cu I window and hot volume. If it acts through shielding the deposition profile and shock should move with it. If the gas absorption geometry, LTE, spectral data, droplets or instrument dominate independently, removing the surplus should leave their characteristic residuals. Similar fractional movement at 80 and 300 ns with unchanged normalized shape would argue against a dominant interface explanation.

## Evidence and reproduction

Read-only checkout `D:\Codex\2026-11-11\wo\outputs\Claude`, ws HEAD `848a2b1aca0061b50b185486fb873cd1308b378e` at inspection. S4r run manifest identifies solver build `83b49f23`. The old member scorer flags a connection close. The separate S4r close check records 16 ranks complete, return code zero, final acknowledged and 800 ns reached. Only archived fields and camera products were used.

- Camera and experimental inputs under the checkout are `configs/imaging/v3_kz_C0.yaml`, `data/params/registry.yaml`, `src/lipsim/image/{run,forward,camera}.py`, `src/lipsim/pipeline/metrics.py`, `data/exp/frames/high/tNNNNns.png`, `data/exp/metrics_high.csv` and `data/exp/curves/fig3d_shock.csv`. The actual arrays are 81×84. The older size note in DATA_NOTES is stale.
- `scripts/paper_runs.py` resolves the paired products. `paths.csv` gives absolute paths for all 16. S0 has no paired images there. S3 lacks a valid paired metrics file and has an invalid-time-axis archive. As a separate check, all 14 current S3 frames match the corrected files in `D:\sim_runs\SYNC_1223\S3_TDM51\gates_28ns` exactly. `check_s3.py` computes `S3_corrected.csv` without the quarantined metrics. At 80 ns it gives 1,114 flagged pixels and Rq = 4.80. This additional unpaired series is outside the 16-run summary. it15 uses `results/T101/C0` for frames and metrics and `results/T078/pe2_thin_G0wr_v1x9_r3/it15` for budgets. Other series use `results/SYNC_1223/<member>`.
- Raw folders are `D:\sim_runs\SYNC_1223\S4r_retry2_TDM51\run`, `D:\sim_runs\SYNC_1223\C1\run_16x1`, `D:\sim_runs\SYNC_1223\S5r_TDM51_0020\run` and `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15`. Read `grid.out`, `dbl.out`, `data.NNNN.dbl`, S4r `droplets.csv` and the archived timing logs. Optical tables are in `D:\sim_runs\tables\v1d_kz`.
- Prior constraints come from `docs/analysis_1128_early_plume.md`, `PRIOR_DIAGNOSIS.md`, `review_1209.md`, `PAPER_OUTLINE_1225.md` §3, `STATE.md`, `DECISIONS.md` (especially Nov 30, Dec 3–5, Dec 7–10 and Dec 23–25), `DATA_NOTES.md`, `SI_METHODS.md`, `SI_LEDGER.md`, `results/SYNC_1223/S4r_S5r_pair.json` and `results/SYNC_1223/S4r/close_check.json`. Older bracket results are identified above and were not rerun.
- All new work is in `D:\sim_runs\DIAG_1226\D`. See `reproduce.ps1` for the serial recipe and exact input indices. The numerical scripts are `common.py`, `frames.py`, `spectra.py`, `rays.cpp`, `compare.py`, `bounds.py`, `gates.py`, `extras.py`, `figures.py` and `tables.py`. Figures are `observables.png`, `shape.png` and `emission.png`.
- `frames.csv` reports all 14 labels for each paired series and the experiment. `common_levels.csv` contains fixed normalized thresholds, spans and capped moments. `bounds.csv` contains rank, face, horizon, mask and droplet checks. `components.csv`, `bins.csv`, `regions.csv`, `lines.csv`, `volumes.csv` and `closure.csv` give the gated detector accounting. `crossrun.csv` contains nearest-midpoint comparisons. `ledger.csv` uses µJ and ng. `laser.csv` stores relative deposition profiles, with relQ in arbitrary volume-weighted units. `camera_variations.csv`, `gaussian.csv`, `spectral_variations.csv`, `timing.csv` and `zero.csv` contain individual probes. “Raw” in the frame table is before blur. “Linear” is after blur and crop. Rounding in the displayed tables does not change the archived numbers.

## Proposed limitations wording

With one gain fixed at 300 ns, the model overpredicts early high-intensity area and the early-to-reference signal even in frames without visible clipping, while the discrepancy in projected size depends on the intensity contour. The computed emission changes from a mixture of continuum and ionic lines to predominantly neutral copper, and rapid loss of hot emitting gas amplifies the discrepancy relative to 300 ns. The published images do not establish absolute radiance or uniquely distinguish errors in plasma evolution, interface energy conservation, spectral transfer and camera response.
