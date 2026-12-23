/* Gates P0-P6 of docs/PENAL_COUPLING.md: ideal gas, gamma 1.4, rho0 = c0 = 1, passive Cu 0.25, initial velocity (VR0, VZ0). */
#include "pluto.h"
#ifndef NO_PENAL
#include "lip_penal.h"
#endif
int lip_solid_ij(Grid *grid, int i, int j) { (void)grid; (void)i; (void)j; return 0; }
void Init(double *v, double x1, double x2, double x3)
{
  (void)x1; (void)x2; (void)x3;
  g_gamma = 1.4;
  v[RHO] = 1.0; v[VX1] = g_inputParam[VR0]; v[VX2] = g_inputParam[VZ0]; v[PRS] = 1.0 / 1.4; v[TRC] = 0.25;
}
void InitDomain(Data *d, Grid *grid) { (void)d; (void)grid; }
void UserDefBoundary(const Data *d, RBox *box, int side, Grid *grid) { (void)d; (void)box; (void)side; (void)grid; }
void Analysis(const Data *d, Grid *grid)
{
  static FILE *fp = NULL;
  int i, j, k = 0;
  double s[4] = {0};
  if (fp == NULL) { fp = fopen("gas.csv", "w"); fprintf(fp, "t,step,mass,mz,energy,cu\n"); }
  DOM_LOOP(k, j, i) {
    double dV = 2.0 * CONST_PI * grid->dV[k][j][i], rho = d->Vc[RHO][k][j][i], ur = d->Vc[VX1][k][j][i], uz = d->Vc[VX2][k][j][i];
    s[0] += rho * dV; s[1] += rho * uz * dV; s[3] += rho * d->Vc[TRC][k][j][i] * dV;
    s[2] += (d->Vc[PRS][k][j][i] / (g_gamma - 1.0) + 0.5 * rho * (ur * ur + uz * uz)) * dV;
  }
  fprintf(fp, "%.10e,%ld,%.15e,%.15e,%.15e,%.15e\n", g_time, g_stepNumber, s[0], s[1], s[2], s[3]); fflush(fp);
#ifndef NO_PENAL
  lip_penal_analysis(d, grid);
#endif
}
