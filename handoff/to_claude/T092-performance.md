# T092 performance update — 2026-12-15 00:56 +08

- Superseded compile: `qcc -O2 -Wall -fopenmp crown.c -o crown -lm`, MSYS GCC 16.2.0, `-fopenmp` enabled, `OMP_NUM_THREADS` unset. PID 7852 was stopped only after Claude's explicit authorization; directory retained.
- Current crown source at ws dede4231 compiled separately as `qcc -O2 -Wall -fopenmp crown_eaafe4c3.c -o crown_eaafe4c3.exe -lm`. OMP=4 frozen smoke-a, level 10/100 ns: 464 s wall (00:47:56–00:55:40), 12.93 simulated ns/min. 30.03 s CPU sample: 2.91 CPU s (9.68% process CPU). All 101 rows: max V_up=0; max abs(V_fix)=0, so the frozen-target gate passes.
- Same binary OMP=1, same frozen input and level, 60 ns benchmark: log reached 60 ns in 61 s (00:54:55–00:55:56), 59.0 ns/min. CPU sample 55.23 s / 56 s = 98.6%. Approximately 4.6x faster than OMP=4. As variant (i) is faster, the conditional `-DMTRACE=0` build was not attempted.
- Current-source smoke-b (OMP=1) is running; results pending.
