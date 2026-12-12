# T077 target timestep sensitivity check

Python-only target-source diagnostic completed on 2026-12-10. No solver rebuild or intervention was performed. All three runs used the same approved case, shielding/feedback from `D:/sim_runs/T075/high_xg4pe_pr_C_G0wr/it10`, and 800 ns target duration; only `numerics.dt_ns` varied. PE area-integral mass was independently integrated as the per-ring `mdot_pe` flux times annular areas from `ring_area(r)`, summed over time steps. This agrees with `budget_J.pe_mass` to numerical precision.

| dt (ns) | PE area-integral mass (kg) | Knight mass (kg) | PE onset (ns) | Peak `T_pe` (K) | Melt depth at 50 ns (µm) | Melt depth at 125 ns (µm) |
|---:|---:|---:|---:|---:|---:|---:|
| 0.0500 | 3.78949217e-12 | 6.52554766e-13 | 23.4500 | 7243.61 | 1.428306 | 3.266965 |
| 0.0250 | 3.84276397e-12 | 6.36373219e-13 | 23.4250 | 7209.73 | 1.428674 | 3.266965 |
| 0.0125 | 3.86858193e-12 | 6.28437477e-13 | 23.4375 | 7175.36 | 1.420689 | 3.266965 |

| Pair | Maximum absolute `Δ mdot_pe` (kg m⁻² s⁻¹) | Pair peak `mdot_pe` (kg m⁻² s⁻¹) | `max|Δ| / peak` |
|---|---:|---:|---:|
| 0.0500 vs 0.0250 ns | 5.11382683e4 | 2.77187284e5 | 0.184490 |
| 0.0250 vs 0.0125 ns | 4.05601485e4 | 2.77187284e5 | 0.146328 |

For flux-difference metrics, the finer history was sampled at matching times on the coarser time grid; radial nodes are identical. PE area-integral mass changes by **+1.4058%** from 0.0500 to 0.0250 ns, and by +0.6719% from 0.0250 to 0.0125 ns. The requested >5% dt-to-dt/2 escalation threshold is not crossed. The pointwise peak-normalized flux differences are separately reported above and are not inferred from integrated mass convergence.

Raw target sources remain under `D:/sim_runs/T077/dtcheck/{dt,dt_half,dt_quarter}`; the original input note has been followed and removed from `handoff/to_codex/`.
