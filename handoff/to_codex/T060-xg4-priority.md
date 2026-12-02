---
card: T060
---
Priority change from the user: the growing crater high_xg4_G0wr is now the result that matters most. It should reach 800 ns at about 00:30–01:00.
1. As soon as it ends with rc 0, start its image_v2r_t28 set first (rim +28 ns; metrics_b_sa_high is the judged file), with as many imaging workers as are free. Run shock_track and emission_layers in parallel on one core each. The other three image sets follow after that.
2. Run T059 UB-a's remaining image sets (after the wide-rim set now running) and T058's remaining sets only after xg4's first set. UB-a already misses the radiation bar, so its other sets are low priority. Do not stop or delete anything; only reorder.
3. When the xg4 image_v2r_t28 set and the two diagnostics are archived and pushed, write handoff/to_claude/T060-xg4-images.md right away, without waiting for the whole card, so the cloud session wakes and reviews it at once.
