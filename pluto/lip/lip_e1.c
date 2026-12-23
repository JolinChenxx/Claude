/* lip_e1.c -- see lip_e1.h */
#include "lip_e1.h"
#include "lip_gasbins.h"
#include "lip_sync.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define KNOT_EPS 1.0e-9            /* num: a step end this close to a knot (in units of the interval) is the knot */
static int port, intervals, replay, dark, frozen;
static double width;               /* ns */
static LipSat sat;
static int nr, nc, shift;          /* rings; global columns; local -> global column */
static double shift_e, p_b, *ring_r, *ring_edge;
static double *pk = NULL;          /* packet[E1_NF][nr] of the interval under way */
static double *geo_D, *geo_R;      /* um, knots 0..intervals */
static int have = -1, cur = -1, closing = 1, finished, terminal;   /* committed knots; interval under way; it is complete */

typedef struct { int n, first; const int *k; const double *A; double ext, all; } Column;   /* its overlaps in the map; ext: area outside the target */
static Column *cols;
static double *acc, *sum;          /* receipts[E1_NQ][nr], open[nr], trans[nc], pressure[nc] */
static LipE1Map map;               /* all columns and overlaps, the same on every rank */
static double *seg, *seg_all;      /* records of the segments of the interval under way, layout of lip_e1_settle; own columns, all */
static int seg_room, seg_w;        /* records allocated; doubles per record */
static double *p_frozen;           /* test builds: prescribed column pressure, Pa */
static double *ring_total;         /* cumulative receipts, rank 0 */
static double covered, t_from;
static LipE1Span span;

/* cumulative local sums; written to e1_ledger.csv under these names */
#define LEDGER(X) X(K_kg) X(K_J) X(K_kin_J) X(P_kg) X(P_J) X(P_kin_J) X(C_kg) X(C_J) X(C_kin_J) X(W_J) X(L_t_J) \
  X(X_W_J) X(X_C_kg) X(X_C_J) X(X_C_kin_J) \
  X(rejected_P_kg) X(rejected_P_J) X(veto_P_kg) X(K_impulse) X(P_impulse) X(over_capacity_kg) \
  X(W_limited_J) X(W_limited_n) X(C_limited_kg) X(C_limited_n) X(C_trace_n) \
  X(clamp_n) X(clamp_J) X(repair_n) X(rho_outside_n) \
  X(Oh_r_kg) X(Oh_r_Cu) X(Oh_r_J) X(Oh_z_kg) X(Oh_z_Cu) X(Oh_z_J) X(Op_r_Cu) X(Op_r_J) X(Op_r_dh) X(Op_z_Cu) X(Op_z_J) X(Op_z_dh) \
  X(leak_kg) X(leak_Cu) X(leak_J) X(leak_abs_kg) X(leak_abs_Cu) X(leak_abs_J)
#define X(name) name,
enum { LEDGER(X) NLED };
#undef X
static double led[NLED];
static double worst[3] = {0.0, 0.0, -1.0e300};   /* max of (J_K + J_P)/capacity, of p_PVTE/p_kin and of its negative */
double *lip_e1_dhfy = NULL;

static void die(const char *what)
{
  printLog("! lip_e1: t = %.9g ns, interval %d: %s\n", g_time, cur, what);
  if (prank == 0) {
    int in;
    long long b[2];
    const char *phase = lip_e1_phase(&in, b);
    printLog("! lip_e1: exchange: %s, %s, %lld bytes sent, %lld received\n", phase, in ? "receiving" : "sending", b[0], b[1]);
    lip_e1_send_failure();
  }
  QUIT_PLUTO(1);
}

static void stop_on(int code)
{
#ifdef PARALLEL
  MPI_Bcast(&code, 1, MPI_INT, 0, MPI_COMM_WORLD);
#endif
  if (code) die(lip_sync_error(code));
}

static void share(double *v, int n)
{
#ifdef PARALLEL
  MPI_Bcast(v, n, MPI_DOUBLE, 0, MPI_COMM_WORLD);
#else
  (void)v; (void)n;
#endif
}

static void total(double *v, double *out, int n)
{
#ifdef PARALLEL
  MPI_Allreduce(v, out, n, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
#else
  memcpy(out, v, n * sizeof(double));
#endif
}

static void largest(double *v, int n)
{
#ifdef PARALLEL
  MPI_Allreduce(MPI_IN_PLACE, v, n, MPI_DOUBLE, MPI_MAX, MPI_COMM_WORLD);
#else
  (void)v; (void)n;
#endif
}

int lip_e1_on(void)
{
  static int on = -1;
  if (on < 0) { FILE *fp = fopen("lip_tables/e1.txt", "r"); on = fp != NULL; if (fp) fclose(fp); }
  return on;
}

int lip_e1_dark(void) { return dark; }

static void read_setup(void)
{
  static const char *foreign[] = {"sync.txt", "target_source.bin", "crater.txt", "crater_knots.bin", "preion.txt", "pulse.txt"};
  char key[32], path[64];
  double v;
  FILE *fp = fopen("lip_tables/e1.txt", "r");
  while (fp && fscanf(fp, "%31s %lf", key, &v) == 2) {
    if (!strcmp(key, "port")) port = (int)v;
    else if (!strcmp(key, "intervals")) intervals = (int)v;
    else if (!strcmp(key, "dt_s")) width = v / LIP_TIME_SI;
    else if (!strcmp(key, "replay")) replay = v != 0.0;
    else if (!strcmp(key, "radiation_off")) dark = v != 0.0;
    else if (!strcmp(key, "frozen_pressure")) frozen = v != 0.0;
    else { printLog("! lip_e1: unknown key %s in e1.txt\n", key); QUIT_PLUTO(1); }
  }
  if (!fp || !feof(fp) || intervals < 1 || !(width > 0.0) || (!replay && (port < 1 || port > 65535))) die("e1.txt needs: port, intervals, dt_s [replay]");
  fclose(fp);
#ifndef LIP_TEST_HOOKS
  if (dark || frozen) die("radiation_off and frozen_pressure are test options; this is a production build");
#endif
  for (int k = 0; k < (int)(sizeof foreign / sizeof *foreign); k++) {   /* one source and one geometry only */
    snprintf(path, sizeof path, "lip_tables/%s", foreign[k]);
    if ((fp = fopen(path, "r"))) { fclose(fp); printLog("! lip_e1: remove %s\n", path); QUIT_PLUTO(1); }
  }
  const double *g = g_inputParam;
  if (g[SRC_ON] < 0.5 || g[BACKP] < 0.5 || g[VMOM] > 0.5 || g[BD_ON] > 0.5 || g[NEC_LIMIT] > 0.5 || g[PULSE_TAB] > 0.5 || g[CROWN_ON] < 0.5
      || g[CROWN_W] < 0.0 || g[CROWN_TB] > 0.0 || !(g[COND_TB] > 0.0) || !(g[COND_SIG] >= 0.0) || !(g[DROP_LV] > 0.0) || !(g[P_AMB] > 0.0))
    die("needs SRC_ON 1, BACKP 1, VMOM 0, BD_ON 0, NEC_LIMIT 0, PULSE_TAB 0, CROWN_ON 1, CROWN_W >= 0, CROWN_TB 0, COND_TB, DROP_LV, P_AMB > 0");
  if (fabs(intervals * width - RuntimeGet()->tstop) > KNOT_EPS * width) die("tstop is not the end of the last interval");
#ifdef CHOMBO
  die("static grids only");
#endif
}

void lip_e1_init(void)
{
  const double kB = 1.380649e-23, mCu = 63.546 * 1.66053906660e-27;   /* registry k_B, A_Cu, amu */
  read_setup();
  sat.p0 = g_inputParam[P_AMB]; sat.Lv = g_inputParam[DROP_LV]; sat.Tb = g_inputParam[COND_TB]; sat.R = kB / mCu;
  geo_D = calloc(intervals + 1, sizeof(double)); geo_R = calloc(intervals + 1, sizeof(double));
  lip_e1_dhfy = calloc(NMAX_POINT, sizeof(double));
}

/* The gas columns in m, the hello, and the overlaps of columns and rings, which both sides derive with the same operations. */
static void connect_target(Grid *grid)
{
  int i, code = 0;
  double head[2] = {0.0, 0.0}, *x, *edge, *area;
  int *col, *ring;
  if (map.nc > 0) return;
  nc = map.nc = grid->np_int_glob[IDIR];
  shift = grid->beg[IDIR] - grid->gbeg[IDIR] - IBEG;
  map.x = x = malloc(nc * sizeof(double)); map.edge = edge = malloc((nc + 1) * sizeof(double));
  for (i = 0; i < nc; i++) { x[i] = grid->x_glob[IDIR][grid->gbeg[IDIR] + i] * LIP_LEN_SI; edge[i] = grid->xl_glob[IDIR][grid->gbeg[IDIR] + i] * LIP_LEN_SI; }
  edge[nc] = grid->xr_glob[IDIR][grid->gend[IDIR]] * LIP_LEN_SI;
  double own[nc], all[nc];                             /* every column has one owner */
  memset(own, 0, sizeof own);
  IDOM_LOOP(i) own[i + shift] = 1.0;
  total(own, all, nc);
  for (i = 0; i < nc; i++) if (all[i] != 1.0) die("a gas column belongs to no rank or to several");

  if (prank == 0) code = lip_e1_hello(port, replay, intervals, width * LIP_TIME_SI, &sat, &map, &nr, &ring_r, &head[0], &head[1]);
  stop_on(code);
#ifdef PARALLEL
  MPI_Bcast(&nr, 1, MPI_INT, 0, MPI_COMM_WORLD);
#endif
  if (prank != 0) ring_r = malloc(nr * sizeof(double));
  share(head, 2); share(ring_r, nr);
  shift_e = head[0]; p_b = head[1];
  ring_edge = malloc((nr + 1) * sizeof(double));
  ring_edge[0] = 0.0;
  for (int k = 1; k < nr; k++) ring_edge[k] = 0.5 * (ring_r[k - 1] + ring_r[k]);
  ring_edge[nr] = ring_r[nr - 1] + 0.5 * (ring_r[nr - 1] - ring_r[nr - 2]);
  for (int k = 0; k < nr; k++) if (!(ring_edge[k + 1] > ring_edge[k])) die("ring centres are not increasing");
  if (edge[nc] < ring_edge[nr]) die("target rings reach beyond the gas domain");
  map.col = col = malloc((nc + nr) * sizeof(int)); map.ring = ring = malloc((nc + nr) * sizeof(int)); map.area = area = malloc((nc + nr) * sizeof(double));
  for (i = 0; i < nc; i++) for (int k = 0; k < nr; k++) {
    const double lo = fmax(edge[i], ring_edge[k]), hi = fmin(edge[i + 1], ring_edge[k + 1]);
    if (hi > lo) { col[map.no] = i; ring[map.no] = k; area[map.no++] = CONST_PI * (hi - lo) * (hi + lo); }
  }
  if (prank == 0) code = lip_e1_overlaps(&map);
  stop_on(code);
  if (frozen) {
    FILE *fp = fopen("lip_tables/e1_pressure.txt", "r");
    p_frozen = malloc(nc * sizeof(double));
    for (i = 0; i < nc; i++) if (!fp || fscanf(fp, "%lf", &p_frozen[i]) != 1 || !(p_frozen[i] > 0.0)) die("e1_pressure.txt needs one pressure per column");
    fclose(fp);
  }
  print("> lip_e1: %s, %d intervals of %g ns, %d rings to %g um, %d columns, %d overlaps, s = %.8g J/kg%s%s\n", replay ? "replay" : "live target",
        intervals, width, nr, ring_edge[nr] * 1.0e6, nc, map.no, shift_e, dark ? ", RADIATION OFF (test)" : "", frozen ? ", PRESSURE PRESCRIBED (test)" : "");
}

int lip_e1_geom(double t, double *D, double *R)
{
  if (!lip_e1_on()) return 0;
  int n = (int)floor(t / width + KNOT_EPS);
  if (n > have) n = have;
  *D = n < 0 ? 0.0 : geo_D[n];
  *R = n < 0 ? 0.0 : geo_R[n];
  return 1;
}

static void setup_columns(Grid *grid)
{
  int i;
  acc = calloc((E1_NQ + 1) * nr + 2 * nc, sizeof(double)); sum = calloc((E1_NQ + 1) * nr + 2 * nc, sizeof(double));
  ring_total = calloc(E1_NQ * nr, sizeof(double));
  pk = calloc(E1_NF * nr, sizeof(double));
  cols = calloc(NX1_TOT, sizeof(Column));
  seg_w = 1 + 3 * nc + E1_SEG_NQ * map.no;
  IDOM_LOOP(i) {
    Column *c = &cols[i];
    const double l = map.edge[i + shift], r = map.edge[i + shift + 1], lo = fmax(l, ring_edge[nr]);
    while (c->first < map.no && map.col[c->first] < i + shift) c->first++;
    while (c->first + c->n < map.no && map.col[c->first + c->n] == i + shift) c->n++;
    c->k = map.ring + c->first; c->A = map.area + c->first;
    c->all = CONST_PI * (r - l) * (r + l);
    c->ext = r > lo ? CONST_PI * (r - lo) * (r + lo) : 0.0;
  }
}

/* Record of segment m of this interval. */
static double *record(int m) { return seg + (size_t)m * seg_w; }

/* R1 map of an intensive column mean onto the rings: linear, even at the axis. */
static double at_ring(const double *v, const double *rc, double r)
{
  if (r <= rc[0]) return v[0];
  int i = 1;
  while (i < nc - 1 && rc[i] < r) i++;
  const double w = (r - rc[i - 1]) / (rc[i] - rc[i - 1]);
  return (1.0 - w) * v[i - 1] + w * v[i];
}

static void check_packet(void)
{
  char text[160];
  for (int k = 0; k < nr; k++) {
#define F(f) pk[(f) * nr + k]
    LipPeState own;
    int code = F(E1_TS) > 0.0 && F(E1_TS) <= F(E1_TLIM) * (1.0 + 1.0e-12) && F(E1_ALPHA) >= 0.0 && F(E1_ALPHA) <= 1.0 && F(E1_JP) >= 0.0 ? 0 : 9;
    if (!code) code = lip_pe_state(&lip_eos, &sat, F(E1_TLIM), &own);
    if (!code && !(fabs(F(E1_RHO) / own.rho - 1.0) < 1.0e-9 && fabs(F(E1_H) / own.h - 1.0) < 1.0e-9 && fabs(F(E1_CS) / own.a - 1.0) < 1.0e-9)) code = 10;
    if (!code && !(F(E1_JP) <= F(E1_RHO) * F(E1_CS) * (1.0 + 1.0e-12))) code = 11;
    if (code) {
      snprintf(text, sizeof text, "ring %d: packet refused, code %d (1-7 EOS state at Tlim = %.17g K, 9 range, 10 state differs, 11 above capacity)",
               k, code, F(E1_TLIM));
      die(text);
    }
#undef F
  }
}

/* Settle interval cur (none yet: cur = -1), receive the packet and the committed geometry of the next one. */
static void exchange(Grid *grid)
{
  int i, k, code = 0;
  const int last = cur == intervals - 1;
  const double t = (cur + 1) * width;
  double geo[2] = {0.0, 0.0}, *open = acc + E1_NQ * nr, mine[nc], now_open[nc];
  memset(mine, 0, sizeof mine);
  IDOM_LOOP(i) if (!lip_solid_ij(grid, i, JBEG)) {
    mine[i + shift] = 1.0;
    for (k = 0; k < cols[i].n; k++) open[cols[i].k[k]] += cols[i].A[k];
  }
  total(acc, sum, (E1_NQ + 1) * nr + 2 * nc);
  total(mine, now_open, nc);
  for (k = 0; k < span.count; k++) {                   /* each entry has one owner; the duration is common */
    if (prank != 0) record(k)[0] = 0.0;
    total(record(k), seg_all + (size_t)k * seg_w, seg_w);
  }
  if (cur >= 0) {
    if (fabs(covered / width - 1.0) > 2.0 * KNOT_EPS) die("the segments do not cover the interval");
    double *tr = sum + (E1_NQ + 1) * nr, *pw = tr + nc;
    for (i = 0; i < 2 * nc; i++) tr[i] /= covered;
    for (k = 0; k < nr; k++) { sum[E1_PMEAN * nr + k] = at_ring(pw, map.x, ring_r[k]); sum[E1_TRANS * nr + k] = at_ring(tr, map.x, ring_r[k]); }
    for (k = 0; k < E1_PMEAN * nr; k++) ring_total[k] += sum[k];
  }
  span.from = t_from * LIP_TIME_SI; span.to = t * LIP_TIME_SI; span.covered = covered * LIP_TIME_SI;
  if (prank == 0) code = lip_e1_settle(cur, last, nr, &map, &span, sum, sum + E1_NQ * nr, now_open, seg_all, pk, &geo[0], &geo[1]);
  stop_on(code);
  share(geo, 2); share(pk, E1_NF * nr);
  have = cur + 1;
  geo_D[have] = geo[0] / LIP_LEN_SI; geo_R[have] = geo[1] / LIP_LEN_SI;
  if (have == 0 && (geo[0] != 0.0 || geo[1] != 0.0)) die("a cold start needs D = R = 0");
  if (have > 0 && (geo_D[have] < geo_D[have - 1] || geo_R[have] < geo_R[have - 1])) die("D or R decreases");
  if (last) finished = 1;
  else check_packet();
  memset(acc, 0, ((E1_NQ + 1) * nr + 2 * nc) * sizeof(double));
  span.first += span.count; span.count = span.steps = 0;
  covered = 0.0; t_from = t; closing = 0; cur++;
}

int lip_e1_segment(Grid *grid, double dt, double off, double *len)
{
  if (acc == NULL) {
    if (g_time != 0.0 || g_stepNumber != 0) die("no restart");
    connect_target(grid);
    setup_columns(grid);
  }
  if (closing) exchange(grid);
  if (cur >= intervals) die("a step beyond the last interval");
  const double knot = (cur + 1) * width, end = g_time + dt;
  const int last = end <= knot + KNOT_EPS * width;
  *len = last ? dt - off : knot - (g_time + off);
  closing = end >= knot - KNOT_EPS * width;
  if (!(*len > 0.0)) die("empty segment");
  if (off == 0.0 || span.count == 0) span.steps++;
  if (span.count == seg_room) {
    seg_room = 2 * seg_room + 16;                      /* num */
    seg = realloc(seg, (size_t)seg_room * seg_w * sizeof(double)); seg_all = realloc(seg_all, (size_t)seg_room * seg_w * sizeof(double));
    if (!seg || !seg_all) die("no memory for the segment records");
  }
  memset(record(span.count), 0, seg_w * sizeof(double));
  span.count++;
  int i;
  IDOM_LOOP(i) if (lip_solid_ij(grid, i, JBEG)) for (int n = 0; n < cols[i].n; n++) {   /* offers on covered overlaps */
    const int k = cols[i].k[n];
    const double J = pk[E1_JP * nr + k], dm = J * cols[i].A[n] * *len * LIP_TIME_SI, u = J / pk[E1_RHO * nr + k];
    led[rejected_P_kg] += dm; led[rejected_P_J] += dm * (pk[E1_H * nr + k] + 0.5 * u * u);
  }
  return last;
}

void lip_e1_sample(const double *trans, const double *pw, Grid *grid, double len)
{
  int i;
  double *tr = acc + (E1_NQ + 1) * nr, *p = tr + nc, *rec = record(span.count - 1);
  rec[0] = len * LIP_TIME_SI;
  IDOM_LOOP(i) {
    const double pi = p_frozen ? p_frozen[i + shift] : pw[i];
    tr[i + shift] += trans[i] * len; p[i + shift] += pi * len;
    rec[1 + i + shift] = pi; rec[1 + nc + i + shift] = trans[i];
    if (lip_solid_ij(grid, i, JBEG)) continue;
    rec[1 + 2 * nc + i + shift] = 1.0;
    for (int n = 0; n < cols[i].n; n++) acc[E1_OPEN * nr + cols[i].k[n]] += cols[i].A[n] * len * LIP_TIME_SI;
  }
  covered += len;
  if (closing && cur == intervals - 1) exchange(grid);   /* the last interval is settled like any other, there is no tail */
}

double lip_e1_absorptance(int i)
{
  double a = 0.0;
  for (int n = 0; n < cols[i].n; n++) a += cols[i].A[n] * pk[E1_ALPHA * nr + cols[i].k[n]];
  return a / cols[i].all;
}

void lip_e1_laser(int i, double I_s, double dt)
{
  for (int n = 0; n < cols[i].n; n++) {
    const int k = cols[i].k[n];
    const double J = cols[i].A[n] * pk[E1_ALPHA * nr + k] * I_s * dt;
    acc[E1_L_J * nr + k] += J; led[L_t_J] += J;
  }
}

/* Common gas temperature T' of the wall heat of one mixed column: V rho [e(T') - e(T)] = sum_n G_n (Ts_n - T'). The left side
 * rises and the right side falls with T', so the root is unique between the extreme temperatures. */
static double wall_temperature(const LipE1Cell *c, int n, const double *G, const double *Ts)
{
  double lo = c->T, hi = c->T, g = 0.0, gT = 0.0;
  for (int k = 0; k < n; k++) {
    if (G[k] <= 0.0) continue;
    if (Ts[k] < lo) lo = Ts[k];
    if (Ts[k] > hi) hi = Ts[k];
    g += G[k]; gT += G[k] * Ts[k];
  }
  if (hi <= lo) return c->T;
  const double e0 = lip_eos_e(&lip_eos, c->rho, c->T, c->Y), m = c->rho * c->V;
  for (int it = 0; it < 100 && hi - lo > 1.0e-13 * hi; it++) {
    const double T = 0.5 * (lo + hi);
    if (m * (lip_eos_e(&lip_eos, c->rho, T, c->Y) - e0) > gT - g * T) hi = T; else lo = T;
  }
  return 0.5 * (lo + hi);
}

void lip_e1_surface(const LipE1Cell *cell, LipE1Cons *u, LipE1Sum *s)
{
  LipE1Cell state = *cell;
  const LipE1Cell *c = &state;
  if (p_frozen) state.p = p_frozen[c->i + shift];
  const Column *col = &cols[c->i];
  const int n = col->n;
  const double Tamb = g_inputParam[T_AMB];
  double A[n + 1], Ts[n + 1], G[n + 1], C[n + 1];   /* entry n: legacy ambient wall outside the target */
  int code;
  memset(s, 0, sizeof *s);
  for (int k = 0; k <= n; k++) {
    A[k] = k < n ? col->A[k] : col->ext;
    Ts[k] = k < n ? pk[E1_TS * nr + col->k[k]] : Tamb;
    G[k] = c->kappa * A[k] * c->dt / (0.5 * c->dz);
    C[k] = 0.0;
  }
#define RING(q, k, v) acc[(q) * nr + col->k[k]] += (v)
#define SEG(q, k, v) record(span.count - 1)[1 + 3 * nc + (q) * map.no + col->first + (k)] = (v)

  /* signed wall heat, one implicit gas temperature and one energy limit per column */
  const double Tn = wall_temperature(c, n + 1, G, Ts);
  double net = 0.0, keep = 1.0;
  for (int k = 0; k <= n; k++) net += G[k] * (Ts[k] - Tn);
  if (net < 0.0 && -net > c->available * c->V) {
    keep = c->available * c->V / -net;
    led[W_limited_n] += 1.0; led[W_limited_J] += -net * (1.0 - keep);
  }
  for (int k = 0; k <= n; k++) {
    const double W = -G[k] * (Ts[k] - Tn) * keep;      /* J, positive gas -> wall */
    u->E -= W / c->V; s->W_J += W;
    if (k < n) { RING(E1_W_J, k, W); SEG(E1_SEG_W, k, W); led[W_J] += W; } else led[X_W_J] += W;
  }

  /* Knight evaporation and phase explosion: mass and total enthalpy, no momentum (stationary support) */
  for (int k = 0; k < n; k++) {
    const double *q = pk + col->k[k];
    const double rho_v = q[E1_RHO * nr], a = q[E1_CS * nr], Jp = q[E1_JP * nr], At = A[k] * c->dt;
    LipKnightState v;
    if ((code = lip_knight_state(&lip_eos, &sat, Ts[k], c->p, &v))) {
      printLog("! lip_e1: Knight state code %d: Ts = %.17g K, p = %.17g Pa, rho = %g kg/m^3, T = %g K\n", code, Ts[k], c->p, v.rho, v.T);
      die("Knight state outside the EOS table");
    }
    if (v.J > 0.0) {
      const double dm = v.J * At, kin = 0.5 * v.u * v.u;
      u->m += dm / c->V; u->mY += dm / c->V; u->E += dm * (v.h + kin) / c->V;
      RING(E1_K_KG, k, dm); RING(E1_K_J, k, dm * (v.h + kin)); RING(E1_K_KIN, k, dm * kin);
      led[K_kg] += dm; led[K_J] += dm * (v.h + kin); led[K_kin_J] += dm * kin; led[K_impulse] += dm * v.u;
      s->K_kg += dm; s->K_J += dm * (v.h + kin);
      worst[1] = fmax(worst[1], v.pvte); worst[2] = fmax(worst[2], -v.pvte);
    }
    if (Jp > 0.0) {
      const double dm = Jp * At, up = Jp / rho_v, kin = 0.5 * up * up, b = q[E1_H * nr] + kin;
      u->m += dm / c->V; u->mY += dm / c->V; u->E += dm * b / c->V;
      RING(E1_P_KG, k, dm); RING(E1_P_J, k, dm * b); RING(E1_P_KIN, k, dm * kin);
      led[P_kg] += dm; led[P_J] += dm * b; led[P_kin_J] += dm * kin; led[P_impulse] += dm * up;
      s->P_kg += dm; s->P_J += dm * b; s->P_kin += dm * kin;
      if (c->p >= lip_psat(&sat, q[E1_TLIM * nr])) { led[veto_P_kg] += dm; s->veto_kg += dm; }   /* recorded, not applied */
    }
    const double load = (v.J + Jp) / (rho_v * a);
    if (Jp > 0.0) worst[0] = fmax(worst[0], load);
    if (Jp > 0.0 && load > 1.0) led[over_capacity_kg] += (v.J + Jp) * At;
    if (v.J > 0.0 || Jp > 0.0) A[k] = 0.0;              /* no condensation where this overlap emits */
  }

  /* condensation (v1s rule) on the overlaps that do not emit, sharing the half-available-Cu limit */
  if (!(g_inputParam[COND_SIG] > 0.0) || !(c->Y > 1.0e-6)) return;
  double want = 0.0;
  for (int k = 0; k <= n; k++) {
    if (A[k] <= 0.0) continue;
    const double J = g_inputParam[COND_SIG] * (c->rho * c->Y * sqrt(sat.R * c->T / (2.0 * CONST_PI)) - lip_psat(&sat, Ts[k]) / sqrt(2.0 * CONST_PI * sat.R * Ts[k]));
    if (J > 0.0) { C[k] = J * A[k] * c->dt; want += C[k]; }
  }
  if (!(want > 0.0)) return;
  s->cond_rate = want / (col->all * c->dt);
  const double most = 0.5 * u->mY * c->V, part = want > most ? most / want : 1.0;
  const double vz = u->pz / u->m, vr = u->pr / u->m, kin = 0.5 * (vr * vr + vz * vz);
  double b;
  int trace;
  if (lip_condensate(&lip_eos, c->rho, c->T, c->Y, kin, &b, &trace)) die("condensing Cu outside the EOS table");
  if (part < 1.0) { led[C_limited_n] += 1.0; led[C_limited_kg] += want * (1.0 - part); }
  if (trace) led[C_trace_n] += 1.0;
  for (int k = 0; k <= n; k++) {
    if (C[k] <= 0.0) continue;
    const double dm = C[k] * part, d = dm / c->V;
    u->m -= d; u->mY -= d; u->pz -= d * vz; u->pr -= d * vr; u->E -= d * b;
    s->C_kg += dm; s->C_J += dm * b;
    if (k < n) {
      RING(E1_C_KG, k, dm); RING(E1_C_J, k, dm * b); RING(E1_C_KIN, k, dm * kin);
      SEG(E1_SEG_CKG, k, dm); SEG(E1_SEG_CJ, k, dm * b); SEG(E1_SEG_CKIN, k, dm * kin);
      led[C_kg] += dm; led[C_J] += dm * b; led[C_kin_J] += dm * kin;
    } else { led[X_C_kg] += dm; led[X_C_J] += dm * b; led[X_C_kin_J] += dm * kin; }
  }
#undef SEG
#undef RING
}

void lip_e1_clamp(int code, double lost) { if (code) { led[clamp_n] += 1.0; led[clamp_J] += lost; } }

void lip_e1_repair(int code, double rho)
{
  if (code) led[repair_n] += 1.0;
  if (lip_eos_outside(&lip_eos, rho, 1.0e3, 0.0, 0.0) & 1) led[rho_outside_n] += 1.0;   /* only the density is tested */
}

/* ------------------------------------------------------------- outer and solid-face fluxes */
/* Energy and mass that the accepted update moved through the outer faces, from the fluxes the update used: RK2 averages its two
 * stage fluxes; the RKL result is linear in the stage fluxes, so the same recurrence applied to them gives their weights.
 * Faces of solid cells and the floor must carry nothing; what they carry is recorded as leakage (positive: into the solid). */
static const double FULL = 2.0 * CONST_PI;   /* math: PLUTO areas and volumes are per radian */
static double now[3][3], at0[3][3], part1[3][3], part2[3][3];   /* rows r_max, z_max, solid; outward Cu, energy, dh F_Y; code units */

static double face_area(int f, Grid *grid)
{
  return g_dir == IDIR ? grid->A[IDIR][g_k][g_j][f] : grid->A[JDIR][g_k][f][g_i];
}

/* 0 inner fluid face, 1 outer face, 2 / -2 solid on the upper / lower side (the floor is a lower solid side) */
static int face_kind(int f, int beg, int end, int below, int above, Grid *grid)
{
  if (f == end && grid->rbound[g_dir] != 0) return below ? 0 : 1;
  if (f == beg - 1) return grid->lbound[g_dir] != 0 && g_dir == JDIR && !above ? -2 : 0;   /* else counted by the rank below */
  return below && !above ? -2 : above && !below ? 2 : 0;
}

/* InternalBoundaryReset drops the faces of solid cells from the CFL condition, but only for cells of this rank: without the
 * same for a solid ghost cell the time step depends on the decomposition. */
void lip_e1_wall_speed(const Sweep *sweep, double *cmax, int beg, int end)
{
  if (!lip_e1_on()) return;
  if (sweep->flag[beg - 1] & FLAG_INTERNAL_BOUNDARY) cmax[beg - 1] = 0.0;
  if (sweep->flag[end + 1] & FLAG_INTERNAL_BOUNDARY) cmax[end] = 0.0;
}

void lip_e1_flux_hydro(const Sweep *sweep, int beg, int end, double dt, Grid *grid)
{
#if TIME_STEPPING != RK2
  #error the stage weights of lip_e1_flux_hydro are those of RK2
#endif
  static const int var[3] = {RHO, TRC, ENG};
  if (!lip_e1_on()) return;
  const double vol = FULL * pow(LIP_LEN_SI, 3), unit[3] = {vol * LIP_RHO_SI, vol * LIP_RHO_SI, vol * LIP_PRS_SI};
  for (int f = beg - 1; f <= end; f++) {
    const int kind = face_kind(f, beg, end, sweep->flag[f] & FLAG_INTERNAL_BOUNDARY, sweep->flag[f + 1] & FLAG_INTERNAL_BOUNDARY, grid);
    if (kind == 0) continue;
    for (int q = 0; q < 3; q++) {
      const double x = 0.5 * dt * sweep->flux[f][var[q]] * face_area(f, grid) * unit[q];
      if (kind == 1) led[(g_dir == IDIR ? Oh_r_kg : Oh_z_kg) + q] += x;
      else { led[leak_kg + q] += kind > 0 ? x : -x; led[leak_abs_kg + q] += fabs(x); }
    }
  }
}

void lip_e1_flux_heat(int nv, const double *fA, int beg, int end, const Data *d, Grid *grid)
{
  if (!lip_e1_on()) return;
  for (int f = beg - 1; f <= end; f++) {
    const int below = g_dir == IDIR ? d->flag[g_k][g_j][f] : d->flag[g_k][f][g_i];
    const int above = g_dir == IDIR ? d->flag[g_k][g_j][f + 1] : d->flag[g_k][f + 1][g_i];
    const int kind = face_kind(f, beg, end, below & FLAG_INTERNAL_BOUNDARY, above & FLAG_INTERNAL_BOUNDARY, grid);
    if (kind == 0) continue;
    const int row = kind == 1 ? g_dir == JDIR : 2;
    const double sign = kind == -2 ? 1.0 : -1.0;       /* F = +kappa grad T: outward is -F */
    now[row][nv != TRC] += sign * fA[f];
    if (nv != TRC) now[row][2] += sign * lip_e1_dhfy[f] * face_area(f, grid);
  }
}

void lip_e1_flux_rkl(int stage, double mu, double nu, double a, double g)
{
  if (!lip_e1_on()) return;
  const double vol = FULL * pow(LIP_LEN_SI, 3), unit[3] = {vol * LIP_RHO_SI, vol * LIP_PRS_SI, vol * LIP_PRS_SI};
  for (int r = 0; r < 3; r++) for (int q = 0; q < 3; q++) {
    if (stage == 0) {                                  /* accepted: Y_s - Y_0 */
      const double x = part1[r][q] * unit[q];
      if (r < 2) led[(r ? Op_z_Cu : Op_r_Cu) + q] += x;
      else if (q < 2) { led[q ? leak_J : leak_Cu] += x; led[q ? leak_abs_J : leak_abs_Cu] += fabs(x); }
    } else if (stage == 1) {
      at0[r][q] = now[r][q]; part2[r][q] = 0.0; part1[r][q] = a * now[r][q];
    } else {
      const double y = mu * part1[r][q] + nu * part2[r][q] + a * now[r][q] + g * at0[r][q];
      part2[r][q] = part1[r][q]; part1[r][q] = y;
    }
    now[r][q] = 0.0;
  }
}

/* ------------------------------------------------------------- logs */
void lip_e1_walls(Grid *grid)
{
  static int logged = -1;
  static double old[4] = {-1.0, 0.0, 0.0, 0.0};
  const double t = lip_wall_time();
  int i, j, n = (int)floor(t / width + KNOT_EPS);
  if (n > have) n = have;
  if (n == logged) return;
  logged = n;
  double v[2] = {0.0, 0.0}, g[2], ends[2] = {-1.0, -nc};   /* solid cells, covered columns; last and -first covered column */
  IDOM_LOOP(i) {
    JDOM_LOOP(j) v[0] += lip_solid_ij(grid, i, j);
    if (lip_solid_ij(grid, i, JBEG)) { v[1] += 1.0; ends[0] = fmax(ends[0], i + shift); ends[1] = fmax(ends[1], -(double)(i + shift)); }
  }
  total(v, g, 2); largest(ends, 2);
  if (prank != 0 || (g[0] == old[0] && g[1] == old[1] && ends[0] == old[2] && ends[1] == old[3])) return;
  FILE *fp = fopen("e1_walls.csv", old[0] < 0.0 ? "w" : "a");
  if (!fp) die("cannot write e1_walls.csv");
  if (old[0] < 0.0) fprintf(fp, "step,t_wall_ns,knot,D_um,R_um,solid_cells,covered_columns,first_column,last_column\n");
  fprintf(fp, "%ld,%.17g,%d,%.17g,%.17g,%.0f,%.0f,%.0f,%.0f\n", g_stepNumber, t, n, geo_D[n], geo_R[n], g[0], g[1], g[1] > 0.0 ? -ends[1] : -1.0, ends[0]);
  fclose(fp);
  old[0] = g[0]; old[1] = g[1]; old[2] = ends[0]; old[3] = ends[1];
}

/* Names of e1_ledger.csv = order of the terminal message: the state, own sums of LipSource, walls, led[], derived columns. */
#define STATE(X) X(t_ns) X(E_g_J) X(M_Cu_kg) X(M_g_kg) X(E_g0_J) X(M_Cu0_kg) X(M_g0_kg) X(s_J_kg)
#define OWN(X) X(L_inc_J) X(L_g_J) X(L_esc_J) X(R_g_J) X(R_withheld_J) X(D_kg) X(D_J)
#define WALLS(X) X(U_kg) X(U_Cu) X(U_J) X(F_kg) X(F_J) X(pushed_kg) X(pushed_Cu) X(pushed_J) X(covered_n) X(uncovered_n)
#define DERIVED(X) X(O_kg) X(O_Cu) X(O_J) X(load_max) X(pvte_max) X(pvte_min) X(res_E_native_J) X(res_E_shifted_J) X(res_Cu_kg) X(res_M_kg) X(tally_defect)
#define X(name) V_##name,
enum { STATE(X) OWN(X) WALLS(X) V_led, V_skip = V_led + NLED - 1, DERIVED(X) NVAL };
#undef X

void lip_e1_analysis(const Data *d, Grid *grid, const LipE1Own *own)
{
  static double e0[3], cold = 1;
  static const char *name =
#define X(name) #name ","
    STATE(X) OWN(X) WALLS(X) LEDGER(X) DERIVED(X);
#undef X
  double x[NVAL], g[NVAL], tot[3] = {0.0, 0.0, 0.0}, w[3];
  connect_target(grid);
  int i, j, k = 0, nv;
  const double vol = FULL * pow(LIP_LEN_SI, 3);
  DOM_LOOP(k, j, i) {
    double v[NVAR];
    if (lip_solid_ij(grid, i, j)) continue;
    NVAR_LOOP(nv) v[nv] = d->Vc[nv][k][j][i];
    const double rho = v[RHO] * LIP_RHO_SI, V = grid->dV[k][j][i] * vol, T = lip_T_from_prim(v);
    tot[0] += rho * V * (lip_eos_e(&lip_eos, rho, T, lip_Y(v)) + 0.5 * (v[VX1] * v[VX1] + v[VX2] * v[VX2] + v[VX3] * v[VX3]) * LIP_VEL_SI * LIP_VEL_SI);
    tot[1] += rho * v[TRC] * V;
    tot[2] += rho * V;
  }
  memset(x, 0, sizeof x);
  memcpy(x + V_E_g_J, tot, sizeof tot);
  memcpy(x + V_L_inc_J, own, sizeof *own);
  x[V_U_kg] = lip_wall_unplaced[RHO] * vol * LIP_RHO_SI; x[V_U_Cu] = lip_wall_unplaced[TRC] * vol * LIP_RHO_SI;
  x[V_U_J] = lip_wall_unplaced[ENG] * vol * LIP_PRS_SI;
  x[V_F_kg] = lip_wall_refill[0]; x[V_F_J] = lip_wall_refill[1];
  x[V_pushed_kg] = lip_wall_pushed[0] * vol * LIP_RHO_SI; x[V_pushed_Cu] = lip_wall_pushed[1] * vol * LIP_RHO_SI;
  x[V_pushed_J] = lip_wall_pushed[2] * vol * LIP_PRS_SI;
  x[V_covered_n] = lip_wall_count[0]; x[V_uncovered_n] = lip_wall_count[1];
  memcpy(x + V_led, led, sizeof led);
  total(x, g, NVAL);
  memcpy(w, worst, sizeof w);
  largest(w, 3);
  if (cold) { cold = 0; if (g_time != 0.0) die("the first analysis must be at t = 0 (cold start)"); memcpy(e0, g + V_E_g_J, sizeof e0); }
  memcpy(g + V_E_g0_J, e0, sizeof e0);
  g[V_t_ns] = g_time; g[V_s_J_kg] = shift_e;
#define L(name) g[V_led + name]
  g[V_O_kg] = L(Oh_r_kg) + L(Oh_z_kg);
  g[V_O_Cu] = L(Oh_r_Cu) + L(Oh_z_Cu) + L(Op_r_Cu) + L(Op_z_Cu);
  g[V_O_J] = L(Oh_r_J) + L(Oh_z_J) + L(Op_r_J) + L(Op_z_J);
  g[V_load_max] = w[0]; g[V_pvte_max] = w[1]; g[V_pvte_min] = w[1] > 0.0 ? -w[2] : 0.0;
  /* spec section 4, gas line: what the inventory has beyond the booked transfers */
  const double heat = g[V_L_g_J] - g[V_R_g_J] - L(W_J) - L(X_W_J);
  const double packets = L(K_J) + L(P_J) - L(C_J) - L(X_C_J) + g[V_D_J] + g[V_F_J] - g[V_U_J] - g[V_O_J];
  const double dCu = g[V_M_Cu_kg] - e0[1], Cu = L(K_kg) + L(P_kg) - L(C_kg) - L(X_C_kg) + g[V_D_kg];
  g[V_res_E_native_J] = g[V_E_g_J] - e0[0] - heat - packets;
  g[V_res_Cu_kg] = dCu - Cu + g[V_U_Cu] + g[V_O_Cu];
  g[V_res_E_shifted_J] = g[V_res_E_native_J] - shift_e * g[V_res_Cu_kg];
  g[V_res_M_kg] = g[V_M_g_kg] - e0[2] - Cu - g[V_F_kg] + g[V_U_kg] + g[V_O_kg];
  g[V_tally_defect] = -1.0;                              /* intervals still open */
  if (finished) {                                        /* receipts sent ring by ring against the sums kept per overlap */
    static const int q[11] = {K_kg, K_J, K_kin_J, P_kg, P_J, P_kin_J, C_kg, C_J, C_kin_J, W_J, L_t_J};
    g[V_tally_defect] = 0.0;
    for (i = 0; i < 11; i++) {
      double a = 0.0, b = 0.0;
      for (k = 0; k < nr; k++) { a += ring_total[i * nr + k]; b += fabs(ring_total[i * nr + k]); }
      if (a != L(q[i])) g[V_tally_defect] = fmax(g[V_tally_defect], b > 0.0 ? fabs(a - L(q[i])) / b : 1.0);
    }
  }
#undef L
  if (prank == 0) {
    FILE *fp = fopen("e1_ledger.csv", g_stepNumber == 0 ? "w" : "a");
    if (!fp) die("cannot write e1_ledger.csv");
    if (g_stepNumber == 0) fprintf(fp, "%.*s\n", (int)strlen(name) - 1, name);
    for (i = 0; i < NVAL; i++) fprintf(fp, "%.17g%c", g[i], i < NVAL - 1 ? ',' : '\n');
    if (fclose(fp)) die("cannot write e1_ledger.csv");
  }
  if (finished && !terminal && g_time >= intervals * width - KNOT_EPS * width) {
    int code = 0;
    if (prank == 0) code = lip_e1_terminal(intervals, g_time * LIP_TIME_SI, NVAL, g);
    stop_on(code);
    terminal = 1;
    print("> lip_e1: terminal state confirmed, %d intervals, %lld source segments\n", intervals, (long long)span.first);
    if (prank == 0) {   /* the records are complete and closed: a bad ending is reported and fails the member in the scorer, not here */
      int in;
      long long b[2];
      const int rc = lip_e1_close(1);
      lip_e1_phase(&in, b);
      if (rc) print("> lip_e1: connection closed %s, %lld bytes sent, %lld received\n", rc > 0 ? "by both sides" : "WITHOUT an answer", b[0], b[1]);
    }
  }
}
