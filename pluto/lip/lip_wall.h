/* lip_wall.h -- floor heat exchange with a temperature jump for molecular air (docs/WALL_JUMP.md).
 * Kernels (lip_wall.c): pure C99, SI. PLUTO side (lip_wall_io.c): active only when lip_tables/wall_jump.txt exists. */
#ifndef LIP_WALL_H
#define LIP_WALL_H
#include "lip_tables.h"

/* free-molecular conductance [W/m^2/K], [2a/(2-a)] sum_s n_s sqrt(kT/(2 pi m_s)) 3k; n = N2, O2, NO [1/m^3] */
double lip_wall_hfm(double alpha, double T, const double n[3]);
/* conductance of the gas path delta/km in series with the jump 1/hfm; 0 if either factor vanishes */
double lip_wall_series(double km, double hfm, double delta);
/* One gas cell against n supports: rho [e(T') - e(T)] = -sum_i (am_i + ao_i)(T' - Tw_i), am and ao in J/m^3/K (molecular
 * and other channels). Net cooling beyond `available` [J/m^3] scales every term by one ratio (*scale).
 * Wm, Wo: applied heat into the gas [J/m^3]. Returns nonzero if e(T) does not bracket a root. */
int lip_wall_step(const LipEOS *eos, double rho, double T, double Y, int n, const double *Tw, const double *am, const double *ao,
                  double available, double *Wm, double *Wo, double *Tnew, double *scale);
#endif
