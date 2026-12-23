/* init.c -- reduced two-way verification problem of docs/SLUG_LOOP.md (planar gas column closed by a liquid slug) */
#include "pluto.h"
extern void lip_wall_epoch(Data *d, Grid *grid);
extern int lip_wall_solid_committed(int i, int j);
extern double lip_wall_ledger[5], lip_wall_tx[14], slug_end_impulse;
extern void lip_wall_terminal(Grid *grid);
extern void slug_exchange(const Data *d, Grid *grid);
extern void slug_frame(Grid *grid);
int lip_control_solid_global(Grid *grid, int i, int j, double t);
double lip_control_wall_time(void);
void lip_crater_depth(double t, double *D, double *R);

int lip_control_solid_global(Grid *grid, int i, int j, double t) { (void)grid; (void)i; (void)j; (void)t; return 0; }
double lip_control_wall_time(void) { return g_time; }
void lip_crater_depth(double t, double *D, double *R) { (void)t; *D = -1.0e30; *R = 0.0; }

void Init(double *v, double x1, double x2, double x3)
{
  (void)x1; (void)x2; (void)x3;
  g_gamma = 5.0 / 3.0;
  v[RHO] = 10.70; v[VX1] = 0.0; v[VX2] = 0.0; v[PRS] = 14.0; v[TRC] = 0.25;
}

void InitDomain(Data *d, Grid *grid) { (void)d; (void)grid; }

void Analysis(const Data *d, Grid *grid)
{
  static FILE *fp = NULL;
  int i, j, k = 0;
  double m = 0.0, mz = 0.0, e = 0.0;
  if (fp == NULL) { fp = fopen("gas.log", "w"); fprintf(fp, "# step t mass mz energy I_z work I_end Pw_floor created failed c2p max_res covers uncovers (per radian)\n"); }
  slug_exchange(d, grid);
  lip_wall_terminal(grid);
  DOM_LOOP(k, j, i) {
    if (lip_wall_solid_committed(i, j)) continue;
    const double dV = grid->dV[k][j][i], rho = d->Vc[RHO][k][j][i], vz = d->Vc[VX2][k][j][i], vr = d->Vc[VX1][k][j][i];
    m += rho * dV; mz += rho * vz * dV;
    e += (d->Vc[PRS][k][j][i] / (g_gamma - 1.0) + 0.5 * rho * (vz * vz + vr * vr)) * dV;
  }
  fprintf(fp, "%ld %.17g %.17g %.17g %.17g %.17g %.17g %.17g %g %g %g %g %g %g %g\n", g_stepNumber, g_time, m, mz, e, lip_wall_ledger[1],
          lip_wall_ledger[2], slug_end_impulse, lip_wall_ledger[3], lip_wall_tx[2], lip_wall_tx[3], lip_wall_tx[4], lip_wall_tx[5], lip_wall_tx[0], lip_wall_tx[1]);
  fflush(fp);
}

void UserDefBoundary(const Data *d, RBox *box, int side, Grid *grid)
{
  int i, j, k = 0, nv;
  double v0[NVAR];
  static long step = -1;
  (void)box;
  if (side != 0) return;
  if (g_stepNumber != step) { slug_exchange(d, grid); slug_frame(grid); step = g_stepNumber; }
  lip_wall_epoch((Data *)d, grid);
  TOT_LOOP(k, j, i) {
    if (lip_wall_solid_committed(i, j)) {
      d->flag[k][j][i] |= FLAG_INTERNAL_BOUNDARY;
      Init(v0, grid->x[IDIR][i], grid->x[JDIR][j], 0.0);
      NVAR_LOOP(nv) d->Vc[nv][k][j][i] = v0[nv];
    } else d->flag[k][j][i] &= ~FLAG_INTERNAL_BOUNDARY;
  }
}
