/* lip_sync.h -- step-synchronous target-gas coupling (docs/SYNC_COUPLING.md); active only when lip_tables/sync.txt exists. */
#ifndef LIP_SYNC_H
#define LIP_SYNC_H
#include "lip_glue.h"
#include "lip_gasbins.h"
#include "lip_sync_io.h"
int  lip_sync_on(void);
void lip_sync_init(void);                                      /* connect; lip_src = full table, only row 0 filled */
void lip_sync_advance(Grid *grid, double dt);                  /* start of LipSource: fetch the rows [t, t+dt] needs */
void lip_sync_book(int what, int i, double value);             /* ledger of column i since the last request; no-op when off */
void lip_sync_sample(const double *trans, const double *pw, Grid *grid, double dt);   /* end of the columns: this step's feedback */
void lip_knots_init(void);                                     /* table runs: crater_knots.bin (t, D, R per source row), if present */
int  lip_sync_geom(double t_ns, double *D, double *R);         /* 1 and um if received rows or crater_knots.bin set the crater, else 0 */
/* iteration inside an interval (lip_rollback.c) */
int  lip_sync_rollback(void);                                  /* 1 if sync.txt has rollback 1 */
int  lip_sync_due(double dt);                                  /* 1 if the step [t, t+dt] needs a row not received yet */
void lip_sync_open(Grid *grid, double dt);                     /* fetch the rows of a new interval with the accepted means */
int  lip_sync_trial(double t, int replay);                     /* close the trial at t [s]; 1: run it again with new rows. replay: must repeat the accepted sums */
int  lip_sync_ended(void);                                     /* 1 at the end of the source table */
void lip_sync_final(void);
void lip_sync_state(int restore);
#endif
