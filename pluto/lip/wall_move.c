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
double lip_wall_ledger[4] = {0.0, 0.0, 0.0, 0.0};      /* impulse r, impulse z, work, P_w floor count */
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
      if (Pw <= 0.0) { Pw = 0.0; lip_wall_ledger[3] += 1.0; }
      double ps = sweep->press[i];
      int nv;
      NVAR_LOOP(nv) sweep->flux[i][nv] = 0.0;
      sweep->flux[i][MXn] = Pw - ps;
      sweep->flux[i][ENG] = Pw * w;
      if (own) lip_wall_moving_faces++;
      if (own) lip_wall_ledger[2] += sf * Pw * w * A * wk * dt;
    }
    if (own) lip_wall_ledger[g_dir == IDIR ? 0 : 1] += sf * Pw * A * wk * dt;
  }
}
