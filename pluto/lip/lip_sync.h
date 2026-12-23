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
#endif
