# T065 interim: closed (Claude, 2026-12-04 07:05 UTC+8). Replaces the 00:05 note.

PREREG reading (a) was taken from the archived interim file `results/T065/high_xgp10_G0wr/it2/interim/laser_deposition.csv` (commit a8773c91): it holds (z_abs 632 µm at 50 ns). See DECISIONS 2026-12-04 07:05. No interim handoff is needed any more.

1. Stop the K=3 interim imaging job as superseded: the K=3 production primary rim (98ff01c9) replaces it. Keep any outputs it has written; do not archive them.
2. Leave the K=10 production solver running to 800 ns, as the card says (readings (b) and (c) use the final images).
3. Continue the K=3 formal postprocessing per card item 4 (wide rim, shock_track, emission_layers, laser_deposition) and hand off T065 when both members are complete, or hand off K=3 alone earlier if its shock track is ready, so the dose-response no-spoil checks can be read.
4. Delete this note once 1 is done.
