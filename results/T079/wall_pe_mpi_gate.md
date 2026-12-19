# T079 — v1x9 wall/PE MPI production gate

**9 passed / 1 failed on both 2 and 4 ranks** (pytest exit 1 in each). The six failures reported by 1211-J did not reproduce as a group: annular mass/energy closure, ambient refill, and both restart refill preconditions pass. The only failing assertion is even-step restart `E_wall_unplaced`: continuous −1.4823441117e−26 J, restarted −2.9646882233e−26 J (absolute difference 1.4823441116e−26 J). The numerical suite is not all-green; no production gate decision was made here.

## Reproduction

- Windows workstation, tests and Python package from detached `91561f303b63a2399aac9665ebacfe71a0d03278`. Existing production executable `D:/sim_tools/pluto_lip/build_v1x9/mpi/pluto.exe`, SHA256 `363d443afc654950ff396bac837d12f25531c019c454a60f9f31181cb3ffec0a`.
- `LIP_TABLES=D:/sim_runs/tables/v1d_kz`; production replay x9 and test inputs have byte-identical EOS/optical tables (SHA256 `8d3ad1d053f9078c8df34979c2d7f1dbe2478016b941526e510bcab52aba39cb` and `b132526adad5cbe9b716cd1f3b9b549a39944f3c4629de31d13193faa1808a53`). The tests generate their own synthetic target/crater/crown data.
- Ran the unmodified test file at 2 ranks. The file hardcodes `-n 2 -dec 2 1`; a scratch-only launcher substituted `-n 4 -dec 4 1` for those calls at 4 ranks. The missing-cumulative-fields case deliberately invokes a direct single-process solver and stays single-process in both suites. Rank-zero PLUTO logs confirm radial decomposition, 8×16 cells per rank at 2 ranks and 4×16 at 4 ranks. No tracked source or tests edited.
- Logs: `wall_pe_mpi/pytest_n2.txt`, `wall_pe_mpi/pytest_n4.txt`, `wall_pe_mpi/launches_n4.jsonl`. Per-rank logs, budgets, checkpoints, adapter and dumps are under `D:/sim_runs/T079_wall_pe_1211K`.

## Per-case results

All observed masses below agree between 2 and 4 ranks at printed precision. Expected values are from the test's analytic integral or named reference; where the test does not assert a numerical admission target, this is stated.

| Test case | 2r | 4r | Expected vs observed admitted PE mass (kg), and other checks |
|---|---|---|---|
| `wall_split_order[5e-05]` | PASS | PASS | Uniform source integral 8.030303521657e−20; observed 8.0303035217e−20. Cu inventory matches source; no unplaced wall Cu. |
| `wall_split_order[0.00015000000000000001]` | PASS | PASS | Same integral and observed mass; no unplaced wall Cu. |
| `pe_annular_closure` | PASS | PASS | Analytic 4.230805882025e−18; observed 4.2308058820e−18. Capped 2.6353485320e−19; masked/unplaced 1.2921612756e−18. Per-column Cu and energy assertions pass. The earlier 1.297e−18 admitted result did not reproduce. |
| `release_books_ambient` | PASS | PASS | PE disabled: expected and observed 0. Refill 8.0371909246e−18 kg and 1.6852988737e−12 J, matching inventory gains 8.0371909000e−18 kg and 1.6852988700e−12 J. |
| `substep_pulse_and_inactive_donor` | PASS | PASS | Analytic 2.736955519807e−22; observed 2.7369555198e−22 for both inactive-donor temperatures. |
| `v2_without_cumulative_fields_requires_rebuild` | PASS | PASS | Must reject before admission; observed nonzero solver exit and expected missing-field message. |
| `pe_cap_is_invariant_to_target_row_split` | PASS | PASS | Expected split to match unsplit reference 4.1690333895e−18; observed 4.1690333895e−18. |
| `restart_across_wall_transition[3-2e-06]` | PASS | PASS | Before restart 4.8181821130e−20 with positive refill; expected continuous final 1.2848485635e−19, observed restarted final 1.2848485635e−19. |
| `restart_across_wall_transition[4-1e-08]` | FAIL | FAIL | Before restart 6.4242428173e−20 with positive refill; expected continuous final 1.2848485635e−19, observed restarted final 1.2848485635e−19. Only `E_wall_unplaced` differs at test tolerance. |
| `moving_wall_restart_requires_checkpoint_sidecar` | PASS | PASS | PE disabled: expected and observed 0 before restart. Restart without sidecar rejects as required. |

## Solid masks and transition timing

Masks below are reconstructed from the test inputs, the 0.5 µm grid and `solid_w` at the applied wall clock, not inferred from bright cells. Crown height is zero. Cell centres start at 0.25 µm in r and z, and depth is linearly interpolated. Geometry advances at full-step start; the times of geometric threshold crossings and the times of applied mask changes are distinct.

| Case | Solid cells and geometric crossings (ns) | Applied clock (ns) |
|---|---|---|
| Annular closure | Static solid: r = 3.75, 4.25, 4.75 µm; z = 0.25, 0.75, 1.25 µm (nine cells; three radial solver columns masked). | From 0 |
| Split-order early / late | One cell at (r,z) = (4.25, 0.25) µm closes as depth exceeds 0.25 µm at 0.0000508333 / 0.0001508333. | 0.0001 / 0.0002 |
| Ambient release | Same cell is initially solid and reopens at depth ≤0.25 µm, crossing at 0.0000583333. | Opens at 0.0001 |
| Restart cut 3 | Same cell closes / opens / recloses at geometric crossings 0.0000983333 / 0.0001916667 / 0.0002983333. | 0.0001 / 0.0002 / 0.0003. Cut checkpoint clock 0.0003 saves applied time 0.0002 (open mask, reclose next). |
| Restart cut 4 | Same first two transitions; geometric reclose at 0.0003983333. | 0.0001 / 0.0002 / 0.0004. Cut checkpoint clock 0.0004 saves applied time 0.0003 (open mask, reclose next). |
| Other cases | Depth remains zero; no solid cells. | No transitions |

## Remaining failure

The even-step test stops at its budget assertion (`rtol=1e−8`, `atol=1e−32 J`); relative difference is 1 because the reference is near zero. Both restart cases book the same **8.0371909246e−18 kg** / **1.6852988737e−12 J** of ambient refill as their continuous controls. Independent comparison of saved even-step final states confirms that `E_wall_unplaced` is the only budget column outside tolerance; all five fields (`rho`, `prs`, `vx1`, `vx2`, `tr1`) pass the test's intended array tolerances. Maximum absolute differences in solver units are respectively 0, 2.11e−15, 1.07e−18, 3.90e−19, 1.08e−18. This isolates the discrepancy to a near-zero energy bookkeeping residual at the tested tolerances; its exact arithmetic origin and whether the earlier environment used the same executable/input bytes are not established.
