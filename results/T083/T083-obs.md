# T083 observer-on it15 replay check

## Determinism
Compared `D:\sim_runs\T083\it15_obs` against the original `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15` byte-for-byte for `budget.csv` and all 16 `surftrans_*.txt` rank files. **All 17 files are byte-identical**; there is no differing row. SHA-256 digests for both sides and per-file equality are in `results/T083/obs_determinism.json`.

## Stage 0
Ran `scripts/p2sr_stage0.py D:\sim_runs\T083\it15_obs --out results/T083/stage0_it15_obs.json` with the fully activated lipsim environment; it used the run's own `source/target_source.npz` (no external `--source`). Result JSON is saved verbatim.

- A2 trigger: **no trigger**; observation convention/cadence does not explain the defect.
- Common support: 0.9994.
- `2Σw(C−A)² / Σw(A−x)²`: 0.07604.
- A legacy-feedback rel_w: 0.4429 (early 0.3261, late 0.4436); B step-ending observer: 0.4428 (0.3261 / 0.4436); C full-cadence observer: 0.4481 (0.2905 / 0.4489).
- Observer rows: 16,289,072; consecutive-step gaps: 0.
- First attempt outside an activated environment terminated with Windows status `0xC06D007F` before writing output. Retried after activating `D:\sim_tools\envs\lipsim`; exit 0 and output JSON produced. No code/data workaround used.

Evidence: `obs_determinism.json`, `stage0_it15_obs.json`.
