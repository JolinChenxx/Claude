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
