/* Gates W1-W3, W5, W6, W9 of docs/WALL_IMPLICIT.md. Called from a copy of main.c after start-up (run_gates.py). */
#include "lip_glue.h"
#include "lip_g.h"
#include "lip_wi.h"

extern void RKL(const Data *, double, timeStep *, Grid *);
typedef void Profile(double x, double y, double *rho, double *T, double *Y);
static double pocket_rho = 1.0;

static void smooth(double x, double y, double *rho, double *T, double *Y)
{
  const double a = cos(CONST_PI * x) * cos(CONST_PI * y);
  *rho = 1.0 + 0.3 * a; *T = 9000.0 + 2500.0 * a; *Y = 0.5 + 0.2 * a;
}
/* the same kind of profile inside one cell of the property table, where the tables have no kink */
static void incell(double x, double y, double *rho, double *T, double *Y)
{
  const double a = cos(CONST_PI * x) * cos(CONST_PI * y);
  int n = 0;
  while (pow(10.0, lip_eos.tab.ax[1][n + 1]) < 9000.0) n++;
  const double lo = lip_eos.tab.ax[1][n], hi = lip_eos.tab.ax[1][n + 1];
  *rho = 1.8 + 0.5 * a; *T = pow(10.0, 0.5 * (lo + hi) + 0.35 * (hi - lo) * a); *Y = 0.62 + 0.08 * a;
}
/* hot dense Cu below, cool gas above, one near-empty cell in the middle */
static void pocket(double x, double y, double *rho, double *T, double *Y)
{
  const int hot = y < 0.5;
  *rho = hot ? 50.0 : 1.0; *T = hot ? 60000.0 : 3000.0; *Y = hot ? 0.95 : 0.05;
  if (fabs(x - 0.5) < 0.5 / 12 && fabs(y - 0.5 + 0.5 / 12) < 0.5 / 12) { *rho = pocket_rho; *T = 8000.0; *Y = 0.5; }
}

static void fill(Data *d, Grid *grid, Profile *f)
{
  int i, j, k, nv;
  const double Lx = grid->xend_glob[IDIR], Ly = grid->xend_glob[JDIR];
  g_time = 0.0; g_stepNumber = 1;
  DOM_LOOP(k, j, i) {
    double v[NVAR] = {0.0}, T;
    f(grid->x[IDIR][i] / Lx, grid->x[JDIR][j] / Ly, &v[RHO], &T, &v[TRC]);
    v[PRS] = Pressure(v, T);
    NVAR_LOOP(nv) d->Vc[nv][k][j][i] = v[nv];
    d->flag[k][j][i] = 0;
  }
}

static void run(Data *d, timeStep *dts, Grid *grid, Profile *f, double end, int steps, double scale)
{
  fill(d, grid, f);
  for (int n = 0; n < steps; n++) {
    lip_wi_limit_scale = scale;
    RKL(d, end / steps, dts, grid);
    g_time = (n + 1) * end / steps; g_stepNumber++;
  }
}

static void keep(const Data *d, Data_Arr out) { int i, j, k, nv; DOM_LOOP(k, j, i) NVAR_LOOP(nv) out[k][j][i][nv] = d->Uc[k][j][i][nv]; }

static void budget(const Data *d, Grid *grid, double *out)
{
  int i, j, k;
  long double cu = 0, e = 0;
  DOM_LOOP(k, j, i) { cu += (long double)d->Uc[k][j][i][TRC] * grid->dV[k][j][i]; e += (long double)d->Uc[k][j][i][ENG] * grid->dV[k][j][i]; }
  out[0] = cu; out[1] = e;
}

static double max_rate(Data *d, Grid *grid, Data_Arr rhs)
{
  RBox box;
  RBoxDefine(IBEG, IEND, JBEG, JEND, KBEG, KEND, CENTER, &box);
  lip_wi_clear(); g_intStage = 1;
  Boundary(d, 0, grid);
  return ParabolicRHS(d, rhs, &box, NULL, RK_LEGENDRE, 1.0, grid);
}

static double worst(const Data *d, Data_Arr ref, int nv)
{
  int i, j, k;
  double e = 0.0;
  DOM_LOOP(k, j, i) e = MAX(e, fabs(d->Uc[k][j][i][nv] - ref[k][j][i][nv]) / fabs(ref[k][j][i][ENG]));
  return e;
}

static unsigned long long seed = 20261223ULL;
static double rnd(void) { seed ^= seed << 13; seed ^= seed >> 7; seed ^= seed << 17; return (double)(seed >> 11) / 9007199254740992.0; }

static int random_pockets(void)
{
  const double dx = 0.25;
  int failed = 0, bad = 0, euler = 0, splits = 0, order = 0, shift = 0;
  double worst_cu = 0.0, worst_e = 0.0, top = 0.0;
  const double Tlo = pow(10.0, lip_eos.tab.ax[1][0]), Thi = pow(10.0, lip_eos.tab.ax[1][lip_eos.tab.n[1] - 1]);
  long iterations = 0;
  for (int c = 0; c < 2000; c++) {
    enum { N = 8 };
    LipWiCell cell[N * N], copy[N * N];
    LipWiFace face[2 * N * N], fcopy[2 * N * N];
    char stiff[N][N] = {{0}}, used[N][N] = {{0}};
    int nc = 0, nf = 0, want = 1 + (int)(12 * rnd()), a = 1 + (int)(6 * rnd()), b = 1 + (int)(6 * rnd());
    while (want-- > 0) {                                   /* random walk: a connected or overlapping set */
      stiff[b][a] = 1;
      if (rnd() < 0.5) a += rnd() < 0.5 ? 1 : -1; else b += rnd() < 0.5 ? 1 : -1;
      a = MAX(1, MIN(N - 2, a)); b = MAX(1, MIN(N - 2, b));
    }
    for (b = 0; b < N; b++) for (a = 0; a < N; a++) if (stiff[b][a]) {
      const int nb[5][2] = {{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}};
      for (int q = 0; q < 5; q++) used[b + nb[q][1]][a + nb[q][0]] = 1;
    }
    for (b = 0; b < N; b++) for (a = 0; a < N; a++) if (used[b][a]) {
      double v[NVAR] = {0.0};
      const double r0 = 3.0 + a * dx, T = 300.0 * pow(200.0, rnd());
      v[RHO] = stiff[b][a] ? 2e-5 * pow(5e3, rnd()) : 0.01 * pow(1e3, rnd());
      v[TRC] = rnd() < 0.2 ? 0.0 : rnd() < 0.25 ? 1.0 : rnd();
      cell[nc++] = (LipWiCell){b * 188 + a, v[RHO], v[RHO] * v[TRC], InternalEnergy(v, T), (r0 + 0.5 * dx) * dx * dx};
      if (a + 1 < N && used[b][a + 1] && (stiff[b][a] || stiff[b][a + 1])) face[nf++] = (LipWiFace){b * 188 + a, b * 188 + a + 1, (r0 + dx) * dx, dx};
      if (b + 1 < N && used[b + 1][a] && (stiff[b][a] || stiff[b + 1][a])) face[nf++] = (LipWiFace){b * 188 + a, b * 188 + a + 188, (r0 + 0.5 * dx) * dx, dx};
    }
    memcpy(copy, cell, sizeof copy); memcpy(fcopy, face, sizeof fcopy);
    double dcu[N * N], de[N * N], dcu2[N * N], de2[N * N];
    LipWiStats st = {0}, st2 = {0};
    const double h = 5e-5 * pow(10.0, 5.0 * rnd());
    double cond[N * N] = {0.0};                              /* largest starting conduction number h R */
    for (int q = 0; q < nf; q++) {
      double v[2][NVAR] = {{0.0}}, T[2], u[NVAR] = {0.0}, k, g, dh;
      int at[2] = {0, 0};
      for (int e = 0; e < 2; e++) {
        while (cell[at[e]].key != (e ? face[q].right : face[q].left)) at[e]++;
        u[RHO] = cell[at[e]].rho; u[TRC] = cell[at[e]].cu; u[ENG] = cell[at[e]].eint;
        if (lip_g_source_status(u, v[e], &T[e])) return 1;
      }
      lip_wi_flux(v[0], v[1], T[0], T[1], dx, &k, &g, &dh);
      for (int e = 0; e < 2; e++) cond[at[e]] += h * face[q].area * k / (dx * cell[at[e]].vol * cell[at[e]].rho * lip_cv_code(v[e]));
    }
    for (int n = 0; n < nc; n++) top = MAX(top, cond[n]);
    if (lip_wi_solve(nc, cell, nf, face, h, dcu, de, &st)) { failed++; continue; }
    iterations += st.iterations; euler += st.euler; splits += st.splits;
    long double cu0 = 0, cu1 = 0, e0 = 0, e1 = 0;
    for (int n = 0; n < nc; n++) {
      double u[NVAR] = {0.0}, v[NVAR] = {0.0}, T;
      u[RHO] = cell[n].rho; u[TRC] = cell[n].cu + dcu[n]; u[ENG] = cell[n].eint + de[n];
      cu0 += (long double)cell[n].cu * cell[n].vol; cu1 += (long double)u[TRC] * cell[n].vol;
      e0 += (long double)cell[n].eint * cell[n].vol; e1 += (long double)u[ENG] * cell[n].vol;
      if (lip_g_source_status(u, v, &T) || T < Tlo || T > Thi) bad++;
    }
    worst_cu = MAX(worst_cu, (double)(fabsl(cu1 - cu0) / fabsl(cu0))); worst_e = MAX(worst_e, (double)(fabsl(e1 - e0) / e0));
    for (int n = nc - 1; n > 0; n--) { const int m = (int)((n + 1) * rnd()); LipWiCell t = copy[n]; copy[n] = copy[m]; copy[m] = t; }
    for (int n = nf - 1; n > 0; n--) { const int m = (int)((n + 1) * rnd()); LipWiFace t = fcopy[n]; fcopy[n] = fcopy[m]; fcopy[m] = t; }
    lip_wi_solve(nc, copy, nf, fcopy, h, dcu2, de2, &st2);
    order += memcmp(dcu, dcu2, nc * sizeof(double)) || memcmp(de, de2, nc * sizeof(double));
    for (int n = 0; n < nc; n++) copy[n].key += 5 * 188 + 3;
    for (int n = 0; n < nf; n++) { fcopy[n].left += 5 * 188 + 3; fcopy[n].right += 5 * 188 + 3; }
    st2 = (LipWiStats){0};
    lip_wi_solve(nc, copy, nf, fcopy, h, dcu2, de2, &st2);
    shift += memcmp(dcu, dcu2, nc * sizeof(double)) || memcmp(de, de2, nc * sizeof(double));
  }
  printf("W5 cases=2000 refused=%d inadmissible=%d euler_intervals=%d splits=%d mean_iterations=%.1f max_R_dt=%.3e\n", failed, bad, euler, splits, iterations / 2000.0, top);
  printf("W4 random cu=%.3e energy=%.3e\n", worst_cu, worst_e);
  printf("W6 shuffled_differs=%d shifted_differs=%d\n", order, shift);
  return 0;
}

static void operator_check(Data *d, Grid *grid, Profile *f, const char *name, Data_Arr rhs)
{
  int i, j, k = KBEG;
  fill(d, grid, f);
  max_rate(d, grid, rhs);
  double err[2] = {0.0, 0.0};
  for (j = JBEG + 1; j < JEND; j++) for (i = IBEG + 1; i < IEND; i++) {
    double sum[2] = {0.0, 0.0}, big[2] = {1e-300, 1e-300};
    for (int dir = 0; dir < 2; dir++) for (int side = 0; side < 2; side++) {
      const int li = i - (dir == IDIR && !side), lj = j - (dir == JDIR && !side), ui = li + (dir == IDIR), uj = lj + (dir == JDIR);
      double vl[NVAR], vr[NVAR], kk, g, dh;
      int nv;
      NVAR_LOOP(nv) { vl[nv] = d->Vc[nv][k][lj][li]; vr[nv] = d->Vc[nv][k][uj][ui]; }
      const int c = dir == IDIR ? li : lj;
      const double dx = grid->x[dir][c + 1] - grid->x[dir][c], A = grid->A[dir][k][lj][li] / grid->dV[k][j][i];
      lip_wi_flux(vl, vr, d->Tc[k][lj][li], d->Tc[k][uj][ui], dx, &kk, &g, &dh);
      const double FY = g * (vr[TRC] - vl[TRC]) / dx, FE = kk * (d->Tc[k][uj][ui] - d->Tc[k][lj][li]) / dx + dh * FY;
      sum[0] += (side ? 1 : -1) * A * FY; sum[1] += (side ? 1 : -1) * A * FE;
      big[0] = MAX(big[0], fabs(A * FY)); big[1] = MAX(big[1], fabs(A * FE));
    }
    err[0] = MAX(err[0], fabs(sum[0] - rhs[k][j][i][TRC]) / big[0]); err[1] = MAX(err[1], fabs(sum[1] - rhs[k][j][i][ENG]) / big[1]);
  }
  printf("W1 %s cu=%.3e energy=%.3e\n", name, err[0], err[1]);
}

/* W8: a full-height wall (thick or one cell, from pluto.ini) splits the domain; near-empty cells touch it on the right.
   Each side must keep its own Cu and energy. */
static void beside_wall(double x, double y, double *rho, double *T, double *Y)
{
  const int left = x * 12 < 6;
  *rho = left ? 5.0 : 1.0; *T = left ? 20000.0 : 3000.0; *Y = left ? 0.95 : 0.05;
  const int n = (int)(x * 12), m = (int)(y * 12), wall = (int)(6 + g_inputParam[CROWN_W] / 0.25 + 0.5);
  if ((n == 5 || n == wall) && m >= 4 && m < 7) { *rho = 1e-4; *T = 8000.0; *Y = 0.5; }
}
static int walls(Data *d, timeStep *dts, Grid *grid)
{
  int i, j, k, nv, solid = 0, touching = 0;
  long double b[2][2][2] = {{{0}}};
  const double dt = 5e-3;
  fill(d, grid, beside_wall);
  Boundary(d, 0, grid);
  RBox box;
  RBoxDefine(IBEG, IEND, JBEG, JEND, KBEG, KEND, CENTER, &box);
  Data_Arr rhs = ARRAY_4D(NX3_TOT, NX2_TOT, NX1_TOT, NVAR, double), start = ARRAY_4D(NX3_TOT, NX2_TOT, NX1_TOT, NVAR, double);
  g_intStage = 1; ParabolicRHS(d, rhs, &box, NULL, RK_LEGENDRE, 1.0, grid);
  PrimToCons3D(d->Vc, d->Uc, &box, grid);
  DOM_LOOP(k, j, i) NVAR_LOOP(nv) start[k][j][i][nv] = d->Uc[k][j][i][nv];
  lip_wi_limit_scale = 0.05;                                      /* so that the near-empty cells on both sides are stiff */
  const int stiff = lip_wi_select(d, dt, dts, grid);
  k = KBEG;
  for (j = JBEG; j <= JEND; j++) for (i = IBEG; i <= IEND; i++) {
    solid += lip_solid_ij(grid, i, j);
    g_i = i; g_j = j;
    touching += lip_wi_face(IDIR, i) && lip_wall_face(IDIR, i, grid);
  }
  const int bad = lip_wi_step(d, dt, grid);
  double moved = 0.0, wall = 0.0;
  for (j = JBEG; j <= JEND; j++) for (i = IBEG; i <= IEND; i++) {
    if (lip_solid_ij(grid, i, j)) { NVAR_LOOP(nv) wall = MAX(wall, fabs(d->Uc[k][j][i][nv] - start[k][j][i][nv])); continue; }
    const int side = grid->x[IDIR][i] > 1.5;
    for (nv = 0; nv < 2; nv++) {
      b[0][side][nv] += (long double)start[k][j][i][nv ? ENG : TRC] * grid->dV[k][j][i];
      b[1][side][nv] += (long double)d->Uc[k][j][i][nv ? ENG : TRC] * grid->dV[k][j][i];
    }
    moved = MAX(moved, fabs(d->Uc[k][j][i][ENG] - start[k][j][i][ENG]) / start[k][j][i][ENG]);
  }
  printf("W8 wall=%g solid=%d stiff=%d stiff_faces_on_wall=%d refused=%d largest_change=%.3e solid_change=%.1e", g_inputParam[CROWN_W], solid, stiff, touching, bad, moved, wall);
  for (int side = 0; side < 2; side++) printf(" side%d cu=%.2e energy=%.2e", side, (double)(fabsl(b[1][side][0] - b[0][side][0]) / b[0][side][0]),
                                              (double)(fabsl(b[1][side][1] - b[0][side][1]) / b[0][side][1]));
  printf("\n");
  return bad;
}

int wi_fixture(Data *d, timeStep *dts, Grid *grid)
{
  const double off = 1e300;
  const char *mode = getenv("WI_FIXTURE");
  Data_Arr ref = ARRAY_4D(NX3_TOT, NX2_TOT, NX1_TOT, NVAR, double), rhs = ARRAY_4D(NX3_TOT, NX2_TOT, NX1_TOT, NVAR, double);
  double b0[2], b1[2];
  if (!lip_wi_on()) return 1;
  if (!strcmp(mode, "fallback")) {                                /* refused implicit part: must equal the unchanged solver */
    int i, j, k, nv, different = 0;
    pocket_rho = 1e-5;
    run(d, dts, grid, pocket, 6e-3, 4, off); keep(d, ref);
    lip_wi_max_iter = 1;
    run(d, dts, grid, pocket, 6e-3, 4, 1.0);
    DOM_LOOP(k, j, i) NVAR_LOOP(nv) different += d->Uc[k][j][i][nv] != ref[k][j][i][nv];
    printf("W0 fallback different_values=%d\n", different);
    return 0;
  }
  if (!strcmp(mode, "wall")) return walls(d, dts, grid);
  if (!strcmp(mode, "random")) return random_pockets();
  if (!strcmp(mode, "operator")) { pocket_rho = 1e-3; operator_check(d, grid, smooth, "smooth", rhs); operator_check(d, grid, pocket, "pocket", rhs); return 0; }
  if (!strcmp(mode, "order") || !strcmp(mode, "incell")) {       /* "incell" is a control added after the first run */
    Profile *f = strcmp(mode, "order") ? incell : smooth;
    fill(d, grid, f);
    const double R = max_rate(d, grid, rhs), end = 40.0 / R, lim = dts->rmax_par * dts->cfl_par / RuntimeGet()->cfl_max_var;
    run(d, dts, grid, f, end, 4096, off); keep(d, ref);
    run(d, dts, grid, f, end, 2048, off);
    printf("W2 %s rate=%.4e end=%.4e reference_change=%.3e\n", mode, R, end, worst(d, ref, ENG));
    fill(d, grid, f);
    PrimToCons3D(d->Vc, d->Uc, &(RBox){IBEG, IEND, JBEG, JEND, KBEG, KEND, 1, 1, 1, CENTER}, grid);
    budget(d, grid, b0);
    double low = R;                                               /* (b) smooth: above 0.7 R; incell: upper half of the rate range */
    fill(d, grid, f); max_rate(d, grid, rhs);
    for (int n = 1; n < 100; n++) {                               /* smallest rate from the selection itself, 1 % resolution */
      lip_wi_limit_scale = 0.01 * n * R * end / lim;
      if (lip_wi_select(d, end, dts, grid) < (int)(grid->np_int_glob[IDIR] * grid->np_int_glob[JDIR])) { low = 0.01 * n * R; break; }
    }
    lip_wi_clear();
    const double cut = f == incell ? 0.5 * (low + R) : 0.7 * R;
    const char *name[3] = {"all", "part", "explicit"};
    for (int part = 0; part < 3; part++) {
      double before = 0.0, beforecu = 0.0;
      for (int n = 4; n <= 512; n *= 2) {             /* (a) every cell, (b) the cells above 0.7 of the peak rate, unchanged RKL */
        run(d, dts, grid, f, end, n, part == 2 ? off : (part ? cut : 0.0) * (end / n) / lim);
        budget(d, grid, b1);
        const double e = worst(d, ref, ENG), c = worst(d, ref, TRC);
        printf("W2 %s %s steps=%d Rdt=%.3f energy=%.4e order=%.2f cu=%.4e order=%.2f W4cu=%.2e W4e=%.2e\n", mode, name[part], n, R * end / n,
               e, before > 0.0 ? log2(before / e) : 0.0, c, beforecu > 0.0 ? log2(beforecu / c) : 0.0,
               fabs(b1[0] - b0[0]) / b0[0], fabs(b1[1] - b0[1]) / b0[1]);
        before = e; beforecu = c;
      }
    }
    return 0;
  }
  if (!strcmp(mode, "pocket") || !strcmp(mode, "speed")) {        /* density chosen so that the cell has the 84.5 ns peak rate */
    double lo = 1e-5, hi = 1.0;
    for (int n = 0; n < 60; n++) {
      pocket_rho = sqrt(lo * hi);
      fill(d, grid, pocket);
      if (max_rate(d, grid, rhs) > 5.4e7) lo = pocket_rho; else hi = pocket_rho;
    }
    int i, j, k = KBEG, ic = IBEG, jc = JBEG;
    fill(d, grid, pocket);
    const double R = max_rate(d, grid, rhs);
    DOM_LOOP(k, j, i) if (d->Vc[RHO][k][j][i] < d->Vc[RHO][KBEG][jc][ic]) { ic = i; jc = j; }
    k = KBEG;
    PrimToCons3D(d->Vc, d->Uc, &(RBox){IBEG, IEND, JBEG, JEND, KBEG, KEND, 1, 1, 1, CENTER}, grid);
    budget(d, grid, b0);
    printf("W3 rho=%.4e cell=%d,%d rate=%.4e\n", pocket_rho, ic - IBEG, jc - JBEG, R);
    const double end = atof(getenv("WI_END"));
    double Tref = 0.0, Yref = 0.0;
    if (!strcmp(mode, "speed")) {                                 /* W9: capped explicit steps, as production took them */
      const int steps = (int)ceil(end * R / (dts->rmax_par * dts->cfl_par));
      clock_t t = clock();
      run(d, dts, grid, pocket, end, steps, off);
      printf("W9 capped steps=%d dt=%.3e stages=%d seconds=%.3f\n", steps, end / steps, dts->Nrkl, (double)(clock() - t) / CLOCKS_PER_SEC);
      keep(d, ref); Tref = lip_T_from_prim((double[NVAR]){[RHO] = d->Vc[RHO][k][jc][ic], [PRS] = d->Vc[PRS][k][jc][ic], [TRC] = d->Vc[TRC][k][jc][ic]});
      Yref = d->Vc[TRC][k][jc][ic];
    } else {
      double change = 1.0;
      for (int n = 32; n <= 65536 && change > 1e-4; n *= 2) {
        run(d, dts, grid, pocket, end, n, off);
        const double T = lip_T_from_prim((double[NVAR]){[RHO] = d->Vc[RHO][k][jc][ic], [PRS] = d->Vc[PRS][k][jc][ic], [TRC] = d->Vc[TRC][k][jc][ic]});
        change = n == 32 ? 1.0 : MAX(MAX(worst(d, ref, ENG), fabs(T - Tref) / Tref), fabs(d->Vc[TRC][k][jc][ic] - Yref));
        keep(d, ref); Tref = T; Yref = d->Vc[TRC][k][jc][ic];
        printf("W3 reference steps=%d stages=%d T=%.6f Y=%.8f change=%.3e\n", n, dts->Nrkl, Tref, Yref, change);
      }
    }
    /* explicit = 1: the unchanged solver with the same steps, for information only */
    for (int explicit = 0; explicit < 2; explicit++) for (int n = 1; n <= 16; n *= 2) {
      clock_t t = clock();
      run(d, dts, grid, pocket, end, n, explicit ? off : 1.0);
      const double sec = (double)(clock() - t) / CLOCKS_PER_SEC;
      const double T = lip_T_from_prim((double[NVAR]){[RHO] = d->Vc[RHO][k][jc][ic], [PRS] = d->Vc[PRS][k][jc][ic], [TRC] = d->Vc[TRC][k][jc][ic]});
      double near = 0.0, nearcu = 0.0, other = 0.0;
      int io = 0, jo = 0;
      DOM_LOOP(k, j, i) if (i != ic || j != jc) {
        const double e = fabs(d->Uc[k][j][i][ENG] - ref[k][j][i][ENG]) / ref[k][j][i][ENG];
        if (e > other) { other = e; io = i - ic; jo = j - jc; }
        if (abs(i - ic) + abs(j - jc) == 1) {
          near = MAX(near, e);
          nearcu = MAX(nearcu, fabs(d->Uc[k][j][i][TRC] - ref[k][j][i][TRC]) / ref[k][j][i][RHO]);
        }
      }
      k = KBEG;
      budget(d, grid, b1);
      printf("%s %s steps=%d Rdt=%.3e dT=%.3e dY=%.3e neighbour_energy=%.3e neighbour_Y=%.3e other_energy=%.3e at %+d,%+d W4cu=%.2e W4e=%.2e seconds=%.4f\n",
             !strcmp(mode, "speed") ? "W9" : "W3", explicit ? "explicit" : "implicit", n, R * end / n, fabs(T - Tref) / Tref,
             fabs(d->Vc[TRC][k][jc][ic] - Yref), near, nearcu, other, io, jo, fabs(b1[0] - b0[0]) / b0[0], fabs(b1[1] - b0[1]) / b0[1], sec);
    }
    return 0;
  }
  return 1;
}
