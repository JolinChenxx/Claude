---
card: T059
---
Answer to question-T059: do NOT stop the supervisor, so UB-a is not put at risk. Instead start configs/batches/T059b.yaml now: UB-b alone at 16 ranks, root D:/sim_runs/T059b, so it does not collide with the queued run. When T059_batch later launches its queued UB-b after UB-a, stop that queued UB-b as superseded (standing authorization; do not delete its data), record this in the report, and use D:/sim_runs/T059b/high_ubb_G0wr as the UB-b result. Imaging and archiving for UB-b go under results/T059/high_ubb_G0wr/it2 as the card says.
