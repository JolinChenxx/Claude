/* slug_loop.c -- test driver of docs/SLUG_LOOP.md: a planar liquid slug that closes the loop around the S-v1a sharp wall.
 * It includes the unmodified wall_move.c, so it can supply the wall mask and velocity in memory instead of lip_tables/wall.bin.
 * Compiled in place of wall_move.o. Without slug.txt every function below is passive and the wall code is the original one. */
#define lip_wall_flux lip_wall_flux_base
#include "wall_move.c"
#undef lip_wall_flux

void lip_wall_flux(const Sweep *sweep, int beg, int end, double dt, Grid *grid);
int slug_on(void);
void slug_exchange(const Data *d, Grid *grid);
void slug_frame(Grid *grid);

double slug_end_impulse = 0.0;                        /* on the gas at z = z_beg, per radian */
static int on = -1, M, mode;                          /* mode: 0 lag, 1 midpoint, 2 prescribed V0 */
static double mass, pb, V0, X0, dts, X, V, w, tn, Iz, Wk;
static long done = -1;
static FILE *out = NULL;

void lip_wall_flux(const Sweep *sweep, int beg, int end, double dt, Grid *grid)
{
  lip_wall_flux_base(sweep, beg, end, dt, grid);
  if (on == 1 && g_dir == JDIR && beg == JBEG - 1)
    slug_end_impulse += (sweep->flux[beg][MXn] + sweep->press[beg]) * grid->x[IDIR][g_i] * grid->dx[IDIR][g_i]
                        * ((TIME_STEPPING == RK2) ? 0.5 : 1.0) * dt;
}

int slug_on(void)
{
  if (on >= 0) return on;
  FILE *fp = fopen("slug.txt", "r");
  on = fp != NULL;
  if (!on) return 0;
  if (fscanf(fp, "%d %d %lf %lf %lf %lf %lf", &mode, &M, &dts, &mass, &pb, &V0, &X0) != 7) { printLog("! slug.txt\n"); QUIT_PLUTO(1); }
  fclose(fp);
  return on;
}

/* w goes through the float32 table field of the wall code: use the same rounded value for the position */
static double as_table(double u) { return (double)(float)(u * 1.0e3) * 1.0e-3; }

static void line(double J, double W, double D, double R)
{
  fprintf(out, "%ld %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g\n", g_stepNumber, g_time, X, V, w, J, W, D, R);
  fflush(out);
}

/* start of step 0 and of every M-th step, and at the end of the run (from Analysis): slug momentum and next wall velocity */
void slug_exchange(const Data *d, Grid *grid)
{
  if (!slug_on() || g_stepNumber == done || g_stepNumber % M) return;
  const double A = 0.5 * pow(grid->xend_glob[IDIR], 2.0);     /* per radian */
  if (done < 0) {
    int j = JBEG;
    while (j < JEND && grid->x[JDIR][j + 1] < X0) j++;
    const double J = d->Vc[PRS][0][j][IBEG] * M * dts;        /* initial gas pressure at the slug */
    X = X0; V = V0; tn = g_time;
    w = as_table(mode == 1 ? V + 0.5 * (J - pb * M * dts) / mass : V);
    out = fopen("slug.log", "w");
    fprintf(out, "# step t_ns X_um V_kms w_next J_interval W_interval D_ns R_interval (per area, code units)\n");
    line(0.0, 0.0, 0.0, 0.0);
  } else {
    const double D = g_time - tn, J = -(lip_wall_ledger[1] - Iz) / A, W = -(lip_wall_ledger[2] - Wk) / A;
    const double dV = (J - pb * D) / mass, wold = w, Vold = V;
    X += wold * D;
    if (mode != 2) V += dV;
    const double R = (J - pb * D) * (wold - 0.5 * (Vold + V));
    w = as_table(mode == 1 ? V + 0.5 * dV : V);
    tn = g_time;
    line(J, W, D, R);
  }
  Iz = lip_wall_ledger[1]; Wk = lip_wall_ledger[2];
  done = g_stepNumber;
}

/* before the epoch of every step: solid where z > X(t) */
void slug_frame(Grid *grid)
{
  if (!slug_on()) return;
  if (tab_on != 1) {
    tab_on = 1; tab_nr = grid->np_int_glob[IDIR]; tab_nz = grid->np_int_glob[JDIR]; tab_nt = 1 << 30; tab_t0 = 0.0; tab_dt = 1.0;
    lip_wall_rc = malloc(tab_nr * sizeof(double)); lip_wall_zc = malloc(tab_nz * sizeof(double));
    for (int i = 0; i < tab_nr; i++) lip_wall_rc[i] = grid->x_glob[IDIR][grid->gbeg[IDIR] + i];
    for (int j = 0; j < tab_nz; j++) lip_wall_zc[j] = grid->x_glob[JDIR][grid->gbeg[JDIR] + j];
    fr_mask = malloc((size_t)tab_nr * tab_nz);
    fr_wz = malloc((size_t)tab_nr * tab_nz * sizeof(float)); fr_wr = calloc((size_t)tab_nr * tab_nz, sizeof(float));
  }
  const double Xt = X + w * (g_time - tn);
  for (int j = 0; j < tab_nz; j++) for (int i = 0; i < tab_nr; i++) {
    const size_t q = (size_t)j * tab_nr + i;
    fr_mask[q] = lip_wall_zc[j] > Xt;
    fr_wz[q] = fr_mask[q] ? (float)(w * 1.0e3) : 0.0f;
  }
  fr_k = frame_of(g_time);                                    /* marks the frame as loaded: the file reader is not used */
}
