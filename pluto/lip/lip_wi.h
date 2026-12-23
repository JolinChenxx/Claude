/* lip_wi.h -- locally implicit conduction and Cu diffusion on stiff cells (docs/WALL_IMPLICIT.md). */
#ifndef LIP_WI_H
#define LIP_WI_H
#include "pluto.h"

#if EOS == PVTE_LAW && THERMAL_CONDUCTION == RK_LEGENDRE && DIMENSIONS == 2 && NTRACER > 0
#define LIP_WI 1

typedef struct { long key; double rho, cu, eint, vol; } LipWiCell;    /* rho, rho Y, internal energy density, volume */
typedef struct { long left, right; double area, dx; } LipWiFace;      /* global cell keys; transfer is positive into left */
typedef struct { int iterations, euler, splits; } LipWiStats;

extern double lip_wi_limit_scale;                /* 1; the fixture lowers it to force cells into the set */
extern int lip_wi_max_iter;                      /* 80; the fixture lowers it to force the fallback */
int  lip_wi_on(void);
int  lip_wi_face(int dir, int i);                /* face between i and i+1 of the current sweep line handled implicitly */
void lip_wi_rates(double ***thermal, double ***copper);
int  lip_wi_select(const Data *d, double dt, const timeStep *Dts, Grid *grid);   /* number of stiff cells (global) */
void lip_wi_clear(void);
int  lip_wi_step(const Data *d, double dt, Grid *grid);                          /* 0, or 1 on every rank if refused */
void lip_wi_log(double dt, double after, int stages, int fallback);
/* cells and faces are sorted in place by key; dcu and de are per cell in that order. */
int  lip_wi_solve(int nc, LipWiCell *cell, int nf, LipWiFace *face, double h, double *dcu, double *de, LipWiStats *st);
void lip_wi_flux(const double *vl, const double *vr, double Tl, double Tr, double dx, double *k, double *g, double *dh);
#endif
#endif
