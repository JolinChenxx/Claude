/* lip_wall_io.c -- see lip_wall_io.h.
 * lip_tables/wall_jump.txt: accommodation coefficient (registry wall_accommodation_air). lip_tables/wall_air.bin
 * (lipsim.tables.wall_air): km_share, N_N2, N_O2, N_NO [1/kg of gas], kappa (copy of the parent opt.bin field), then a
 * trailer "WALLAIR1 <sha256 of the parent opt.bin>".
 * walljump.bin (f8, little endian): nc, width [ns], r_support [m], alpha; r[nc], dr[nc] [m]; one record per bin: index, t0, t1
 * [ns], then the COLS below, nc values each. Columns with r > r_support see the exterior (T_AMB). */
#include "lip_wall_io.h"
#include "lip_sync.h"
#include <string.h>

enum { MOL_J, OTHER_J, MOL_HELD_J, OTHER_HELD_J,            /* heat gas -> floor; withheld by the energy limit */
       TW, TG, JUMP, SPEED, INTACT, COLS };                 /* time means: K, K, jump length / delta, v_z / sqrt(2kT/m_N2), molecular share of the air mass */
static LipTable air;
static int f_share, f_n[3];
static double alpha, *step[COLS];

int lip_wall_on(void)
{
  static int on = -1;
  if (on < 0) { FILE *fp = fopen("lip_tables/wall_jump.txt", "r"); on = fp != NULL; if (fp) fclose(fp); }
  return on;
}

static void fail(const char *why) { printLog("! lip wall jump: %s\n", why); QUIT_PLUTO(1); }

static void init(void)
{
  const char *path = "lip_tables/wall_air.bin", *names[3] = {"N_N2", "N_O2", "N_NO"};
  char sha[65] = "";
  FILE *fp = fopen("lip_tables/wall_jump.txt", "r");
  if (!fp || fscanf(fp, "%lf", &alpha) != 1 || !(alpha >= 0.0 && alpha <= 1.0)) fail("wall_jump.txt needs a coefficient in [0, 1]");
  fclose(fp);
  if (lip_table_read(path, &air)) fail("cannot read wall_air.bin");
  if (!(fp = fopen(path, "rb")) || fseek(fp, -74L, SEEK_END) || fscanf(fp, "WALLAIR1 %64s", sha) != 1) fail("wall_air.bin is not version 1");
  fclose(fp);
  f_share = lip_table_field(&air, "km_share");
  int kap = lip_table_field(&air, "kappa"), old = lip_table_field(&lip_opt, "kappa"), same = f_share >= 0 && kap >= 0 && old >= 0;
  for (int s = 0; s < 3; s++) same = same && (f_n[s] = lip_table_field(&air, names[s])) >= 0;
  size_t size = 8;
  for (int a = 0; a < 3 && same; a++) {
    same = air.n[a] == lip_opt.n[a] && !memcmp(air.ax[a], lip_opt.ax[a], 8 * air.n[a]);
    size *= air.n[a];
  }
  if (!same || memcmp(air.f[kap], lip_opt.f[old], size)) fail("wall_air.bin was not made for this opt.bin");
  if (lip_sync_on()) fail("not available with the synchronous coupling");
  if (g_time != 0.0) fail("the heat record must start at t = 0 (no restart)");
  for (int c = 0; c < COLS; c++) step[c] = calloc(NX1_TOT, sizeof(double));
  printLog("> lip: floor temperature jump for molecular air, alpha = %g, parent opt.bin %s\n", alpha, sha);
}

double lip_wall_share(double rho, double T, double Y)
{
  if (step[0] == NULL) init();
  return lip_interp(&air, f_share, log10(rho), log10(T), Y, 0);
}

double lip_wall_cell(int i, double rho, double T, double Y, double vz, double kappa, double Tw, double dt, double dz, double dV, double available)
{
  const double kB = 1.380649e-23, amu = 1.66053906660e-27, A[3] = {2 * 14.007, 2 * 15.999, 14.007 + 15.999};   /* registry */
  double n[3], air_kg = 0.0, delta = 0.5 * dz, km = kappa * lip_wall_share(rho, T, Y), Wm, Wo, Tn, scale;
  for (int s = 0; s < 3; s++) {
    n[s] = rho * lip_interp(&air, f_n[s], log10(rho), log10(T), Y, 0);
    air_kg += n[s] * A[s] * amu;
  }
  double h = lip_wall_hfm(alpha, T, n);
  double am = lip_wall_series(km, h, delta) * dt / dz, ao = (kappa - km) / delta * dt / dz;
  if (lip_wall_step(&lip_eos, rho, T, Y, 1, &Tw, &am, &ao, available, &Wm, &Wo, &Tn, &scale)) fail("no temperature bracket in a floor cell");
  double held = scale < 1.0 ? 1.0 - scale : 0.0;            /* withheld part of the trial heat */
  step[MOL_J][i] = -Wm * dV; step[OTHER_J][i] = -Wo * dV;
  step[MOL_HELD_J][i] = held * am * (Tn - Tw) * dV; step[OTHER_HELD_J][i] = held * ao * (Tn - Tw) * dV;
  step[TW][i] = Tw; step[TG][i] = T;
  step[JUMP][i] = h > 0.0 ? km / (h * delta) : 0.0;
  step[SPEED][i] = vz / sqrt(2.0 * kB * T / (A[0] * amu));
  step[INTACT][i] = Y < 1.0 ? air_kg / (rho * (1.0 - Y)) : 0.0;
  return Wm + Wo;
}

void lip_wall_book_other(int i, double T, double Tw, double J, double held)
{
  step[OTHER_J][i] = J; step[OTHER_HELD_J][i] = held; step[TW][i] = Tw; step[TG][i] = T;
}

void lip_wall_bins(Grid *grid, double dt)
{
  static double *acc = NULL, *sum;
  static int nc, shift, bin;
  const double width = 0.5;                                  /* ns, num: bin of the registered heat histories */
  int i, c;
  FILE *fp;
  if (step[0] == NULL) init();
  if (acc == NULL) {
    nc = grid->np_int_glob[IDIR];
    shift = grid->beg[IDIR] - grid->gbeg[IDIR] - IBEG;
    acc = calloc(COLS * nc, sizeof(double)); sum = calloc(COLS * nc, sizeof(double));
    if (prank == 0) {
      double head[4] = {nc, width, lip_src.r[lip_src.nr - 1], alpha};
      if (!(fp = fopen("walljump.bin", "wb"))) fail("cannot open walljump.bin");
      fwrite(head, 8, 4, fp);
      for (i = 0; i < nc; i++) { double r = grid->x_glob[IDIR][grid->gbeg[IDIR] + i] * LIP_LEN_SI; fwrite(&r, 8, 1, fp); }
      for (i = 0; i < nc; i++) { double r = grid->dx_glob[IDIR][grid->gbeg[IDIR] + i] * LIP_LEN_SI; fwrite(&r, 8, 1, fp); }
      fclose(fp);
    }
  }
  const double end = g_time + dt, tstop = RuntimeGet()->tstop;
  const int last = end >= tstop * (1.0 - 1.0e-9);
  for (double t = g_time; t < end; ) {
    double edge = (bin + 1) * width, close = last && end < edge + 1.0e-9 * width ? end : edge, stop = fmin(end, close);
    for (c = 0; c < COLS; c++) IDOM_LOOP(i) acc[c * nc + i + shift] += step[c][i] * (stop - t) / (c < TW ? dt : 1.0);
    t = stop;
    if (stop < close) continue;
    memcpy(sum, acc, COLS * nc * sizeof(double));
#ifdef PARALLEL
    MPI_Allreduce(acc, sum, COLS * nc, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
#endif
    if (prank == 0) {
      double head[3] = {bin, bin * width, close};
      for (i = TW * nc; i < COLS * nc; i++) sum[i] /= head[2] - head[1];
      fp = fopen("walljump.bin", "ab");
      if (!fp || fwrite(head, 8, 3, fp) != 3 || fwrite(sum, 8, COLS * nc, fp) != (size_t)(COLS * nc) || fclose(fp)) fail("walljump.bin: write failed");
    }
    memset(acc, 0, COLS * nc * sizeof(double));
    bin++;
  }
  for (c = 0; c < COLS; c++) memset(step[c], 0, NX1_TOT * sizeof(double));   /* solid floor cells exchange nothing */
}
