---
card: T061
---
high_xg4_G0wrr is the critical path: it decides whether the growing crater is adopted. It advances about 7–9 ns/h (50.5 ns at 02:00, 84 ns at 06:31). T058c (v1x3, also G0wrr, 16 ranks) did about 17 ns/h in the same phase.
1. Stop T058's remaining crown-breakup wide-rim imaging now. It is superseded: every T058 result used the leaky v1x3 walls and is void (DECISIONS 2026-12-02 16:xx). Keep all its data; record the reason.
2. Make sure the physical cores are not oversubscribed. Solver ranks plus imaging workers must be ≤ 64. If they are not, cap the other imaging jobs (T060 unmasked +28 ns, static crown, UB-b) so that xg4_G0wrr has its 16 cores to itself.
3. In the next report, give xg4_G0wrr's mean dt per 10 ns (from the log or dbl.out) against T058c high_xg_G0wrr over the same solver times. This tells whether it is slow because of contention or because of a smaller dt.
