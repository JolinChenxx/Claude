# S4W affinity verification

Pinned only the W-member PLUTO rank processes. The W-off run had already terminated at 30 ns, so it has no live rank PIDs to pin. S4W-lo and S4W-hi use disjoint processor groups and cores. Imaging-worker processes were not modified.

| PID | member | group | core | CPU seconds gained in 30 s |
|---:|---|---:|---:|---:|
  PID Member Group Core CPUsec30
  --- ------ ----- ---- --------
23020 S4W-lo     0   16    21.84
24456 S4W-lo     0   17    19.88
25440 S4W-lo     0   18     22.3
34248 S4W-lo     0   19    24.83
34756 S4W-lo     0   20       22
37148 S4W-lo     0   21    20.83
40392 S4W-lo     0   22    26.17
43936 S4W-lo     0   23    24.95
71644 S4W-lo     0   24    25.36
74556 S4W-lo     0   25    21.39
74808 S4W-lo     0   26    22.14
75236 S4W-lo     0   27    19.12
79268 S4W-lo     0   28    26.09
82624 S4W-lo     0   29    24.47
84088 S4W-lo     0   30    26.72
84724 S4W-lo     0   31    23.92
 8364 S4W-hi     1   16    22.91
28140 S4W-hi     1   17    25.75
34888 S4W-hi     1   18    23.05
37996 S4W-hi     1   19    21.64
40852 S4W-hi     1   20    27.02
53848 S4W-hi     1   21    25.52
59052 S4W-hi     1   22    26.97
67776 S4W-hi     1   23    25.86
73816 S4W-hi     1   24    22.66
74620 S4W-hi     1   25    20.44
75260 S4W-hi     1   26    23.41
76040 S4W-hi     1   27    21.34
76920 S4W-hi     1   28    27.38
78200 S4W-hi     1   29    26.12
80812 S4W-hi     1   30    26.98
83800 S4W-hi     1   31    22.59




