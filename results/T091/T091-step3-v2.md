# T091 step 3 rerun (fixed target replay hook)

- Fixed source: `scripts/target_fields_replay.py` from ws `93dcfee0` or later; production tree `D:\sim_tools\T078_fix_91561`.
- X input: `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15\source\target_source.npz` (SHA-256 `694d4c8b93260aa54eabae446b66cca6b65efe8f02fce5b44ac47645ac3af66d`).
- F input: `D:\sim_runs\T085\it15_F.npz`; projection record `results/T085/it15_project.json`. The record's `npz_sha256` and independently computed SHA-256 both equal `95eb226e1355d72be2d6ac74e532a0f13cc583665c043c64b547c22680851faa`.
- Case: `D:/sim_runs/T078_it12_case.yaml`; `--snap-ns 1`.
- Runs were concurrent. Mode x: 166 s, 800 snapshots. Mode full: 169 s, 800 snapshots. Outputs preserved at `D:\sim_runs\T091\fields_{x,F}_v2.npz` and copied to `results/T091/` (16,581,805 and 16,400,321 bytes respectively). The prior fields_x/fields_F artifacts were not modified.
- Mode-x exactness gate passed: all 12 reported archived source fields were exactly equal (`q_abs`, `mdot_bp`, `mdot_pe`, `mdot`, `Ts`, `Tv`, `rhov`, `uv`, `A`, `I_inc`, `q_overcap`, `T_pe`; max absolute difference 0 for each).
- Full mode completed with the required F projection record; replay output reports the same F input SHA-256 as the record. Full-mode-vs-x max absolute differences are in `fields_F_v2.json` (expected to be nonzero for feedback-dependent fields). Both outputs are 800 snapshots and under 25 MB.
- Logs/JSON are committed verbatim as `fields_x_v2.json` and `fields_F_v2.json`; output hashes: x `5b8f7092f1f8307a539fb0ec521c278dfab006ea58d6c6e7a28a463bf6696615`; full `17f82217089ea83e8bef935e3822cd2118523aca1aee1699eb8e9944ce5a2ef7`.

Plume export / drive_B (T091 step 4) is already complete per `results/T091/T091.md` and `handoff/to_claude/T091b.md`; no duplicate export was run.

## Revalidation after round-2 fix (ws through eaafe4c3)

The latest production replay hook was re-run against `D:\sim_tools\T078_fix_91561` after pulling ws (`468fff19`, containing the `eaafe4c3` follow-up). Fresh NPZ outputs were written separately under `D:\sim_runs\T091\*_v2_r2.npz`; the prior v2 artifacts were preserved.

- Production `model.py` SHA-256: `f4cb668fd5fef453034d4c12dda8708d2dc7cbd252dd953e3fb86a0abe8b5a30`; the fixed script found exactly one hook anchor and one signature anchor in the production source.
- Mode x completed with 800 snapshots; all 12 archived arrays were exactly reproduced (max absolute difference 0 for each).
- Mode full completed with 800 snapshots and the required `--F-record results/T085/it15_project.json`; its `npz_sha256` matched `D:\sim_runs\T085\it15_F.npz` (`95eb226e1355d72be2d6ac74e532a0f13cc583665c043c64b547c22680851faa`).
- Fresh output hashes equal the previously stored v2 outputs byte-for-byte: x `5b8f7092f1f8307a539fb0ec521c278dfab006ea58d6c6e7a28a463bf6696615`; full `17f82217089ea83e8bef935e3822cd2118523aca1aee1699eb8e9944ce5a2ef7`. Thus the existing `fields_{x,F}_v2.npz` and JSON remain valid; no replacement was needed.
- Fresh stdout JSON: `fields_x_v2_rerun.json`, `fields_F_v2_rerun.json`.
