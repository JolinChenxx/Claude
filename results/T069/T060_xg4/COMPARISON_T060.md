# T060 primary rim +28 ns: v2r vs v3r

All 29 v3r frames are finite and the gain reference is 300 ns. Unblurred band b: 212 pixels in 15 frames exceed 1 + 1e-9; 0 pixels in 0 frames exceed 1.01. Maximum SA/thin = 1.001624609495. Of 197,316 samples, 446 joint zeros satisfy the inequality and have no defined ratio. No positive-over-zero samples; no radiance floor. Pass per quadrature ruling 7aa52cdb.

## Eight primary b_sa_high frames

Values are v2r / v3r. Widths are square roots of the archived second moments; widths and centroid height in micrometres. L is the camera-image sum.

| Frame (ns) | sigma_x | sigma_z | zc | L |
|---:|---:|---:|---:|---:|
| 80 | 143.802 / 142.509 | 94.181 / 93.866 | 147.415 / 147.513 | 321682 / 318420 |
| 150 | 138.460 / 138.181 | 104.570 / 103.709 | 166.311 / 164.424 | 266902 / 261976 |
| 160 | 138.901 / 138.484 | 107.400 / 106.448 | 171.497 / 169.356 | 264496 / 257692 |
| 180 | 141.163 / 141.119 | 111.236 / 110.275 | 177.845 / 175.771 | 239484 / 238934 |
| 200 | 140.890 / 140.654 | 113.691 / 112.858 | 181.632 / 179.921 | 227850 / 227234 |
| 250 | 140.286 / 140.088 | 120.539 / 119.819 | 199.499 / 197.686 | 206944 / 205486 |
| 260 | 140.248 / 140.199 | 122.663 / 121.866 | 204.103 / 201.917 | 202236 / 201344 |
| 300 | 140.075 / 140.028 | 127.715 / 126.822 | 216.695 / 214.421 | 178728 / 178724 |

## Late-time metrics

| Metric | v2r | v3r |
|---|---:|---:|
| L730/L300 (camera L) | 0.160333 | 0.167745 |
| Decay time, 300-630 ns (ns; pipeline P1, L_radiance) | 249.702068 | 252.611313 |
| Radiance L730/L300 (reference) | 0.176475 | 0.183220 |
| Camera-L decay time, same window (ns; reference) | 242.197414 | 245.341246 |

Decay time is -1/slope from least squares of log signal against time over the inclusive interval.

## Early band-b radiance

Spatial sum of unblurred SA divided by spatial sum of unblurred thin, before gain.

| Frame (ns) | v2r | v3r |
|---:|---:|---:|
| 20 | 1.255177 | 0.863955 |
| 30 | 1.353611 | 0.876926 |
| 50 | 1.620922 | 0.878400 |

## Peak lift

All heights in micrometres. Each model pair is v2r / v3r.

| Frame (ns) | Experimental min / max | SA | Thin |
|---:|---:|---:|---:|
| 150 | 124.9 / 211.7 | 123.3 / 123.3 | 123.3 / 123.3 |
| 160 | 128.5 / 219.1 | 123.3 / 112.6 | 112.6 / 112.6 |
| 180 | 143.4 / 237.6 | 101.8 / 112.6 | 101.8 / 101.8 |
| 200 | 147.0 / 245.2 | 112.6 / 112.6 | 112.6 / 101.8 |
| 250 | 177.2 / 281.3 | 112.6 / 112.6 | 112.6 / 112.6 |
| 260 | 176.3 / 280.0 | 101.8 / 101.8 | 101.8 / 101.8 |
| 300 | 179.6 / 295.0 | 251.9 / 241.2 | 251.9 / 251.9 |
| 310 | 191.0 / 316.9 | 251.9 / 251.9 | 262.6 / 262.6 |
| 330 | 186.9 / 319.0 | 251.9 / 251.9 | 262.6 / 262.6 |
| 350 | 187.1 / 306.8 | 241.2 / 241.2 | 251.9 / 251.9 |
| 360 | 186.0 / 304.6 | 241.2 / 241.2 | 251.9 / 251.9 |
| 400 | 174.9 / 293.6 | 251.9 / 251.9 | 262.6 / 262.6 |
| 420 | 188.1 / 315.7 | 262.6 / 251.9 | 273.4 / 273.4 |
| 450 | 197.0 / 326.4 | 251.9 / 251.9 | 251.9 / 251.9 |
| 500 | 169.8 / 325.9 | 262.6 / 262.6 | 262.6 / 262.6 |
| 510 | 179.4 / 298.8 | 262.6 / 262.6 | 273.4 / 273.4 |
| 530 | 179.6 / 315.1 | 273.4 / 273.4 | 273.4 / 273.4 |
| 580 | 163.4 / 274.2 | 294.8 / 294.8 | 294.8 / 294.8 |
| 610 | 171.5 / 344.2 | 305.5 / 305.5 | 305.5 / 305.5 |
| 630 | 193.8 / 309.6 | 316.2 / 316.2 | 316.2 / 316.2 |

Sources: `step5-sources.json` records archive paths and SHA-256 of inputs used here. `band_b_acceptance.json` records all 26 v3r output hashes and original strict counts by frame.
