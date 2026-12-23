/* lip_rollback.h -- iteration inside each coupling interval (docs/SYNC_ROLLBACK.md); active only with "rollback 1" in sync.txt. */
#ifndef LIP_ROLLBACK_H
#define LIP_ROLLBACK_H
#include "lip_glue.h"
/* The three hooks of main.c. Without rollback: 1, nothing, 0. */
int  lip_rollback_step(Data *d, timeStep *Dts, Runtime *runtime, Grid *grid, char *first, char *last);   /* top of a step, dt known. 0: no output now */
void lip_rollback_open(Data *d, timeStep *Dts, Grid *grid, char *first, char *last);   /* after the output: rows for a new interval, state saved */
int  lip_rollback_end(Data *d, timeStep *Dts, Grid *grid, char *first, char *last);    /* after the last step. 1: go on, an interval is repeated */
int  lip_rollback_quiet(void);         /* 1 during a trial: nothing may be written */
void lip_rollback_due(void);           /* something should have been written: the accepted trial is run once more with output */
void lip_keep(void **copy, void *live, size_t n, int restore);   /* save n bytes of live, or bring them back */
#endif
