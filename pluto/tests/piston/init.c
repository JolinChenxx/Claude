/* S-v1a gate 3 (PREREG S-v1a amendment B): planar axial piston on the cylindrical grid, through the production path
 * (pluto/lip/wall_move.c: v2 table reader, geometry epoch, conservative transaction, piston flux hook, wall-frame
 * mirror). Ideal gas gamma 1.4, rho0 = 1, c0 = 1, p0 = 1/gamma, uniform passive Cu fraction 0.25, gas at rest.
 * The piston mask/velocity come from lip_tables/wall.bin (make_table.py). piston.log: per analysis step the gas
 * inventories (mass, Cu, z momentum, energy; per radian) and the wall ledgers. */
#include "pluto.h"
extern void lip_wall_epoch(Data *d, Grid *grid);
extern int lip_wall_solid_committed(int i, int j);
extern double lip_wall_ledger[5], lip_wall_tx[14];
extern long lip_wall_moving_faces;

int lip_control_solid(Grid *grid, int i, int j, double t) { (void)grid; (void)i; (void)j; (void)t; return 0; }
void lip_crater_depth(double t, double *D, double *R) { (void)t; *D = -1.0e30; *R = 0.0; }   /* no control crater */
extern void lip_wall_terminal(Grid *grid);

void Init(double *v, double x1, double x2, double x3)
{
  (void)x1; (void)x2; (void)x3;
  g_gamma = 1.4;
  v[RHO] = 1.0; v[VX1] = 0.0; v[VX2] = 0.0; v[PRS] = 1.0 / 1.4; v[TRC] = 0.25;
  { const char *e = getenv("PISTON_V0"); if (e) { v[VX2] = atof(e); v[VX1] = 0.5 * atof(e); } }   /* leak test: flow onto static walls */
  { const char *e = getenv("STATIC_VZ"); if (e) { v[VX2] = atof(e); v[VX1] = 0.0; } }               /* gate 2.2 inflow */
}

void InitDomain(Data *d, Grid *grid) { (void)d; (void)grid; }

/* gate 2.2 static wall (thick): the bottom block z < 0 plus a 3-cell-thick ledge 0.30 <= z < 0.3075, r < 0.02 */
int static_wall(double r, double z) { return z < 0.0 || (z >= 0.30 && z < 0.3075 && r < 0.02); }

void Analysis(const Data *d, Grid *grid)
{
  static FILE *fp = NULL;
  if (fp == NULL) { fp = fopen("piston.log", "w"); fprintf(fp, "t mass cu mz energy I_r I_z work Pw_floor covers uncovers created failed c2p_fail max_res tx moving_faces\n"); }
  lip_wall_terminal(grid);
  double m = 0, cu = 0, mz = 0, e = 0;
  int i, j, k = 0;
  extern int lip_wall_table_on(void);
  int legacy = !lip_wall_table_on() && getenv("STATIC_WALL") != NULL;
  DOM_LOOP(k, j, i) {
    if (legacy ? static_wall(grid->x[IDIR][i], grid->x[JDIR][j]) : lip_wall_solid_committed(i, j)) continue;
    double dV = grid->dV[k][j][i], rho = d->Vc[RHO][k][j][i], vz = d->Vc[VX2][k][j][i], vr = d->Vc[VX1][k][j][i];
    m += rho * dV; cu += rho * d->Vc[TRC][k][j][i] * dV; mz += rho * vz * dV;
    e += (d->Vc[PRS][k][j][i] / (g_gamma - 1.0) + 0.5 * rho * (vz * vz + vr * vr)) * dV;
  }
  fprintf(fp, "%.10e %.15e %.15e %.15e %.15e %.15e %.15e %.15e %g %g %g %g %g %g %g %g %ld\n", g_time, m, cu, mz, e,
          lip_wall_ledger[0], lip_wall_ledger[1], lip_wall_ledger[2], lip_wall_ledger[3], lip_wall_tx[0], lip_wall_tx[1],
          lip_wall_tx[2], lip_wall_tx[3], lip_wall_tx[4], lip_wall_tx[5], lip_wall_tx[6], lip_wall_moving_faces);
  fflush(fp);
}

void UserDefBoundary(const Data *d, RBox *box, int side, Grid *grid)
{
  (void)box;
  if (side != 0) return;
  lip_wall_epoch((Data *)d, grid);
  int i, j, k = 0, nv;
  double v0[NVAR];
  extern int lip_wall_table_on(void);
  int legacy = !lip_wall_table_on() && getenv("STATIC_WALL") != NULL;   /* gate 2.2: same static wall, no table */
  TOT_LOOP(k, j, i) {
    int sol = legacy ? static_wall(grid->x[IDIR][i], grid->x[JDIR][j]) : lip_wall_solid_committed(i, j);
    if (sol) {
      d->flag[k][j][i] |= FLAG_INTERNAL_BOUNDARY;
      Init(v0, grid->x[IDIR][i], grid->x[JDIR][j], 0.0);
      NVAR_LOOP(nv) d->Vc[nv][k][j][i] = v0[nv];
    } else d->flag[k][j][i] &= ~FLAG_INTERNAL_BOUNDARY;
  }
}
