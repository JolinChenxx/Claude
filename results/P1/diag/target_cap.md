# Target source budgets and cap history (read-only)

`budget_J` and mass fields below are copied from `source_meta.json`; masses are kg. The axis ring is `r[0] = 0` in `target_source.npz`; `T_s` is sampled at 0.05 ns. Cap duration is the sampled plateau span from the first to the last sample with `T_s[:,0] == 7020 K` (not the number of samples times the timestep).

| Run | `inc` (J) | `abs` (J) | `vap_latent` (J) | `overcap` (J) | `mass` (kg) | `stored` (J) | overcap / abs | vaporised mass (kg) | axis-ring peak T_s (K) | capped samples | cap interval (ns) | sampled plateau span (ns) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| T060 high_xg4_G0wr it2 | 3.94379769413e-4 | 3.49800711974e-5 | 4.13295527131e-6 | 9.45533269617e-6 | 8.73774898798e-13 | 2.139178322996e-5 | 0.2703062736 | 8.73774898798e-13 | 7020 | 1836 | 23.45–115.20 | 91.75 |
| T071 high_xg4bd_C_G0wr it4 | 3.94379769413e-4 | 3.85505452206e-5 | 3.43080337986e-6 | 1.28907604130e-5 | 7.25328410118e-13 | 2.222898142778e-5 | 0.3343859429 | 7.25328410118e-13 | 7020 | 1809 | 23.45–113.85 | 90.40 |
| T071 high_xg4bd_C_G0wr it5 | 3.94379769413e-4 | 4.16186432154e-5 | 3.26817303609e-6 | 1.54651838546e-5 | 6.90945673592e-13 | 2.288528632473e-5 | 0.3715926964 | 6.90945673592e-13 | 7020 | 1813 | 23.45–114.05 | 90.60 |

## Source hashes (SHA-256)

| Run | `source_meta.json` | `target_source.npz` |
|---|---|---|
| T060 it2 | `53d406a52fd8c86c904d7e4ca03def4b35a4b8bf48c8895e474b4a177fc07d49` | `17ef7dffab9066226af7b88a49e49139c94071c8504ab6055d2bd871533d973c` |
| T071 C it4 | `90452c666fb4e7722f12db624de9a0cda3f703efcf208de1a8a30a34ba55b397` | `d9456e3fac81c4500449458f828278ac27958ab81353534ab210fc625d1ea44f` |
| T071 C it5 | `b279e7fbcff36a84eff0f049e1def6d13cd7735aeff7507f5e28c0d2cabe3a31` | `3d8822b25d34fb4d0285668c5f79ea5b595ff1c35cd83dc9f6b553802ede0cbd` |
