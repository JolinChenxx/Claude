/* lip_rollback.c -- see lip_rollback.h. Every module keeps its own state (lip_*_state); PLUTO's is kept here. */
#include "lip_rollback.h"
#include "lip_sync.h"
#include <stdlib.h>
#include <string.h>

static int open_, replay, resumed, due;   /* interval running; pass with output; state just brought back; output is owed */

int  lip_rollback_quiet(void) { return open_ && !replay; }
void lip_rollback_due(void)   { due = 1; }

void lip_keep(void **copy, void *live, size_t n, int restore)
{
  if (*copy == NULL && (*copy = malloc(n)) == NULL) { printLog("! lip_rollback: out of memory\n"); QUIT_PLUTO(1); }
  memcpy(restore ? live : *copy, restore ? *copy : live, n);
}

static void state(Data *d, timeStep *Dts, char *first, char *last, int restore)
{
  static void *V, *t, *dt, *n, *D, *f, *l;
  lip_keep(&V, d->Vc[0][0][0], sizeof(double) * NVAR * NX3_TOT * NX2_TOT * NX1_TOT, restore);   /* ghosts included; Uc and flags follow from it */
  lip_keep(&t, &g_time, sizeof g_time, restore); lip_keep(&dt, &g_dt, sizeof g_dt, restore);
  lip_keep(&n, &g_stepNumber, sizeof g_stepNumber, restore);
  lip_keep(&D, Dts, sizeof *Dts, restore);       /* cmax is reset in every step */
  lip_keep(&f, first, 1, restore); lip_keep(&l, last, 1, restore);
  lip_glue_state(restore); lip_wall_state(restore); lip_gasbins_state(restore); lip_sync_state(restore);
}

/* The interval ends at time t [s]: 1 if it is run again, as the next trial or to write the output of the accepted one. */
static int close_trial(Data *d, timeStep *Dts, char *first, char *last, double t)
{
  int again = lip_sync_trial(t, replay);
  if (!again && !replay && due) { replay = again = 1; }
  if (again) { state(d, Dts, first, last, 1); resumed = 1; }
  else open_ = replay = 0;
  due = 0;
  return again;
}

/* the conditions of CheckForOutput and CheckForAnalysis inside a run */
static int output_due(Runtime *q)
{
  const double t = g_time, t1 = g_time + g_dt;
  for (int n = 0; n < MAX_OUTPUT_TYPES; n++) {
    Output *o = q->output + n;
    if (o->dclock > 0.0) { printLog("! lip_rollback: output by wall-clock time cannot be repeated\n"); QUIT_PLUTO(1); }
    if ((o->dt > 0.0 && (int)(t1 / o->dt) != (int)(t / o->dt)) || (o->dn > 0 && g_stepNumber % o->dn == 0)) return 1;
  }
  return (q->anl_dt > 0.0 && ((int)(t1 / q->anl_dt) != (int)(t / q->anl_dt) || fabs(t - q->tstop) < 1.e-9)) ||
         (q->anl_dn > 0 && g_stepNumber % q->anl_dn == 0);
}

int lip_rollback_step(Data *d, timeStep *Dts, Runtime *runtime, Grid *grid, char *first, char *last)
{
  if (!lip_sync_rollback()) return 1;
  if (!resumed && open_ && lip_sync_due(g_dt)) close_trial(d, Dts, first, last, g_time * LIP_TIME_SI);
  if (resumed) return 0;                      /* the output of the first step of an interval precedes the saved state */
  if (!lip_rollback_quiet()) return 1;
  if (output_due(runtime)) due = 1;
  return 0;
}

void lip_rollback_open(Data *d, timeStep *Dts, Grid *grid, char *first, char *last)
{
  if (!lip_sync_rollback()) return;
  if (!resumed && !open_) {
    if (!lip_sync_due(g_dt)) { printLog("! lip_rollback: a step without an interval\n"); QUIT_PLUTO(1); }
    lip_sync_open(grid, g_dt);
    state(d, Dts, first, last, 0);
    open_ = 1; due = 0;
  }
  resumed = 0;
}

int lip_rollback_end(Data *d, timeStep *Dts, Grid *grid, char *first, char *last)
{
  (void)grid;
  if (!lip_sync_rollback() || !open_ || !lip_sync_ended()) return 0;
  if (close_trial(d, Dts, first, last, g_time * LIP_TIME_SI)) return 1;
  lip_sync_final();
  return 0;
}
