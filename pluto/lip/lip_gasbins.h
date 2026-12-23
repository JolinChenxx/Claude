/* lip_gasbins.h -- pre-source feedback of the gas and its fixed-bin record (PREREG SYNC-1 R1 item 1). The record is written when
 * lip_tables/gasbins.txt exists (bin width in ns), with or without the synchronous coupling; it changes nothing else. */
#ifndef LIP_GASBINS_H
#define LIP_GASBINS_H
#include "lip_glue.h"
int  lip_gasbins_on(void);
const double *lip_pre_pressure(const Data *d, Grid *grid);    /* Pa per local column, first exposed gas cell, before the source */
void lip_check_samples(const double *trans, const double *pw, Grid *grid);   /* stops on an invalid single sample */
void lip_gasbins_step(const double *trans, const double *pw, Grid *grid, double dt);
void lip_gasbins_state(int restore);   /* the open bin, for the rollback */
#endif
