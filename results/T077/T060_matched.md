# T060 matched imaging and Stark propagation check

| Provenance | T069 T060 archived metrics | T077 A/B T060 |
|---|---|---|
| Scenario | `configs/imaging/v3_rim.yaml` | A/B/C scenario copies of `configs/imaging/v3_rim_kz.yaml`, restricted to seven frame labels |
| Tables | `D:/sim_runs/tables/v1d` | `D:/sim_runs/tables/v1d_kz` |
| Line source | Not overridden; code default `nist` unless `LIPSIM_LINES` was set (not captured) | Explicit `nist+kurucz` |
| Revision | `6106893c` (job launch metadata) | `d45a2b89` (job launch metadata) |
| `T_from_p` / `gate_exact` | `true` / `true` | `true` / `true` |

The maximum relative pre-gain difference was 0.57732422. This was not a same-input reproduction test: the optical tables, configured line source, and code differed. The T060 solver's `lip_tables/eos.bin` is byte-identical to both candidate EOS binaries (SHA256 `8d3ad1d053f9078c8df34979c2d7f1dbe2478016b941526e510bcab52aba39cb`), so the matched rerender can use `v1d_kz` while reproducing the solver's pressure-to-temperature inversion.

## Stark worker check

T075 it10 snapshot 73: solver time 182.4901 ns, or 154.4901 ns on the frame clock. One process called `_snapshot_images` twice using the native v3 band-b SA path with subpix 1. A wrapper on `stark_fwhm_m` recorded the effective mode and unique `(wavelength, element, charge)` identities invoked by the transfer.

| Requested mode | Mode seen inside worker transfer | Identities evaluated | Identities with nonzero width | Sum of pixel radiances |
|---|---|---:|---:|---:|
| legacy | legacy | 156 | 3 (Cu I only) | 47570112.548847787 |
| strict | strict | 156 | 3 (Cu I only) | 47570112.548847787 |

Legacy/strict sum ratio = 1; maximum pixel difference = 0. At this snapshot the extra legacy catalog matches did not produce nonzero widths in the transfer. This does not rule out a difference at other snapshots. No targeted legacy rerun was needed to correct mode propagation.

## Matched full-frame rerender

Job `T077_T060_matched`, launch revision `1a3ae529`: same scenario as the it14b image (`v3_rim_kz`, strict Stark, subpix 1, high series, band b, +28 ns), with 15 workers so the single-worker probe could run without exceeding capacity.

The rerender exited 0 with 29 distinct band-b SA metric frames. The image summary records code revision `15c8a2cb`. The archived shock track was unchanged; see `results/T077/scorecard_T060_matched.md`. Shock log-RMSE: 0.082 (21 points); 80-250 ns light trend log-RMSE: 0.26 (6 frames).

