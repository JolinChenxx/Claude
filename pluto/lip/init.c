/* init.c -- lipsim v0: ambient air at rest; physics in LipSource (split_source.c). */
#include "lip_glue.h"

static double rho_amb = -1.0;

static double ambient_density(void)
{
  /* rho such that p(rho, T_AMB, Y=0) = P_AMB (bisection in log rho on the table) */
  double lo = -5.0, hi = 3.0;
  lip_init();
  for (int it = 0; it < 200; it++) {
    double mid = 0.5 * (lo + hi);
    double p = lip_eos_p(&lip_eos, pow(10.0, mid), g_inputParam[T_AMB], 0.0);
    if (p > g_inputParam[P_AMB]) hi = mid; else lo = mid;
  }
  return pow(10.0, 0.5 * (lo + hi));
}

void Init(double *v, double x1, double x2, double x3)
{
  (void)x1; (void)x2; (void)x3;
  if (rho_amb < 0.0) rho_amb = ambient_density();
  v[RHO] = rho_amb / LIP_RHO_SI;
  v[VX1] = 0.0;
  v[VX2] = 0.0;
  v[PRS] = g_inputParam[P_AMB] / LIP_PRS_SI;
  v[TRC] = 0.0;
#if NTRACER > 1
  v[TRC + 1] = 0.0;
#endif
}

/* v1y far-field continuation (PREREG 2026-11-30 'long-time shock'): if remap_in/remap.txt exists, the primitive fields
 * are read from remap_in/<var>.dbl on remap_in/grid0.out (written by scripts/farfield_setup.py, conservative average of
 * an earlier run's snapshot) and the clock starts at that snapshot's time. Without the file nothing changes (= v1x). */
void InitDomain(Data *d, Grid *grid)
{
  FILE *fp = fopen("remap_in/remap.txt", "r");
  if (fp == NULL) return;
  double t0 = 0.0;
  if (fscanf(fp, "%lf", &t0) != 1) { fclose(fp); printLog("! v1y: remap_in/remap.txt unreadable\n"); QUIT_PLUTO(1); }
  fclose(fp);
  const char *names[] = {"rho", "vx1", "vx2", "prs", "tr1", "tr2"};
  int vars[] = {RHO, VX1, VX2, PRS, TRC, TRC + 1};
  int nv = (NTRACER > 1) ? 6 : 5;
  int i, j, k;
  for (int n = 0; n < nv; n++) {
    char fn[64];
    sprintf(fn, "remap_in/%s.dbl", names[n]);
    int id = InputDataOpen(fn, "remap_in/grid0.out", "little", 0, CENTER);
    DOM_LOOP(k, j, i) d->Vc[vars[n]][k][j][i] = InputDataInterpolate(id, grid->x[IDIR][i], grid->x[JDIR][j], grid->x[KDIR][k]);
    InputDataClose(id);
  }
  g_time = t0;
  print("> v1y: initial state read from remap_in/, t0 = %g\n", t0);
}

void Analysis(const Data *d, Grid *grid) { lip_analysis(d, grid); }

/* v1x crater + melt crown (PREREG 2026-11-30 'crater collimation'). The z = 0 face of the domain is the crater floor.
 * Solid: (r >= R_c and z < D) or (R_c <= r < R_c + W and z < D + h(t)), with h(t) the measured spatter-top height on the
 * solver clock (lip_tables/crown.txt: t_ns h_um). Solid cells mirror the nearest fluid cell across the nearest wall face
 * with the normal velocity reversed (reflective wall) and are flagged as internal boundary. */
static int crown_n = -1;
static double crown_t[1024], crown_h[1024];

static double crown_height(double t_ns)
{
  if (crown_n < 0) {
    crown_n = 0;
    FILE *fp = fopen("lip_tables/crown.txt", "r");
    if (fp != NULL) {
      while (crown_n < 1024 && fscanf(fp, "%lf %lf", &crown_t[crown_n], &crown_h[crown_n]) == 2) crown_n++;
      fclose(fp);
    }
    if (crown_n == 0) { printLog("! v1x: CROWN_ON but lip_tables/crown.txt missing or empty\n"); QUIT_PLUTO(1); }
  }
  if (t_ns <= crown_t[0]) return crown_h[0];
  for (int n = 1; n < crown_n; n++)
    if (t_ns <= crown_t[n]) return crown_h[n - 1] + (crown_h[n] - crown_h[n - 1]) * (t_ns - crown_t[n - 1]) / (crown_t[n] - crown_t[n - 1]);
  return crown_h[crown_n - 1];
}

/* v1x3 (review_1202 N2): growing crater. lip_tables/crater.txt holds t_ns D_um R_um from the target model's melt history
 * (lipsim.target.build melt_history.csv, written by lipsim.batch); depth, radius and crown wall thickness (= depth) follow it. */
static int crater_n = -1;
static double crater_t[4096], crater_D[4096], crater_R[4096];

/* v1x3 is on when lip_tables/crater.txt exists (PLUTO allows at most 32 user parameters, so no new ini parameter) */
static int crater_dyn(void)
{
  static int on = -1;
  if (on < 0) { FILE *fp = fopen("lip_tables/crater.txt", "r"); on = (fp != NULL); if (fp) fclose(fp); if (on) print("> v1x3: growing crater from lip_tables/crater.txt\n"); }
  return on;
}

static void crater_geom(double t_ns, double *D, double *R)
{
  if (crater_n < 0) {
    crater_n = 0;
    FILE *fp = fopen("lip_tables/crater.txt", "r");
    if (fp != NULL) {
      while (crater_n < 4096 && fscanf(fp, "%lf %lf %lf", &crater_t[crater_n], &crater_D[crater_n], &crater_R[crater_n]) == 3) crater_n++;
      fclose(fp);
    }
    if (crater_n == 0) { printLog("! v1x3: lip_tables/crater.txt empty or unreadable\n"); QUIT_PLUTO(1); }
  }
  if (t_ns <= crater_t[0]) { *D = crater_D[0]; *R = crater_R[0]; return; }
  for (int n = 1; n < crater_n; n++)
    if (t_ns <= crater_t[n]) {
      double f = (t_ns - crater_t[n - 1]) / (crater_t[n] - crater_t[n - 1]);
      *D = crater_D[n - 1] + f * (crater_D[n] - crater_D[n - 1]);
      *R = crater_R[n - 1] + f * (crater_R[n] - crater_R[n - 1]);
      return;
    }
  *D = crater_D[crater_n - 1]; *R = crater_R[crater_n - 1];
}

int lip_is_solid(double r, double z, double t_ns)
{
  if (g_inputParam[CROWN_ON] < 0.5) return 0;
  double D = g_inputParam[CRATER_D], Rc = g_inputParam[CRATER_R], W = g_inputParam[CROWN_W];
  if (crater_dyn()) {
    /* v1x3b (2026-12-02 fix): a growing RING wall R(t) <= r < R(t)+W(t), W = D, on a flat surface. The outer surface is
       not raised, so no gas is overwritten outside the rim (v1x3 deleted a 0.7 um air layer over the whole floor). */
    crater_geom(t_ns, &D, &Rc); W = D;
    if (D <= 0.0 || Rc <= 0.0 || r < Rc || r >= Rc + W) return 0;
    if (z < D) return 1;
    if (g_inputParam[CROWN_TB] > 0.0 && t_ns >= g_inputParam[CROWN_TB]) return 0;
    return z < D + crown_height(t_ns);
  }
  if (r < Rc) return 0;
  if (z < D) return 1;
  if (g_inputParam[CROWN_TB] > 0.0 && t_ns >= g_inputParam[CROWN_TB]) return 0;  /* v1x2: crown broken up (PREREG 2026-12-01) */
  return (r < Rc + W && z < D + crown_height(t_ns));
}

static int nearest_index(const double *x, int lo, int hi, double v)
{
  int best = lo;
  for (int n = lo; n <= hi; n++) if (fabs(x[n] - v) < fabs(x[best] - v)) best = n;
  return best;
}

void UserDefBoundary(const Data *d, RBox *box, int side, Grid *grid)
{ (void)d; (void)box; (void)side; (void)grid; }

/* Called at the end of every LipSource step (operator split): solid cells take the mirrored state, so the next hydro
 * step sees a reflective wall at the crater and crown faces. Domain cells only; the z = 0 floor keeps X2-beg reflective. */
void lip_apply_walls(Data *d, Grid *grid)
{
  if (g_inputParam[CROWN_ON] < 0.5) return;
  double D = g_inputParam[CRATER_D], Rc = g_inputParam[CRATER_R], W = g_inputParam[CROWN_W];
  if (crater_dyn()) { crater_geom(g_time, &D, &Rc); W = D; }   /* v1x3: same geometry as lip_is_solid */
  double H = D + ((g_inputParam[CROWN_TB] > 0.0 && g_time >= g_inputParam[CROWN_TB]) ? 0.0 : crown_height(g_time));
  int i, j, k, nv;
  double *xr = grid->x[IDIR], *xz = grid->x[JDIR];
  int ilo = IBEG, ihi = IEND, jlo = JBEG, jhi = JEND;
  DOM_LOOP(k, j, i) {
    double r = xr[i], z = xz[j];
    if (!lip_is_solid(r, z, g_time)) continue;
    double top = (r < Rc + W) ? H : D;          /* wall surface above this column */
    double dz_top = top - z;                    /* distance to the top face */
    double dr_in = r - Rc;                      /* distance to the inner crater face (r = Rc), only below H */
    double dr_out = ((z >= D || crater_dyn()) && z < H) ? (Rc + W) - r : 1e30;   /* outer crown face (v1x3b ring: at all heights) */
    int mi = i, mj = j, flip = JDIR;
    if (dr_in <= dz_top && dr_in <= dr_out && z < H) { mi = nearest_index(xr, ilo, ihi, 2.0 * Rc - r); flip = IDIR; }
    else if (dr_out < dz_top) { mi = nearest_index(xr, ilo, ihi, 2.0 * (Rc + W) - r); flip = IDIR; }
    else { mj = nearest_index(xz, jlo, jhi, 2.0 * top - z); }
    if (lip_is_solid(xr[mi], xz[mj], g_time)) {   /* mirror lands in solid (corner / outside the local domain): rest at ambient */
      double v0[NVAR];
      Init(v0, r, z, 0.0);
      NVAR_LOOP(nv) d->Vc[nv][k][j][i] = v0[nv];
    } else {
      NVAR_LOOP(nv) d->Vc[nv][k][j][i] = d->Vc[nv][k][mj][mi];
      if (flip == IDIR) d->Vc[VX1][k][j][i] = -d->Vc[VX1][k][mj][mi];
      else d->Vc[VX2][k][j][i] = -d->Vc[VX2][k][mj][mi];
    }
  }
}
