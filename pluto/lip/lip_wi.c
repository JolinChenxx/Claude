/* lip_wi.c -- locally implicit conduction and Cu diffusion on the cells that would set the RKL time-step cap.
 * Method, criterion and gates: docs/WALL_IMPLICIT.md. */
#include "lip_wi.h"
#ifdef LIP_WI
#include "lip_glue.h"
#include "lip_g.h"
#include <limits.h>
#include <float.h>

#define WI_TOL    1.0e-9
#define WI_DEPTH  8

double lip_wi_limit_scale = 1.0;
int lip_wi_max_iter = 80;
int lip_wi_parts = 1, lip_wi_shell = 0, lip_wi_refuse_at = 0;
void (*lip_wi_witness)(const LipWiCell *, const LipWiCell *, const LipWiFace *, double, double, double, double, double, double) = NULL;
int (*lip_wi_pick)(long) = NULL;
static double ***rate_T, ***rate_Cu;             /* receiving rates of the last ParabolicRHS at stage 1 */
static long *stiff;                              /* sorted global keys */
static int nstiff, npocket, refused, calls;
static unsigned char **map;                      /* stiff flag on the local grid, ghosts included */
static int last_cells, last_faces;
static double rate_before;
static LipWiStats total;

/* 0: no file, 1: valid settings, 2: malformed */
static int read_settings(void)
{
  FILE *fp = fopen("lip_tables/implicit.txt", "r");
  char key[32];
  int value, on = 0, bad = 0;
  if (!fp) return 0;
  while (fscanf(fp, "%31s", key) == 1) {
    if (fscanf(fp, "%d", &value) != 1) { bad = 1; break; }
    if (!strcmp(key, "stiff_cells") && value == 1) on = 1;
    else if (!strcmp(key, "parts") && value >= 1 && value <= 1024) lip_wi_parts = value;
    else if (!strcmp(key, "shell") && value >= 0 && value <= 8) lip_wi_shell = value;
    else bad = 1;
  }
  fclose(fp);
  return on && !bad ? 1 : 2;
}

int lip_wi_on(void)              /* first called by all ranks in the first parabolic step */
{
  static int on = -1;
  if (on >= 0) return on;
  int mine[3], lo[3], hi[3];
  mine[0] = read_settings(); mine[1] = lip_wi_parts; mine[2] = lip_wi_shell;
  memcpy(lo, mine, sizeof lo); memcpy(hi, mine, sizeof hi);
#ifdef PARALLEL
  MPI_Allreduce(mine, lo, 3, MPI_INT, MPI_MIN, MPI_COMM_WORLD);
  MPI_Allreduce(mine, hi, 3, MPI_INT, MPI_MAX, MPI_COMM_WORLD);
#endif
  if (hi[0] == 2 || memcmp(lo, hi, sizeof lo)) {
    printLog("! lip_wi: lip_tables/implicit.txt is malformed or differs between ranks (here: %d %d %d)\n", mine[0], mine[1], mine[2]);
    print("! lip_wi: lip_tables/implicit.txt is malformed or differs between ranks; stopping\n");
    QUIT_PLUTO(1);
  }
  on = mine[0];
  if (on) print("> lip_wi: stiff conduction and Cu diffusion cells are treated implicitly, parts %d, shell %d\n", lip_wi_parts, lip_wi_shell);
  return on;
}

/* ---- global numbering ---- */
static long nx(const Grid *g) { return g->gend[IDIR] - g->gbeg[IDIR] + 1; }
static long ny(const Grid *g) { return g->gend[JDIR] - g->gbeg[JDIR] + 1; }
static long gi(const Grid *g, int i) { return g->beg[IDIR] + i - IBEG - g->gbeg[IDIR]; }
static long gj(const Grid *g, int j) { return g->beg[JDIR] + j - JBEG - g->gbeg[JDIR]; }
static int inside(const Grid *g, int i, int j) { return gi(g, i) >= 0 && gi(g, i) < nx(g) && gj(g, j) >= 0 && gj(g, j) < ny(g); }
static long key_of(const Grid *g, int i, int j) { return gj(g, j) * nx(g) + gi(g, i); }
static int owned(int i, int j) { return i >= IBEG && i <= IEND && j >= JBEG && j <= JEND; }

static int cmp_key(const void *a, const void *b)
{
  const long x = *(const long *)a, y = *(const long *)b;     /* key is the first member of LipWiCell */
  return (x > y) - (x < y);
}
static int cmp_face(const void *a, const void *b)
{
  const LipWiFace *x = a, *y = b;
  if (x->left != y->left) return x->left < y->left ? -1 : 1;
  return (x->right > y->right) - (x->right < y->right);
}
static void *grow(void *p, size_t bytes)
{
  p = realloc(p, bytes ? bytes : 1);
  if (!p) { printLog("! lip_wi: out of memory\n"); QUIT_PLUTO(1); }
  return p;
}

/* concatenate the ranks' records in all (reallocated); returns the global count */
static void *gather(const void *mine, int n, size_t size, void *all, int *count)
{
#ifdef PARALLEL
  int ranks, sum = 0, bytes = n * (int)size;
  MPI_Comm_size(MPI_COMM_WORLD, &ranks);
  int *cnt = grow(NULL, ranks * sizeof(int)), *off = grow(NULL, ranks * sizeof(int));
  MPI_Allgather(&bytes, 1, MPI_INT, cnt, 1, MPI_INT, MPI_COMM_WORLD);
  for (int r = 0; r < ranks; r++) { off[r] = sum; sum += cnt[r]; }
  all = grow(all, sum);
  MPI_Allgatherv((void *)mine, bytes, MPI_BYTE, all, cnt, off, MPI_BYTE, MPI_COMM_WORLD);
  free(cnt); free(off);
  *count = sum / (int)size;
#else
  all = grow(all, n * size);
  memcpy(all, mine, n * size);
  *count = n;
#endif
  return all;
}

static int any(int flag)
{
#ifdef PARALLEL
  int out;
  MPI_Allreduce(&flag, &out, 1, MPI_INT, MPI_MAX, MPI_COMM_WORLD);
  return out;
#else
  return flag;
#endif
}

/* ---- stiff set ---- */
void lip_wi_rates(double ***thermal, double ***copper) { rate_T = thermal; rate_Cu = copper; }

int lip_wi_face(int dir, int i)
{
  if (nstiff == 0) return 0;
  return dir == IDIR ? map[g_j][i] || map[g_j][i + 1] : map[i][g_i] || map[i + 1][g_i];
}

static int wall_between(int dir, int i, int j, Grid *grid)   /* face between (i,j) and its upper neighbour in dir */
{
#if INTERNAL_BOUNDARY == YES
  const int si = g_i, sj = g_j;
  g_i = i; g_j = j;
  const int wall = lip_wall_face(dir, dir == IDIR ? i : j, grid);
  g_i = si; g_j = sj;
  return wall;
#else
  (void)dir; (void)i; (void)j; (void)grid;
  return 0;
#endif
}

void lip_wi_clear(void)
{
  if (map) for (int j = 0; j < NX2_TOT; j++) memset(map[j], 0, NX1_TOT);
  nstiff = npocket = 0;
}

/* no physical-boundary face that carries a gradient: such a face has no implicit partner cell */
static int eligible(const Data *d, int i, int j, Grid *grid)
{
  const int k = KBEG;
  for (int dir = 0; dir < 2; dir++) for (int side = -1; side <= 1; side += 2) {
    const int ii = i + (dir == IDIR ? side : 0), jj = j + (dir == JDIR ? side : 0);
    const int li = side < 0 ? ii : i, lj = side < 0 ? jj : j;           /* lower cell of the face */
    if (inside(grid, ii, jj) || wall_between(dir, li, lj, grid) || grid->A[dir][k][lj][li] == 0.0) continue;
    if (d->Tc[k][jj][ii] != d->Tc[k][j][i] || d->Vc[TRC][k][jj][ii] != d->Vc[TRC][k][j][i]) return 0;
  }
  return 1;
}

static void mark(Grid *grid)                     /* map from the sorted global list, ghosts included */
{
  qsort(stiff, nstiff, sizeof(long), cmp_key);
  for (int n = 0; n < nstiff; n++) {
    const long q = stiff[n] % nx(grid) - gi(grid, 0), r = stiff[n] / nx(grid) - gj(grid, 0);
    if (q >= 0 && q < NX1_TOT && r >= 0 && r < NX2_TOT) map[r][q] = 1;
  }
}

int lip_wi_select(const Data *d, double dt, const timeStep *Dts, Grid *grid)
{
  int i, j, k = KBEG, n = 0, bad = 0;
  const double limit = lip_wi_limit_scale * Dts->rmax_par * Dts->cfl_par / (dt * RuntimeGet()->cfl_max_var);
  static long *mine;
  double peak = 0.0;
  if (!map) map = ARRAY_2D(NX2_TOT, NX1_TOT, unsigned char);
  lip_wi_clear();
  calls = 0;
  memset(&total, 0, sizeof total);
  mine = grow(mine, (size_t)NX1_TOT * NX2_TOT * sizeof(long));
  for (j = JBEG; j <= JEND; j++) for (i = IBEG; i <= IEND; i++) {
    const double rate = MAX(rate_T[k][j][i], rate_Cu[k][j][i]);
    peak = MAX(peak, rate);
    if (lip_wi_pick ? !lip_wi_pick(key_of(grid, i, j)) : !(rate > limit)) continue;
    if (isfinite(rate) && eligible(d, i, j, grid)) mine[n++] = key_of(grid, i, j); else bad++;
  }
  stiff = gather(mine, n, sizeof(long), stiff, &nstiff);
  npocket = nstiff;
  mark(grid);
  for (int layer = 0; layer < lip_wi_shell && nstiff > 0; layer++) {     /* open neighbours of the set, by their owners */
    n = 0;
    for (j = JBEG; j <= JEND; j++) for (i = IBEG; i <= IEND; i++) {
      if (map[j][i]) { mine[n++] = key_of(grid, i, j); continue; }
      if (lip_solid_ij(grid, i, j)) continue;
      const int touch = (map[j][i - 1] && !wall_between(IDIR, i - 1, j, grid)) || (map[j][i + 1] && !wall_between(IDIR, i, j, grid))
                     || (map[j - 1][i] && !wall_between(JDIR, i, j - 1, grid)) || (map[j + 1][i] && !wall_between(JDIR, i, j, grid));
      if (touch && eligible(d, i, j, grid)) mine[n++] = key_of(grid, i, j);
    }
    stiff = gather(mine, n, sizeof(long), stiff, &nstiff);
    mark(grid);
  }
#ifdef PARALLEL
  MPI_Allreduce(MPI_IN_PLACE, &peak, 1, MPI_DOUBLE, MPI_MAX, MPI_COMM_WORLD);
  MPI_Allreduce(MPI_IN_PLACE, &bad, 1, MPI_INT, MPI_SUM, MPI_COMM_WORLD);
#endif
  rate_before = peak; refused = bad;
  return nstiff;
}

/* ---- the operator: same face formula as tc_flux.c ---- */
void lip_wi_flux(const double *vl, const double *vr, double Tl, double Tr, double dx, double *k, double *g, double *dh)
{
  double vi[NVAR], knor, phi, D;
  int nv;
  (void)Tl; (void)Tr;
  NVAR_LOOP(nv) vi[nv] = 0.5 * (vl[nv] + vr[nv]);
  TC_kappa(vi, 0.0, 0.0, 0.0, k, &knor, &phi);
  lip_diff_code(vi, &D, dh);
  const double FY = vi[RHO] * D * (vr[TRC] - vl[TRC]) / dx;
  double up[NVAR];
  memcpy(up, FY > 0.0 ? vr : vl, sizeof up);
  const double Jmax = 0.25 * up[RHO] * lip_Y(up) * lip_cu_vth_code(up);
  const double lim = Jmax > 0.0 ? 1.0 / (1.0 + fabs(FY) / Jmax) : 0.0;
  *g = vi[RHO] * D * lim;
}

typedef struct {
  int nc, nf;
  const LipWiCell *cell;
  const LipWiFace *face;
  int *l, *r, *first;            /* face ends; first column of each row of the envelope */
  size_t *row;                   /* offset so that A[row[n] + m] is element (n, m), first[n] <= m <= n */
  double *A, *diag, *b, *v, *k, *g, *dh, *Yn, *Tn, *gain;
} Wi;

/* Cholesky in envelope storage. M = diag + sum over faces of w (e_l - e_r)(e_l - e_r)^T, w >= 0. */
static int spd_solve(Wi *s, const double *w, double *x)
{
  int n, m, q;
  memset(s->A, 0, s->row[s->nc] * sizeof(double));
#define AT(n, m) s->A[s->row[n] + (m) - s->first[n]]
  for (n = 0; n < s->nc; n++) AT(n, n) = s->diag[n];
  for (q = 0; q < s->nf; q++) {
    const int a = MIN(s->l[q], s->r[q]), c = MAX(s->l[q], s->r[q]);
    AT(a, a) += w[q]; AT(c, c) += w[q]; AT(c, a) -= w[q];
  }
  for (n = 0; n < s->nc; n++) {
    for (m = s->first[n]; m <= n; m++) {
      double sum = AT(n, m);
      for (q = MAX(s->first[n], s->first[m]); q < m; q++) sum -= AT(n, q) * AT(m, q);
      if (m < n) AT(n, m) = sum / AT(m, m);
      else { if (!(sum > 0.0) || !isfinite(sum)) return 1; AT(n, n) = sqrt(sum); }
    }
  }
  for (n = 0; n < s->nc; n++) {
    double sum = x[n];
    for (q = s->first[n]; q < n; q++) sum -= AT(n, q) * x[q];
    x[n] = sum / AT(n, n);
  }
  for (n = s->nc - 1; n >= 0; n--) {
    x[n] /= AT(n, n);
    for (q = s->first[n]; q < n; q++) x[q] -= AT(n, q) * x[n];
  }
#undef AT
  return 0;
}

static double energy_density(double rho, double T, double Y)
{
  double v[NVAR] = {0.0};
  v[RHO] = rho; v[TRC] = Y;
  return InternalEnergy(v, T);
}

static int temperature(const LipWiCell *c, double cu, double e, double *T)   /* G-1 conversion of the raw conserved state */
{
  double u[NVAR] = {0.0}, v[NVAR] = {0.0};
  u[RHO] = c->rho; u[TRC] = cu;
  u[MX1] = c->mom[0]; u[MX2] = c->mom[1]; u[MX3] = c->mom[2];
  u[ENG] = e + 0.5 * (u[MX1] * u[MX1] + u[MX2] * u[MX2] + u[MX3] * u[MX3]) / c->rho;
  return lip_g_source_status(u, v, T) == NULL;
}

/* A converged stage is accepted only if its fluxes also hold with everything recomputed from its final state: no Cu flux above the
   one-way flux of its donor, Cu balance of each cell closed, raw conserved state admissible. The energy balance is checked by stage(). */
static int stage_holds(Wi *s, const double *cu0, const double *e0, double h, const double *Y, const double *T, const double *FY, const double *FE)
{
  int n, q;
  double T1;
  for (n = 0; n < s->nc; n++) {
    double *v = s->v + (size_t)n * NVAR;
    v[TRC] = Y[n]; v[PRS] = Pressure(v, T[n]);
    s->gain[n] = s->b[n] = 0.0;
  }
  for (q = 0; q < s->nf; q++) {
    const LipWiFace *f = &s->face[q];
    const int l = s->l[q], r = s->r[q], up = FY[q] > 0.0 ? r : l;
    double *vu = s->v + (size_t)up * NVAR;
    const double round = 64.0 * DBL_EPSILON * s->g[q] / h * MAX(Y[l], Y[r]);
    const double most = f->area * 0.25 * vu[RHO] * MAX(0.0, MIN(1.0, Y[up])) * lip_cu_vth_code(vu);
    if (!(fabs(FY[q]) <= most * (1.0 + WI_TOL) + round)) return 0;
    s->gain[l] += h * FY[q]; s->gain[r] -= h * FY[q];
    s->b[l] += h * round; s->b[r] += h * round;
  }
  for (n = 0; n < s->nc; n++) {
    const LipWiCell *c = &s->cell[n];
    const double want = c->vol * cu0[n] + s->gain[n], have = c->vol * c->rho * Y[n];
    if (!(fabs(want - have) <= WI_TOL * fabs(have) + s->b[n] + 64.0 * DBL_EPSILON * c->vol * c->rho)) return 0;
    s->gain[n] = want / c->vol; s->b[n] = c->vol * e0[n];
  }
  for (q = 0; q < s->nf; q++) { s->b[s->l[q]] += h * FE[q]; s->b[s->r[q]] -= h * FE[q]; }
  for (n = 0; n < s->nc; n++) if (!temperature(&s->cell[n], s->gain[n], s->b[n] / s->cell[n].vol, &T1)) return 0;
  return 1;
}

/* U = U0 + h div F(U): Y, T hold the guess on entry and the solution on return; FY, FE are area x flux per face */
static int stage(Wi *s, const double *cu0, const double *e0, double h, double *Y, double *T, double *FY, double *FE, LipWiStats *st)
{
  int n, q;
  const double Tlo = pow(10.0, lip_eos.tab.ax[1][0]), Thi = pow(10.0, lip_eos.tab.ax[1][lip_eos.tab.n[1] - 1]);
  for (int it = 0; it < lip_wi_max_iter; it++) {
    st->iterations++;
    for (n = 0; n < s->nc; n++) {
      double *v = s->v + (size_t)n * NVAR;
      memset(v, 0, NVAR * sizeof(double));
      v[RHO] = s->cell[n].rho; v[TRC] = Y[n]; v[PRS] = Pressure(v, T[n]);
      if (!(v[PRS] > 0.0) || !isfinite(v[PRS])) return 1;
    }
    for (q = 0; q < s->nf; q++) {
      const LipWiFace *f = &s->face[q];
      lip_wi_flux(s->v + (size_t)s->l[q] * NVAR, s->v + (size_t)s->r[q] * NVAR, T[s->l[q]], T[s->r[q]], f->dx, &s->k[q], &s->g[q], &s->dh[q]);
      s->k[q] *= f->area / f->dx; s->g[q] *= h * f->area / f->dx;
      if (!isfinite(s->k[q]) || !isfinite(s->g[q]) || !isfinite(s->dh[q])) return 1;
    }
    /* Cu */
    for (n = 0; n < s->nc; n++) { s->diag[n] = s->cell[n].vol * s->cell[n].rho; s->Yn[n] = s->cell[n].vol * cu0[n]; }
    if (spd_solve(s, s->g, s->Yn)) return 1;
    for (q = 0; q < s->nf; q++) FY[q] = s->g[q] / h * (s->Yn[s->r[q]] - s->Yn[s->l[q]]);
    /* energy, one Newton step at the new Y */
    for (n = 0; n < s->nc; n++) {
      const LipWiCell *c = &s->cell[n];
      const double e = energy_density(c->rho, T[n], s->Yn[n]);
      double cv = (energy_density(c->rho, T[n] * (1.0 + 1e-5), s->Yn[n]) - energy_density(c->rho, T[n] * (1.0 - 1e-5), s->Yn[n])) / (2e-5 * T[n]);
      if (T[n] >= Thi * (1.0 - 1e-5) || T[n] <= Tlo * (1.0 + 1e-5)) cv *= 2.0;       /* the table is flat outside */
      if (!(cv > 0.0)) return 1;
      s->diag[n] = c->vol * cv;
      s->Tn[n] = c->vol * (e0[n] - e) + s->diag[n] * T[n];
      s->gain[n] = 0.0;
    }
    for (q = 0; q < s->nf; q++) {
      const double t = h * s->dh[q] * FY[q];
      s->Tn[s->l[q]] += t; s->Tn[s->r[q]] -= t;
      s->k[q] *= h;
    }
    if (spd_solve(s, s->k, s->Tn)) return 1;
    double change = 0.0, flow_scale;
    for (n = 0; n < s->nc; n++) {
      if (!isfinite(s->Tn[n])) return 1;
      s->Tn[n] = MAX(Tlo, MIN(Thi, s->Tn[n]));
      change = MAX(change, MAX(fabs(s->Yn[n] - Y[n]), fabs(s->Tn[n] - T[n]) / s->Tn[n]));
      s->b[n] = 0.0;
    }
    for (q = 0; q < s->nf; q++) {
      const int l = s->l[q], r = s->r[q];
      FE[q] = s->k[q] / h * (s->Tn[r] - s->Tn[l]) + s->dh[q] * FY[q];
      flow_scale = 64.0 * DBL_EPSILON * (s->k[q] * MAX(s->Tn[l], s->Tn[r]) + h * fabs(s->dh[q] * FY[q]));
      s->gain[l] += h * FE[q]; s->gain[r] -= h * FE[q];
      s->b[l] += flow_scale; s->b[r] += flow_scale;
    }
    int done = change <= WI_TOL;
    for (n = 0; n < s->nc; n++) {       /* the state implied by the fluxes must be the state the fluxes were taken from */
      const LipWiCell *c = &s->cell[n];
      const double want = c->vol * e0[n] + s->gain[n], have = c->vol * energy_density(c->rho, s->Tn[n], s->Yn[n]);
      if (!(fabs(want - have) <= WI_TOL * fabs(have) + s->b[n])) done = 0;
    }
    memcpy(Y, s->Yn, s->nc * sizeof(double)); memcpy(T, s->Tn, s->nc * sizeof(double));
    if (done && stage_holds(s, cu0, e0, h, Y, T, FY, FE)) {
      if (lip_wi_witness) for (q = 0; q < s->nf; q++) {
        const int l = s->l[q], r = s->r[q];
        lip_wi_witness(&s->cell[l], &s->cell[r], &s->face[q], Y[l], Y[r], T[l], T[r], FY[q], FE[q]);
      }
      return 0;
    }
  }
  return 1;
}

/* advance (cu, e) over h; the face transfers are added to GY, GE only if the interval is accepted */
static int interval(Wi *s, double *cu, double *e, double h, int depth, double *GY, double *GE, LipWiStats *st)
{
  const int nc = s->nc, nf = s->nf;
  const double gam = 1.0 - sqrt(0.5);
  double *w = grow(NULL, (size_t)(7 * nc + 6 * nf + 1) * sizeof(double));
  double *Y0 = w, *T0 = Y0 + nc, *Y = T0 + nc, *T = Y + nc, *c1 = T + nc, *e1 = c1 + nc, *spare = e1 + nc;
  double *F1 = spare + nc, *H1 = F1 + nf, *F2 = H1 + nf, *H2 = F2 + nf, *SY = H2 + nf, *SE = SY + nf;
  int n, q, ok = 0;
  for (n = 0; n < nc; n++) {
    Y0[n] = cu[n] / s->cell[n].rho;
    if (!temperature(&s->cell[n], cu[n], e[n], &T0[n])) { free(w); return 1; }
  }
  for (int scheme = 0; scheme < 2 && !ok; scheme++) {          /* 0: SDIRK2, 1: backward Euler */
    memcpy(Y, Y0, nc * sizeof(double)); memcpy(T, T0, nc * sizeof(double));
    if (stage(s, cu, e, scheme ? h : gam * h, Y, T, F1, H1, st)) continue;
    if (scheme == 0) {
      memcpy(c1, cu, nc * sizeof(double)); memcpy(e1, e, nc * sizeof(double));
      for (q = 0; q < nf; q++) {
        const int l = s->l[q], r = s->r[q];
        const double a = (1.0 - gam) * h * F1[q], b = (1.0 - gam) * h * H1[q];
        c1[l] += a / s->cell[l].vol; c1[r] -= a / s->cell[r].vol;
        e1[l] += b / s->cell[l].vol; e1[r] -= b / s->cell[r].vol;
      }
      if (stage(s, c1, e1, gam * h, Y, T, F2, H2, st)) continue;
      for (q = 0; q < nf; q++) { SY[q] = h * ((1.0 - gam) * F1[q] + gam * F2[q]); SE[q] = h * ((1.0 - gam) * H1[q] + gam * H2[q]); }
    } else for (q = 0; q < nf; q++) { SY[q] = h * F1[q]; SE[q] = h * H1[q]; }
    memcpy(c1, cu, nc * sizeof(double)); memcpy(e1, e, nc * sizeof(double));
    for (q = 0; q < nf; q++) {
      const int l = s->l[q], r = s->r[q];
      c1[l] += SY[q] / s->cell[l].vol; c1[r] -= SY[q] / s->cell[r].vol;
      e1[l] += SE[q] / s->cell[l].vol; e1[r] -= SE[q] / s->cell[r].vol;
    }
    ok = 1;
    for (n = 0; n < nc && ok; n++) ok = temperature(&s->cell[n], c1[n], e1[n], &spare[n]);
    if (ok) st->euler += scheme;
  }
  if (ok) {
    memcpy(cu, c1, nc * sizeof(double)); memcpy(e, e1, nc * sizeof(double));
    for (q = 0; q < nf; q++) { GY[q] += SY[q]; GE[q] += SE[q]; }
  }
  free(w);
  if (ok) return 0;
  if (depth >= WI_DEPTH) return 1;
  st->splits++;
  return interval(s, cu, e, 0.5 * h, depth + 1, GY, GE, st) || interval(s, cu, e, 0.5 * h, depth + 1, GY, GE, st);
}

static int find(const LipWiCell *cell, int nc, long key)
{
  const LipWiCell *c = bsearch(&key, cell, nc, sizeof *cell, cmp_key);
  return c ? (int)(c - cell) : -1;
}

int lip_wi_solve(int nc, LipWiCell *cell, int nf, LipWiFace *face, double h, int parts, double *dcu, double *de, LipWiStats *st)
{
  Wi s = {0};
  int n, q, err = 0;
  qsort(cell, nc, sizeof *cell, cmp_key);
  qsort(face, nf, sizeof *face, cmp_face);
  s.nc = nc; s.nf = nf; s.cell = cell; s.face = face;
  int *iw = grow(NULL, (size_t)(2 * nf + nc + 1) * sizeof(int));
  s.l = iw; s.r = iw + nf; s.first = iw + 2 * nf;
  s.row = grow(NULL, (size_t)(nc + 1) * sizeof(size_t));
  for (n = 0; n < nc; n++) s.first[n] = n;
  for (q = 0; q < nf; q++) {
    s.l[q] = find(cell, nc, face[q].left); s.r[q] = find(cell, nc, face[q].right);
    if (s.l[q] < 0 || s.r[q] < 0) { printLog("! lip_wi: face without its cells\n"); QUIT_PLUTO(1); }
    const int a = MIN(s.l[q], s.r[q]), c = MAX(s.l[q], s.r[q]);
    s.first[c] = MIN(s.first[c], a);
  }
  s.row[0] = 0;
  for (n = 0; n < nc; n++) s.row[n + 1] = s.row[n] + (size_t)(n - s.first[n] + 1);
  s.A = grow(NULL, s.row[nc] * sizeof(double));
  double *w = grow(NULL, ((size_t)nc * (NVAR + 7) + (size_t)nf * 5 + 1) * sizeof(double));
  s.v = w; s.diag = w + (size_t)nc * NVAR; s.b = s.diag + nc; s.Yn = s.b + nc; s.Tn = s.Yn + nc; s.gain = s.Tn + nc;
  double *cu = s.gain + nc, *e = cu + nc;
  s.k = e + nc; s.g = s.k + nf; s.dh = s.g + nf;
  double *GY = s.dh + nf, *GE = GY + nf;
  for (n = 0; n < nc; n++) { cu[n] = cell[n].cu; e[n] = cell[n].eint; dcu[n] = de[n] = 0.0; }
  for (q = 0; q < nf; q++) GY[q] = GE[q] = 0.0;
  for (n = 0; n < parts && !err; n++) err = interval(&s, cu, e, h / parts, 0, GY, GE, st);
  if (!err) for (q = 0; q < nf; q++) {
    const int l = s.l[q], r = s.r[q];
    dcu[l] += GY[q] / cell[l].vol; dcu[r] -= GY[q] / cell[r].vol;
    de[l] += GE[q] / cell[l].vol; de[r] -= GE[q] / cell[r].vol;
  }
  free(w); free(s.A); free(s.row); free(iw);
  return err;
}

/* ---- one implicit substep on d->Uc and d->Vc ---- */
int lip_wi_step(const Data *d, double dt, int parts, Grid *grid)
{
  static LipWiCell *mine, *cell;
  static LipWiFace *myf, *face;
  static double *dcu, *de;
  static unsigned char **seen;
  int k = KBEG, nc = 0, nf = 0, n, nv;
  if (++calls == lip_wi_refuse_at) return 1;
  if (!seen) {                                      /* ARRAY_2D does not clear */
    seen = ARRAY_2D(NX2_TOT, NX1_TOT, unsigned char);
    for (n = 0; n < NX2_TOT; n++) memset(seen[n], 0, NX1_TOT);
  }
  mine = grow(mine, (size_t)5 * nstiff * sizeof *mine);
  myf = grow(myf, (size_t)4 * nstiff * sizeof *myf);
  for (int pass = 0; pass < 2; pass++) for (n = 0; n < nstiff; n++) {
    const long q = stiff[n] % nx(grid) - gi(grid, 0), r = stiff[n] / nx(grid) - gj(grid, 0);
    for (int dir = -1; dir < 2; dir++) for (int side = -1; side <= 1; side += 2) {
      if (dir < 0 && side > 0) continue;                                       /* dir -1: the cell itself */
      const long ii = q + (dir == IDIR ? side : 0), jj = r + (dir == JDIR ? side : 0);
      if (pass) {                                                              /* clear the marks */
        if (ii >= 0 && ii < NX1_TOT && jj >= 0 && jj < NX2_TOT) seen[jj][ii] = 0;
        continue;
      }
      if (dir >= 0) {
        const long li = side < 0 ? ii : q, lj = side < 0 ? jj : r;             /* lower cell of the face owns it */
        if (li >= IBEG && li <= IEND && lj >= JBEG && lj <= JEND && inside(grid, (int)ii, (int)jj)
            && inside(grid, (int)q, (int)r) && !(side < 0 && map[jj][ii])) {   /* stiff lower cell: already listed */
          if (!wall_between(dir, (int)li, (int)lj, grid)) {
            const int ui = (int)li + (dir == IDIR), uj = (int)lj + (dir == JDIR), c = dir == IDIR ? (int)li : (int)lj;
            myf[nf++] = (LipWiFace){key_of(grid, (int)li, (int)lj), key_of(grid, ui, uj),
                                    grid->A[dir][k][lj][li], grid->x[dir][c + 1] - grid->x[dir][c]};
          }
        }
      }
      if (ii < IBEG || ii > IEND || jj < JBEG || jj > JEND || seen[jj][ii] || lip_solid_ij(grid, (int)ii, (int)jj)) continue;
      const double *u = d->Uc[k][jj][ii];
      seen[jj][ii] = 1;
      mine[nc++] = (LipWiCell){key_of(grid, (int)ii, (int)jj), u[RHO], u[TRC],
                               u[ENG] - 0.5 * (u[MX1] * u[MX1] + u[MX2] * u[MX2] + u[MX3] * u[MX3]) / u[RHO], grid->dV[k][jj][ii],
                               {u[MX1], u[MX2], u[MX3]}};
    }
  }
  cell = gather(mine, nc, sizeof *mine, cell, &nc);
  face = gather(myf, nf, sizeof *myf, face, &nf);
  last_cells = nc; last_faces = nf;
  dcu = grow(dcu, nc * sizeof(double)); de = grow(de, nc * sizeof(double));
  int bad = lip_wi_solve(nc, cell, nf, face, dt, parts, dcu, de, &total);
  for (n = 0; n < nc && !bad; n++) {
    const long i = cell[n].key % nx(grid) - gi(grid, 0), j = cell[n].key / nx(grid) - gj(grid, 0);
    if (i < IBEG || i > IEND || j < JBEG || j > JEND) continue;
    double *u = d->Uc[k][j][i], v[NVAR], T;
    u[TRC] += dcu[n]; u[ENG] += de[n];
    NVAR_LOOP(nv) v[nv] = 0.0;
    if (lip_g_source_status(u, v, &T)) bad = 1;
    else NVAR_LOOP(nv) d->Vc[nv][k][j][i] = v[nv];
  }
  return any(bad);
}

void lip_wi_log(double t, double dt, double after, int stages, int fallback)
{
  static FILE *fp;
  if (prank != 0) return;
  if (!fp) {
    fp = fopen("wall_implicit.log", "a");
    if (!fp) { printLog("! lip_wi: cannot write wall_implicit.log\n"); QUIT_PLUTO(1); }
    fprintf(fp, "# step t dt stiff implicit cells faces refused iterations euler splits rate_before rate_after stages fallback (parts %d shell %d)\n", lip_wi_parts, lip_wi_shell);
  }
  fprintf(fp, "%ld %.17g %.17g %d %d %d %d %d %d %d %d %.6e %.6e %d %d\n", g_stepNumber, t, dt, npocket, nstiff, last_cells, last_faces,
          refused, total.iterations, total.euler, total.splits, rate_before, after, stages, fallback);
  fflush(fp);
}
#endif
