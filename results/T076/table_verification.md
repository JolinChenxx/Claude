# T076 Self-Absorbed Radiative-Transport Table Verification

- **Base table:** `D:\sim_runs\tables\v1d_kz` (`opt.bin` SHA256 `b132526adad5cbe9`)

- **Code commit:** `0a548912`

- **Grid shape:** `(81, 160, 14)` (`181440` nodes)

- **Build wall time:** `549.8 s` (`48` workers)

- **Global checks:** all finite = `True`, all strictly `> 0` = `True`, max `(nec_esc - nec_thin)/nec_thin` before float clamp = `6.70e-16`, max monotonicity diff = `0.00e+00`, `R->0` recovery max err = `3.15e-16`


## Per-Radius Binary & Off-Node Verification

| Table Dir | R_p (碌m) | min(nec_trap) | max(nec_trap) | median(nec_trap/nec_thin) | off-node max rel diff | opt.bin SHA256 |
|---|---:|---:|---:|---:|---:|---|
| `v1e_kz_R25` | 25 | 1.667e-111 | 5.405e+20 | 0.5088 | 0.007 | `774db56626e8465e` |
| `v1e_kz_R50` | 50 | 1.667e-111 | 5.405e+20 | 0.4170 | 0.008 | `33ba4148768b166f` |
| `v1e_kz_R100` | 100 | 1.667e-111 | 5.405e+20 | 0.3313 | 0.010 | `79b77437d4244217` |

