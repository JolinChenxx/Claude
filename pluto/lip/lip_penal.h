/* lip_penal.h -- liquid-to-gas feedback by volume penalisation (docs/PENAL_COUPLING.md). Off without lip_tables/penal.bin. */
#ifndef LIP_PENAL_H
#define LIP_PENAL_H
#include "pluto.h"
void   lip_penal_step(Data *d, double dt, Grid *grid);           /* end of LipSource: relax to the liquid velocity at t + dt */
double lip_penal_open(int i, int j);                              /* gas fraction 1 - alpha of the last step; exactly 1 when off */
void   lip_penal_analysis(const Data *d, Grid *grid);             /* penal.csv */

/* Kernel (per volume): du/dt = (alpha/eta)(w - u) over dt. Returns the dissipated relative kinetic energy; J is the impulse
 * on the gas and *work = J.w the work of the liquid on the gas, so dE_gas = *work and d(rho e) = return value exactly. */
static inline double lip_penal_cell(double alpha, double dt, double eta, double rho, const double *w, double *u, double *J, double *work)
{
  double b = -expm1(-alpha * dt / eta), d2 = 0.0;
  *work = 0.0;
  for (int n = 0; n < 2; n++) {
    double d = w[n] - u[n];
    J[n] = rho * b * d; *work += J[n] * w[n]; d2 += d * d; u[n] += b * d;
  }
  return 0.5 * rho * d2 * b * (2.0 - b);
}
#endif
