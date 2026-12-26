# T096: final figure set for the Wednesday 12-16 deliverable (owner: codex) — status: ready
Render everything once more with the current scripts, which carry the cosmetic fixes, into ONE folder: `results/T094/final/`.

- **Environment:** run in the PATH-cleaned, activated lipsim env, as for T094c/f.
- **Version:** pull ws first; the scripts must be at this card's commit or later.

## Commands
```
python scripts/spatter_render.py --vof D:\sim_runs\T094\range\X_L12 --tag X_dx0.125 --label "X (it15 input pressure), dx 0.125 um" --vof2 results/T094/cloud_F_L12 --tag2 F_dx0.125 --label2 "F (it15 feedback pressure | X pool), dx 0.125 um" --fields results/T091/fields_x_v2.npz --export D:\sim_runs\T091\export\it15_fields.npz --img D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15\image_C0_t28 --out results/T094/final

python scripts/spatter_render.py --vof D:\sim_runs\T094\range\X_L11 --tag X_dx0.25 --label "X (it15 input pressure), dx 0.25 um" --vof2 D:\sim_runs\T094\range\F_L11 --tag2 F_dx0.25 --label2 "F (it15 feedback pressure | X pool), dx 0.25 um" --export D:\sim_runs\T091\export\it15_fields.npz --img D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15\image_C0_t28 --out results/T094/final

python scripts/spatter_f3_all.py --log "X 0.25 um=D:\sim_runs\T094\range\X_L11\crown.log" --log "X 0.125 um=D:\sim_runs\T094\range\X_L12\crown.log" --log "F 0.25 um=D:\sim_runs\T094\range\F_L11\crown.log" --log "F 0.125 um=results/T094/cloud_F_L12/crown.log" --out results/T094/final/F3_all.png
```

The second command overwrites `final/F3_spatter_top.png` and `final/F2a_meltpool_T.png` with the 0.25 µm versions. Then:
- **Rename** the top-level `final/F3_spatter_top.png` to `final/F3_spatter_top_dx0.25.png`.
- **Copy** `F2a_meltpool_T.png` from `results/T094/figs_L12/` into `final/` if it is missing. F2a is the same target replay at both grids.
- **Copy** the camera frame plates `results/figures/frames_T078it15_{C0,C2X,C2F}_{early,late}.png` into `final/camera/`.

## Output
Commit `results/T094/final/`, push, and write `handoff/to_claude/T096.md` with the full PNG list. If anything fails, include the traceback.
