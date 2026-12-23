/* lip_glue.c -- table loading, EOS helpers, the operator-split source step LipSource() and budgets.
 *
 * LipSource (called once per full step from the local copy of split_source.c), per radial column:
 *   1. T(ρ,p,Y) for every cell; α1064(ρ,T,Y) from opt.bin.
 *   2. Laser: collimated column marching from the top boundary down to the target face and back up
 *      after reflection of the unabsorbed part (1 − A(t,r)), A from the target source table.
 *   3. Radiation: Q = 4π·NEC (thin or trap per NEC_LIMIT), limited so that the cell does not cool below
 *      T_FLOOR within one step (the withheld energy is booked as "rad_limited").
 *   4. Evaporation (j = first interior row above the target): mass ṁ, Cu mass ṁ, z-momentum ṁ u_v and
 *      total enthalpy ṁ h_v enter as conservative sources.
 * Requires each MPI rank to hold complete z columns (run with -dec N 1).
 * Budgets (J, kg) are accumulated per rank and written by lip_analysis() to budget.csv; the surface
 * transmission I_surf/I_top(t, r) is appended to surftrans_<rank>.txt for the Picard iteration. */
#include "lip_glue.h"
#include "lip_sync.h"
#include "lip_e1.h"
#include <stdio.h>
#include <string.h>
#include <errno.h>
#include <dirent.h>

LipEOS      lip_eos;
LipTable    lip_opt;
LipSrcTable lip_src;
static int  lip_ready = 0, i_alpha = -1, i_nec = -1, i_kappa = -1, i_D = -1, i_dh = -1;
static int  s_mdot, s_Tv, s_rhov, s_uv, s_A, s_Ts, s_mpe = -1, s_tpe = -1;   /* s_mpe: P2-PE near-critical ejecta flux (optional field) */
static int s_mcum, s_kcum;
static int has_pe_v2;
static double **q_las = NULL, **q_rad = NULL, **T_cell = NULL;
static double *trans = NULL, *pw_cell = NULL;
static double B_bp[1];   /* v1k: evaporated mass suppressed by back pressure (kg) */
static double B_mom[1];  /* v1p: z-momentum injected with the vapour (kg m/s) */
static double B_cd[1];   /* v1s: Cu mass recondensed on the target (kg) */
enum { PE_MASS, PE_VETO, PE_CAPPED, PE_UNPLACED, PE_KIN, PE_KIN_CAPPED, PE_KIN_UNPLACED, PE_COUNT };
static double B_pe[PE_COUNT];  /* cumulative kg or J */
static double B_dr[1];   /* v1n: droplet mass left condensed by the energy limit (kg) */
static double B_bd[1];   /* v1m: energy held in non-equilibrium ionisation (J, cumulative transfer = current store) */
static double **I_cell = NULL, **Te_cell = NULL;
/* v1r (PREREG 2026-11-25): droplet parcels, one per launch bin of LIP_PAR_BIN; identical on every rank */
#define LIP_NPAR    4096
#define LIP_PAR_BIN 1.0e-9   /* s, num: launch-time bin of one parcel */
static int    np_par = 0, par_j[LIP_NPAR], par_next[LIP_NPAR], *row_head = NULL;
static double par_tL[LIP_NPAR], par_m0[LIP_NPAR], par_m[LIP_NPAR], par_ev[LIP_NPAR], par_W[2 * LIP_NPAR];
static double par_a[LIP_NPAR], par_C[LIP_NPAR], **qfm_c = NULL, **K_c = NULL;
static double B_par[2];  /* v1r: launched, evaporated droplet mass (kg, global) */
static double drop_done;
static double preion_K_in = 0.0;  /* v1y bracket (PREREG 2026-12-03): K from lip_tables/preion.txt; absent = off */
static double B[9];   /* budget: inc, gas_abs, targ_abs, esc, rad, rad_limited, mass_src, energy_src, wall (gas->target) */
static char budget_path[80] = "budget.csv";
static int new_budget_segment;
static long budget_start;
static long feedback_segment;

void lip_init(void)
{
  if (lip_ready) return;
  if (lip_eos_init(&lip_eos, "lip_tables/eos.bin")) { printLog("! lip: cannot read lip_tables/eos.bin\n"); QUIT_PLUTO(1); }
  if (lip_table_read("lip_tables/opt.bin", &lip_opt)) { printLog("! lip: cannot read lip_tables/opt.bin\n"); QUIT_PLUTO(1); }
  i_alpha = lip_table_field(&lip_opt, "alpha1064");
  { FILE *fk = fopen("lip_tables/preion.txt", "r");
    if (fk) { if (fscanf(fk, "%lf", &preion_K_in) != 1 || preion_K_in < 1.0) { printLog("! lip: lip_tables/preion.txt unreadable or K < 1\n"); QUIT_PLUTO(1); }
              fclose(fk); printLog("> lip: v1y pre-ionisation bracket K = %g\n", preion_K_in); } }
  i_nec = lip_table_field(&lip_opt, (g_inputParam[NEC_LIMIT] > 0.5 && g_inputParam[NEC_LIMIT] < 1.5) ? "nec_trap" : "nec_thin");  /* 2/3: v2u bracket on thin */
  i_kappa = lip_table_field(&lip_opt, "kappa");
  i_D = lip_table_field(&lip_opt, "D_cuair"); i_dh = lip_table_field(&lip_opt, "dh_dY");
  if (lip_e1_on()) lip_e1_init();
  else if (lip_sync_on()) lip_sync_init();
  else if (lip_src_read("lip_tables/target_source.bin", &lip_src)) { printLog("! lip: cannot read target_source.bin\n"); QUIT_PLUTO(1); }
  if (!lip_sync_on() && !lip_e1_on()) lip_knots_init();
  s_mdot = lip_src_field(&lip_src, "mdot"); s_Tv = lip_src_field(&lip_src, "Tv");
  s_rhov = lip_src_field(&lip_src, "rhov"); s_uv = lip_src_field(&lip_src, "uv"); s_A = lip_src_field(&lip_src, "A"); s_Ts = lip_src_field(&lip_src, "Ts");
  s_mpe = lip_src_field(&lip_src, "mdot_pe");   /* P2-PE: present only in near-critical tables; -1 keeps v1x5 behaviour */
  s_tpe = lip_src_field(&lip_src, "T_pe");      /* P2-PE v2: ejecta temperature T_lim(t, r); -1 -> fixed DROP_TCAP (P2-PE v1) */
  s_mcum = lip_src_field(&lip_src, "Mpe_cum");
  s_kcum = lip_src_field(&lip_src, "Kpe_cum");
  has_pe_v2 = s_tpe >= 0;
  if ((s_mcum < 0) != (s_kcum < 0)) { printLog("! lip: incomplete cumulative PE table\n"); QUIT_PLUTO(1); }
  if (has_pe_v2 && (s_mcum < 0 || s_kcum < 0)) {
    printLog("! P2-PE v2 source table lacks Mpe_cum/Kpe_cum. Rebuild it with the current lipsim.target.build before running.\n");
    QUIT_PLUTO(1);
  }
  if (s_mpe >= 0) printLog("> lip: P2-PE near-critical ablation source present in target_source.bin\n");
  if (!lip_e1_on() && (s_mdot < 0 || s_Tv < 0 || s_rhov < 0 || s_uv < 0 || s_A < 0)) { printLog("! lip: source table fields missing\n"); QUIT_PLUTO(1); }
#if THERMAL_CONDUCTION != NO
  if (i_kappa < 0 || (s_Ts < 0 && !lip_e1_on()) || i_D < 0 || i_dh < 0) { printLog("! lip: conduction build needs opt.bin fields kappa, D_cuair, dh_dY and source field Ts (v1 step-2 tables)\n"); QUIT_PLUTO(1); }
#endif
  if (g_inputParam[DROP_A0] > 0.0 && (g_inputParam[DROP_VD] <= 0.0 || g_inputParam[DROP_TPL] > 0.0 || g_inputParam[DROP_TB] <= 0.0
                                       || g_inputParam[DROP_RL] <= 0.0 || i_kappa < 0)) {
    printLog("! lip: v1r (DROP_A0 > 0) needs DROP_VD > 0, DROP_TPL = 0, DROP_TB > 0, DROP_RL > 0 and opt.bin kappa\n"); QUIT_PLUTO(1); }
  memset(B, 0, sizeof(B)); memset(B_bp, 0, sizeof(B_bp)); memset(B_bd, 0, sizeof(B_bd)); memset(B_dr, 0, sizeof(B_dr)); memset(B_mom, 0, sizeof(B_mom)); memset(B_par, 0, sizeof(B_par)); memset(B_cd, 0, sizeof(B_cd)); memset(B_pe, 0, sizeof(B_pe));
  lip_ready = 1;
}

double lip_Y(const double *v)
{
  double Y = v[TRC];
  return Y < 0.0 ? 0.0 : (Y > 1.0 ? 1.0 : Y);
}

double lip_T_from_prim(double *v)
{
  double T;
  lip_init();
  lip_eos_T_from_p(&lip_eos, v[RHO] * LIP_RHO_SI, v[PRS] * LIP_PRS_SI, lip_Y(v), &T);
  return T;
}

double lip_kappa_SI(double *v)
{
  lip_init();
  if (i_kappa < 0) return 0.0;
  double T = lip_T_from_prim(v);
  return lip_interp(&lip_opt, i_kappa, log10(v[RHO] * LIP_RHO_SI), log10(T), lip_Y(v), 1);
}

double lip_cv_code(double *v)
{
  double T = lip_T_from_prim(v), rho = v[RHO] * LIP_RHO_SI, Y = lip_Y(v);
  double h = 1.0e-3;
  double cv = (lip_eos_e(&lip_eos, rho, T * (1 + h), Y) - lip_eos_e(&lip_eos, rho, T * (1 - h), Y)) / (2 * h * T);
  return cv / (LIP_VEL_SI * LIP_VEL_SI);   /* J/kg/K -> code energy per mass per K */
}

void lip_diff_code(double *v, double *D, double *dh)
{
  /* Cu–air binary diffusion coefficient [code length^2/time] and h_Cu - h_air [code energy/mass] */
  lip_init();
  double T = lip_T_from_prim(v), lr = log10(v[RHO] * LIP_RHO_SI), Y = lip_Y(v);
  *D  = lip_interp(&lip_opt, i_D,  lr, log10(T), Y, 1) / (LIP_LEN_SI * LIP_VEL_SI);
  *dh = lip_interp(&lip_opt, i_dh, lr, log10(T), Y, 0) / (LIP_VEL_SI * LIP_VEL_SI);
}

double lip_cu_vth_code(double *v)
{
  /* mean thermal speed of Cu atoms sqrt(8 k T / (pi m_Cu)) in code velocity units */
  const double kB = 1.380649e-23, mCu = 63.546 * 1.66053906660e-27;   /* registry k_B, A_Cu, amu */
  double T = lip_T_from_prim(v);
  return sqrt(8.0 * kB * T / (CONST_PI * mCu)) / LIP_VEL_SI;
}

static int pulse_n = -1; static double *pulse_t = NULL, *pulse_P = NULL;
static double pulse_power(double t)
{
  if (pulse_n < 0) {
    FILE *fp = fopen("lip_tables/pulse.txt", "r");
    if (!fp || fscanf(fp, "%d", &pulse_n) != 1 || pulse_n < 2) { printLog("! lip: PULSE_TAB=1 but lip_tables/pulse.txt unreadable\n"); QUIT_PLUTO(1); }
    pulse_t = (double *)malloc(pulse_n * sizeof(double)); pulse_P = (double *)malloc(pulse_n * sizeof(double));
    for (int n = 0; n < pulse_n; n++) if (fscanf(fp, "%lf %lf", &pulse_t[n], &pulse_P[n]) != 2) { printLog("! lip: pulse.txt short\n"); QUIT_PLUTO(1); }
    fclose(fp);
  }
  if (t <= pulse_t[0] || t >= pulse_t[pulse_n - 1]) return 0.0;
  double dt = pulse_t[1] - pulse_t[0];                       /* uniform spacing (written by lipsim.batch) */
  int k = (int)((t - pulse_t[0]) / dt); if (k > pulse_n - 2) k = pulse_n - 2;
  double f = (t - pulse_t[k]) / dt;
  return (1.0 - f) * pulse_P[k] + f * pulse_P[k + 1];
}

static double laser_I(double r, double t)
{
  double w = 0.5 * g_inputParam[D_BEAM];
  if (g_inputParam[PULSE_TAB] > 0.5) return pulse_power(t) * 2.0 / (CONST_PI * w * w) * exp(-2.0 * r * r / (w * w));
  double s = g_inputParam[FWHM] / (2.0 * sqrt(2.0 * log(2.0)));
  double P = g_inputParam[E_PULSE] / (s * sqrt(2.0 * CONST_PI)) * exp(-0.5 * pow((t - g_inputParam[T_PEAK]) / s, 2));
  return P * 2.0 / (CONST_PI * w * w) * exp(-2.0 * r * r / (w * w));
}

/* v1r: free-molecular flux and Kirchhoff conductivity integral for a droplet at T_b in the gas (rho, T, Y) */
static void drop_gas_flux(double rho, double T, double Y, double *qfm, double *K)
{
  const double mCu = 63.546 * 1.66053906660e-27, mAir = 28.96 * 1.66053906660e-27;   /* registry A_Cu, amu; air */
  double Tb = g_inputParam[DROP_TB];
  *qfm = 0.0; *K = 0.0;
  if (T <= Tb || rho <= 0.0) return;
  double mbar = 1.0 / (Y / mCu + (1.0 - Y) / mAir);
  double eg = lip_eos_e(&lip_eos, rho, T, Y) + 0.5 * lip_eos_p(&lip_eos, rho, T, Y) / rho;
  double eb = lip_eos_e(&lip_eos, rho, Tb, Y) + 0.5 * lip_eos_p(&lip_eos, rho, Tb, Y) / rho;
  *qfm = lip_drop_qfm(rho, T, mbar, eg - eb);
  const int nk = 8;                                                /* num: trapezoid points of the Kirchhoff integral */
  double lr = log10(rho), s = 0.0, kp = 0.0;
  for (int n = 0; n <= nk; n++) {
    double Tn = Tb + (T - Tb) * n / nk;
    double kn = lip_interp(&lip_opt, i_kappa, lr, log10(Tn), Y, 1);
    if (n > 0) s += 0.5 * (kp + kn) * (T - Tb) / nk;
    kp = kn;
  }
  *K = s;
}

/* v1n/v1r energy limit: largest dmd in [0, dmd] such that the mixture stays at or above T_boil */
static double drop_energy_limit(double m, double mY, double ei, double dmd, double einj)
{
  double lo = 0.0, hi = dmd, Yd = (mY + hi) / (m + hi);
  if (ei + hi * einj >= (m + hi) * lip_eos_e(&lip_eos, m + hi, g_inputParam[DROP_TB], Yd)) return dmd;
  for (int it = 0; it < 50; it++) {
    double mid = 0.5 * (lo + hi), Ym = (mY + mid) / (m + mid);
    if (ei + mid * einj >= (m + mid) * lip_eos_e(&lip_eos, m + mid, g_inputParam[DROP_TB], Ym)) lo = mid; else hi = mid;
  }
  return lo;
}

/* P1 polish (PREREG 2026-12-06, review_1206): specific energy that evaporated droplet mass brings into the gas, on the
   gas EOS reference. The droplet is liquid at DROP_TCAP; its vapour is evaluated at the saturated-vapour density at that
   temperature (Clausius-Clapeyron through (COND_TB, P_AMB), as the recondensation source), where Cu is essentially
   neutral. Before: e(rho_cell, T_cap, Y = 1), which at plume densities is LTE-ionised vapour (+4 to +12 MJ/kg of
   ionisation energy that a liquid droplet does not carry). */
static double drop_einj(void)
{
  const double kB = 1.380649e-23, mCu = 63.546 * 1.66053906660e-27;   /* registry k_B, A_Cu, amu */
  double Tc = g_inputParam[DROP_TCAP], Tb = g_inputParam[COND_TB] > 0.0 ? g_inputParam[COND_TB] : 2835.0;
  double psat = g_inputParam[P_AMB] * exp(mCu * g_inputParam[DROP_LV] / kB * (1.0 / Tb - 1.0 / Tc));
  double rs = psat * mCu / (kB * Tc);
  return lip_eos_e(&lip_eos, rs, Tc, 1.0) - g_inputParam[DROP_LV];
}

static double pe_psat(double T)
{
  const double mCu = 63.546 * 1.66053906660e-27, kB = 1.380649e-23;
  double Tb = g_inputParam[COND_TB] > 0.0 ? g_inputParam[COND_TB] : 2835.0;
  return g_inputParam[P_AMB] * exp(mCu * g_inputParam[DROP_LV] / kB * (1.0 / Tb - 1.0 / T));
}

enum { RATE_MASS, RATE_KIN, RATE_THERMAL, RATE_CAP, RATE_COUNT };

/* A partially covered donor feeds only its own exposed overlap. All ranks hold full z columns. */
static void remap_pe(Grid *grid, double t, double dt, double **pe)
{
  const double mCu = 63.546 * 1.66053906660e-27, kB = 1.380649e-23;
  int nr = lip_src.nr, i;
  double wt;
  int n = lip_src_time(&lip_src, t, &wt);
  double edge[nr + 1];
  int cumulative = s_mcum >= 0;
  double end_w;
  int end = cumulative ? lip_src_time(&lip_src, t + dt, &end_w) + 1 : n + 1;
  IDOM_LOOP(i) memset(pe[i], 0, RATE_COUNT * sizeof(double));
  edge[0] = 0.0;
  for (int k = 1; k < nr; k++) edge[k] = 0.5 * (lip_src.r[k-1] + lip_src.r[k]);
  edge[nr] = 1.5 * lip_src.r[nr-1] - 0.5 * lip_src.r[nr-2];
  for (int row = cumulative ? n + 1 : n; row <= end; row++) {
    double span = cumulative ? lip_src.t[row] - lip_src.t[row-1] : 0.0;
    double weight = cumulative ? fmax(0.0, fmin(t + dt, lip_src.t[row]) - fmax(t, lip_src.t[row-1])) / dt
                               : (1.0 - wt) * (row == n) + wt * (row == n + 1);
    if (weight <= 0.0) continue;
    double donor[nr][RATE_COUNT], interval_open[nr];
    memset(donor, 0, sizeof donor);
    memset(interval_open, 0, sizeof interval_open);
    for (int k = 0; k < nr; k++) {
      size_t at = (size_t)row * nr + k;
      double j = cumulative ? (lip_src.f[s_mcum][at] - lip_src.f[s_mcum][at-nr]) / span : lip_src.f[s_mpe][at];
      if (j <= 0.0) continue;
      double T = s_tpe >= 0 ? lip_src.f[s_tpe][at] : g_inputParam[DROP_TCAP];
      double psat = pe_psat(T), rs = mCu * psat / (kB * T), u = j / rs;
      donor[k][RATE_MASS] = j;
      donor[k][RATE_KIN] = cumulative ? (lip_src.f[s_kcum][at] - lip_src.f[s_kcum][at-nr]) / span : 0.5*j*u*u;
      donor[k][RATE_THERMAL] = j * (lip_eos_e(&lip_eos, rs, T, 1.0) + psat/rs);
      donor[k][RATE_CAP] = rs * sqrt(5.0/3.0 * kB*T/mCu);
    }
    IDOM_LOOP(i) {
      if (lip_solid_ij(grid, i, JBEG)) continue;
      double l = grid->xl[IDIR][i] * LIP_LEN_SI, r = grid->xr[IDIR][i] * LIP_LEN_SI;
      for (int k = 0; k < nr && edge[k] < r; k++) {
        double lo = fmax(l, edge[k]), hi = fmin(r, edge[k+1]);
        if (hi > lo && donor[k][RATE_MASS] > 0.0)
          interval_open[k] += CONST_PI * (hi-lo) * (hi+lo);
      }
    }
#ifdef PARALLEL
    MPI_Allreduce(MPI_IN_PLACE, interval_open, nr, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
#endif
    double local[NX1_TOT * RATE_COUNT];
    memset(local, 0, sizeof local);
    IDOM_LOOP(i) {
      if (lip_solid_ij(grid, i, JBEG)) continue;
      double l = grid->xl[IDIR][i] * LIP_LEN_SI, r = grid->xr[IDIR][i] * LIP_LEN_SI;
      for (int k = 0; k < nr && edge[k] < r; k++) {
        double lo = fmax(l, edge[k]), hi = fmin(r, edge[k+1]);
        if (hi <= lo || interval_open[k] <= 0.0) continue;
        double overlap = CONST_PI * (hi-lo) * (hi+lo);
        double share = overlap / interval_open[k];
        for (int q = RATE_MASS; q < RATE_CAP; q++)
          local[i*RATE_COUNT+q] += donor[k][q] * CONST_PI*(edge[k+1]-edge[k])*(edge[k+1]+edge[k]) * share;
        local[i*RATE_COUNT+RATE_CAP] += donor[k][RATE_CAP] * overlap;
      }
    }
    for (i = IBEG; i <= IEND; i++) {
      double mass = local[i*RATE_COUNT+RATE_MASS];
      if (mass <= 0.0) continue;
      double admitted = fmin(mass, local[i*RATE_COUNT+RATE_CAP]);
      double fraction = admitted / mass;
      pe[i][RATE_MASS] += weight * admitted;
      pe[i][RATE_KIN] += weight * local[i*RATE_COUNT+RATE_KIN] * fraction;
      pe[i][RATE_THERMAL] += weight * local[i*RATE_COUNT+RATE_THERMAL] * fraction;
      B_pe[PE_CAPPED] += weight * (mass-admitted) * dt;
      B_pe[PE_KIN_CAPPED] += weight * local[i*RATE_COUNT+RATE_KIN] * (1.0-fraction) * dt;
    }
    if (prank == 0) for (int k = 0; k < nr; k++) if (interval_open[k] == 0.0) {
      double area = CONST_PI * (edge[k+1]-edge[k]) * (edge[k+1]+edge[k]);
      B_pe[PE_UNPLACED] += weight * donor[k][RATE_MASS] * area * dt;
      B_pe[PE_KIN_UNPLACED] += weight * donor[k][RATE_KIN] * area * dt;
    }
  }
}

/* tightest over the segments of one LipSource call */
static double inv_src;   /* source-term time-step constraint (1/s), N-grade stability limits */
/* diagnostic (T016e high_trap it3 stall): which cell and which source term sets inv_src */
static int lim_kind, lim_i, lim_j; static double lim_rho, lim_T, lim_rhoe, lim_q;
static double vmax, vmax_rho, vmax_T, vmax_vr, vmax_vz; static int vmax_i, vmax_j;
static LipE1Own e1_own;

/* All sources over [t0, t0 + dt] (code time), starting from the state in d->Vc: the whole step, or with E1 one segment of it. */
static void source_segment(Data *d, double t0, double dt, Grid *grid)
{
  int i, j, k = 0;
  double t_SI = t0 * LIP_TIME_SI, dt_SI = dt * LIP_TIME_SI;
  const int e1 = lip_e1_on();
#define LIP_LIM(kind, val, q_) do { double _v = (val); if (_v > inv_src) { inv_src = _v; lim_kind = (kind); lim_i = i; lim_j = j; \
      lim_rho = rho; lim_T = T; lim_rhoe = rhoe; lim_q = (q_); } } while (0)
  const double F_E = 0.2, F_M = 0.5;
  int nz = grid->np_int[JDIR];
  if (q_las == NULL) {
    q_las = ARRAY_2D(NX2_TOT, NX1_TOT, double);
    q_rad = ARRAY_2D(NX2_TOT, NX1_TOT, double);
    T_cell = ARRAY_2D(NX2_TOT, NX1_TOT, double);
    trans = ARRAY_1D(NX1_TOT, double);
    pw_cell = ARRAY_1D(NX1_TOT, double);
    for (i = 0; i < NX1_TOT; i++) pw_cell[i] = NAN;
    I_cell = ARRAY_2D(NX2_TOT, NX1_TOT, double);
    Te_cell = ARRAY_2D(NX2_TOT, NX1_TOT, double);
    for (j = 0; j < NX2_TOT; j++) for (i = 0; i < NX1_TOT; i++) { I_cell[j][i] = 0.0; Te_cell[j][i] = 0.0; }
  }
  /* v1m (PREREG 2026-11-24): two-temperature avalanche breakdown of Cu vapour while the pulse is on */
  const double mCu_bd = 63.546 * 1.66053906660e-27, mAir_bd = 28.96 * 1.66053906660e-27;   /* registry A_Cu, amu; air */
  const double chiJ_bd = 7.72638 * 1.602176634e-19;                                          /* registry IP_Cu_I */
  int bd_active = 0;
#if NTRACER > 1
  bd_active = g_inputParam[BD_ON] > 0.5 && t_SI < g_inputParam[T_PEAK] + 1.5 * g_inputParam[FWHM];
#endif
  /* v1y (PREREG 2026-12-03 'pre-ionisation bracket'): absorption multiplier for shocked air while the pulse is on */
  const double preion_K = (t_SI < g_inputParam[T_PEAK] + 1.5 * g_inputParam[FWHM]) ? preion_K_in : 0.0;
  double *dz = ARRAY_1D(nz, double), *al = ARRAY_1D(nz, double), *q = ARRAY_1D(nz, double);
  /* v1j droplet release: mass for this step (global, identical on all ranks) and the global weight sum */
  double drop_dm = 0.0, drop_W = 0.0;
  const int v1r = g_inputParam[DROP_A0] > 0.0;
  if (g_inputParam[DROP_M] > 0.0 && t_SI + dt_SI > g_inputParam[DROP_T0] && drop_done < g_inputParam[DROP_M]) {
    if (!v1r) IDOM_LOOP(i) {
      double rr = grid->x[IDIR][i] * LIP_LEN_SI, dr = grid->dx[IDIR][i] * LIP_LEN_SI;
      JDOM_LOOP(j) {
        double Yc = d->Vc[TRC][k][j][i];
        int in_row = 1;
        if (g_inputParam[DROP_VD] > 0.0) {     /* v1q: only the row that holds the droplet front z_d(t) */
          double tz = t_SI + dt_SI; if (g_inputParam[DROP_TPL] > 0.0 && tz > g_inputParam[DROP_TPL]) tz = g_inputParam[DROP_TPL]; double zd = g_inputParam[DROP_VD] * (tz - g_inputParam[DROP_T0]) / LIP_LEN_SI;
          double zl = grid->x[JDIR][j] - 0.5 * grid->dx[JDIR][j], zh = zl + grid->dx[JDIR][j];
          in_row = (zd >= zl && zd < zh);
        }
        if (Yc > 0.5 && in_row) drop_W += d->Vc[RHO][k][j][i] * LIP_RHO_SI * Yc * 2.0 * CONST_PI * rr * dr * grid->dx[JDIR][j] * LIP_LEN_SI;
      }
    }
#ifdef PARALLEL
    { double wl = drop_W; MPI_Allreduce(&wl, &drop_W, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD); }
#endif
    if (drop_W > 0.0 || v1r) {
      double frac = (t_SI + dt_SI - g_inputParam[DROP_T0]) / (g_inputParam[DROP_T1] - g_inputParam[DROP_T0]);
      double target = g_inputParam[DROP_M] * (frac < 1.0 ? frac : 1.0);
      drop_dm = target - drop_done;
      if (drop_dm < 0.0) drop_dm = 0.0;
      drop_done += drop_dm;
    }
  }
  /* v1r (PREREG 2026-11-25): the step's launched mass joins the parcel of its launch bin. Every droplet of a parcel
     flies at the measured spatter speed DROP_VD from the face (drag-free: Stokes time >> 1 us) and loses mass by the
     gas heat flux in the row it is in, shared over that row's Cu-core cells in proportion to rho*Y (as v1n/v1q). */
  if (v1r && drop_dm > 0.0) {
    int b = (int)floor((t_SI + dt_SI - g_inputParam[DROP_T0]) / LIP_PAR_BIN);
    if (b < 0) b = 0;
    if (b >= LIP_NPAR) b = LIP_NPAR - 1;
    while (np_par <= b) { par_tL[np_par] = g_inputParam[DROP_T0] + (np_par + 0.5) * LIP_PAR_BIN; par_m0[np_par] = par_m[np_par] = 0.0; np_par++; }
    par_m0[b] += drop_dm; par_m[b] += drop_dm; B_par[0] += drop_dm;
  }
  static double **pe = NULL;
  int remapped = s_mpe >= 0 && (s_tpe >= 0 || s_mcum >= 0) && g_inputParam[SRC_ON] > 0.5 && grid->lbound[JDIR];
  if (remapped) {
    if (pe == NULL) pe = ARRAY_2D(NX1_TOT, RATE_COUNT, double);
    remap_pe(grid, t_SI, dt_SI, pe);
  }
  int par_any = 0;
  if (v1r && np_par > 0) {
    if (qfm_c == NULL) { qfm_c = ARRAY_2D(NX2_TOT, NX1_TOT, double); K_c = ARRAY_2D(NX2_TOT, NX1_TOT, double); row_head = ARRAY_1D(NX2_TOT, int); }
    for (j = 0; j < NX2_TOT; j++) row_head[j] = -1;
    for (int p = 0; p < np_par; p++) {
      par_j[p] = -1; par_ev[p] = 0.0; par_W[2 * p] = par_W[2 * p + 1] = 0.0; par_C[p] = 0.0;
      if (par_m[p] <= 0.0) continue;
      double zp = g_inputParam[DROP_VD] * (t_SI - par_tL[p]) / LIP_LEN_SI;
      if (zp < 0.0) zp = 0.0;
      par_a[p] = g_inputParam[DROP_A0] * cbrt(par_m[p] / par_m0[p]);
      JDOM_LOOP(j) {
        double zl = grid->x[JDIR][j] - 0.5 * grid->dx[JDIR][j], zh = zl + grid->dx[JDIR][j];
        if (zp >= zl && zp < zh) { par_j[p] = j; par_next[p] = row_head[j]; row_head[j] = p; par_any = 1; break; }
      }
    }
    JDOM_LOOP(j) {
      if (row_head[j] < 0) continue;
      IDOM_LOOP(i) {
        double v[NVAR];
        int nv;
        NVAR_LOOP(nv) v[nv] = d->Vc[nv][k][j][i];
        double rho = v[RHO] * LIP_RHO_SI, Y = lip_Y(v), T = lip_T_from_prim(v);
        qfm_c[j][i] = K_c[j][i] = 0.0;
        if (Y <= 0.5) continue;
        drop_gas_flux(rho, T, Y, &qfm_c[j][i], &K_c[j][i]);
        double w = rho * Y * 2.0 * CONST_PI * grid->x[IDIR][i] * grid->dx[IDIR][i] * grid->dx[JDIR][j] * pow(LIP_LEN_SI, 3);
        for (int p = row_head[j]; p >= 0; p = par_next[p]) {
          par_W[2 * p] += w;
          par_W[2 * p + 1] += w * lip_drop_q(qfm_c[j][i], K_c[j][i], par_a[p]);
        }
      }
    }
#ifdef PARALLEL
    { static double tmp[2 * LIP_NPAR]; memcpy(tmp, par_W, 2 * np_par * sizeof(double));
      MPI_Allreduce(tmp, par_W, 2 * np_par, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD); }
#endif
    for (int p = 0; p < np_par; p++) {
      if (par_j[p] < 0 || par_W[2 * p] <= 0.0) continue;
      double N = par_m0[p] / (4.0 / 3.0 * CONST_PI * pow(g_inputParam[DROP_A0], 3) * g_inputParam[DROP_RL]);
      double c = dt_SI * N * 4.0 * CONST_PI * par_a[p] * par_a[p] / (par_W[2 * p] * g_inputParam[DROP_LV]);
      double D = c * par_W[2 * p + 1];                               /* parcel demand this step (kg) */
      par_C[p] = (D > par_m[p] && D > 0.0) ? c * par_m[p] / D : c;  /* never more than the parcel holds */
    }
  }
  IDOM_LOOP(i) {
    double r = grid->x[IDIR][i] * LIP_LEN_SI;
    double dr = grid->dx[IDIR][i] * LIP_LEN_SI;
    double ring = 2.0 * CONST_PI * r * dr;
    if (lip_solid_ij(grid, i, JBEG)) pw_cell[i] = NAN;  /* bottom may reopen before Analysis */
    /* 1. temperatures and absorption */
    for (j = JBEG; j <= JEND; j++) {
      double v[NVAR];
      int nv;
      NVAR_LOOP(nv) v[nv] = d->Vc[nv][k][j][i];
      double T = lip_T_from_prim(v);
      T_cell[j][i] = T;
      double rho = v[RHO] * LIP_RHO_SI, Y = lip_Y(v);
      dz[j - JBEG] = grid->dx[JDIR][j] * LIP_LEN_SI;
      al[j - JBEG] = lip_interp(&lip_opt, i_alpha, log10(rho), log10(T), Y, 1);
      if (lip_solid_ij(grid, i, j)) al[j - JBEG] = 0.0;  /* v1x: the beam crosses the solid to the target surface model */
      if (preion_K > 1.0 && Y < 0.5 && v[PRS] * LIP_PRS_SI > 1.2 * g_inputParam[P_AMB])
        al[j - JBEG] *= preion_K * preion_K;  /* v1y bracket: n_e x K in shocked air, inverse bremsstrahlung alpha ~ n_e^2 */
      Te_cell[j][i] = T;
#if NTRACER > 1
      if (bd_active) {
        double neL = lip_interp(&lip_eos.tab, lip_eos.ine, log10(rho), log10(T), Y, 1);
        double neN = neL + fmax(v[TRC + 1], 0.0) * rho / mCu_bd;     /* LTE electrons + stored excess (seed = LTE) */
        if (Y > 1e-3) {
          double n0 = fmax(rho * Y / mCu_bd - neN, 0.0) + rho * (1.0 - Y) / mAir_bd;
          double Te = lip_te_qs(I_cell[j][i], neN, n0, T, g_inputParam[SIG_EN], g_inputParam[LOTZ_A]);
          double a2 = lip_alpha_2t(neN, Te, n0, g_inputParam[SIG_EN]);
          if (a2 > al[j - JBEG]) al[j - JBEG] = a2;
          Te_cell[j][i] = Te;
        }
      }
#endif
    }
    /* 2. laser */
    double I_top = laser_I(r, t_SI);
    double A_s = e1 ? lip_e1_absorptance(i) : lip_src_get(&lip_src, s_A, t_SI, r);
    if (lip_sync_on() && !isfinite(A_s)) { printLog("! lip_sync: source row used before it was received\n"); QUIT_PLUTO(1); }
    double I_s, I_e;
    double absd = lip_laser_column(nz, dz, al, I_top, A_s, q, &I_s, &I_e);
    trans[i] = I_top > 0.0 ? I_s / I_top : 1.0;
    if (e1) lip_e1_laser(i, I_s, dt_SI);
    lip_sync_book(SYNC_I_SURF, i, I_s * dt_SI); lip_sync_book(SYNC_I_TOP, i, I_top * dt_SI);
    for (j = JBEG; j <= JEND; j++)   /* local intensity for the next step's quasi-steady Te (v1m), I ~ q / alpha */
      I_cell[j][i] = al[j - JBEG] > 0.0 ? q[j - JBEG] / al[j - JBEG] : I_top;
    B[0] += I_top * ring * dt_SI; B[1] += absd * ring * dt_SI;
    B[2] += A_s * I_s * ring * dt_SI; B[3] += I_e * ring * dt_SI;
    /* v2u (PREREG 2026-12-02 'B2 upper-bound bracket', NEC_LIMIT 2/3): per column, Cu-rich cells (Y > 0.5) radiate the
       blackbody bound L_bb = 2 sigma (T_col^4 - T_amb^4) when it exceeds their thin loss, distributed like the thin
       emissivity; mode 3 deposits the downward half of the extra loss in the column's dense cold layer (Cu cells below the
       emission-weighted height, by mass). Air cells and modes 0/1 are unchanged. */
    static double *Qc = NULL, *Qdep = NULL;
    if (Qc == NULL) { Qc = ARRAY_1D(NX2_TOT, double); Qdep = ARRAY_1D(NX2_TOT, double); }
    {
      int mode = (int)(g_inputParam[NEC_LIMIT] + 0.5);
      double Lth = 0.0, WT = 0.0, Wz = 0.0;
      for (j = JBEG; j <= JEND; j++) {
        double vv[NVAR]; int nv2;
        NVAR_LOOP(nv2) vv[nv2] = d->Vc[nv2][k][j][i];
        double rho = vv[RHO] * LIP_RHO_SI, Y = lip_Y(vv), T = T_cell[j][i];
        Qc[j] = 4.0 * CONST_PI * lip_interp(&lip_opt, i_nec, log10(rho), log10(T), Y, 1);
        Qdep[j] = 0.0;
        if (e1 && lip_e1_dark()) Qc[j] = 0.0;
        if (mode >= 2 && Y > 0.5) {
          double w = Qc[j] * dz[j - JBEG];
          Lth += w; WT += w * T; Wz += w * grid->x[JDIR][j];
        }
      }
      if (mode >= 2 && Lth > 0.0) {
        const double sigma_sb = 5.670374419e-8;   /* CODATA Stefan-Boltzmann */
        double Tc = WT / Lth, Ta = g_inputParam[T_AMB];
        double Lbb = 2.0 * sigma_sb * (pow(Tc, 4) - pow(Ta, 4));
        if (Lbb > Lth) {
          double f = Lbb / Lth;
          for (j = JBEG; j <= JEND; j++) {
            double vv[NVAR]; int nv2;
            NVAR_LOOP(nv2) vv[nv2] = d->Vc[nv2][k][j][i];
            if (lip_Y(vv) > 0.5) Qc[j] *= f;
          }
          if (mode == 3) {
            double ze = Wz / Lth, Msum = 0.0, extra = 0.5 * (Lbb - Lth);   /* W/m^2 deposited downward */
            for (j = JBEG; j <= JEND; j++) {
              double vv[NVAR]; int nv2;
              NVAR_LOOP(nv2) vv[nv2] = d->Vc[nv2][k][j][i];
              if (lip_Y(vv) > 0.5 && grid->x[JDIR][j] < ze) Msum += vv[RHO] * LIP_RHO_SI * dz[j - JBEG];
            }
            if (Msum > 0.0) for (j = JBEG; j <= JEND; j++) {
              double vv[NVAR]; int nv2;
              NVAR_LOOP(nv2) vv[nv2] = d->Vc[nv2][k][j][i];
              if (lip_Y(vv) > 0.5 && grid->x[JDIR][j] < ze) Qdep[j] = extra * vv[RHO] * LIP_RHO_SI / Msum;   /* W/m^3 */
            }
          }
        }
      }
    }
    /* 3./4. update cells */
    for (j = JBEG; j <= JEND; j++) {
      double v[NVAR];
      int nv;
      if (lip_solid_ij(grid, i, j)) { q_las[j][i] = q_rad[j][i] = 0.0; continue; }  /* v1x4: no sources in walls */
      NVAR_LOOP(nv) v[nv] = d->Vc[nv][k][j][i];
      double rho = v[RHO] * LIP_RHO_SI, Y = lip_Y(v), T = T_cell[j][i];
      double vr = v[VX1] * LIP_VEL_SI, vz = v[VX2] * LIP_VEL_SI;
      double rhoe = rho * lip_eos_e(&lip_eos, rho, T, Y);
      { double sp = sqrt(vr * vr + vz * vz);
        if (sp > vmax) { vmax = sp; vmax_i = i; vmax_j = j; vmax_rho = rho; vmax_T = T; vmax_vr = vr; vmax_vz = vz; } }
      double dV = ring * dz[j - JBEG];
      double ql = q[j - JBEG];
      double Q = Qc[j] - Qdep[j];   /* net radiative loss (v2u: scaled thin loss minus downward deposition) */
      double rhoe_floor = rho * lip_eos_e(&lip_eos, rho, g_inputParam[T_FLOOR], Y);
      double dE_rad = Q * dt_SI;
      if (rhoe + ql * dt_SI - dE_rad < rhoe_floor) {
        double lim = rhoe + ql * dt_SI - rhoe_floor;
        if (lim < 0.0) lim = 0.0;
        B[5] += (dE_rad - lim) * dV;
        dE_rad = lim;
      }
      B[4] += dE_rad * dV;
      q_las[j][i] = ql; q_rad[j][i] = dE_rad / dt_SI;
      double m = rho, mY = rho * Y, pz = rho * vz, pr = rho * vr;   /* P1 polish: radial momentum tracked too */
      double E = rhoe + 0.5 * rho * (vr * vr + vz * vz) + (ql * dt_SI - dE_rad);
      if (e1 && j == JBEG) {   /* overlap by overlap: wall heat, Knight, phase explosion, condensation; replaces the four blocks below */
        LipE1Cell c = {i, dt_SI, rho, T, Y, v[PRS] * LIP_PRS_SI, 0.0, dz[0], dV, fmax(0.0, (rhoe - rhoe_floor) + (ql * dt_SI - dE_rad))};
        LipE1Cons u = {m, mY, pr, pz, E};
        LipE1Sum x;
        c.kappa = lip_interp(&lip_opt, i_kappa, log10(rho), log10(T), Y, 1);
        pw_cell[i] = c.p;
        lip_e1_surface(&c, &u, &x);
        m = u.m; mY = u.mY; pr = u.pr; pz = u.pz; E = u.E;
        B[6] += x.K_kg + x.P_kg - x.C_kg; B[7] += x.K_J + x.P_J - x.C_J; B[8] += x.W_J;
        B_cd[0] += x.C_kg; B_pe[PE_MASS] += x.P_kg; B_pe[PE_KIN] += x.P_kin; B_pe[PE_VETO] += x.veto_kg;
        if (x.cond_rate > 0.0) LIP_LIM(3, x.cond_rate / (dz[0] * rho * Y * F_M), -x.cond_rate / dz[0]);
      }
#if THERMAL_CONDUCTION != NO
      /* v1: conductive exchange between the first gas cell and the target surface at T_s(t,r) (one-way):
         q = kappa (T_s - T_1) / (dz/2); energy enters/leaves the gas, booked as B[8] (positive = gas -> target).
         v1i: backward Euler in T with kappa frozen. Solve rho [e(T_n) - e(T)] = a (T_s - T_n), with
         a = kappa dt / (dz/2 · dz), by bisection on [min(T,T_s), max(T,T_s)]. The left side rises with T_n and the
         right side falls, so the root is unique and T_n stays between T and T_s: no overshoot, no explicit
         stability limit. As a·dt → 0 it reduces to the explicit flux. Same physics as v1h, but the rarefied cold
         cell next to the wall (rho ~ 1e-3 kg/m^3 after the plume leaves) no longer caps dt at ~1e-12 s. */
      if (j == JBEG && grid->lbound[JDIR] != 0 && s_Ts >= 0) {
        double Ts = lip_src_get(&lip_src, s_Ts, t_SI, r);
        if (Ts < g_inputParam[T_AMB]) Ts = g_inputParam[T_AMB];
        double kap = lip_interp(&lip_opt, i_kappa, log10(rho), log10(T), Y, 1);
        double a = kap * dt_SI / (0.5 * dz[0] * dz[0]);       /* J/m^3/K */
        double lo = T < Ts ? T : Ts, hi = T < Ts ? Ts : T, Tn = T;
        double e0 = lip_eos_e(&lip_eos, rho, T, Y);
        if (a > 0.0 && hi > lo) {
          int it;
          for (it = 0; it < 60 && hi - lo > 1e-9 * hi; it++) {
            Tn = 0.5 * (lo + hi);
            double f = rho * (lip_eos_e(&lip_eos, rho, Tn, Y) - e0) - a * (Ts - Tn);
            if (f > 0.0) hi = Tn; else lo = Tn;
          }
          Tn = 0.5 * (lo + hi);
        }
        double dEw = a * (Ts - Tn);                           /* J/m^3 (= flux at T_n times dt / dz) */
        /* Intentional compatibility exception: legacy wall cooling could spend energy already taken by NEC. */
        double available = fmax(0.0, (rhoe - rhoe_floor) + (ql * dt_SI - dE_rad));
        dEw = fmax(dEw, -available);
        E += dEw;
        B[8] -= dEw * dV;
        lip_sync_book(SYNC_WALL_J, i, -dEw * dV);
      }
#endif
      int evap_now = 0;
      if (!e1 && j == JBEG && g_inputParam[SRC_ON] > 0.5 && grid->lbound[JDIR] != 0) {
        double mdot = lip_src_get(&lip_src, s_mdot, t_SI, r);
        pw_cell[i] = v[PRS] * LIP_PRS_SI;          /* wall-cell gas pressure, Picard input of the target model */
        if (mdot > 0.0) {
          double Tv = lip_src_get(&lip_src, s_Tv, t_SI, r), rv = lip_src_get(&lip_src, s_rhov, t_SI, r);
          double uv = lip_src_get(&lip_src, s_uv, t_SI, r);
          /* v1k (PLAN v3 §3.2 v1 item, PREREG 2026-11-24): Knight layer with back pressure. The table holds the
             sonic state for T_s; the gas pressure of this cell sets the exit Mach number. No free parameter. */
          if (g_inputParam[BACKP] > 0.5) {
            const double kB = 1.380649e-23, mCu = 63.546 * 1.66053906660e-27;   /* registry k_B, A_Cu, amu */
            double tr1, rr1, M, tr, rr;
            lip_knight_bp(0.0, NULL, &tr1, &rr1);
            double Ts_k = Tv / tr1, rhos = rv / rr1, psat = rhos * kB * Ts_k / mCu;
            double pg = v[PRS] * LIP_PRS_SI;
            double f = lip_knight_bp(pg / psat, &M, &tr, &rr);
            Tv = tr * Ts_k; rv = rr * rhos; uv = M * sqrt(5.0 / 3.0 * kB * Tv / mCu);
            mdot = rv * uv;
            (void)f;
            B_bp[0] += (lip_src_get(&lip_src, s_mdot, t_SI, r) - mdot) * ring * dt_SI;   /* suppressed mass */
          }
          double dm = mdot / dz[0] * dt_SI;
          double hv = lip_vapour_enthalpy(&lip_eos, rv, uv, Tv);
          /* v1 correction (pre-declared, PREREG_v0 §5 / STATE 11-17): inject mass and the vapour's stagnation
             enthalpy only; no direct momentum next to the reflecting wall (the ṁu_v momentum source drove
             E − ½ρv² negative in the first cells -> ConsToPrim repairs). The pressure accelerates the vapour. */
          if (dm > 0.0) evap_now = 1;
          m += dm; mY += dm; E += dm * hv;
          /* v1p (PREREG 2026-11-24): the vapour leaves the Knudsen layer with the Knight exit velocity u_v (normal to
             the face, +z), so it carries momentum dm*u_v. hv already contains u_v^2/2, so the energy is consistent; the
             mixing with the cell gas is inelastic and cannot make the internal energy negative. */
          if (g_inputParam[VMOM] > 0.5) { pz += dm * uv; B_mom[0] += dm * uv * dV; }
          B[6] += dm * dV; B[7] += dm * hv * dV;
          lip_sync_book(SYNC_KNIGHT_KG, i, dm * dV); lip_sync_book(SYNC_KNIGHT_J, i, dm * hv * dV);
        }
      }
      /* P2-PE (PREREG_v0 'P2-PE', registry phase_explosion_v2_model): near-critical ejecta at (T_cap, rho_sat(T_cap)) with
         u = m_pe / rho_sat, mass and stagnation enthalpy only (as the Knight source, no direct momentum); none against a
         wall-cell pressure >= p_sat(T_cap). */
      if (j == JBEG && s_mpe >= 0 && g_inputParam[SRC_ON] > 0.5 && grid->lbound[JDIR] != 0) {
        double mpe = remapped ? pe[i][RATE_MASS] / ring : lip_src_get(&lip_src, s_mpe, t_SI, r);
        if (mpe > 0.0) {
          const double kB = 1.380649e-23, mCu = 63.546 * 1.66053906660e-27;
          double Tc = g_inputParam[DROP_TCAP];
          if (s_tpe >= 0) {  /* receiver temperature only for the counterfactual live-veto diagnostic */
            double rc = fmin(r, lip_src.r[lip_src.nr-1]);  /* last donor extends half a ring */
            Tc = fmax(Tc, lip_src_get(&lip_src, s_tpe, t_SI, rc));
          }
          double psat = pe_psat(Tc), rs = psat * mCu / (kB * Tc);
          double ke = remapped ? pe[i][RATE_KIN] / pe[i][RATE_MASS] : 0.5 * (mpe / rs) * (mpe / rs);
          if (!remapped) mpe = fmin(mpe, rs * sqrt(5.0 / 3.0 * kB * Tc / mCu));
          if (s_tpe >= 0 || v[PRS] * LIP_PRS_SI < psat) {
            double hth = remapped ? pe[i][RATE_THERMAL] / pe[i][RATE_MASS] : lip_eos_e(&lip_eos, rs, Tc, 1.0) + psat / rs;
            double hpe = hth + ke;
            B_pe[PE_KIN] += mpe * ring * dt_SI * ke;
            double dm = mpe / dz[0] * dt_SI;
            m += dm; mY += dm; E += dm * hpe; evap_now = 1;
            B[6] += dm * dV; B[7] += dm * hpe * dV; B_pe[PE_MASS] += dm * dV;
            lip_sync_book(SYNC_PE_KG, i, dm * dV); lip_sync_book(SYNC_PE_J, i, dm * hpe * dV);
            /* v2 diagnostic only (astra 1209-C): M_pe_suppressed records the mass a live veto would have suppressed */
            if (s_tpe >= 0 && v[PRS] * LIP_PRS_SI >= psat) B_pe[PE_VETO] += dm * dV;
          } else {
            B_pe[PE_VETO] += mpe / dz[0] * dt_SI * dV;
          }
        }
      }
      /* v1j droplet bound (PREREG 2026-11-24): condensed ejecta evaporate inside the Cu core (Y > 0.5) during
         [DROP_T0, DROP_T1] (end of pulse to t_ref). Each cell receives the step's droplet mass in proportion to its rho·Y. The droplets arrive
         at rest (momentum conserved) with the Cu-vapour internal energy at DROP_TCAP minus the latent heat, so the gas
         pays L_v. Booked as source mass/energy (B[6], B[7]). Off when DROP_M = 0 (bit-identical to v1i). */
      /* v1s (PREREG 2026-11-25): recondensation of Cu vapour on the target. Net Hertz-Knudsen mass flux into the face,
         j = sigma [rho_Cu sqrt(kT/(2 pi m)) - p_sat(T_s) sqrt(m/(2 pi k T_s))], applied only when the Knight source is not
         evaporating this step (no double counting). The condensing Cu carries its effusive energy e_Cu + p_Cu/(2 rho_Cu)
         plus its kinetic energy out of the gas (booked as a negative source). The latent heat released in the target is
         not fed back to T_s (estimated surface rise < 10 K). */
      if (j == JBEG && g_inputParam[COND_SIG] > 0.0 && grid->lbound[JDIR] != 0 && s_Ts >= 0 && !evap_now && Y > 1e-6) {
        const double kB = 1.380649e-23, mCu = 63.546 * 1.66053906660e-27;   /* registry k_B, A_Cu, amu */
        double Ts = lip_src_get(&lip_src, s_Ts, t_SI, r);
        if (Ts < g_inputParam[T_AMB]) Ts = g_inputParam[T_AMB];
        double psat = g_inputParam[P_AMB] * exp(mCu * g_inputParam[DROP_LV] / kB * (1.0 / g_inputParam[COND_TB] - 1.0 / Ts));
        double rc = rho * Y;
        double jc = g_inputParam[COND_SIG] * (rc * sqrt(kB * T / (2.0 * CONST_PI * mCu)) - psat * sqrt(mCu / (2.0 * CONST_PI * kB * Ts)));
        if (jc > 0.0) {
          double dmc = jc * dt_SI / dz[0];
          if (dmc > 0.5 * mY) dmc = 0.5 * mY;
          /* P1 polish: p/rho of the Cu partial gas at a density inside the table (p is clamped at the table's lowest
             density while rc can be far below it, which inflated p/rc by up to 1e3-1e4 in trace-Cu cells) */
          double rcc = fmax(rc, pow(10.0, lip_eos.tab.ax[0][0]));
          double eps = lip_eos_e(&lip_eos, rcc, T, 1.0) + 0.5 * lip_eos_p(&lip_eos, rcc, T, 1.0) / rcc;
          double vzc = pz / m, vrc = pr / m, ek = eps + 0.5 * (vrc * vrc + vzc * vzc);
          m -= dmc; mY -= dmc; pz -= dmc * vzc; pr -= dmc * vrc; E -= dmc * ek;
          B[6] -= dmc * dV; B[7] -= dmc * ek * dV; B_cd[0] += dmc * dV;
          lip_sync_book(SYNC_COND_KG, i, dmc * dV); lip_sync_book(SYNC_COND_J, i, dmc * ek * dV);
          LIP_LIM(3, jc / (dz[0] * rc * F_M), -jc / dz[0]);
        }
      }
      double m_pre_drop = m;
      int drop_row = 1;
      if (g_inputParam[DROP_VD] > 0.0) {
        double tz = t_SI + dt_SI; if (g_inputParam[DROP_TPL] > 0.0 && tz > g_inputParam[DROP_TPL]) tz = g_inputParam[DROP_TPL]; double zd = g_inputParam[DROP_VD] * (tz - g_inputParam[DROP_T0]) / LIP_LEN_SI;
        double zl = grid->x[JDIR][j] - 0.5 * grid->dx[JDIR][j], zh = zl + grid->dx[JDIR][j];
        drop_row = (zd >= zl && zd < zh);
      }
      if (!v1r && drop_dm > 0.0 && Y > 0.5 && drop_row) {
        double dmd = drop_dm * rho * Y / drop_W;                          /* kg/m^3 this step */
        double einj = drop_einj();
        if (g_inputParam[DROP_TB] > 0.0) {
          /* v1n (PREREG 2026-11-24): energy-limited release. Droplets evaporate only as far as the mixture stays at or
             above T_boil (it cannot pay L_v below that); the rest stays condensed (booked, removed from the bound). */
          double KE = 0.5 * m * (vr * vr + vz * vz);
          double ei = E - KE;                                             /* internal energy per volume now */
          double lo = 0.0, hi = dmd;
          double Yd = (mY + hi) / (m + hi);
          if (ei + hi * einj < (m + hi) * lip_eos_e(&lip_eos, m + hi, g_inputParam[DROP_TB], Yd)) {
            for (int it = 0; it < 50; it++) {
              double mid = 0.5 * (lo + hi), Ym = (mY + mid) / (m + mid);
              if (ei + mid * einj >= (m + mid) * lip_eos_e(&lip_eos, m + mid, g_inputParam[DROP_TB], Ym)) lo = mid; else hi = mid;
            }
            B_dr[0] += (dmd - lo) * dV;
            dmd = lo;
          }
        }
        m += dmd; mY += dmd; E += dmd * einj;
        B[6] += dmd * dV; B[7] += dmd * einj * dV;
        e1_own.D_kg += dmd * dV; e1_own.D_J += dmd * einj * dV;
      }
      if (par_any && row_head[j] >= 0 && Y > 0.5 && qfm_c[j][i] > 0.0) {
        /* v1r: each parcel in this row evaporates C_p * rho*Y * q(a_p) kg/m^3; the sum is energy-limited (T_boil) and the
           withheld mass stays on the droplets (airborne), not condensed */
        double dmd = 0.0;
        for (int p = row_head[j]; p >= 0; p = par_next[p]) dmd += par_C[p] * rho * Y * lip_drop_q(qfm_c[j][i], K_c[j][i], par_a[p]);
        if (dmd > 0.0) {
          double einj = drop_einj();
          double ok = drop_energy_limit(m, mY, E - 0.5 * m * (vr * vr + vz * vz), dmd, einj);
          double sc = ok / dmd;
          for (int p = row_head[j]; p >= 0; p = par_next[p])
            par_ev[p] += sc * par_C[p] * rho * Y * lip_drop_q(qfm_c[j][i], K_c[j][i], par_a[p]) * dV;
          m += ok; mY += ok; E += ok * einj;
          B[6] += ok * dV; B[7] += ok * einj * dV;
          e1_own.D_kg += ok * dV; e1_own.D_J += ok * einj * dV;
        }
      }
      /* stability limits for the next step: |Δ(rhoe)| ≤ F_E·rhoe, injected mass ≤ F_M·ρ, vapour signal speed */
      if (rhoe > 0.0) LIP_LIM(2, fabs(ql - dE_rad / dt_SI) / (F_E * rhoe), ql - dE_rad / dt_SI);
      if (m > rho) {
        double Sm = (m - rho) / dt_SI;
        LIP_LIM(3, Sm / (F_M * rho), Sm);
        if (j == JBEG) {
          double cv = sqrt(lip_eos_cs2(&lip_eos, m, T, mY / m));
          LIP_LIM(4, (fabs(vz) + cv) / dz[0], cv);
        }
      }
      double vz_new = pz / m;
      /* P1 polish (PREREG 2026-12-06, review_1206): vapour and droplet mass arrive with zero radial momentum, so
         (rho u_r)' = rho u_r and u_r' = pr / m (before: u_r was kept for the vapour source, creating radial momentum) */
      double vr_new = pr / m;
      (void)m_pre_drop;
      double rhoe_new = E - 0.5 * m * (vr_new * vr_new + vz_new * vz_new);
      double Y_new = mY / m, T_new;
      int outside = lip_eos_T_from_e(&lip_eos, m, rhoe_new / m, Y_new, &T_new);
      if (e1) lip_e1_clamp(outside, outside ? (rhoe_new - m * lip_eos_e(&lip_eos, m, T_new, Y_new)) * dV : 0.0);
#if NTRACER > 1
      if (g_inputParam[BD_ON] > 0.5) {
        /* v1m: tracer 2 is the EXCESS electron number per Cu-atom mass above LTE, x = (n_e - n_e,LTE) m_Cu / rho, and it
           carries chi per electron outside the LTE EOS. It is advected with rho, so the store changes only here, and
           every change is taken from / returned to rhoe (total energy conserved exactly). After the pulse the store is
           returned (x -> 0). */
        double x_old = fmax(v[TRC + 1], 0.0);
        double Ex_old = chiJ_bd * x_old * rho / mCu_bd;             /* store per volume (added mass carries no excess) */
        double neL_new = lip_interp(&lip_eos.tab, lip_eos.ine, log10(m), log10(T_new), Y_new, 1);
        double neN_new = neL_new;
        if (bd_active && Y_new > 1e-3) {
          double neL_old = lip_interp(&lip_eos.tab, lip_eos.ine, log10(rho), log10(T), Y, 1);
          double ne_s = neL_old * m / rho + x_old * rho / mCu_bd;    /* LTE electrons scale with the added mass; excess does not */
          neN_new = lip_ne_step(ne_s, m * Y_new / mCu_bd, Te_cell[j][i], dt_SI, g_inputParam[LOTZ_A]);
        }
        if (neN_new < neL_new) neN_new = neL_new;
        double dEx = chiJ_bd * (neN_new - neL_new) - Ex_old;
        double rhoe_fl = m * lip_eos_e(&lip_eos, m, g_inputParam[T_FLOOR], Y_new);
        if (rhoe_new - dEx < rhoe_fl) {                              /* ionisation limited by the available energy */
          dEx = rhoe_new - rhoe_fl;
          neN_new = neL_new + (Ex_old + dEx) / chiJ_bd;
        }
        if (dEx != 0.0) {
          rhoe_new -= dEx;
          lip_eos_T_from_e(&lip_eos, m, rhoe_new / m, Y_new, &T_new);
        }
        B_bd[0] += dEx * dV;
        d->Vc[TRC + 1][k][j][i] = (Ex_old + dEx) / chiJ_bd * mCu_bd / m;   /* exact: store / (chi rho / m_Cu) */
      }
#endif
      double p_new = lip_eos_p(&lip_eos, m, T_new, Y_new);
      d->Vc[RHO][k][j][i] = m / LIP_RHO_SI;
      d->Vc[VX2][k][j][i] = vz_new / LIP_VEL_SI;
      d->Vc[VX1][k][j][i] = vr_new / LIP_VEL_SI;
      d->Vc[PRS][k][j][i] = p_new / LIP_PRS_SI;
      d->Vc[TRC][k][j][i] = Y_new;
      T_cell[j][i] = T_new;
    }
  }
  FreeArray1D(dz); FreeArray1D(al); FreeArray1D(q);
  if (par_any) {
#ifdef PARALLEL
    { static double tmp[LIP_NPAR]; memcpy(tmp, par_ev, np_par * sizeof(double));
      MPI_Allreduce(tmp, par_ev, np_par, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD); }
#endif
    for (int p = 0; p < np_par; p++) {
      double e = par_ev[p] < par_m[p] ? par_ev[p] : par_m[p];
      par_m[p] -= e; B_par[1] += e;
    }
  }
}

void LipSource(Data *d, double dt, timeStep *Dts, Grid *grid)
{
  lip_init();
  if (grid->nproc[JDIR] != 1) { printLog("! LipSource: run with -dec N 1 (full z columns per rank)\n"); QUIT_PLUTO(1); }
  inv_src = vmax = 0.0;
  lim_kind = 0; lim_i = lim_j = vmax_i = vmax_j = -1;
  lim_rho = lim_T = lim_rhoe = lim_q = vmax_rho = vmax_T = vmax_vr = vmax_vz = 0.0;
  if (lip_e1_on()) {   /* the scorer's bins keep the pressure before the enclosing step, the target gets the one before each segment */
    static double *pw_step = NULL;
    double off = 0.0, len;
    int last;
    if (pw_step == NULL) pw_step = ARRAY_1D(NX1_TOT, double);
    memcpy(pw_step, lip_pre_pressure(d, grid), NX1_TOT * sizeof(double));
    do {
      last = lip_e1_segment(grid, dt, off, &len);
      const double *pw = lip_pre_pressure(d, grid);
      source_segment(d, g_time + off, len, grid);
      lip_check_samples(trans, pw, grid);
      if (lip_gasbins_on()) lip_gasbins_step(trans, pw_step, grid, g_time + off, len);
      lip_e1_sample(trans, pw, grid, len);
      off += len;
    } while (!last);
  } else {
    const double *pw_pre = lip_sync_on() || lip_gasbins_on() ? lip_pre_pressure(d, grid) : NULL;
    if (lip_sync_on()) lip_sync_advance(grid, dt);
    source_segment(d, g_time, dt, grid);
    if (pw_pre) lip_check_samples(trans, pw_pre, grid);
    if (lip_gasbins_on()) lip_gasbins_step(trans, pw_pre, grid, g_time, dt);
    if (lip_sync_on()) lip_sync_sample(trans, pw_pre, grid, dt);
  }
  /* PLUTO computes dt_next = cfl / invDt_hyp (code time units); fold the source constraint in */
  if (g_stepNumber % 1000 == 0)
    printLog("! lip vmax: step %ld [i,j=%d,%d] |v|=%.3e m/s vr=%.3e vz=%.3e rho=%.3e T=%.3e\n",
             g_stepNumber, vmax_i, vmax_j, vmax, vmax_vr, vmax_vz, vmax_rho, vmax_T);
  if (g_stepNumber % 1000 == 0 && inv_src * LIP_TIME_SI / RuntimeGet()->cfl > Dts->invDt_hyp)
    printLog("! lip dt-limit: step %ld kind %d (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=%d,%d] rho=%.3e T=%.3e rhoe=%.3e q=%.3e dt_src=%.3e s\n",
             g_stepNumber, lim_kind, lim_i, lim_j, lim_rho, lim_T, lim_rhoe, lim_q, 1.0 / inv_src);
  Dts->invDt_hyp = MAX(Dts->invDt_hyp, inv_src * LIP_TIME_SI / RuntimeGet()->cfl);
  lip_apply_walls(d, grid);   /* v1x crater/crown (no-op unless CROWN_ON) */
  if (lip_e1_on()) lip_e1_walls(grid);
}

/* Local ledgers are summed once at output and restored on rank zero. Replicated parcel
 * state is written once and broadcast on read, including when the rank count changes. */
static void checkpoint_values(FILE *fp, double *v, int count, int restore, int replicated)
{
  if (!count) return;
  double global[count];
  if (restore) {
    memset(v, 0, count * sizeof(*v));
    if (prank == 0) for (int i = 0; i < count; i++)
      if (fscanf(fp, "%lf", v+i) != 1 || !isfinite(v[i])) { printLog("! invalid lip checkpoint value\n"); QUIT_PLUTO(1); }
#ifdef PARALLEL
    if (replicated) MPI_Bcast(v, count, MPI_DOUBLE, 0, MPI_COMM_WORLD);
#endif
  } else {
    double *total = v;
#ifdef PARALLEL
    if (!replicated) {
      MPI_Reduce(v, global, count, MPI_DOUBLE, MPI_SUM, 0, MPI_COMM_WORLD);
      total = global;
    }
#endif
    if (prank == 0) for (int i = 0; i < count; i++)
      if (fprintf(fp, "%.17g\n", total[i]) < 0) { printLog("! lip checkpoint write failed\n"); QUIT_PLUTO(1); }
  }
}

void lip_checkpoint(const char *dir, int restore, Grid *grid)
{
  char path[1024];
  if (restore && (lip_sync_on() || lip_e1_on())) { printLog("! lip_sync: a synchronous run cannot be restarted (the target state is not checkpointed)\n"); QUIT_PLUTO(1); }
  snprintf(path, sizeof path, "%s/lip_restart.%ld.txt", dir, g_stepNumber);
  double applied = lip_wall_time();
  FILE *fp = NULL;
  int legacy = 0;
  long saved_segment = feedback_segment;
  if (prank == 0) {
    fp = fopen(path, restore ? "r" : "w");
    legacy = !fp && restore && errno == ENOENT;
    if (!fp && !legacy) { printLog("! cannot open %s\n", path); QUIT_PLUTO(1); }
    if (restore && fp) {
      int nv;
      double time;
      if (fscanf(fp, "LIPRST1 %d %lf %lf %d %ld %ld", &nv, &time, &applied, &np_par, &budget_start, &saved_segment) != 6 ||
          nv != NVAR || time != g_time || !isfinite(applied) || np_par < 0 || np_par > LIP_NPAR) {
        printLog("! incompatible lip checkpoint %s\n", path); QUIT_PLUTO(1);
      }
    } else if (fp) {
      fprintf(fp, "LIPRST1 %d %.17g %.17g %d %ld %ld\n", NVAR, g_time, applied, np_par, budget_start, feedback_segment);
    }
  }
  if (restore) {
#ifdef PARALLEL
    MPI_Bcast(&legacy, 1, MPI_INT, 0, MPI_COMM_WORLD);
    MPI_Bcast(&applied, 1, MPI_DOUBLE, 0, MPI_COMM_WORLD);
    MPI_Bcast(&np_par, 1, MPI_INT, 0, MPI_COMM_WORLD);
    MPI_Bcast(&budget_start, 1, MPI_LONG, 0, MPI_COMM_WORLD);
    MPI_Bcast(&saved_segment, 1, MPI_LONG, 0, MPI_COMM_WORLD);
#endif
    lip_restore_wall(legacy ? g_time : applied, grid);
    if (legacy) {
      if (g_inputParam[CROWN_ON] > 0.5) {
        printLog("! moving-wall restart requires lip_restart.<step>.txt to restore the applied wall mask; refusing unsafe continuation\n");
        QUIT_PLUTO(1);
      }
      printLog("! no lip checkpoint: starting a new budget and feedback segment\n");
      budget_start = g_stepNumber;
      new_budget_segment = 1;
    }
    feedback_segment = saved_segment + 1;
    if (prank == 0) {
      DIR *dir = opendir(".");
      if (dir != NULL) {
        struct dirent *ent;
        while ((ent = readdir(dir)) != NULL) {
          long found;
          if (sscanf(ent->d_name, "surftrans_seg%ld_", &found) == 1 && found >= feedback_segment)
            feedback_segment = found + 1;
        }
        closedir(dir);
      }
    }
#ifdef PARALLEL
    MPI_Bcast(&feedback_segment, 1, MPI_LONG, 0, MPI_COMM_WORLD);
#endif
    if (feedback_segment) {
      snprintf(budget_path, sizeof budget_path, "budget.seg%06ld.csv", feedback_segment);
      new_budget_segment = 1;
    }
    if (legacy) return;
  }
  checkpoint_values(fp, B, 9, restore, 0);
  checkpoint_values(fp, B_bp, 1, restore, 0);
  checkpoint_values(fp, B_mom, 1, restore, 0);
  checkpoint_values(fp, B_cd, 1, restore, 0);
  checkpoint_values(fp, B_dr, 1, restore, 0);
  checkpoint_values(fp, B_bd, 1, restore, 0);
  checkpoint_values(fp, B_pe, PE_COUNT, restore, 0);
  checkpoint_values(fp, lip_wall_unplaced, NVAR, restore, 0);
  checkpoint_values(fp, lip_wall_refill, 2, restore, 0);
  checkpoint_values(fp, lip_wall_pushed, 3, restore, 0);
  checkpoint_values(fp, B_par, 2, restore, 1);
  checkpoint_values(fp, &drop_done, 1, restore, 1);
  checkpoint_values(fp, par_tL, np_par, restore, 1);
  checkpoint_values(fp, par_m0, np_par, restore, 1);
  checkpoint_values(fp, par_m, np_par, restore, 1);
  if (prank == 0 && fclose(fp)) { printLog("! closing lip checkpoint failed\n"); QUIT_PLUTO(1); }
}

double lip_uservar(const char *name, int k, int j, int i)
{
  (void)k;
  if (q_las == NULL) return 0.0;
  if (!strcmp(name, "T")) return T_cell[j][i];
  if (!strcmp(name, "qlas")) return q_las[j][i];
  if (!strcmp(name, "qrad")) return q_rad[j][i];
  return 0.0;
}

void lip_analysis(const Data *d, Grid *grid)
{
  int i, j, k = 0;
  double tot[5] = {0, 0, 0, 0, 0}, glob[5], Bg[9], Bbpg[1], Bbdg[1], Bdrg[1], Bmomg[1], Bcdg[1], Bpeg[PE_COUNT], wall[NVAR];
  lip_init();
  double refill[2];
  DOM_LOOP(k, j, i) {
    double v[NVAR];
    int nv;
    if (lip_solid_ij(grid, i, j)) continue;   /* P1 polish: wall cells (constant cold air) are not gas inventory */
    NVAR_LOOP(nv) v[nv] = d->Vc[nv][k][j][i];
    double rho = v[RHO] * LIP_RHO_SI, Y = lip_Y(v), T = lip_T_from_prim(v);
    double dV = 2.0 * CONST_PI * grid->x[IDIR][i] * grid->dx[IDIR][i] * grid->dx[JDIR][j] * pow(LIP_LEN_SI, 3);
    double vr = v[VX1] * LIP_VEL_SI, vz = v[VX2] * LIP_VEL_SI;
    tot[0] += rho * lip_eos_e(&lip_eos, rho, T, Y) * dV;
    tot[1] += 0.5 * rho * (vr * vr + vz * vz) * dV;
    tot[2] += rho * Y * dV;
    tot[3] += rho * dV;
#if NTRACER > 1
    {   /* v1m: current energy held in ionisation above LTE (the difference to E_bd_transfer is the hydro-step change) */
      tot[4] += 7.72638 * 1.602176634e-19 * fmax(v[TRC + 1], 0.0) * rho / (63.546 * 1.66053906660e-27) * dV;
    }
#endif
  }
#ifdef PARALLEL
  MPI_Allreduce(tot, glob, 5, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B, Bg, 9, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_bp, Bbpg, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_bd, Bbdg, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_dr, Bdrg, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_mom, Bmomg, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_cd, Bcdg, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(lip_wall_unplaced, wall, NVAR, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(lip_wall_refill, refill, 2, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_pe, Bpeg, PE_COUNT, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
#else
  Bcdg[0] = B_cd[0]; memcpy(Bpeg, B_pe, sizeof Bpeg); memcpy(wall, lip_wall_unplaced, sizeof wall);
  memcpy(refill, lip_wall_refill, sizeof refill);
  memcpy(glob, tot, sizeof(tot)); memcpy(Bg, B, sizeof(B)); memcpy(Bbpg, B_bp, sizeof(B_bp)); memcpy(Bbdg, B_bd, sizeof(B_bd)); memcpy(Bdrg, B_dr, sizeof(B_dr)); memcpy(Bmomg, B_mom, sizeof(B_mom));
#endif
  if (prank == 0) {
    int header = g_stepNumber == 0 || new_budget_segment;
    FILE *fp = fopen(budget_path, header ? "w" : "a");
    new_budget_segment = 0;
    if (header)
      fprintf(fp, "t_ns,E_internal,E_kinetic,M_Cu,M_total,E_inc,E_gas_abs,E_targ_abs,E_esc,E_rad,E_rad_limited,M_src,E_src,E_wall,M_bp_suppressed,E_bd_transfer,E_bd_store,M_drop_condensed,P_vap_mom,M_drop_airborne,M_recondensed,M_pe,M_pe_suppressed,M_pe_capped,M_pe_unplaced,Ekin_pe,Ekin_pe_capped,Ekin_pe_unplaced,M_wall_unplaced,M_Cu_wall_unplaced,P_r_wall_unplaced,P_z_wall_unplaced,P_phi_wall_unplaced,E_wall_unplaced,E_bd_wall_unplaced,M_wall_refill,E_wall_refill\n");
    fprintf(fp, "%.6e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e", g_time,
            glob[0], glob[1], glob[2], glob[3], Bg[0], Bg[1], Bg[2], Bg[3], Bg[4], Bg[5], Bg[6], Bg[7], Bg[8], Bbpg[0], Bbdg[0], glob[4], Bdrg[0], Bmomg[0], B_par[0] - B_par[1], Bcdg[0], Bpeg[PE_MASS], Bpeg[PE_VETO]);
    for (int n = PE_CAPPED; n < PE_COUNT; n++) fprintf(fp, ",%.10e", Bpeg[n]);
    double vol = 2.0 * CONST_PI * pow(LIP_LEN_SI, 3), kg = vol * LIP_RHO_SI;
    double mom = kg * LIP_VEL_SI, bd = 0.0;
#if NTRACER > 1
    bd = wall[TRC+1] * kg * (7.72638 * 1.602176634e-19) / (63.546 * 1.66053906660e-27);
#endif
    fprintf(fp, ",%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e\n",
            wall[RHO]*kg, wall[TRC]*kg, wall[MX1]*mom, wall[MX2]*mom, wall[MX3]*mom,
            wall[ENG]*vol*LIP_PRS_SI, bd, refill[0], refill[1]);
    fclose(fp);
    if (g_inputParam[DROP_A0] > 0.0) {
      /* v1r diagnostics: spatter-top height = highest parcel holding more than half its launched mass (PREREG check) */
      double ztop = 0.0, zfr = 0.0, t_SI = g_time * LIP_TIME_SI;
      for (int p = 0; p < np_par; p++) {
        if (par_m0[p] <= 0.0 || par_m[p] <= 0.0) continue;
        double zp = g_inputParam[DROP_VD] * (t_SI - par_tL[p]); if (zp < 0.0) zp = 0.0;
        if (zp > zfr) zfr = zp;
        if (par_m[p] > 0.5 * par_m0[p] && zp > ztop) ztop = zp;
      }
      FILE *fd = fopen("droplets.csv", g_stepNumber == 0 ? "w" : "a");
      if (g_stepNumber == 0) fprintf(fd, "t_ns,n_parcels,M_launched,M_evaporated,M_airborne,z_top_half_um,z_front_um\n");
      fprintf(fd, "%.6e,%d,%.10e,%.10e,%.10e,%.6e,%.6e\n", g_time, np_par, B_par[0], B_par[1], B_par[0] - B_par[1], ztop * 1e6, zfr * 1e6);
      fclose(fd);
    }
  }
  if (lip_e1_on()) {
    e1_own.L_inc = B[0]; e1_own.L_g = B[1]; e1_own.L_esc = B[3]; e1_own.R_g = B[4]; e1_own.R_withheld = B[5];
    lip_e1_analysis(d, grid, &e1_own);
  }
  if (trans != NULL && grid->lbound[JDIR] != 0) {
    char fn[64];
    if (feedback_segment) snprintf(fn, sizeof fn, "surftrans_seg%06ld_%03d.txt", feedback_segment, prank);
    else snprintf(fn, sizeof fn, "surftrans_%03d.txt", prank);
    FILE *fp = fopen(fn, "a");
    IDOM_LOOP(i) {
      j = JBEG;
      while (j <= JEND && lip_solid_ij(grid, i, j)) j++;
      double pw = pw_cell[i];  /* retain the pre-source Picard sample on an exposed floor */
      if (j != JBEG || !isfinite(pw))
        pw = j <= JEND ? d->Vc[PRS][0][j][i] * LIP_PRS_SI : NAN;
      fprintf(fp, "%.6e %.6e %.6e %.6e\n", g_time * LIP_TIME_SI, grid->x[IDIR][i] * LIP_LEN_SI, trans[i], pw);
    }
    fclose(fp);
  }
}
