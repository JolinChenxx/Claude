/* lip_sync.c -- PLUTO/MPI side of the step-synchronous coupling. Rank 0 talks to the target server (lip_sync_io.c) and
 * broadcasts every row; any error stops all ranks. Collective calls happen at the same step on every rank because
 * they depend only on g_time, dt and the row counter. */
#include "lip_sync.h"
#include "lip_rollback.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int port, rows, wall_heat, knight_settle, crater_table, rollback;   /* sync.txt */
static double dt_row, p_block;
static int have, nc, shift, averaged, steps;   /* last received row; global columns; local -> global index; 1 once avg is a mean */
static int knots;                       /* 1: table run with crater_knots.bin */
static double *geo_D = NULL, *geo_R;           /* um, per row (full length, unlike the 4096-row crater.txt reader) */
static double *acc = NULL, *avg, weight;   /* [SYNC_NV][nc]: sums since the last request (weight: accepted dt), last message */
static double t_from, t_to;             /* s, span of the last message */
static int closed, first_row, trial;   /* rollback: avg holds an accepted interval not yet sent; first row and number of the trial */
static double *r_SI;                    /* m, global column centres */

static void stop_on(int code, int row)
{
#ifdef PARALLEL
  MPI_Bcast(&code, 1, MPI_INT, 0, MPI_COMM_WORLD);
#endif
  if (code) { printLog("! lip_sync: row %d: %s\n", row, lip_sync_error(code)); QUIT_PLUTO(1); }
}

static void share(double *v, int n)
{
#ifdef PARALLEL
  MPI_Bcast(v, n, MPI_DOUBLE, 0, MPI_COMM_WORLD);
#else
  (void)v; (void)n;
#endif
}

static void share_row(int n, double D, double R)
{
  double geo[2] = {D / LIP_LEN_SI, R / LIP_LEN_SI};
  share(geo, 2);
  geo_D[n] = geo[0]; geo_R[n] = geo[1];
  for (int k = 0; k < lip_src.nf; k++) share(lip_src.f[k] + (size_t)n * lip_src.nr, lip_src.nr);
  have = n;
}

int lip_sync_on(void)
{
  static int on = -1;
  if (on < 0) { FILE *fp = fopen("lip_tables/sync.txt", "r"); on = fp != NULL; if (fp) fclose(fp); }
  return on;
}

static void read_setup(void)
{
  char key[32];
  double v;
  FILE *fp = fopen("lip_tables/sync.txt", "r");
  while (fp && fscanf(fp, "%31s %lf", key, &v) == 2) {
    if (!strcmp(key, "port")) port = (int)v;
    else if (!strcmp(key, "rows")) rows = (int)v;
    else if (!strcmp(key, "dt_s")) dt_row = v;
    else if (!strcmp(key, "wall_heat")) wall_heat = v != 0.0;
    else if (!strcmp(key, "knight_settle")) knight_settle = v != 0.0;
    else if (!strcmp(key, "crater_table")) crater_table = v != 0.0;
    else if (!strcmp(key, "rollback")) rollback = v != 0.0;
    else { printLog("! lip_sync: unknown key %s in sync.txt\n", key); QUIT_PLUTO(1); }
  }
  if (!fp || !feof(fp) || port < 1 || port > 65535 || rows < 2 || !(dt_row > 0.0)) {
    printLog("! lip_sync: sync.txt needs: port, rows, dt_s [wall_heat, knight_settle, crater_table, rollback]\n"); QUIT_PLUTO(1);
  }
  fclose(fp);
  if (rollback && (wall_heat || crater_table)) { printLog("! lip_sync: rollback excludes wall_heat and crater_table\n"); QUIT_PLUTO(1); }
  /* one geometry and one source only: a leftover table must not be mistaken for the live one */
  if ((fp = fopen("lip_tables/target_source.bin", "r"))) { fclose(fp); printLog("! lip_sync: remove target_source.bin\n"); QUIT_PLUTO(1); }
  fp = fopen("lip_tables/crater.txt", "r");
  if ((fp != NULL) != crater_table) { printLog("! lip_sync: crater.txt must exist exactly when crater_table is 1\n"); QUIT_PLUTO(1); }
  if (fp) fclose(fp);
}

void lip_sync_init(void)
{
  int code = 0;
  double D = 0.0, R = 0.0;
  read_setup();
  if (prank == 0) code = lip_sync_hello(port, rows, dt_row, wall_heat * SYNC_WALL_HEAT + knight_settle * SYNC_KNIGHT_SETTLE + rollback * SYNC_ROLLBACK, &lip_src, &p_block, &D, &R);
  stop_on(code, 0);
#ifdef PARALLEL
  int shape[2] = {lip_src.nr, lip_src.nf};
  MPI_Bcast(shape, 2, MPI_INT, 0, MPI_COMM_WORLD);
  if (prank != 0) lip_sync_alloc(&lip_src, rows, shape[0], shape[1]);
  MPI_Bcast(lip_src.name, sizeof lip_src.name, MPI_CHAR, 0, MPI_COMM_WORLD);
#endif
  share(&p_block, 1); share(lip_src.t, lip_src.nt); share(lip_src.r, lip_src.nr);
  geo_D = malloc(sizeof(double) * rows); geo_R = malloc(sizeof(double) * rows);
  share_row(0, D, R);
  if (rollback) print("> lip_sync: every coupling interval is iterated (docs/SYNC_ROLLBACK.md)\n");
  print("> lip_sync: target model on port %d, %d rows of %g ns, wall_heat %d, knight_settle %d, crater_table %d\n",
        port, rows, dt_row * 1.0e9, wall_heat, knight_settle, crater_table);
}

/* Close the running sums at time t: means over the accepted steps, ledgers as sums, over all ranks. */
static void close_interval(double t)
{
  int i;
  memcpy(avg, acc, SYNC_NV * nc * sizeof(double));
#ifdef PARALLEL
  MPI_Allreduce(acc, avg, SYNC_NV * nc, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
#endif
  for (i = 0; i < SYNC_I_SURF * nc; i++) avg[i] /= weight;   /* TRANS, PWALL, BLOCKED */
  for (i = 0; i < SYNC_AREA * nc; i++) acc[i] = 0.0;         /* the areas stay */
  t_from = t_to; t_to = t;
  weight = 0.0; averaged = 1;
}

static void exchange(int type, int n, int held)
{
  double t[3] = {lip_src.t[n], t_from, t_to}, D = 0.0, R = 0.0;
  int code = 0;
  if (prank == 0) code = lip_sync_send(type, n, nc, steps, held, t, r_SI, avg, &lip_src, &D, &R);
  stop_on(code, n);
  if (type == SYNC_ROW) share_row(n, D, R);
  steps = 0;
}

static void fetch(Grid *grid, double dt)
{
  int i;
  const double t0 = g_time * LIP_TIME_SI, t1 = t0 + dt * LIP_TIME_SI;   /* formed as in LipSource */
  if (acc == NULL) {
    nc = grid->np_int_glob[IDIR];
    shift = grid->beg[IDIR] - grid->gbeg[IDIR] - IBEG;
    acc = calloc(SYNC_NV * nc, sizeof(double)); avg = calloc(SYNC_NV * nc, sizeof(double));
    r_SI = malloc(nc * sizeof(double));
    for (i = 0; i < nc; i++) r_SI[i] = grid->x_glob[IDIR][grid->gbeg[IDIR] + i] * LIP_LEN_SI;
    IDOM_LOOP(i) acc[SYNC_AREA * nc + i + shift] = 2.0 * CONST_PI * grid->x[IDIR][i] * grid->dx[IDIR][i] * LIP_LEN_SI * LIP_LEN_SI;
    memcpy(avg, acc, SYNC_NV * nc * sizeof(double));
#ifdef PARALLEL
    MPI_Allreduce(acc, avg, SYNC_NV * nc, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
#endif
    for (i = 0; i < nc; i++) {   /* the columns must tile [0, r_max], each owned by one rank */
      double a = CONST_PI * (pow(grid->xr_glob[IDIR][grid->gbeg[IDIR] + i], 2) - pow(grid->xl_glob[IDIR][grid->gbeg[IDIR] + i], 2)) * LIP_LEN_SI * LIP_LEN_SI;
      if (fabs(avg[SYNC_AREA * nc + i] / a - 1.0) > 1.0e-9) { printLog("! lip_sync: column %d has no single owner\n", i); QUIT_PLUTO(1); }
    }
    for (i = 0; i < nc; i++) avg[i] = 1.0;   /* no sample yet: trans = 1, pwall = 0, build.py's fill values (samples = 0) */
    t_from = t_to = t0;
  }
  /* >=: a lookup at exactly t[have] also reads row have+1 (with weight 0), which would still be NaN */
  while (have < lip_src.nt - 1 && t1 >= lip_src.t[have]) {
    int held = weight == 0.0 && averaged && !closed;
    if (weight > 0.0) close_interval(t0);
    else if (held) {   /* a step longer than one row: same means over an empty interval, ledgers already sent */
      t_from = t_to;
      for (i = SYNC_I_SURF * nc; i < SYNC_AREA * nc; i++) avg[i] = 0.0;
    }
    exchange(SYNC_ROW, have + 1, held);
    closed = 0;
  }
}

void lip_sync_advance(Grid *grid, double dt)
{
  if (!rollback) fetch(grid, dt);   /* otherwise main.c has asked before the step */
}

int lip_sync_rollback(void) { return lip_sync_on() && rollback; }

int lip_sync_due(double dt)
{
  const double t0 = g_time * LIP_TIME_SI, t1 = t0 + dt * LIP_TIME_SI;
  return have < lip_src.nt - 1 && t1 >= lip_src.t[have];
}

int lip_sync_ended(void) { return have == lip_src.nt - 1 && g_time * LIP_TIME_SI >= lip_src.t[have] * (1.0 - 1.0e-9); }

void lip_sync_open(Grid *grid, double dt)
{
  first_row = have + 1; trial = 1;
  fetch(grid, dt);
}

void lip_sync_final(void) { exchange(SYNC_FINAL, have, 0); closed = 0; }

void lip_sync_state(int restore)
{
  static void *c[4];   /* the running sums are zero at the start of an interval */
  lip_keep(&c[0], &t_from, sizeof t_from, restore); lip_keep(&c[1], &t_to, sizeof t_to, restore);
  lip_keep(&c[2], &averaged, sizeof averaged, restore); lip_keep(&c[3], &steps, sizeof steps, restore);
  closed = 0;
}

int lip_sync_trial(double t, int replay)
{
  static double *kept = NULL;   /* accepted means and sums, with the end and the number of steps */
  static double kept_t;
  static int kept_steps;
  const int rows_in = have - first_row + 1;
  const size_t size = SYNC_NV * nc * sizeof(double);
  int again = 0, code = 0;
  unsigned long long moves = lip_wall_moves;
  close_interval(t);
  closed = 1;
  if (replay) {
    if (memcmp(kept, avg, size) || t != kept_t || steps != kept_steps) {
      printLog("! lip_sync: rows %d..%d: the repeated trial differs from the accepted one\n", first_row, have); QUIT_PLUTO(1);
    }
    return 0;
  }
#ifdef PARALLEL
  MPI_Allreduce(&lip_wall_moves, &moves, 1, MPI_UNSIGNED_LONG_LONG, MPI_SUM, MPI_COMM_WORLD);
#endif
  double T[3] = {lip_src.t[have], t_from, t_to}, D[rows_in], R[rows_in];
  if (prank == 0) code = lip_sync_send_trial(have, first_row, trial, moves, nc, steps, T, r_SI, avg, &lip_src, &again, D, R);
  stop_on(code, have);
#ifdef PARALLEL
  MPI_Bcast(&again, 1, MPI_INT, 0, MPI_COMM_WORLD);
#endif
  if (again) { for (int k = 0, a = first_row; k < rows_in; k++) share_row(a + k, D[k], R[k]); trial++; }
  else {
    if (kept == NULL) kept = malloc(size);
    memcpy(kept, avg, size); kept_t = t; kept_steps = steps;
  }
  return again;
}

void lip_sync_book(int what, int i, double value)
{
  if (acc != NULL) acc[what * nc + i + shift] += value;
}

void lip_sync_sample(const double *trans, const double *pw, Grid *grid, double dt)
{
  int i;
  IDOM_LOOP(i) {
    lip_sync_book(SYNC_TRANS, i, trans[i] * dt);
    lip_sync_book(SYNC_PWALL, i, pw[i] * dt);
    lip_sync_book(SYNC_BLOCKED, i, pw[i] >= p_block ? dt : 0.0);
  }
  weight += dt; steps++;
  double end = lip_src.t[lip_src.nt - 1], t1 = (g_time + dt) * LIP_TIME_SI;
  if (!rollback && have == lip_src.nt - 1 && t1 >= end * (1.0 - 1.0e-9)) {   /* last step: close the ledgers */
    close_interval(t1);
    exchange(SYNC_FINAL, have, 0);
  }
}

void lip_knots_init(void)
{
  FILE *fp = fopen("lip_tables/crater_knots.bin", "rb"), *old;
  double n = 0.0;
  if (!fp) return;
  if ((old = fopen("lip_tables/crater.txt", "r"))) { printLog("! crater.txt and crater_knots.bin exclude each other\n"); QUIT_PLUTO(1); }
  size_t m = lip_src.nt;
  double *t = malloc(m * sizeof(double));
  geo_D = malloc(m * sizeof(double)); geo_R = malloc(m * sizeof(double));
  if (fread(&n, 8, 1, fp) != 1 || n != lip_src.nt || fread(t, 8, m, fp) != m || memcmp(t, lip_src.t, m * sizeof(double)) ||
      fread(geo_D, 8, m, fp) != m || fread(geo_R, 8, m, fp) != m) {
    printLog("! crater_knots.bin does not match the source table\n"); QUIT_PLUTO(1);
  }
  fclose(fp); free(t);
  for (size_t k = 0; k < m; k++) { geo_D[k] /= LIP_LEN_SI; geo_R[k] /= LIP_LEN_SI; }
  have = lip_src.nt - 1; knots = 1;
  print("> lip: growing crater from crater_knots.bin, %d knots\n", lip_src.nt);
}

int lip_sync_geom(double t_ns, double *D, double *R)
{
  double w;
  if (!knots && (!lip_sync_on() || crater_table)) return 0;
  int n = lip_src_time(&lip_src, t_ns * LIP_TIME_SI, &w);
  if (n >= have) { *D = geo_D[have]; *R = geo_R[have]; return 1; }
  *D = geo_D[n] + w * (geo_D[n + 1] - geo_D[n]);
  *R = geo_R[n] + w * (geo_R[n + 1] - geo_R[n]);
  return 1;
}
