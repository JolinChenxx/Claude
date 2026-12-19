/* S-v1a moving wall, step 1 (docs/S-v1a_code_design.md, astra 1217-B B1/F1/F2): wall traction and the wall-frame mirror.
 *
 * Fixed grid; walls are cells flagged FLAG_INTERNAL_BOUNDARY (v1x4). Each wall cell carries a wall velocity
 * (w_r, w_z) in code units (um/ns = km/s; table m/s / 1000), zero unless a moving-wall table is loaded (step 2).
 *
 * At a fluid|solid face of a sweep, after the Riemann solver and AdvectFlux (hook in update_stage.c):
 *  - w_n == 0 exactly (every face of the static v1x4 configuration): the solver flux is left untouched (bitwise
 *    regression path); the wall traction flux[MXn] + press is only booked.
 *  - w_n != 0: impermeable moving piston. With the reconstructed gas-side face state (rho_g, u_g, p_g, a_g),
 *        q = u_g - w_n,  S = -(|q| + a_g) for gas on the left, +(|q| + a_g) for gas on the right  (Davis, wall frame)
 *        P_w = p_g + rho_g q (q - S)                                  (HLLC star pressure for the mirrored pair)
 *    and the fluxes become  F_rho = F_tracers = F_mt = F_mb = 0,  F_mn = P_w - press (PLUTO's pressure split is kept),
 *    F_E = P_w w_n. A non-positive P_w (strong expansion) is counted and floored at 0 (reported; gate 3 tests it).
 *  - The mirror states (plm_states 7b, FluidInterfaceBoundary) use v_n -> 2 w_n - v_n (lip_wall_wn), identical to
 *    the v1x4 sign flip when w_n == 0.
 * Ledger (RK2 stage weight 1/2; areas per radian: r-face r_{i+1/2} dz, z-face r dr): signed traction impulse on the gas
 * per direction and the wall work, s_f = +1 for solid-left/gas-right, -1 for gas-left/solid-right.
 * Step 2 (geometry epoch, conservative cover/uncover transaction, tables) and step 3 (replay) come next. */
#include "pluto.h"

static double **wall_wr = NULL, **wall_wz = NULL;     /* [NX2_TOT][NX1_TOT], code units */
double lip_wall_ledger[5] = {0.0, 0.0, 0.0, 0.0, 0.0}; /* per-rank partials: impulse r, impulse z, work, P_w floor
                                                          count, swept volume int s_f w A dt (for R_V); all SUM-reduced */
long lip_wall_moving_faces = 0;

static void wall_alloc(void)
{
  if (wall_wr != NULL) return;
  wall_wr = ARRAY_2D(NX2_TOT, NX1_TOT, double);
  wall_wz = ARRAY_2D(NX2_TOT, NX1_TOT, double);
  for (int j = 0; j < NX2_TOT; j++) for (int i = 0; i < NX1_TOT; i++) wall_wr[j][i] = wall_wz[j][i] = 0.0;
}

/* wall velocity of the cell at sweep index n (current sweep direction g_dir), normal component */
double lip_wall_wn(int n)
{
  if (wall_wr == NULL) return 0.0;
  if (g_dir == IDIR) return wall_wr[g_j][n];
  return wall_wz[n][g_i];
}

/* step 2 fills these from the committed geometry epoch; exposed for the gate tests */
void lip_wall_set_velocity(int i, int j, double wr, double wz)
{
  wall_alloc();
  wall_wr[j][i] = wr; wall_wz[j][i] = wz;
}

void lip_wall_flux(const Sweep *sweep, int beg, int end, double dt, Grid *grid)
{
  const State *stL = &(sweep->stateL), *stR = &(sweep->stateR);
  double wk = (TIME_STEPPING == RK2) ? 0.5 : 1.0;
  for (int i = beg; i <= end; i++) {
    int bL = (sweep->flag[i] & FLAG_INTERNAL_BOUNDARY) != 0;
    int bR = (sweep->flag[i + 1] & FLAG_INTERNAL_BOUNDARY) != 0;
    if (bL == bR) continue;
    int s = bL ? i : i + 1;                          /* solid cell (sweep index) */
    int gcell = bL ? i + 1 : i;                      /* only the owner of the gas cell books the face */
    int own = (gcell >= beg + 1 && gcell <= end);
    double w = lip_wall_wn(s);
    double sf = bL ? 1.0 : -1.0;
    double A, Pw;
    if (g_dir == IDIR) A = grid->xr[IDIR][i] * grid->dx[JDIR][g_j];
    else A = grid->x[IDIR][g_i] * grid->dx[IDIR][g_i];
    if (w == 0.0) {
      Pw = sweep->flux[i][MXn] + sweep->press[i];
    } else {
      const double *vg = bL ? stR->v[i] : stL->v[i];  /* gas-side reconstructed face state */
      double a2 = bL ? stR->a2[i] : stL->a2[i];
      double q = vg[VXn] - w, b = fabs(q) + sqrt(a2), S = bL ? b : -b;
      Pw = vg[PRS] + vg[RHO] * q * (q - S);
      if (!isfinite(Pw)) { printLog("! S-v1a: non-finite wall traction\n"); QUIT_PLUTO(1); }
      if (Pw <= 0.0) { Pw = 0.0; if (own) lip_wall_ledger[3] += 1.0; }
      double ps = sweep->press[i];
      int nv;
      NVAR_LOOP(nv) sweep->flux[i][nv] = 0.0;
      sweep->flux[i][MXn] = Pw - ps;
      sweep->flux[i][ENG] = Pw * w;
      if (own) lip_wall_moving_faces++;
      if (own) lip_wall_ledger[2] += sf * Pw * w * A * wk * dt;
      if (own) lip_wall_ledger[4] += sf * w * A * wk * dt;
    }
    if (own) lip_wall_ledger[g_dir == IDIR ? 0 : 1] += sf * Pw * A * wk * dt;
  }
}

/* ===================================================================================================================
 * S-v1a step 2 (astra 1217-B B3/B4/B5/F4): wall table v2, geometry epoch, conservative cover/uncover transaction.
 *
 * Active only when lip_tables/wall.bin exists (legacy v1x4 path untouched otherwise, bitwise).
 * Table v2 (little endian): char magic[8] = "SV1AWAL2"; int32 version = 2, nt, nr, nz; double t0_ns, dt_ns;
 *   double rc[nr], zc[nz] (PLUTO cell centres, um); then per frame uint8 mask[nz][nr], float32 wz[nz][nr],
 *   float32 wr[nz][nr] (m/s, already in the PLUTO frame: w_z = u_z + dD_P/dt). Frame k is used for
 *   t in [t0 + (k - 1/2) dt, t0 + (k + 1/2) dt) (nearest frame, ties up); t beyond the table: QUIT (fail closed).
 * Geometry epoch: once per full step (keyed on g_stepNumber), at the first of UserDefBoundary(side 0) or LipSource,
 *   at t = g_time (step start). New solid = control solid (solid_w at t) U VOF mask of the frame. If any cell changes,
 *   one global transaction (dense arrays, MPI_Allreduce SUM; the grid is 188 x 270):
 *   1. every owned old-gas cell contributes Q = U dV (all NVAR conserved), V = dV;
 *   2. covering cells (old gas -> new solid), in global-index order, hand Q to the first persistent-gas cell found by a
 *      BFS through old-gas cells, neighbours ordered by alignment with the wall velocity (ties: +z, +r, -r, -z);
 *   3. uncovered components (old solid -> new gas, 4-connected, labelled in global-index order) are mixed with their
 *      4-adjacent persistent-gas donors: U_mix = sum_D Q / (sum_D V + sum_N V), assigned to D U N;
 *      a component without donors keeps ambient (Init) gas and is booked as created (gate: must stay 0);
 *   4. each rank writes back its owned changed cells (ConsToPrim, failures counted); the halo exchange follows in
 *      Boundary(). Conservation residual of the transaction (gas totals before vs after) is booked per component.
 * =================================================================================================================== */
#ifdef PARALLEL
#include <mpi.h>
#endif

static int tab_on = -1;
double *lip_wall_rc = NULL, *lip_wall_zc = NULL;
static FILE *tab_fp = NULL;
static int tab_nt, tab_nr, tab_nz;
static double tab_t0, tab_dt;
static long tab_hdr;
static int *gi2t = NULL, *gj2t = NULL;              /* global cell index -> table index (-1 outside) */
static unsigned char *fr_mask = NULL; static float *fr_wz = NULL, *fr_wr = NULL;
static int fr_k = -1;
static unsigned char **solid_c = NULL;              /* committed local mask (incl. ghosts) */
static long ep_step = -1;
static double t_epoch = -1.0;
double lip_wall_tx[14] = {0};    /* covers, uncovers, created cells, failed routes, ConsToPrim failures, max rel residual,
                                   transactions, P_w floor (copy) */

int lip_wall_table_on(void)
{
  if (tab_on >= 0) return tab_on;
  tab_fp = fopen("lip_tables/wall.bin", "rb");
  tab_on = (tab_fp != NULL);
  if (!tab_on) return 0;
  char magic[8]; int hdr[4];
  if (fread(magic, 1, 8, tab_fp) != 8 || memcmp(magic, "SV1AWAL2", 8) != 0 || fread(hdr, sizeof(int), 4, tab_fp) != 4
      || hdr[0] != 2) { printLog("! wall.bin: bad magic/version\n"); QUIT_PLUTO(1); }
  tab_nt = hdr[1]; tab_nr = hdr[2]; tab_nz = hdr[3];
  if (fread(&tab_t0, sizeof(double), 1, tab_fp) != 1 || fread(&tab_dt, sizeof(double), 1, tab_fp) != 1
      || tab_nt < 1 || tab_nr < 1 || tab_nz < 1 || !(tab_dt > 0.0)) { printLog("! wall.bin: bad header\n"); QUIT_PLUTO(1); }
  double *rc = malloc(tab_nr * sizeof(double)), *zc = malloc(tab_nz * sizeof(double));
  if (fread(rc, sizeof(double), tab_nr, tab_fp) != (size_t)tab_nr || fread(zc, sizeof(double), tab_nz, tab_fp) != (size_t)tab_nz)
    { printLog("! wall.bin: truncated coordinates\n"); QUIT_PLUTO(1); }
  tab_hdr = ftell(tab_fp);
  { long cur = ftell(tab_fp); fseek(tab_fp, 0, SEEK_END); long len = ftell(tab_fp); fseek(tab_fp, cur, SEEK_SET);
    long want = tab_hdr + (long)tab_nt * 9L * (long)tab_nr * (long)tab_nz;
    if (len != want) { printLog("! wall.bin: length %ld, expected %ld\n", len, want); QUIT_PLUTO(1); }
    for (int q = 0; q < tab_nr; q++) if (!isfinite(rc[q]) || (q && rc[q] <= rc[q-1])) { printLog("! wall.bin: bad r centres\n"); QUIT_PLUTO(1); }
    for (int q = 0; q < tab_nz; q++) if (!isfinite(zc[q]) || (q && zc[q] <= zc[q-1])) { printLog("! wall.bin: bad z centres\n"); QUIT_PLUTO(1); } }
  fr_mask = malloc((size_t)tab_nr * tab_nz); fr_wz = malloc((size_t)tab_nr * tab_nz * sizeof(float));
  fr_wr = malloc((size_t)tab_nr * tab_nz * sizeof(float));
  print("> S-v1a: moving-wall table lip_tables/wall.bin, %d frames x %d x %d, t0 %g dt %g ns\n", tab_nt, tab_nr, tab_nz, tab_t0, tab_dt);
  lip_wall_rc = rc; lip_wall_zc = zc;           /* coordinate maps are built against the grid in wall_maps */
  return 1;
}

static void wall_maps(Grid *grid)
{
  if (gi2t != NULL) return;
  int NI = grid->np_tot_glob[IDIR], NJ = grid->np_tot_glob[JDIR];
  gi2t = malloc(NI * sizeof(int)); gj2t = malloc(NJ * sizeof(int));
  for (int ig = 0; ig < NI; ig++) {
    gi2t[ig] = -1;
    for (int q = 0; q < tab_nr; q++) if (fabs(lip_wall_rc[q] - grid->x_glob[IDIR][ig]) < 1.0e-6 * (1.0 + fabs(lip_wall_rc[q]))) { gi2t[ig] = q; break; }
  }
  for (int jg = 0; jg < NJ; jg++) {
    gj2t[jg] = -1;
    for (int q = 0; q < tab_nz; q++) if (fabs(lip_wall_zc[q] - grid->x_glob[JDIR][jg]) < 1.0e-6 * (1.0 + fabs(lip_wall_zc[q]))) { gj2t[jg] = q; break; }
  }
}

static void load_frame(int k)
{
  if (k == fr_k) return;
  size_t n = (size_t)tab_nr * tab_nz;
  long off = tab_hdr + (long)k * (long)(n + 2 * n * sizeof(float));
  if (fseek(tab_fp, off, SEEK_SET) != 0 || fread(fr_mask, 1, n, tab_fp) != n || fread(fr_wz, sizeof(float), n, tab_fp) != n
      || fread(fr_wr, sizeof(float), n, tab_fp) != n) { printLog("! wall.bin: frame %d unreadable\n", k); QUIT_PLUTO(1); }
  for (size_t q = 0; q < n; q++)
    if (!isfinite(fr_wz[q]) || !isfinite(fr_wr[q]) || fr_mask[q] > 1) { printLog("! wall.bin: frame %d invalid record\n", k); QUIT_PLUTO(1); }
  fr_k = k;
}

/* VOF wall at global cell (ig, jg) of the loaded frame, with its velocity (code units) */
static int vof_at(int ig, int jg, double *wr, double *wz)
{
  int a = gi2t[ig], b = gj2t[jg];
  *wr = *wz = 0.0;
  if (a < 0 || b < 0) return 0;                 /* outside the table window: no VOF contribution */
  size_t q = (size_t)b * tab_nr + a;
  if (!fr_mask[q]) return 0;
  *wr = fr_wr[q] * 1.0e-3; *wz = fr_wz[q] * 1.0e-3;
  return 1;
}

int lip_wall_solid_committed(int i, int j) { return solid_c != NULL && solid_c[j][i]; }
double lip_wall_epoch_time(void) { return t_epoch; }

extern int lip_control_solid_global(Grid *grid, int ig, int jg, double t);
extern double lip_control_wall_time(void);
extern void lip_crater_depth(double t, double *D, double *R);

static int gI(Grid *grid, int i) { return grid->beg[IDIR] + (i - IBEG); }
static int gJ(Grid *grid, int j) { return grid->beg[JDIR] + (j - JBEG); }

/* The same global union supplies the epoch mask and the thin-wall predicate. */
static int wall_union_at(Grid *grid, int ig, int jg, double t, double depth,
                         int table, double *wr, double *wz)
{
  int ctrl = lip_control_solid_global(grid, ig, jg, t);
  *wr = *wz = 0.0;
  if (ctrl || !table || grid->x_glob[JDIR][jg] < depth) return ctrl;
  return vof_at(ig, jg, wr, wz);
}

static int stencil_solid(Grid *grid, int ig, int jg, double t, double depth, int table)
{
  int axis = grid->gbeg[IDIR];
  if (table && ig < axis) ig = 2 * axis - 1 - ig;
  double wr, wz;
  return wall_union_at(grid, ig, jg, t, depth, table, &wr, &wz);
}

int lip_wall_thin_cell(Grid *grid, int dir, int i, int j)
{
  int table = lip_wall_table_on();
#ifdef CROWN_ON
  if (!table && g_inputParam[CROWN_ON] < 0.5) return 0;
#endif
  double t = table ? t_epoch : lip_control_wall_time();
  double depth = 0.0, radius;
  if (table) lip_crater_depth(t, &depth, &radius);
  const int ig = gI(grid, i), jg = gJ(grid, j);
  if (stencil_solid(grid, ig, jg, t, depth, table)) return 0;
  const int ngh = GetNghost();
  for (int sign = -1; sign <= 1; sign += 2) {
    for (int n = 1; n <= ngh + 1; n++) {
      int a = ig + (dir == IDIR ? sign * n : 0);
      int b = jg + (dir == JDIR ? sign * n : 0);
      if (a < 0 || a >= grid->np_tot_glob[IDIR] ||
          b < 0 || b >= grid->np_tot_glob[JDIR]) break;
      if (!stencil_solid(grid, a, b, t, depth, table)) {
        if (n > 1) return 1;
        break;
      }
    }
  }
  return 0;
}

static void reduce_sum(double *a, size_t n)
{
#ifdef PARALLEL
  MPI_Allreduce(MPI_IN_PLACE, a, (int)n, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
#else
  (void)a; (void)n;
#endif
}

static void transaction(Data *d, Grid *grid, unsigned char **snew)
{
  int NI = grid->np_tot_glob[IDIR], NJ = grid->np_tot_glob[JDIR];
  int I0 = grid->gbeg[IDIR], I1 = grid->gend[IDIR], J0 = grid->gbeg[JDIR], J1 = grid->gend[JDIR];
  size_t NC = (size_t)NI * NJ;
  static double *Q = NULL, *V = NULL, *os = NULL, *ns = NULL, *gwr = NULL, *gwz = NULL;
  static int *stamp = NULL, *queue = NULL, *qd = NULL, *xdon = NULL; static unsigned char *chg = NULL, *made = NULL;
  if (Q == NULL) {
    Q = malloc(NVAR * NC * sizeof(double)); V = malloc(NC * sizeof(double)); os = malloc(NC * sizeof(double));
    ns = malloc(NC * sizeof(double)); gwr = malloc(NC * sizeof(double)); gwz = malloc(NC * sizeof(double));
    stamp = malloc(NC * sizeof(int)); queue = malloc(NC * sizeof(int)); chg = malloc(NC); made = malloc(NC);
    qd = malloc(NC * sizeof(int)); xdon = malloc(NC * sizeof(int));
  }
  memset(Q, 0, NVAR * NC * sizeof(double)); memset(V, 0, NC * sizeof(double)); memset(os, 0, NC * sizeof(double));
  memset(ns, 0, NC * sizeof(double)); memset(gwr, 0, NC * sizeof(double)); memset(gwz, 0, NC * sizeof(double));
  static double **vp = NULL, **up = NULL; static uint16_t fl[1];
  if (vp == NULL) { vp = ARRAY_2D(1, NVAR, double); up = ARRAY_2D(1, NVAR, double); }
  int i, j, nv;
  for (j = JBEG; j <= JEND; j++) for (i = IBEG; i <= IEND; i++) {          /* 1. owned contributions */
    size_t c = (size_t)gJ(grid, j) * NI + gI(grid, i);
    os[c] = solid_c[j][i]; ns[c] = snew[j][i]; V[c] = grid->dV[0][j][i];
    gwr[c] = wall_wr[j][i]; gwz[c] = wall_wz[j][i];
    if (!solid_c[j][i]) {
      NVAR_LOOP(nv) vp[0][nv] = d->Vc[nv][0][j][i];
      PrimToCons(vp, up, 0, 0);
      NVAR_LOOP(nv) Q[nv * NC + c] = up[0][nv] * V[c];
    }
  }
  reduce_sum(Q, NVAR * NC); reduce_sum(V, NC); reduce_sum(os, NC); reduce_sum(ns, NC); reduce_sum(gwr, NC); reduce_sum(gwz, NC);
  double before[NVAR], after[NVAR], scale[NVAR];
  NVAR_LOOP(nv) before[nv] = after[nv] = scale[nv] = 0.0;
  for (int jg = J0; jg <= J1; jg++) for (int ig = I0; ig <= I1; ig++) {
    size_t c = (size_t)jg * NI + ig;
    if (os[c] < 0.5) NVAR_LOOP(nv) { before[nv] += Q[nv * NC + c]; scale[nv] += fabs(Q[nv * NC + c]); }
  }
  memset(chg, 0, NC); memset(made, 0, NC);
  for (size_t c = 0; c < NC; c++) stamp[c] = -1;
#define OLDGAS(c) (os[c] < 0.5)
#define NEWGAS(c) (ns[c] < 0.5)
#define PERSIST(c) (OLDGAS(c) && NEWGAS(c))
  /* 2. covers: BFS through old gas to the first persistent-gas cell, neighbours by wall-velocity alignment */
  int tag = 0;
  for (int jg = J0; jg <= J1; jg++) for (int ig = I0; ig <= I1; ig++) {
    size_t c0 = (size_t)jg * NI + ig;
    if (!(OLDGAS(c0) && !NEWGAS(c0))) continue;
    int dz[4] = {1, 0, 0, -1}, dr[4] = {0, 1, -1, 0}, ord[4] = {0, 1, 2, 3};
    double al[4];
    for (int q = 0; q < 4; q++) al[q] = gwz[c0] * dz[q] + gwr[c0] * dr[q];
    for (int a = 1; a < 4; a++) {                                               /* stable insertion sort, descending */
      int key = ord[a], b = a - 1;                                              /* alignment; ties keep +z,+r,-r,-z */
      while (b >= 0 && al[ord[b]] < al[key]) { ord[b + 1] = ord[b]; b--; }
      ord[b + 1] = key;
    }
    tag++;
    int h = 0, n = 0, found = -1;
    queue[n++] = (int)c0; stamp[c0] = tag;
    while (h < n && found < 0) {
      int c = queue[h++], cj = c / NI, ci = c % NI;
      for (int q = 0; q < 4; q++) {
        int nj = cj + dz[ord[q]], ni = ci + dr[ord[q]];
        if (ni < I0 || ni > I1 || nj < J0 || nj > J1) continue;
        int cc = nj * NI + ni;
        if (stamp[cc] == tag || !OLDGAS(cc)) continue;
        stamp[cc] = tag;
        if (PERSIST(cc)) { found = cc; break; }
        queue[n++] = cc;
      }
    }
    if (found < 0) {                       /* amendment D fallback: route through any cells to the nearest persistent gas */
      tag++; h = 0; n = 0; queue[n++] = (int)c0; stamp[c0] = tag; qd[0] = 0;
      while (h < n && found < 0) {
        int c = queue[h], dd = qd[h]; h++;
        int cj = c / NI, ci = c % NI;
        for (int q = 0; q < 4; q++) {
          int nj = cj + dz[ord[q]], ni = ci + dr[ord[q]];
          if (ni < I0 || ni > I1 || nj < J0 || nj > J1) continue;
          int cc = nj * NI + ni;
          if (stamp[cc] == tag) continue;
          stamp[cc] = tag;
          if (PERSIST(cc)) { found = cc; if (dd + 1 > lip_wall_tx[9]) lip_wall_tx[9] = dd + 1; break; }
          qd[n] = dd + 1; queue[n++] = cc;
        }
      }
      if (found < 0) { lip_wall_tx[3] += 1.0; continue; }
      lip_wall_tx[7] += 1.0; lip_wall_tx[12] += V[c0];
    }
    NVAR_LOOP(nv) { Q[nv * NC + found] += Q[nv * NC + c0]; Q[nv * NC + c0] = 0.0; }
    chg[found] = 1; lip_wall_tx[0] += 1.0; lip_wall_tx[10] += V[c0];
  }
  /* 3. uncovered components and their persistent-gas donors (astra 1217-D B2): components that share a donor are
        merged (union-find), and each group is mixed ONCE from the post-cover snapshot, every donor counted once. */
  static int *comp = NULL, *uf = NULL; static double *gq = NULL, *gv = NULL; static char *fbc = NULL;
  if (comp == NULL) { comp = malloc(NC * sizeof(int)); uf = malloc(NC * sizeof(int)); }
  for (size_t c = 0; c < NC; c++) comp[c] = -1;
  int ncomp = 0;
  for (int jg = J0; jg <= J1; jg++) for (int ig = I0; ig <= I1; ig++) {
    size_t c0 = (size_t)jg * NI + ig;
    if (!(!OLDGAS(c0) && NEWGAS(c0)) || comp[c0] >= 0) continue;
    int h = 0, n = 0;
    queue[n++] = (int)c0; comp[c0] = ncomp;
    while (h < n) {
      int c = queue[h++], cj = c / NI, ci = c % NI;
      int nb[4] = {c + NI, c + 1, c - 1, c - NI}, okb[4] = {cj + 1 <= J1, ci + 1 <= I1, ci - 1 >= I0, cj - 1 >= J0};
      for (int q = 0; q < 4; q++) if (okb[q]) {
        int cc = nb[q];
        if (comp[cc] < 0 && !OLDGAS(cc) && NEWGAS(cc)) { comp[cc] = ncomp; queue[n++] = cc; }
      }
    }
    uf[ncomp] = ncomp; ncomp++;
  }
#define FIND(x) ({ int _r = (x); while (uf[_r] != _r) _r = uf[_r] = uf[uf[_r]]; _r; })
  for (int jg = J0; jg <= J1; jg++) for (int ig = I0; ig <= I1; ig++) {      /* donors merge the components they touch */
    int c = jg * NI + ig;
    if (!PERSIST(c)) continue;
    int nb[4] = {c + NI, c + 1, c - 1, c - NI}, okb[4] = {jg + 1 <= J1, ig + 1 <= I1, ig - 1 >= I0, jg - 1 >= J0}, first = -1;
    for (int q = 0; q < 4; q++) if (okb[q] && comp[nb[q]] >= 0) {
      int r = FIND(comp[nb[q]]);
      if (first < 0) first = r; else if (r != first) uf[r] = first;
    }
  }
  /* amendment D fallback: a group with no adjacent persistent-gas donor takes, as donors, all persistent-gas cells at
     the minimal BFS distance (through any cells) from its cells; groups sharing such a donor are merged, so every
     donor is still debited once */
  for (size_t c = 0; c < NC; c++) xdon[c] = -1;
  if (ncomp > 0) {
    char *hasd = calloc(ncomp, 1);
    fbc = realloc(fbc, ncomp);
    memset(fbc, 0, ncomp);
    for (int jg = J0; jg <= J1; jg++) for (int ig = I0; ig <= I1; ig++) {
      int c = jg * NI + ig;
      if (!PERSIST(c)) continue;
      int nb[4] = {c + NI, c + 1, c - 1, c - NI}, okb[4] = {jg + 1 <= J1, ig + 1 <= I1, ig - 1 >= I0, jg - 1 >= J0};
      for (int q = 0; q < 4; q++) if (okb[q] && comp[nb[q]] >= 0) hasd[FIND(comp[nb[q]])] = 1;
    }
    for (int r0 = 0; r0 < ncomp; r0++) {
      if (FIND(r0) != r0 || hasd[r0]) continue;
      tag++; int h = 0, n = 0;
      for (size_t c = 0; c < NC; c++) if (comp[c] >= 0 && FIND(comp[c]) == r0) { stamp[c] = tag; qd[n] = 0; queue[n++] = (int)c; }
      int best = -1;
      while (h < n) {
        int c = queue[h], dd = qd[h]; h++;
        if (best >= 0 && dd >= best) break;
        int cj = c / NI, ci = c % NI;
        int nb[4] = {c + NI, c + 1, c - 1, c - NI}, okb[4] = {cj + 1 <= J1, ci + 1 <= I1, ci - 1 >= I0, cj - 1 >= J0};
        for (int q = 0; q < 4; q++) if (okb[q]) {
          int cc = nb[q];
          if (stamp[cc] == tag) continue;
          stamp[cc] = tag;
          if (PERSIST(cc)) {
            best = dd + 1;
            int r = FIND(r0), o = -1;
            int nb2[4] = {cc + NI, cc + 1, cc - 1, cc - NI}, cj2 = cc / NI, ci2 = cc % NI;
            int okb2[4] = {cj2 + 1 <= J1, ci2 + 1 <= I1, ci2 - 1 >= I0, cj2 - 1 >= J0};
            for (int q2 = 0; q2 < 4; q2++) if (okb2[q2] && comp[nb2[q2]] >= 0) { o = FIND(comp[nb2[q2]]); break; }
            if (o < 0 && xdon[cc] >= 0) o = FIND(xdon[cc]);
            if (o >= 0 && o != r) uf[o] = r;
            xdon[cc] = r;
          } else { qd[n] = dd + 1; queue[n++] = cc; }
        }
      }
      if (best < 0) continue;                                                   /* stays donorless: abort below */
      lip_wall_tx[8] += 1.0; if (best > lip_wall_tx[9]) lip_wall_tx[9] = best;
      fbc[r0] = 1;
    }
    free(hasd);
  }
  if (ncomp > 0) {
    gq = realloc(gq, (size_t)ncomp * NVAR * sizeof(double)); gv = realloc(gv, (size_t)ncomp * sizeof(double));
    int *gd = calloc(ncomp, sizeof(int));
    char *fbg = calloc(ncomp, 1);
    for (int x = 0; x < ncomp; x++) if (fbc[x]) fbg[FIND(x)] = 1;
    for (int g = 0; g < ncomp; g++) { gv[g] = 0.0; NVAR_LOOP(nv) gq[(size_t)g * NVAR + nv] = 0.0; }
    for (int jg = J0; jg <= J1; jg++) for (int ig = I0; ig <= I1; ig++) {    /* group sums from the snapshot */
      int c = jg * NI + ig, g = -1;
      if (comp[c] >= 0) g = FIND(comp[c]);
      else if (PERSIST(c)) {
        int nb[4] = {c + NI, c + 1, c - 1, c - NI}, okb[4] = {jg + 1 <= J1, ig + 1 <= I1, ig - 1 >= I0, jg - 1 >= J0};
        for (int q = 0; q < 4 && g < 0; q++) if (okb[q] && comp[nb[q]] >= 0) g = FIND(comp[nb[q]]);
        if (g < 0 && xdon[c] >= 0) g = FIND(xdon[c]);
        if (g >= 0) { NVAR_LOOP(nv) gq[(size_t)g * NVAR + nv] += Q[nv * NC + c]; gd[g]++; }
      }
      if (g >= 0) gv[g] += V[c];
    }
    for (int jg = J0; jg <= J1; jg++) for (int ig = I0; ig <= I1; ig++) {    /* assign once */
      int c = jg * NI + ig, g = -1;
      if (comp[c] >= 0) { g = FIND(comp[c]); lip_wall_tx[1] += 1.0; lip_wall_tx[11] += V[c]; if (fbg[g]) lip_wall_tx[13] += V[c]; }
      else if (PERSIST(c)) {
        int nb[4] = {c + NI, c + 1, c - 1, c - NI}, okb[4] = {jg + 1 <= J1, ig + 1 <= I1, ig - 1 >= I0, jg - 1 >= J0};
        for (int q = 0; q < 4 && g < 0; q++) if (okb[q] && comp[nb[q]] >= 0) g = FIND(comp[nb[q]]);
        if (g < 0 && xdon[c] >= 0) g = FIND(xdon[c]);
      }
      if (g < 0) continue;
      if (gd[g] == 0) { made[c] = 1; lip_wall_tx[2] += 1.0; continue; }
      NVAR_LOOP(nv) Q[nv * NC + c] = gq[(size_t)g * NVAR + nv] / gv[g] * V[c];
      chg[c] = 1;
    }
    free(gd); free(fbg);
  }
#undef FIND
  /* 4. stage, validate and measure (astra 1217-D B3): every rank converts every changed cell identically; any failed
        route, donorless group, invalid state or residual above 1e-12 aborts the run (fail closed, nothing committed). */
  static double *stg = NULL;
  stg = realloc(stg, NVAR * NC * sizeof(double));
  int bad = (lip_wall_tx[3] > 0.0) || (lip_wall_tx[2] > 0.0), nbad = 0;
  for (size_t c = 0; c < NC; c++) {                                             /* inputs must be finite */
    if (!isfinite(V[c])) bad = 1;
    NVAR_LOOP(nv) if (!isfinite(Q[nv * NC + c])) bad = 1;
  }
  for (int jg = J0; jg <= J1; jg++) for (int ig = I0; ig <= I1; ig++) {
    size_t c = (size_t)jg * NI + ig;
    if (!NEWGAS(c)) continue;
    if (!chg[c]) { NVAR_LOOP(nv) after[nv] += Q[nv * NC + c]; continue; }
    NVAR_LOOP(nv) up[0][nv] = Q[nv * NC + c] / V[c];
    fl[0] = 0;
    int err = ConsToPrim(up, vp, 0, 0, fl);
    int ok = (err == 0) && (fl[0] == 0) && vp[0][RHO] > 0.0 && vp[0][PRS] > 0.0;
    NVAR_LOOP(nv) ok = ok && isfinite(vp[0][nv]);
    #if NTRACER > 0
    ok = ok && vp[0][TRC] >= -1.0e-12 && vp[0][TRC] <= 1.0 + 1.0e-12;
    #endif
    if (!ok) { nbad++; bad = 1; }
    NVAR_LOOP(nv) stg[nv * NC + c] = vp[0][nv];
    PrimToCons(vp, up, 0, 0);                                                   /* measured round trip */
    NVAR_LOOP(nv) after[nv] += up[0][nv] * V[c];
  }
  lip_wall_tx[4] += nbad;
  double res = 0.0;
  NVAR_LOOP(nv) {
    double r = fabs(after[nv] - before[nv]) / (scale[nv] > 0.0 ? scale[nv] : 1.0);
    if (r > res) res = r;
  }
  if (!isfinite(res)) { bad = 1; res = HUGE_VAL; }
  NVAR_LOOP(nv) if (!isfinite(after[nv]) || !isfinite(before[nv])) bad = 1;
  if (res > lip_wall_tx[5]) lip_wall_tx[5] = res;
  lip_wall_tx[6] += 1.0;
  if (bad || res > 1.0e-12) {
    printLog("! S-v1a transaction rejected at t = %.9g ns: failed routes %g, donorless cells %g, invalid states %d, "
             "residual %.3e (limit 1e-12)\n", g_time, lip_wall_tx[3], lip_wall_tx[2], nbad, res);
    QUIT_PLUTO(1);
  }
  /* 5. commit: owned changed cells */
  for (j = JBEG; j <= JEND; j++) for (i = IBEG; i <= IEND; i++) {
    size_t c = (size_t)gJ(grid, j) * NI + gI(grid, i);
    if (!NEWGAS(c) || !chg[c]) continue;
    NVAR_LOOP(nv) d->Vc[nv][0][j][i] = stg[nv * NC + c];
  }
#undef OLDGAS
#undef NEWGAS
#undef PERSIST
}

/* mask (and, if setvel, wall velocities) at time t for every local cell incl. ghosts; control solid takes precedence;
   axis ghosts take the even reflection of both control and VOF (w_r odd) (astra 1217-D FIX) */
static int frame_of(double t)
{
  int k = (int)floor((t - tab_t0) / tab_dt + 0.5);
  if (k < 0) { printLog("! S-v1a: t = %g ns before the wall table\n", t); QUIT_PLUTO(1); }
  if (k >= tab_nt) { printLog("! S-v1a: t = %g ns beyond the wall table\n", t); QUIT_PLUTO(1); }
  return k;
}
static void build_mask(Grid *grid, double t, unsigned char **m, int setvel)
{
  int k = frame_of(t);
  load_frame(k);
  double Dt, Rt;
  lip_crater_depth(t, &Dt, &Rt);                                /* same clock as the control (astra 1217-E B6) */
  int i, j, I0 = grid->gbeg[IDIR];
  for (j = 0; j < NX2_TOT; j++) for (i = 0; i < NX1_TOT; i++) {
    int ig = gI(grid, i), jg = gJ(grid, j), sgn = 1;
    if (ig < I0) { ig = 2 * I0 - 1 - ig; sgn = -1; }
    double wr, wz;
    m[j][i] = (unsigned char)wall_union_at(grid, ig, jg, t, Dt, 1, &wr, &wz);
    if (setvel) lip_wall_set_velocity(i, j, sgn * wr, wz);
  }
}

/* Records (astra 1217-D B5, 1217-E B4/B5): rank 0 writes wall_epochs.log. Phase 0 = start of a step BEFORE its
   transaction (= the state a checkpoint at this time holds: ledgers through the previous step); phase 1 = after the
   transaction; phase 2 = terminal (lip_wall_terminal, from Analysis). The very first epoch's records are held in
   memory until the second epoch shows that the run is not a restart (startup Boundary precedes RestartFromFile). */
#define NREC 25
static char *rec_buf = NULL; static size_t rec_len = 0;
static void epoch_record(Grid *grid, int k, double nchg, int phase, int hold)
{
  double led[5], vg = 0.0;
  for (int q = 0; q < 5; q++) led[q] = lip_wall_ledger[q];
  for (int j = JBEG; j <= JEND; j++) for (int i = IBEG; i <= IEND; i++) if (!solid_c[j][i]) vg += grid->dV[0][j][i];
  reduce_sum(led, 5); reduce_sum(&vg, 1);
  if (prank != 0) return;
  char line[1024];
  snprintf(line, sizeof line, "%ld %.17g %d %g %.17g %.17g %.17g %g %.17g %g %g %g %g %g %.3e %g %.17g %g %g %g %.17g %.17g %.17g %.17g %d\n",
           g_stepNumber, g_time, k, nchg, led[0], led[1], led[2], led[3], led[4], lip_wall_tx[0], lip_wall_tx[1], lip_wall_tx[2],
           lip_wall_tx[3], lip_wall_tx[4], lip_wall_tx[5], lip_wall_tx[6], vg, lip_wall_tx[7], lip_wall_tx[8], lip_wall_tx[9],
           lip_wall_tx[10], lip_wall_tx[11], lip_wall_tx[12], lip_wall_tx[13], phase);
  if (hold) { rec_buf = realloc(rec_buf, rec_len + strlen(line) + 1); memcpy(rec_buf + rec_len, line, strlen(line) + 1); rec_len += strlen(line); return; }
  FILE *fp = fopen("wall_epochs.log", "a");
  if (ftell(fp) == 0)
    fprintf(fp, "# step t_epoch_ns frame nchg I_r I_z work Pw_floor swept_V covers uncovers created failed c2p max_res transactions V_gas"
                " fb_cover fb_groups fb_maxdist V_cover V_uncover V_fb_cover V_fb_uncover phase(0 pre,1 post,2 terminal)"
                " (per radian, code units)\n");
  if (rec_len) { fputs(rec_buf, fp); rec_len = 0; }
  fputs(line, fp);
  fclose(fp);
}

void lip_wall_terminal(Grid *grid) { if (lip_wall_table_on() && solid_c != NULL) epoch_record(grid, frame_of(g_time), 0.0, 2, 0); }

/* B4 (1217-E): geometry = last phase-1 record strictly before the restart time; ledgers/counters = the phase-0 record
   AT the restart time (the checkpoint state); missing -> fail closed. Later records are truncated (branch). */
static void restart_restore(Grid *grid)
{
  rec_len = 0;                                                  /* the startup epoch's held records are discarded */
  FILE *fp = fopen("wall_epochs.log", "r");
  if (fp == NULL) { printLog("! S-v1a restart: wall_epochs.log missing\n"); QUIT_PLUTO(1); }
  char line[1024]; double best_t = -1e300, rec_at[NREC], rec_b[NREC]; int have_at = 0, have_b = 0;
  size_t cap = 1 << 20, used = 0; char *keep = malloc(cap); keep[0] = 0;
  while (fgets(line, sizeof line, fp)) {
    if (line[0] == '#') continue;
    double r[NREC]; int n = 0; char *p = line, *e;
    for (n = 0; n < NREC; n++) { r[n] = strtod(p, &e); if (e == p) break; p = e; }
    if (n != NREC) continue;
    int at = fabs(r[1] - g_time) <= 1e-12 * (1.0 + fabs(g_time));
    if (at && r[24] == 0.0) { memcpy(rec_at, r, sizeof r); have_at = 1; }
    if (r[1] < g_time && !at) {
      if (r[24] == 1.0 && r[1] >= best_t) { best_t = r[1]; memcpy(rec_b, r, sizeof r); have_b = 1; }
      size_t L = strlen(line);
      if (used + L + 1 > cap) { cap *= 2; keep = realloc(keep, cap); }
      memcpy(keep + used, line, L + 1); used += L;
    }
  }
  fclose(fp);
  if (!have_b || !have_at) {
    printLog("! S-v1a restart at t = %.12g: incomplete epoch history (post-before %d, pre-at %d)\n", g_time, have_b, have_at);
    QUIT_PLUTO(1);
  }
  build_mask(grid, rec_b[1], solid_c, 0);
  for (int q = 0; q < 5; q++) lip_wall_ledger[q] = (prank == 0) ? rec_at[4 + q] : 0.0;
  for (int q = 0; q < 7; q++) lip_wall_tx[q] = rec_at[9 + q];
  for (int q = 7; q < 14; q++) lip_wall_tx[q] = rec_at[10 + q];
#ifdef PARALLEL
  MPI_Barrier(MPI_COMM_WORLD);
#endif
  if (prank == 0) {                                             /* branch: drop records at/after the restart time */
    FILE *fw = fopen("wall_epochs.log", "w");
    fprintf(fw, "# (restarted at t = %.17g; later records truncated)\n", g_time);
    fputs(keep, fw); fclose(fw);
  }
  free(keep);
  print("> S-v1a restart: geometry from the epoch at t = %.12g ns, ledgers from the pre-transaction record at t = %.12g ns\n", rec_b[1], g_time);
}

/* once per full step, before either operator: commit the geometry and run the transaction if the mask changed */
void lip_wall_epoch(Data *d, Grid *grid)
{
  if (!lip_wall_table_on()) return;
  if ((long)g_stepNumber == ep_step && solid_c != NULL) return;
  int first = (solid_c == NULL);
  int restarted = !first && ((long)g_stepNumber != ep_step + 1 || g_time < t_epoch);
  ep_step = g_stepNumber; t_epoch = g_time;
  wall_alloc(); wall_maps(grid);
  if (first) solid_c = ARRAY_2D(NX2_TOT, NX1_TOT, unsigned char);
  if (restarted) restart_restore(grid);
  static unsigned char **snew = NULL;
  if (snew == NULL) snew = ARRAY_2D(NX2_TOT, NX1_TOT, unsigned char);
  int i, j, k = frame_of(g_time);
  if (!first) epoch_record(grid, k, 0.0, 0, 0);                 /* phase 0: checkpoint-equivalent state */
  build_mask(grid, g_time, snew, 1);
  double nchg = 0.0;
  if (!first)
    for (j = JBEG; j <= JEND; j++) for (i = IBEG; i <= IEND; i++) if (snew[j][i] != solid_c[j][i]) nchg += 1.0;
  reduce_sum(&nchg, 1);
  if (!first && nchg > 0.0) transaction(d, grid, snew);
  for (j = 0; j < NX2_TOT; j++) for (i = 0; i < NX1_TOT; i++) solid_c[j][i] = snew[j][i];
  epoch_record(grid, k, nchg, 1, first);                        /* phase 1 (held for the very first epoch) */
}
