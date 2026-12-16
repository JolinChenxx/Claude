# bvrop8c batch (WSL, OMP 8 per run): results fetched to the cloud

## F_L12_rg2: F drive, 0.125 um, rho_gas x2. Finished 800 ns, exit 0, 1 u.x/p warning
Rendered on bvrop8c with `spatter_render.py --tag F_L12_rg2`; figures and crown.log are in figs/F_L12_rg2/.

| run | rise 130-440 (m/s) | RMSE 90-640 (um) | plateau slope (m/s) | plateau residual (um) |
|---|---|---|---|---|
| F 0.125 base (cloud) | 396.0 | 36.1 | 366.8 | +51.1 |
| F 0.125 rho_gas x2 | 400.9 | 35.8 | 360.7 | +50.9 |

- **H_any (exp ns 132/172/272/472/772):** base 35.4/60.1/102.4/178.3/284.8; x2 35.8/59.9/99.4/178.4/282.8.
- **End state:** M_above 10.50 against 10.52 ng; M_det 9.05 against 9.41 ng; crater 11.31 against 11.06 um.
- **Reading:** the spatter-top observables are insensitive to doubling the gas density (< 3%). Only the connected-crown height H_conn breaks up earlier (8.9 against 43.8 um at 172 ns).

## Speed at 23:07 (+08:00)
- **Fpool_L13:** about 9 ns/h. It will not reach 800 ns by 12-16 14:00; it covers the early window (130-300 ns) only.
- **F_L12_rg05:** about 20 ns/h, with 9 Poisson warnings (res within 1.2-2.6x tol, not growing). This is a sensitivity run only.

## F_L12_HA4 and Fpool_L12: both finished 800 ns, exit 0 (HA4 has 1 warning, Fpool 0)
These are the PREREG addendum 3 members.

| run | rise 130-440 (m/s) | RMSE 90-640 (um) | plateau slope (m/s) | plateau residual (um) |
|---|---|---|---|---|
| F base (H_A 2 um, X-pool) | 396.0 | 36.1 | 366.8 | +51.1 |
| F H_A 4 um | 466.4 | 61.2 | 333.5 | +76.4 |
| F-pool (F pressure on F melt history) | 386.3 | 31.7 | 405.7 | +47.0 |
| X 0.125 ws (reference) | 90.7 | 53.5 | 91.5 | -100.9 |

H_any at exp 132/172/272/472/772 ns:

| run | 132 | 172 | 272 | 472 | 772 | M_above (ng) | M_det (ng) | crater (um) | drops |
|---|---|---|---|---|---|---|---|---|---|
| base | 35.4 | 60.1 | 102.4 | 178.3 | 284.8 | 10.52 | 9.41 | 11.06 | 53 |
| HA4 | 42.3 | 77.3 | 139.1 | 206.2 | 301.6 | 10.42 | 10.44 | 10.94 | 63 |
| F-pool | 32.6 | 54.8 | 93.1 | 171.1 | 291.7 | 10.07 | 9.39 | 8.19 | 56 |

**Reading**
- **F-pool:** using the F-consistent melt history gives a shallower crater (8.2 against 11.1 um), but the spatter-top metrics change by less than 12%. The X-pool shortcut in the F scenario is therefore not what drives the F result.
- **H_A, the pressure application depth:** this is a sensitive declared choice. Going from 2 to 4 um raises the rise speed by 18% and worsens the RMSE from 36 to 61 um. H_A stays at the registered 2 um; no tuning. HA1 is still running, at 743 ns.
- **Gas density (rho_gas x2, above):** insensitive.

## Main workstation L13 (Codex 00:20 +08:00)
- Both runs are at solver 149 ns, about 16 ns/h.
- X_L13 has 4 u.x warnings, one of them with res 1.17 against tol 1e-3. Watch it.

## F_L12_HA1: finished 800 ns, exit 0, 2 warnings
- **Metrics:** rise 564.2 m/s, RMSE 78.1 um, plateau slope 394.8 m/s, residual +116.6 um.
- **H_any at exp 132/172/272/472/772 ns:** 49.6, 79.3, 143.7, 240.6, 361.4 um.
- **End state:** M_above 10.31 ng, M_det 9.55 ng, crater 11.06 um, 69 drops.
- **H_A sensitivity is non-monotonic** (1/2/4 um: rise 564/396/466 m/s). H_any is set by the on-axis jet. M_above and the crater are robust.

## Early-window grid check, L11/L12/L13 at the latest L13 row (04:44 +08:00)
Values are H_any (um) / M_above (ng).

| case | solver ns | 0.25 um | 0.125 um | 0.0625 um |
|---|---|---|---|---|
| X | 174 | 15.9 / 6.82 | 18.3 / 6.92 | 19.2 / 7.01 |
| F | 165 | 32.6 / 6.27 | 38.8 / 6.50 | 40.3 / 6.53 |
| F-pool | 158 | - | 31.3 / 6.60 | 33.4 / 6.66 |

## X_L12_HA4 (bvrop8c) and X_L12_rg2 (main WSL): finished 800 ns, exit 0
| run | rise | RMSE | plateau slope | residual | M_above |
|---|---|---|---|---|---|
| X_L12_HA4 | 109.5 | 54.6 | 122.0 | -100.2 | 10.12 |
| X_L12_rg2 | 84.7 | 55.3 | 104.1 | -105.7 | 10.05 |

The production X_L12 (Windows) is 90.7 / 53.5 / 91.5 / -100.9 / 9.53. The M_above offset matches the known Windows vs Linux difference (cloud Linux X 0.125 preview: 10.05).

## F_L12_lx: finished 800 ns, exit 0, 6 warnings. Full cross-platform replicate of the F production run
| run | rise | RMSE | plateau slope | residual | end H_any | M_above | M_det | crater |
|---|---|---|---|---|---|---|---|---|
| F 0.125 cloud Linux (production) | 396.0 | 36.1 | 366.8 | +51.1 | 284.8 | 10.516 | 9.41 | 11.06 |
| F 0.125 bvrop8c WSL | 404.3 | 37.3 | 373.0 | +53.8 | 288.7 | 10.534 | 9.02 | 11.19 |

All PREREG metrics agree within 2.1% (rise), 3.3% (RMSE), 1.7% (plateau slope) and 2.7 um (residual). This was not in the 14:00 deliverable; it goes into the next report.

## X_L12_lx and X_L12_HA1: both finished 800 ns, exit 0, 0 warnings
| run | rise | RMSE | plateau slope | residual | end H_any | M_above | M_det | crater |
|---|---|---|---|---|---|---|---|---|
| X 0.125 Windows (production) | 90.7 | 53.5 | 91.5 | -100.9 | 81.8 | 9.532 | 9.04 | 10.688 |
| X 0.125 bvrop8c WSL (replicate) | 85.8 | 54.4 | 119.4 | -101.1 | 83.8 | 10.098 | 8.57 | 10.688 |
| X H_A 1 um | 165.8 | 36.7 | 88.5 | -74.5 | 99.9 | 9.783 | 9.17 | 10.688 |

**X replicate.**
- Rise, RMSE and residual agree within about 5%. The X plateau slope differs by 30%; it is threshold-flicker dominated, as the deliverable notes.
- M_above: the Linux runs agree with each other (cloud preview 10.05, bvrop8c 10.10, H_A4 10.12, rg2 10.05). The Windows production run, at 9.53, is the outlier: a platform effect of about 6% on X M_above.
- **Next deliverable revision:** state the X M_above range as platform-dependent, 9.5 (Windows) against 10.1 (Linux).

**X H_A sensitivity** (1/2/4 um, rise 166/91/110 m/s) is non-monotonic as in F. No tuning: H_A stays at 2 um.
