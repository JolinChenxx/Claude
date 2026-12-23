/* lip_gasbins.c -- see lip_gasbins.h. gasbins.bin (f8, little endian): nc, width [ns], rc[nc] [m]; then one record per bin:
 * index, t0, t1 [ns], covered time [ns], solver steps touching the bin, trans[nc], p[nc] [Pa]. The means are sums of
 * sample x overlap divided by the length of the bin; the last bin is closed at tstop. */
#include "lip_gasbins.h"
#include "lip_rollback.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int lip_gasbins_on(void)
{
  static int on = -1;
  if (on < 0) { FILE *fp = fopen("lip_tables/gasbins.txt", "r"); on = fp != NULL; if (fp) fclose(fp); }
  return on;
}

const double *lip_pre_pressure(const Data *d, Grid *grid)
{
  static double *pw = NULL;
  int i, j;
  if (pw == NULL) pw = ARRAY_1D(NX1_TOT, double);
  IDOM_LOOP(i) {
    for (j = JBEG; j <= JEND && lip_solid_ij(grid, i, j); j++) ;
    if (j > JEND) { printLog("! lip feedback: column %d is solid throughout\n", i); QUIT_PLUTO(1); }
    pw[i] = d->Vc[PRS][0][j][i] * LIP_PRS_SI;
  }
  return pw;
}

void lip_check_samples(const double *trans, const double *pw, Grid *grid)
{
  int i;
  IDOM_LOOP(i) if (!(trans[i] >= 0.0 && trans[i] <= 1.0 + 1.0e-12) || !(pw[i] > 0.0 && pw[i] < 1.0e300)) {
    printLog("! lip feedback: r = %g um, t = %g ns: transmission %g, pressure %g Pa\n", grid->x[IDIR][i], g_time, trans[i], pw[i]);
    QUIT_PLUTO(1);
  }
}

static double *acc = NULL, *sum, width, cover;   /* {trans[nc], p[nc]}: overlap sums of the open bin */
static int nc, shift, bin, steps;

void lip_gasbins_state(int restore)
{
  static void *c[4];
  static int have_bins;
  if (!restore) have_bins = acc != NULL;
  if (have_bins) {
    lip_keep(&c[0], acc, 2 * nc * sizeof(double), restore); lip_keep(&c[1], &cover, sizeof cover, restore);
    lip_keep(&c[2], &bin, sizeof bin, restore); lip_keep(&c[3], &steps, sizeof steps, restore);
  } else if (acc != NULL) { memset(acc, 0, 2 * nc * sizeof(double)); cover = 0.0; bin = steps = 0; }
}

void lip_gasbins_step(const double *trans, const double *pw, Grid *grid, double dt)
{
  int i;
  FILE *fp;
  if (acc == NULL) {
    fp = fopen("lip_tables/gasbins.txt", "r");
    if (!fp || fscanf(fp, "%lf", &width) != 1 || !(width > 0.0)) { printLog("! gasbins.txt needs the bin width in ns\n"); QUIT_PLUTO(1); }
    fclose(fp);
    if (g_time != 0.0) { printLog("! gasbins: the record must start at t = 0 (no restart)\n"); QUIT_PLUTO(1); }
    nc = grid->np_int_glob[IDIR];
    shift = grid->beg[IDIR] - grid->gbeg[IDIR] - IBEG;
    acc = calloc(2 * nc, sizeof(double)); sum = calloc(2 * nc, sizeof(double));
    if (prank == 0) {
      double head[2] = {nc, width};
      if (!(fp = fopen("gasbins.bin", "wb"))) { printLog("! cannot open gasbins.bin\n"); QUIT_PLUTO(1); }
      fwrite(head, 8, 2, fp);
      for (i = 0; i < nc; i++) { double r = grid->x_glob[IDIR][grid->gbeg[IDIR] + i] * LIP_LEN_SI; fwrite(&r, 8, 1, fp); }
      fclose(fp);
    }
  }
  const double end = g_time + dt, tstop = RuntimeGet()->tstop;
  const int last = end >= tstop * (1.0 - 1.0e-9);
  double t = g_time;
  int counted = -1;
  while (t < end) {
    double edge = (bin + 1) * width, stop = end < edge ? end : edge, ov = stop - t;
    if (last && ov < 1.0e-9 * width && cover == 0.0) break;   /* round-off sliver beyond the endpoint */
    IDOM_LOOP(i) { acc[i + shift] += trans[i] * ov; acc[nc + i + shift] += pw[i] * ov; }
    cover += ov; t = stop;
    if (counted != bin) { steps++; counted = bin; }
    if (end >= edge || last) {
      memcpy(sum, acc, 2 * nc * sizeof(double));
#ifdef PARALLEL
      MPI_Allreduce(acc, sum, 2 * nc, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
#endif
      if (lip_rollback_quiet()) lip_rollback_due();
      else if (prank == 0) {
        double head[5] = {bin, bin * width, last && end < edge ? end : edge, cover, steps};
        for (i = 0; i < 2 * nc; i++) sum[i] /= head[2] - head[1];
        fp = fopen("gasbins.bin", "ab");
        if (!fp || fwrite(head, 8, 5, fp) != 5 || fwrite(sum, 8, 2 * nc, fp) != (size_t)(2 * nc) || fclose(fp)) {
          printLog("! gasbins.bin: write failed\n"); QUIT_PLUTO(1);
        }
      }
      memset(acc, 0, 2 * nc * sizeof(double));
      cover = 0.0; steps = 0; bin++;
    }
  }
}
