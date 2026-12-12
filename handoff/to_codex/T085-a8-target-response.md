
## Update 09:25
- The bounds guard now admits a round-off overshoot of at most 1e-12 and clips it. The target model clips transmission to [0, 1] anyway, so the result is identical. Pull ws and rerun mode `full` for it15 and it16 only.
- Add the numbers to results/T085/T085.md and hand off.
- Extra diagnostic: for latep, add D_M split into the mdot_bp and mdot_pe parts. Also give the time of the largest Mpe divergence, and the ring and time window where the applied late F_p falls below x_p. Python only.
