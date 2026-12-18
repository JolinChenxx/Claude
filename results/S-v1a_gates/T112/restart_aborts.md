# T112 restart aborts

Both 16-rank attempts exited 1 in moving-wall restart restoration. The T112 staging omitted the required wall_epochs.log from both restart directories. The fatal pair was recorded by five X ranks and four F ranks. The other rank logs contain no bang-prefixed lines. The retry queue was disabled before either retry launched.

| Run | DBL read | Dump time (ns) | Step | Abort stage |
|---|---:|---:|---:|---|
| X_restart | 33 | 82.49864 | 46106 | Wall restart restore, before hydro/RKL stages |
| F_restart | 17 | 42.49975 | 13410 | Wall restart restore, before hydro/RKL stages |

The dump numbers come from the solver's restart messages. Times and steps are the indexed rows of dbl.out. The fatal path is restart_restore() in pluto/lip/wall_move.c, which aborts when opening wall_epochs.log fails. There are no G-1 rejection lines, so there is no rejected cell, coordinate, density, pressure or operator to report. The logs establish a missing restart input as the cause and do not test whether the old EOS clamp creates an inconsistent primitive state under the extended tables.

## X_restart all-rank evidence

The stage is wall restart restore in every row. The counter column covers rejected, table_edge, below, retries, depth and PLM. 'Not emitted' indicates no counter line was present.

| Rank | Step | All bang-prefixed lines in order | G counters |
|---:|---:|---|---|
| 0 | Not emitted |  | Not emitted |
| 1 | Not emitted |  | Not emitted |
| 2 | Not emitted |  | Not emitted |
| 3 | Not emitted |  | Not emitted |
| 4 | Not emitted |  | Not emitted |
| 5 | Not emitted |  | Not emitted |
| 6 | Not emitted |  | Not emitted |
| 7 | 46106 | `! S-v1a restart: wall_epochs.log missing`<br>`! Abort` | Not emitted |
| 8 | Not emitted |  | Not emitted |
| 9 | 46106 | `! S-v1a restart: wall_epochs.log missing`<br>`! Abort` | Not emitted |
| 10 | 46106 | `! S-v1a restart: wall_epochs.log missing`<br>`! Abort` | Not emitted |
| 11 | Not emitted |  | Not emitted |
| 12 | 46106 | `! S-v1a restart: wall_epochs.log missing`<br>`! Abort` | Not emitted |
| 13 | Not emitted |  | Not emitted |
| 14 | 46106 | `! S-v1a restart: wall_epochs.log missing`<br>`! Abort` | Not emitted |
| 15 | Not emitted |  | Not emitted |

## F_restart all-rank evidence

The stage is wall restart restore in every row. The counter column covers rejected, table_edge, below, retries, depth and PLM. 'Not emitted' indicates no counter line was present.

| Rank | Step | All bang-prefixed lines in order | G counters |
|---:|---:|---|---|
| 0 | Not emitted |  | Not emitted |
| 1 | Not emitted |  | Not emitted |
| 2 | Not emitted |  | Not emitted |
| 3 | Not emitted |  | Not emitted |
| 4 | Not emitted |  | Not emitted |
| 5 | Not emitted |  | Not emitted |
| 6 | Not emitted |  | Not emitted |
| 7 | Not emitted |  | Not emitted |
| 8 | 13410 | `! S-v1a restart: wall_epochs.log missing`<br>`! Abort` | Not emitted |
| 9 | 13410 | `! S-v1a restart: wall_epochs.log missing`<br>`! Abort` | Not emitted |
| 10 | 13410 | `! S-v1a restart: wall_epochs.log missing`<br>`! Abort` | Not emitted |
| 11 | 13410 | `! S-v1a restart: wall_epochs.log missing`<br>`! Abort` | Not emitted |
| 12 | Not emitted |  | Not emitted |
| 13 | Not emitted |  | Not emitted |
| 14 | Not emitted |  | Not emitted |
| 15 | Not emitted |  | Not emitted |

## ctrlG rank 0 startup

The step-0 vmax line is a diagnostic from lip_glue.c. The maximum starts at zero and its indices start at (-1,-1); only a strictly positive sampled speed replaces those defaults. ctrlG advanced beyond startup.

```text
! lip vmax: step 0 [i,j=-1,-1] |v|=0.000e+000 m/s vr=0.000e+000 vz=0.000e+000 rho=0.000e+000 T=0.000e+000
```

First 40 lines verbatim

```text

   ___  __   __  ____________   
  / _ \/ /  / / / /_  __/ __ \ 
 / ___/ /__/ /_/ / / / / /_/ /  
/_/  /____/\____/ /_/  \____/   
=============================    v. 4.4-patch4 (Jun 2026)  

> System:

  sysconf.out file not found... 

  - Basic data type size (Bytes):
    o sizeof (char)     = 1
    o sizeof (uchar)    = 1
    o sizeof (uint16_t) = 2
    o sizeof (short)    = 2
    o sizeof (ushort)   = 2
    o sizeof (int)      = 4
    o sizeof (long)     = 4
    o sizeof (*int)     = 8
    o sizeof (float)    = 4
    o sizeof (double)   = 8
    o sizeof (*double)  = 8

  - Structure data type (Bytes):
    o sizeof (cmdLine)    = 64
    o sizeof (Data)       = 272
    o sizeof (Grid)       = 1024
    o sizeof (Float_Vect) = 12
    o sizeof (Image)      = 856
    o sizeof (Output)     = 1768
    o sizeof (RGB)        = 3
    o sizeof (Runtime)    = 47008
    o sizeof (Restart)    = 128
    o sizeof (timeStep)   = 144
    o sizeof (RBox)       = 112
    o sizeof (State)      = 128
    o sizeof (Sweep)      = 568

> Local time:       Fri Dec 18 20:09:02 2026
```
