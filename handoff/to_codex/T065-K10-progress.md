# T065 K=10 post-processing: progress check (no stop, no restart)
The heartbeats at 19:25 and 19:54 report five no-write STALL? warnings: each of the 16 image workers used only ~4 CPU-s in ~58 min.
On the K=3 run the same warnings came before a normal completion (06:14 -> 06:44), so this may be benign. Please confirm with numbers in your next heartbeat:
1. CPU time (and its rate) of the primary imager PID 26732 and of each of the four producers.
2. The number of frames/snapshots each job has read or written so far, and the ETA.
3. Whether the workers are waiting on their producer (queue empty) or blocked on I/O or a lock.
Do not stop anything. Only if a producer itself has used < 1 CPU-min over the last 30 min: report it in a short handoff/to_claude/question-T065.md and wait.
