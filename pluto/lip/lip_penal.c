/* lip_penal.c -- volume penalisation of the gas inside above-face VOF liquid (docs/PENAL_COUPLING.md).
 * lip_tables/penal.bin (scripts/penal_table.py), little endian:
 *   "PENAL001" | int32 nt nr nz | double t0 dt eta (ns) | double rc[nr] zc[nz] (um) | int64 offset[nt]
 *   per frame: int32 n | n x { int32 cell = j*nr + i; float32 alpha, alpha*w_z, alpha*w_r (m/s) }
 * Ledger units: kg/m^3 um^3 (km/s)^n, full 2 pi. */
#include "lip_penal.h"
#if EOS != IDEAL
#include "lip_glue.h"
#else
int lip_solid_ij(Grid *grid, int i, int j);
#endif

static int on = -1, nt, nr, nz, fr = -10;
static double t0, dtf, eta;
static long long *off;
static FILE *fp;
static int *mi, *mj;                                  /* local index -> table index, -1 outside */
static double ***F0, ***F1;                           /* [alpha, alpha wz, alpha wr][j][i] of frames fr, fr + 1 */
static double **al_now, **rho_prev;
static double L[8];                                   /* I_r, I_z, work, dissipation, M_swept, M_flow */
#define TWO_PI_ (2.0 * CONST_PI)

static void die(const char *m) { printLog("! lip_penal: %s\n", m); QUIT_PLUTO(1); }

static void rd(void *p, size_t s, size_t n) { if (fread(p, s, n, fp) != n) die("short penal.bin"); }

static int match(const double *x, int n, double v, double dx)
{
  for (int k = 0; k < n; k++) if (fabs(x[k] - v) < 1.0e-3 * dx) return k;
  if (v > x[0] && v < x[n - 1]) die("table grid does not match the PLUTO grid");
  return -1;
}

static void init(Grid *grid)
{
  char magic[8]; int h[3], i, j;
  if (on >= 0) return;
  fp = fopen("lip_tables/penal.bin", "rb");
  on = fp != NULL;
  if (!on) return;
  rd(magic, 1, 8); if (memcmp(magic, "PENAL001", 8)) die("bad magic");
  rd(h, 4, 3); nt = h[0]; nr = h[1]; nz = h[2];
  rd(&t0, 8, 1); rd(&dtf, 8, 1); rd(&eta, 8, 1);
  if (nt < 2 || nr < 1 || nz < 1 || !(dtf > 0.0) || !(eta > 0.0)) die("bad header");
  double *rc = malloc(8 * nr), *zc = malloc(8 * nz);
  off = malloc(8 * nt); rd(rc, 8, nr); rd(zc, 8, nz); rd(off, 8, nt);
  mi = malloc(sizeof(int) * NX1_TOT); mj = malloc(sizeof(int) * NX2_TOT);
  for (i = 0; i < NX1_TOT; i++) mi[i] = i < IBEG || i > IEND ? -1 : match(rc, nr, grid->x[IDIR][i], grid->dx[IDIR][i]);
  for (j = 0; j < NX2_TOT; j++) mj[j] = j < JBEG || j > JEND ? -1 : match(zc, nz, grid->x[JDIR][j], grid->dx[JDIR][j]);
  free(rc); free(zc);
  F0 = ARRAY_3D(3, NX2_TOT, NX1_TOT, double); F1 = ARRAY_3D(3, NX2_TOT, NX1_TOT, double);
  al_now = ARRAY_2D(NX2_TOT, NX1_TOT, double); rho_prev = ARRAY_2D(NX2_TOT, NX1_TOT, double);
  memset(al_now[0], 0, sizeof(double) * NX2_TOT * NX1_TOT);
  print("> lip_penal: %d frames from %g ns every %g ns, eta %g ns\n", nt, t0, dtf, eta);
}

static void frame(int k, double ***F)
{
  static int *li = NULL, *lj = NULL;
  int i, j, n;
  if (li == NULL) {
    li = malloc(sizeof(int) * nr); lj = malloc(sizeof(int) * nz);
    for (i = 0; i < nr; i++) li[i] = -1;
    for (j = 0; j < nz; j++) lj[j] = -1;
    for (i = 0; i < NX1_TOT; i++) if (mi[i] >= 0) li[mi[i]] = i;
    for (j = 0; j < NX2_TOT; j++) if (mj[j] >= 0) lj[mj[j]] = j;
  }
  memset(F[0][0], 0, sizeof(double) * 3 * NX2_TOT * NX1_TOT);
#ifdef _WIN32
  if (_fseeki64(fp, off[k], SEEK_SET)) die("seek");
#else
  if (fseeko(fp, (off_t)off[k], SEEK_SET)) die("seek");
#endif
  rd(&n, 4, 1);
  for (int q = 0; q < n; q++) {
    struct { int cell; float a, z, r; } c;
    rd(&c, 16, 1);
    if (c.cell < 0 || c.cell >= nr * nz || !(c.a > 0.0f && c.a <= 1.0001f) || !isfinite(c.z) || !isfinite(c.r)) die("bad table cell");
    i = li[c.cell % nr]; j = lj[c.cell / nr];
    if (i < 0 || j < 0) continue;
    F[0][j][i] = c.a < 1.0f ? c.a : 1.0; F[1][j][i] = 1.0e-3 * c.z; F[2][j][i] = 1.0e-3 * c.r;
  }
}

double lip_penal_open(int i, int j) { return on > 0 ? 1.0 - al_now[j][i] : 1.0; }

void lip_penal_step(Data *d, double dt, Grid *grid)
{
  int i, j, k = 0;
  init(grid);
  if (!on) return;
  static int first = 1;
  double x = (g_time + dt - t0) / dtf;
  if (x > nt - 1 + 1.0e-9) die("table ends before the run");
  int n = (int)floor(x); if (n > nt - 2) n = nt - 2;
  double f = x - n;
  if (x >= 0.0 && n != fr) {
    if (n == fr + 1) { double ***t = F0; F0 = F1; F1 = t; } else frame(n, F0);
    frame(n + 1, F1); fr = n;
  }
  DOM_LOOP(k, j, i) {
    double a = 0.0, w[2] = {0.0, 0.0}, *V[4] = {&d->Vc[RHO][k][j][i], &d->Vc[VX1][k][j][i], &d->Vc[VX2][k][j][i], &d->Vc[PRS][k][j][i]};
    double dV = TWO_PI_ * grid->dV[k][j][i], rho = *V[0];
    if (x >= 0.0 && !lip_solid_ij(grid, i, j)) {
      a = (1.0 - f) * F0[0][j][i] + f * F1[0][j][i];
      if (a > 0.0) { w[0] = ((1.0 - f) * F0[2][j][i] + f * F1[2][j][i]) / a; w[1] = ((1.0 - f) * F0[1][j][i] + f * F1[1][j][i]) / a; }
    }
    if (!first) { L[4] += (a - al_now[j][i]) * rho * dV; L[5] += al_now[j][i] * (rho - rho_prev[j][i]) * dV; }
    else L[4] += a * rho * dV;
    al_now[j][i] = a; rho_prev[j][i] = rho;
    if (a <= 0.0) continue;
    double u[2] = {*V[1], *V[2]}, J[2], W, Q = lip_penal_cell(a, dt, eta, rho, w, u, J, &W);
    *V[1] = u[0]; *V[2] = u[1];
    L[0] += J[0] * dV; L[1] += J[1] * dV; L[2] += W * dV; L[3] += Q * dV;
    if (Q > 0.0) {
#if EOS == IDEAL
      *V[3] += (g_gamma - 1.0) * Q;
#else
      double v[NVAR], T; int nv;
      NVAR_LOOP(nv) v[nv] = d->Vc[nv][k][j][i];
      double rs = rho * LIP_RHO_SI, Y = lip_Y(v);
      double e = lip_eos_e(&lip_eos, rs, lip_T_from_prim(v), Y) + Q * LIP_PRS_SI / rs;
      lip_eos_T_from_e(&lip_eos, rs, e, Y, &T);
      *V[3] = lip_eos_p(&lip_eos, rs, T, Y) / LIP_PRS_SI;
#endif
    }
  }
  first = 0;
}

void lip_penal_analysis(const Data *d, Grid *grid)
{
  int i, j, k = 0;
  init(grid);
  if (!on) return;
  double s[12] = {0}, g[12];
  DOM_LOOP(k, j, i) {
    double a = al_now[j][i], dV = TWO_PI_ * grid->dV[k][j][i], rho = d->Vc[RHO][k][j][i];
    if (a <= 0.0) continue;
    s[0] += a * dV; s[1] += 1.0; s[2] += a * rho * dV; s[3] += a * rho * d->Vc[TRC][k][j][i] * dV;
#if EOS == IDEAL
    s[4] += a * d->Vc[PRS][k][j][i] / (g_gamma - 1.0) * dV;
#else
    double v[NVAR]; int nv; NVAR_LOOP(nv) v[nv] = d->Vc[nv][k][j][i];
    s[4] += a * rho * LIP_RHO_SI / LIP_PRS_SI * lip_eos_e(&lip_eos, rho * LIP_RHO_SI, lip_T_from_prim(v), lip_Y(v)) * dV;
#endif
  }
  for (i = 0; i < 6; i++) s[5 + i] = L[i];
#ifdef PARALLEL
  MPI_Allreduce(s, g, 12, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
#else
  memcpy(g, s, sizeof g);
#endif
  if (prank) return;
  static FILE *out = NULL;
  if (out == NULL) {
    out = fopen("penal.csv", g_stepNumber == 0 ? "w" : "a");
    if (out == NULL) die("cannot open penal.csv");
    fprintf(out, "t_ns,V_liq,cells,M_in,MCu_in,E_in,I_gas_r,I_gas_z,work,dissipation,M_in_motion,M_in_flow\n");
  }
  fprintf(out, "%.8e", g_time);
  for (i = 0; i < 11; i++) fprintf(out, ",%.15e", g[i]);
  fprintf(out, "\n"); fflush(out);
}
