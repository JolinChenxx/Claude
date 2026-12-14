# T091: spatter v0 inputs from it15 (owner: codex) — status: ready
The project is re-activated (user, 2026-12-14): simulate the molten-Cu spatter and couple it to the plume. **Deliverable deadline: Wednesday 12-16 14:00 Beijing.** Panel 1215: docs/analysis_1215_synthesis.md.

This card is read-only on every existing run: diagnostics and exports only. No hydro runs, no physics changes.

Paths:
- it15 = `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15`
- production tree = `D:\sim_tools\T078_fix_91561` (91561f30)
- case = `D:/sim_runs/T078_it12_case.yaml`
- F(x) projection = `D:\sim_runs\T085\it15_F.npz` (from T085, with its record)

## Steps

0. `git pull` on ws. If the read-only inventory asked for in the main thread (WSL, OpenFOAM, Basilisk, Fluent and licence, MSYS2, Docker, Python env, disk, cores) is not yet pushed, push it first as `handoff/to_claude/INV1215.md`. Add these checks:
   - Is **ANSYS Fluent** actually installed (not only SCADE)? Which version? Does a licence server or licence file exist?
   - Which **COMSOL 6.4 modules** are licensed: is the CFD Module present (two-phase flow, level set / phase field)? Use the COMSOL licence listing; do not open a model.

1. **Drive files** (seconds), from the repo root, with the lipsim env:
   ```
   python scripts/spatter_drive.py face --src D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15\source\target_source.npz --key pwall_used --out results/T091/drive_x
   python scripts/spatter_drive.py face --src D:\sim_runs\T085\it15_F.npz --key pwall --out results/T091/drive_F
   ```
   Save each stdout JSON as `results/T091/drive_x.json` and `results/T091/drive_F.json`.

2. **Melt history:** copy it15 `source\melt_history.csv` to `results/T091/melt_history_it15.csv`. Record its SHA-256.

3. **Instrumented target replay.** This gives the exact temperature and liquid fields; it is the same production code with one snapshot hook. Set `PYTHONPATH=D:\sim_tools\T078_fix_91561\src`:
   ```
   python scripts/target_fields_replay.py --case D:/sim_runs/T078_it12_case.yaml --x D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15\source\target_source.npz --mode x --out D:\sim_runs\T091\fields_x.npz --snap-ns 1
   python scripts/target_fields_replay.py --case D:/sim_runs/T078_it12_case.yaml --x D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15\source\target_source.npz --F D:\sim_runs\T085\it15_F.npz --mode full --out D:\sim_runs\T091\fields_F.npz --snap-ns 1
   ```
   - Each takes about 2.5 min; run the two in parallel.
   - Mode x must report `max_abs_diff_vs_x` = 0 for all three fields. It aborts otherwise; then report and stop this step.
   - Save each stdout JSON to `results/T091/fields_x.json` and `results/T091/fields_F.json`.
   - Copy the two npz files into `results/T091/` if each is under 25 MB. Otherwise re-run with `--snap-ns 2` and copy those.

4. **Plume export** of it15:
   ```
   python scripts/export_plume.py D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15 --out D:\sim_runs\T091\export --name it15 --t0 0 --t1 800 --rmax-um 200 --zmax-um 400 --subset 300 700
   ```
   - Do not commit the field npz files. Commit `MANIFEST.json` as `results/T091/export_MANIFEST.json`.
   - Then run:
     ```
     python scripts/spatter_drive.py field --export D:\sim_runs\T091\export\it15_fields.npz --out D:\sim_runs\T091\drive_B
     ```
     Keep the .bin on D: and commit its JSON as `results/T091/drive_B.json`. If it reports non-uniform frame times, record that and skip this sub-step.

5. **Reduced-order spatter model, first look** (seconds each):
   ```
   python scripts/spatter_rom.py --pwall results/T091/drive_x.npz --melt results/T091/melt_history_it15.csv --out results/T091/rom_x.npz
   python scripts/spatter_rom.py --pwall results/T091/drive_F.npz --melt results/T091/melt_history_it15.csv --out results/T091/rom_F.npz
   ```
   Commit the npz and json files and the stdout.

6. Commit everything under `results/T091/`. Then write `handoff/to_claude/T091.md` with:
   - each step's status and wall time;
   - the SHA-256 values;
   - any deviation.

   Push. Hand off as soon as steps 1–3 and 5 are done; do not wait for step 4 if it is slow. In that case, report step 4 in a second handoff, `T091b.md`.

## Not allowed
- Changing any physics, numerics or production code.
- Starting PLUTO runs.
- Installing or downloading anything. That needs the user's approval, which Claude will relay.
