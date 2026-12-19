[2026-12-19 13:59:22 +08:00] PlasmaPlume heartbeat. Host CPU averaged 89.0% (57.0/64 core-equivalents, scaled from total utilization). 63 Windows PLUTO ranks and four WSL crown workers live. No imaging or benchmark workers observed.
T112 dryX_mC_G, T115 X restart, and T116 1219-H F (16/15 ranks) live. Latest budget t_ns in order: 85.99924, 83.99988, 47.99985, 44.99881. T095 L13 X/F at 527/408 ns and T114 mode C L13 X/F at 454/260 ns (crown logs).
Monitor exit 10 for unchanged T116 verification fixtures. No new finish, crash, NaN, unacknowledged handoff or ready T07* card. No card started.

[2026-12-19 13:56:41 +08:00] T115 X MPI PID 58132 live at wall epoch 84.399794284488721 ns (step 54900). Audited F comparison already handed off in bcff9dfb.
T114 X/F L13 WSL PIDs 6980/6982 live at 454/259 ns. F below 262 ns. Dec 20 noon refresh pending. No new T115 jobs. T112 MPI PID 69836 live.

[2026-12-19 13:49:24 +08:00] T116 1219-H F live. F_16_64ns MPI PID 32116 (mpiexec) at 46.942643125933742 ns, step 16112 | F_15_50ns MPI PID 44104 (mpiexec) at 44.377365927274731 ns, step 14907
Both launches already handed off. No cards started in this T116-only pass. T114 retains priority.

[2026-12-19 13:39:15 +08:00] T116 1219-H F live. F_15_50ns MPI PID 44104 (mpiexec) at 43.85658094932316 ns, step 14487 | F_16_64ns MPI PID 32116 (mpiexec) at 45.534489447256966 ns, step 15488
Both launches already handed off. No cards started in this T116-only pass. T114 retains priority.

[2026-12-19 13:29:08 +08:00] T116 1219-H both F runs live. F_16_64ns MPI PID 32116: 14950 44.433952170871052 44 0 -33916.38354160091 -50338.218196921254 -5277.7220954820632 7585 0.79368083380926213 65 41 0 0 0 2.537e-016 38 1079999976.5625 0 0 0 54.09375 30.65625 0 0 1 | F_15_50ns MPI PID 44104: 14092 43.349915232962367 43 0 -30180.204009559671 -45280.668829507063 -4531.2160838365935 7357 0.47832893960512168 59 39 0 0 0 2.537e-016 37 1079999980.375 0 0 0 48.78125 29.15625 0 0 1
No cards started in this T116-only pass. T114 retains priority. Both launches already handed off.

[2026-12-19 13:28:54 +08:00] PlasmaPlume heartbeat. Host CPU 91% (58.2/64 core-equivalent); 63 Windows PLUTO ranks and four WSL crown workers live; no imaging or benchmark workers observed.
T112 dryX_mC_G, T115 X restart and T116 1219-H F pair live. Latest budget t_ns respectively: 85.99924, 83.99988, 43.99984 (16 ranks), 42.99982 (15 ranks). T095/T114 L13 crown runs live.
Monitor exit 0; no new actionable handoff or ready T07* card. No card started.

[2026-12-19 13:27:23 +08:00] T115 X MPI PID 58132 live at wall epoch 84.391256977299165 ns (step 54309). Audited F already handed off in bcff9dfb.
T114 F L13 PID 6982 live at 259 ns, below 262 ns. Dec 20 noon refresh pending. No new T115 jobs. T112 PID 69836 left running.

[2026-12-19 13:23:49 +08:00] Scheduled T094/T095 read-only snapshot pushed on ws at eeafaae9. T094 all 18 final rows unchanged.
T095 X_L13 at 525 ns (Rsl, PID 1201, 1590 warnings) and F_L13 at 406 ns (Rsl, PID 1202, 624 warnings). The four L12 runs logged 800 ns and had no active crown process.
No cards started during the scheduled inspection.

[2026-12-19 13:19:27 +08:00] T116 1219-H both F runs live. Last wall epochs: MPI PID 32116 at 43.888973199947714 ns (step 14512) and MPI PID 44104 at 42.834252220234987 ns (step 13675). Shifted launch handoff pushed at 5ec43f55.
No cards started in this T116-only pass. T114 retains priority.

[2026-12-19 13:09:19 +08:00] T116 1219-H F 16-rank MPI PID 32116 live at wall epoch 43.312938167631501 ns. Shifted 15-rank F still awaits 90% CPU admission.
No cards started in this T116-only pass. T114 retains priority.

[2026-12-19 13:03:02 +08:00] T116 1219-H F 16-rank MPI PID 32116 live at wall epoch 42.877248017361957 ns. Shifted 15-rank F awaits CPU admission. Launch handoff already on origin/ws at 3337b259.
No new cards started in this T116-only pass. T114 retains priority.

[2026-12-19 13:02:09 +08:00] T115 X MPI PID 58132 live at wall epoch 84.382981606648173 ns (step 53774). Audited F handed off in bcff9dfb. Follow-up remains active.
T114 F L13 at 258 ns, below 262 ns. Dec 20 noon refresh is pending. No new T115 jobs under the T114 priority rule. T112 MPI PID 69836 left running.

[2026-12-19 12:59:28 +08:00] T116 1219-H arithmetic, local and native gates passed. F 16×1 MPI PID 32116 live at 42.652095543575811 ns. Shifted 15×1 waits for the 90% cap. Launch handoff pushed at 3337b259.
T114 F L13 live at 258 ns, below refresh threshold. T115 X PID 58132 at 84.381953286588384 ns. T112 dry X PID 69836 live beyond 84.10 ns. No other cards started during T116 verification.

[2026-12-19 12:58:33 +08:00] T116 1219-H F 16-rank run live toward 64 ns, wall epoch 42.57157 ns, first budget row pending. F 15-rank run awaiting launch. T112/T115 X latest budget t_ns 85.99924/83.99988 ns, wall epochs 86.41504/84.38145 ns. T095 L13 X/F 524/405 ns and T114 mode C X/F 449/258 ns from crown logs.
48 PLUTO ranks plus four 8-thread crown workers occupy 80 nominal slots for 64 physical cores. Host CPU sampled 66% of 128 logical CPUs. No imaging or benchmark workers observed.
Monitor exit 10 for inactive T116 retry fixtures. No new actionable event, unacknowledged handoff, or ready T07 card at origin/ws 1a9e3664.

[2026-12-19 12:44:12 +08:00] T116 ruling 1219-H pushed to ws 11ed1ff6. Symmetric final coverage within G-6C, MPI straddle verification pending. Latest epochs T115 X 84.375697791140311 ns and T112 X 86.38971964560524 ns. Review only, no cards started or jobs changed.

[2026-12-19 12:39:34 +08:00] T116 blocked at corrected MPI straddle PID 7288, exit 1 before commit. Tentative final coverage +1 ulp. F withheld. Report and handoff pushed to ws 0ce96004.
T114 F L13 PID 6982 live at 257 ns, trigger pending. T115 X 58132 live at 84.37333 ns. T112 dry X PID 69836 live and past 84.10 ns. No other cards started during T116 handoff.

[2026-12-19 12:37:06 +08:00] T116 1219-G compensated clock and corrected local gates passed. Corrected native replay checks running through Task Scheduler. F launcher waits for gates and the 90% cap.
T114 F L13 at 257 ns, below refresh trigger. T115 X MPI 58132 live at 84.37246 ns, frame 84. T112 dryX MPI 69836 live at 85.99924 ns. No other ready card started during T116 verification.

[2026-12-19 12:28:14 +08:00] T112 dryX_mC_G and T115 X_restart_90 live at budget t_ns 85.99924 and 83.99988 ns. T095 L13 X/F at 522/404 ns and T114 mode C X/F at 447/257 ns (crown.log).
32 live PLUTO ranks and four 8-thread crown workers occupy 64/64 nominal physical-core slots. No imaging or benchmark workers observed.
Monitor exit 10 for unchanged T116 fixture budgets (no live fixture workers). No new actionable event, unacknowledged handoff, or ready T07 card. Fetched ws cd0b8e4b.

[2026-12-19 12:26:27 +08:00] T115 X MPI PID 58132 live at wall epoch 84.367998691041961 ns, step 52893. Audited F comparison already handed off.
T114 threshold and Dec 20 noon refresh retain priority. No ready cards started on this T115 outcome check. T112 PID 69836 remains live.

[2026-12-19 12:25:44 +08:00] T116 diagnosis 1219-G pushed to ws cd0b8e4b. Both F runs failed on the final coverage audit. Latest epochs T115 X 84.367671565869358 ns and T112 X 86.348168622846899 ns. Diagnosis only, no cards started or jobs changed.

[2026-12-19 12:17:12 +08:00] T116 1219-F final handoff pushed on ws at 03a386bb. MPI PIDs 51076 and 72140 both exited 1 at wall epoch 42.84279431374754 ns (step 13682, frame 43), source interval coverage.
T115 X PID 58132 observed live. T114 retains priority. This scheduled pass only monitors the existing T116 trajectories, so no ready cards were started.

[2026-12-19 11:58:29 +08:00] T112 dryX_mC_G and T115 X_restart_90 live at budget t_ns 85.99924 and 83.99988 ns. T095 L13 X/F at 520/402 ns and T114 mode C X/F at 444/256 ns (crown.log).
32 PLUTO ranks plus four 8-thread crown workers occupy 64/64 nominal physical-core slots. Host CPU sampled 88% of 128 logical CPUs. No imaging or benchmark workers observed.
T116 1219-F both exited 1 at wall epoch 42.842794 ns (step 13682), source interval coverage. Alert sent to main thread. Monitor exit 0. No ready T07 cards or new handoffs. Fetched ws 61b7f99d.

[2026-12-19 11:56:07 +08:00] T115 X PID 58132 live at completed wall epoch 84.353326654841851 ns (step 52135). Dump-17 F comparison already handed off.
T114 retains priority with its F threshold and Dec 20 noon refresh pending. T112 PID 69836 live. No new T115 jobs or ready-card starts.

[2026-12-19 11:48:25 +08:00] T115 X PID 58132 running at wall epoch 84.349542715199746 ns (step 51955). Dump-17 F comparison already acknowledged in e766c40d.
T114 L13 X/F at 444/255 ns, with F below 262 ns and the Dec 20 noon refresh pending. No new T115 jobs. T112 PID 69836 remains live.

[2026-12-19 11:46 +08:00] T116 writer fixed, 1219-F local/pair checks passed. Clean F 16×1 PID 51076 at 42.579669 ns and 15×1 PID 72140 at 42.512766 ns; both past previous abort. Launch handoff fafa66be; outcome monitor scheduled.
T115 X PID 58132 still running in frame 84. T114 retains priority; no 800 ns runs.

[2026-12-19 11:28:34 +08:00] T112 dryX_mC_G and T115 X_restart_90 live, 16 PLUTO ranks each. Latest budget t_ns 85.49994 and 83.9988 ns. T095 X/F at 518/401 ns and T114 mode C X/F at 442/254 ns (crown.log). T116 replay writer failure already handed off.
32 PLUTO ranks plus four 8-thread crown workers occupy 64/64 nominal physical-core slots. Host CPU sampled 42% of 128 logical CPUs. No imaging or benchmark workers observed.
Monitor exit 0, no fresh events. No ready T07 cards or new handoffs since the previous heartbeat. origin/ws aa51c681.

[2026-12-19 11:22:06 +08:00] T094/T098 read-only snapshot pushed to ws aa51c681. All 18 T094 rows, log timestamps and exit states match the previous snapshot.
T095 X_L13 at 517 ns (Rsl / 1201, 1574 warnings), F_L13 at 400 ns (Rsl / 1202, 620 warnings). All four requested L12 runs are at 800 ns with no solver PID.
Card launches were outside the scope of this scheduled check.

[2026-12-19 11:20 +08:00] T116 1219-F step 1 stopped: first real replay writer PID 34596 exited 1 before creating replay files. Handoff pushed at 3a048457; no later gates or F trajectories.
T115 X PID 58132 remains in frame 84, 84.333500 ns. T114 retains priority.

[2026-12-19 11:15:20 +08:00] T116 review 1219-F pushed to ws 8ba77d7e. Item 5 cleared. F launches await replay, audit, cold-wall and pair checks. Latest epochs T115 X 84.330665127976971 ns and T112 X 85.649243912733738 ns. Independent review only, no job changes.

[2026-12-19 11:09 +08:00] T116 local smooth order and item 4 passed; handoff pushed at 5d1fdfdc. Item 5/trajectories held for astra review.
T115 X PID 58132 last observed in frame 84 at 84.326249 ns. No milestone or production launch.

[2026-12-19 10:58:35 +08:00] T112 dryX_mC_G and T115 X_restart_90 live, 16 PLUTO ranks each. Latest budget t_ns 84.99810 and 83.99988 ns (T115 CSV is headerless). Wall epochs 85.45714 and 84.31931 ns.
T095 X/F at 516/399 ns and T114 mode C X/F at 440/253 ns. Four 8-thread crown workers plus 32 PLUTO ranks occupy 64/64 nominal core slots. Host CPU sampled 63-91%. No imaging or benchmark workers observed.
T116 G-6C.2 awaits the eleventh rate fixture. origin/ws bf570cbf. Monitor exit 0. No ready T07 cards or new handoffs.
