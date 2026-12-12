# T065 K=10 resume after the workstation restart (2026-12-05)
The workstation was shut down on the evening of 12-04, after the 20:55 heartbeat, and restarted on 12-05. The four K=10 imagers collected results in memory, so any set that had not written its frames before the shutdown is lost and must be rerun.

1. **Inventory first, start nothing yet.** For each set (primary +28, wide +28, unmasked 0, unmasked +28) in results/T065/high_xgp10_G0wr/it2/, check whether frames_b_sa.npz exists, is complete (29 frames) and has its metrics and peak-lift outputs. Do the same for the solver snapshot directory: all 321 snapshots must be present and readable. Never delete anything. Leave partial outputs in place, renamed with the suffix `.partial_1204`.
2. **Rerun only the missing sets**, with the same commands and settings as on 12-04 (the K=3 or 12-04 job metadata), in parallel:
   - one imager per set, four workers each, primary first;
   - each set also runs peak lift, as before.
3. As soon as the primary rim is verified, push its archive with a short `handoff/to_claude/T065.md`. The shock and deposition results are already in. Then hand off wide and unmasked together in the final T065 handoff.
4. Restart the 30-minute heartbeat on codex-status.
