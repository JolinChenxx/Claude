# T082 — T081 seed archive restoration and blend checks

The T078 r3 it15 archive was backed up before replacement and regenerated from copies of all 16 raw rank files using the v1x9 `91561f30` merger. The α=0.25 input passes and was left running. Both later inputs failed; only those jobs were stopped, and their data and stop records were preserved. Their fresh replacements rebuild with the same v1x9 command and must pass the ws blend check on the exact saved NPZ before MPI can start.

| Archive | SHA256 |
|---|---|
| Original before merit | No pre-merit copy found in the seed directory |
| `surface_transmission.after_merit_1211.npz` | `583d651906763eaf45e798e24be9704d3d0620cd4784080c67ad74859a235b49` |
| Regenerated `surface_transmission.npz` | `0cc082007e3be21cb3842118cde406cfc03e456964712df870f8529f2c229277` |

| Trial | Max abs transmission error | Max abs pressure error (Pa) | Rel pressure error | Result |
|---|---:|---:|---:|---|
| T078 r3 it16, α=0.25 | 1.110e−16 | 5.960e−08 | 5.318e−17 | PASS; unchanged |
| T081_a050, α=0.5 | 3.362e−04 | 3.983e+05 | 3.554e−04 | FAIL; stopped at 60.49834 ns; fresh root `T081_a050_r2` |
| T081_a0125, α=0.125 | 8.406e−05 | 9.957e+04 | 8.884e−05 | FAIL; stopped at 50.49971 ns; fresh root `T081_a0125_r2` |

## Seed merit blocked by the new guard

On `495ad22d`, with the previously published convergence JSON copied unchanged into the seed run, the new read-only merit script exits 1: `radial feedback axis is not uniform (missing column?)`. The budget starts with `t_ns,E_internal,E_kinetic,M_Cu,M_total,...`; this is not a time-header failure. The restored archive SHA256 remained unchanged after the attempt.

The 188 feedback radii match all 188 `grid.out` cell centres one-for-one (maximum coordinate difference 4.84e−10 m at raw output precision). The grid is intentionally nonuniform: `X1-grid 3 0.0 60 u 30.0 48 u 150.0 80 s 1200.0`; observed centre spacings span 0.500–36.799 µm. The uniformity guard rejects this grid even though no radial column is missing. No workaround or code change was made. `seed_it15.json` remains the historical first calculation, **not a validated Stage 1 seed merit**. Please review the guard against the declared grid before merit-based acceptance.
