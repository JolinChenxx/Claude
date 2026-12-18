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
#include "lip_g.h"
#include <stdio.h>
#include <string.h>

LipEOS      lip_eos;
LipTable    lip_opt;
LipSrcTable lip_src;
static int  lip_ready = 0, i_alpha = -1, i_nec = -1, i_kappa = -1, i_D = -1, i_dh = -1;
static int  s_mdot, s_Tv, s_rhov, s_uv, s_A, s_Ts, s_mpe = -1, s_tpe = -1;   /* s_mpe: P2-PE near-critical ejecta flux (optional field) */
static double **q_las = NULL, **q_rad = NULL, **T_cell = NULL;
static double *trans = NULL, *pw_cell = NULL;
static double B_bp[1];   /* v1k: evaporated mass suppressed by back pressure (kg) */
static double B_mom[1];  /* v1p: z-momentum injected with the vapour (kg m/s) */
static double B_cd[1];   /* v1s: Cu mass recondensed on the target (kg) */
static double B_pe[2];   /* P2-PE: ejecta mass injected, ejecta mass suppressed by back pressure (kg) */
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
static double preion_K_in = 0.0;  /* v1y bracket (PREREG 2026-12-03): K from lip_tables/preion.txt; absent = off */
static double B[9];   /* budget: inc, gas_abs, targ_abs, esc, rad, rad_limited, mass_src, energy_src, wall (gas->target) */

/* S-v1a source replay (PREREG S-v1a item 4, astra 1217-B B6 / 1217-E (b)): env LIP_REPLAY=write|read.
   write: per LipSource call, the admitted Knight + PE extensive contributions of every owned floor ring (j = JBEG):
          mass (= Cu mass, kg), total energy (J) and z momentum (kg m/s, only if VMOM) are appended to
          replay_<rank>.bin as {tau0, dtau, n, n x (ig, m, E, pz)}; tau is the source clock (sum of LipSource dt, SI),
          so Strang half calls and alternating calls give contiguous intervals.
   read:  the same files (LIP_REPLAY_DIR, same -dec) are replayed: each call injects, per ring, the recorded amounts
          integrated over the overlap of [tau, tau + dt] with the recorded intervals (totals preserved). Back-pressure
          gating, PE normalisation and admission caps are NOT re-evaluated. evap_now keeps its meaning (replayed mass > 0).
          A replayed amount on a covered floor ring is a cover straddle (T108/T109 rplR, 12-18: the replay and control step
          boundaries differ, so the control's last open-ring record overlaps a replay step that starts after the cover
          time). It is injected into the first open cell above in the same column (totals preserved) and booked in
          lip_replay_redir. A real geometry conflict is persistent: the run aborts (pair invalid) if one ring is redirected
          in more than RP_REDIR_MAX consecutive calls, or if its column has no open cell. */
#define RP_REDIR_MAX 4
static int    rp_mode = -1;                     /* 0 off, 1 write, 2 read */
static FILE  *rp_fp = NULL;
static FILE *source_audit;

static void lip_source_audit_row(int stage, int i, int j, double dt,
                                const double *before, const double *after,
                                double T, double Ts, double wall, double rad,
                                double laser, double dm, double effusive,
                                double dpr, double dpz)
{
  if (!source_audit) {
    char name[64];
    snprintf(name, sizeof name, "source_audit_%d.csv", prank);
    source_audit = fopen(name, "a");
    if (!source_audit) QUIT_PLUTO(1);
    fprintf(source_audit, "step,t_ns,rk_stage,check,i,j,dt_s,T_K,Ts_K,wall_debit_J_m3,rad_debit_J_m3,laser_credit_J_m3,cond_dm_kg_m3,cond_energy_J_m3,cond_pr_kg_m2_s,cond_pz_kg_m2_s");
    for (int n = 0; n < NVAR; n++) fprintf(source_audit, ",pre_U_%d", n);
    for (int n = 0; n < NVAR; n++) fprintf(source_audit, ",trial_U_%d", n);
    fputc('\n', source_audit);
  }
  fprintf(source_audit, "%ld,%.17g,%d,%d,%d,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g",
          g_stepNumber, g_time, g_intStage, stage, i, j, dt, T, Ts, wall, rad,
          laser, dm, effusive, dpr, dpz);
  for (int n = 0; n < NVAR; n++) fprintf(source_audit, ",%.17g", before[n]);
  for (int n = 0; n < NVAR; n++) fprintf(source_audit, ",%.17g", after[n]);
  fputc('\n', source_audit);
  fflush(source_audit);
}
static double rp_tau = 0.0;
static double *rp_m = NULL, *rp_E = NULL, *rp_pz = NULL;   /* per local column i: this call's amounts */
static int    *rp_redir_n = NULL;               /* read: consecutive calls in which ring i was redirected */
double lip_replay_redir[2] = {0.0, 0.0};        /* read: straddle mass (kg) and energy (J) moved up past a covered floor cell */
typedef struct { double t0, dt; int n; int *ig; double *m, *E, *pz; } RpRec;
static RpRec *rp_rec = NULL; static long rp_nrec = 0, rp_cur = 0;
long lip_replay_covered = 0;
static void replay_init(Grid *grid)
{
  if (rp_mode >= 0) return;
  const char *e = getenv("LIP_REPLAY");
  rp_mode = !e ? 0 : !strcmp(e, "write") ? 1 : !strcmp(e, "read") ? 2 : -2;
  if (rp_mode == -2) { printLog("! LIP_REPLAY must be write or read\n"); QUIT_PLUTO(1); }
  if (rp_mode == 0) return;
  rp_m = ARRAY_1D(NX1_TOT, double); rp_E = ARRAY_1D(NX1_TOT, double); rp_pz = ARRAY_1D(NX1_TOT, double);
  rp_redir_n = ARRAY_1D(NX1_TOT, int);
  for (int i = 0; i < NX1_TOT; i++) rp_redir_n[i] = 0;
  char fn[1024]; const char *dir = getenv("LIP_REPLAY_DIR");
  snprintf(fn, sizeof fn, "%s/replay_%d.bin", (rp_mode == 2 && dir) ? dir : ".", prank);
  int hdr[4] = {0x52504C31, grid->nproc[IDIR], grid->beg[IDIR], grid->np_int[IDIR]};
  if (rp_mode == 1) {
    rp_fp = fopen(fn, "wb"); fwrite(hdr, sizeof(int), 4, rp_fp);
    print("> S-v1a replay: recording admitted Knight/PE sources to %s\n", fn);
    return;
  }
  FILE *fp = fopen(fn, "rb"); int h2[4];
  if (fp == NULL || fread(h2, sizeof(int), 4, fp) != 4 || memcmp(h2, hdr, sizeof hdr)) {
    printLog("! S-v1a replay: %s missing or decomposition mismatch\n", fn); QUIT_PLUTO(1);
  }
  long cap = 1024;
  rp_rec = malloc(cap * sizeof(RpRec));
  for (;;) {
    double td[2]; int n;
    if (fread(td, sizeof(double), 2, fp) != 2 || fread(&n, sizeof(int), 1, fp) != 1) break;
    if (rp_nrec == cap) { cap *= 2; rp_rec = realloc(rp_rec, cap * sizeof(RpRec)); }
    RpRec *r = &rp_rec[rp_nrec++];
    r->t0 = td[0]; r->dt = td[1]; r->n = n;
    r->ig = malloc((n ? n : 1) * sizeof(int)); r->m = malloc((n ? n : 1) * sizeof(double));
    r->E = malloc((n ? n : 1) * sizeof(double)); r->pz = malloc((n ? n : 1) * sizeof(double));
    for (int q = 0; q < n; q++) {
      double v3[3];
      if (fread(&r->ig[q], sizeof(int), 1, fp) != 1 || fread(v3, sizeof(double), 3, fp) != 3) { printLog("! replay truncated\n"); QUIT_PLUTO(1); }
      r->m[q] = v3[0]; r->E[q] = v3[1]; r->pz[q] = v3[2];
    }
  }
  fclose(fp);
  print("> S-v1a replay: %ld recorded source intervals read from %s\n", rp_nrec, fn);
}
/* read mode: fill rp_m/E/pz for [rp_tau, rp_tau + dtau] by overlap integration */
static void replay_fetch(Grid *grid, double dtau)
{
  for (int i = 0; i < NX1_TOT; i++) rp_m[i] = rp_E[i] = rp_pz[i] = 0.0;
  double a = rp_tau, b = rp_tau + dtau;
  while (rp_cur < rp_nrec && rp_rec[rp_cur].t0 + rp_rec[rp_cur].dt <= a) rp_cur++;
  for (long q = rp_cur; q < rp_nrec && rp_rec[q].t0 < b; q++) {
    RpRec *r = &rp_rec[q];
    double lo = fmax(a, r->t0), hi = fmin(b, r->t0 + r->dt);
    if (hi <= lo || r->dt <= 0.0) continue;
    double f = (hi - lo) / r->dt;
    for (int n = 0; n < r->n; n++) {
      int i = r->ig[n] - grid->beg[IDIR] + IBEG;
      if (i < IBEG || i > IEND) continue;
      rp_m[i] += f * r->m[n]; rp_E[i] += f * r->E[n]; rp_pz[i] += f * r->pz[n];
    }
  }
}
static void replay_straddle(Grid *grid, int i, int j, double dtau)
{
  static FILE *fp;
  if (!fp) {
    char name[64];
    snprintf(name, sizeof name, "replay_straddle_%d.csv", prank);
    fp = fopen(name, "a");
    if (!fp) QUIT_PLUTO(1);
    setvbuf(fp, NULL, _IOLBF, 0);
  }
  const int ig = grid->beg[IDIR] + i - IBEG, jg = grid->beg[JDIR] + j - JBEG;
  for (long q = rp_cur; q < rp_nrec && rp_rec[q].t0 < rp_tau + dtau; q++) {
    const RpRec *r = &rp_rec[q];
    double lo = fmax(rp_tau, r->t0), hi = fmin(rp_tau + dtau, r->t0 + r->dt);
    if (hi <= lo || r->dt <= 0.0) continue;
    double f = (hi - lo) / r->dt;
    for (int n = 0; n < r->n; n++) if (r->ig[n] == ig)
      fprintf(fp, "%ld,%d,%d,%.17g,%.17g,%ld,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",
              g_stepNumber, ig, jg, g_time, rp_tau, q, r->t0, r->dt, lo, hi,
              f*r->m[n], f*r->E[n], f*r->pz[n]);
  }
}

static void replay_write(Grid *grid, double dtau)
{
  int n = 0;
  for (int i = IBEG; i <= IEND; i++) if (rp_m[i] != 0.0 || rp_E[i] != 0.0 || rp_pz[i] != 0.0) n++;
  double td[2] = {rp_tau, dtau};
  fwrite(td, sizeof(double), 2, rp_fp); fwrite(&n, sizeof(int), 1, rp_fp);
  for (int i = IBEG; i <= IEND; i++) if (rp_m[i] != 0.0 || rp_E[i] != 0.0 || rp_pz[i] != 0.0) {
    int ig = grid->beg[IDIR] + (i - IBEG); double v3[3] = {rp_m[i], rp_E[i], rp_pz[i]};
    fwrite(&ig, sizeof(int), 1, rp_fp); fwrite(v3, sizeof(double), 3, rp_fp);
  }
  fflush(rp_fp);
}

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
  if (lip_src_read("lip_tables/target_source.bin", &lip_src)) { printLog("! lip: cannot read target_source.bin\n"); QUIT_PLUTO(1); }
  s_mdot = lip_src_field(&lip_src, "mdot"); s_Tv = lip_src_field(&lip_src, "Tv");
  s_rhov = lip_src_field(&lip_src, "rhov"); s_uv = lip_src_field(&lip_src, "uv"); s_A = lip_src_field(&lip_src, "A"); s_Ts = lip_src_field(&lip_src, "Ts");
  s_mpe = lip_src_field(&lip_src, "mdot_pe");   /* P2-PE: present only in near-critical tables; -1 keeps v1x5 behaviour */
  s_tpe = lip_src_field(&lip_src, "T_pe");      /* P2-PE v2: ejecta temperature T_lim(t, r); -1 -> fixed DROP_TCAP (P2-PE v1) */
  if (s_mpe >= 0) printLog("> lip: P2-PE near-critical ablation source present in target_source.bin\n");
  if (s_mdot < 0 || s_Tv < 0 || s_rhov < 0 || s_uv < 0 || s_A < 0) { printLog("! lip: source table fields missing\n"); QUIT_PLUTO(1); }
#if THERMAL_CONDUCTION != NO
  if (i_kappa < 0 || s_Ts < 0 || i_D < 0 || i_dh < 0) { printLog("! lip: conduction build needs opt.bin fields kappa, D_cuair, dh_dY and source field Ts (v1 step-2 tables)\n"); QUIT_PLUTO(1); }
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

void LipSource(Data *d, double dt, timeStep *Dts, Grid *grid)
{
  int i, j, k = 0;
  double ***V = (double ***)d->Vc[0];
  double t_SI = g_time * LIP_TIME_SI, dt_SI = dt * LIP_TIME_SI;
  double inv_src = 0.0;   /* source-term time-step constraint (1/s), N-grade stability limits */
  /* diagnostic (T016e high_trap it3 stall): which cell and which source term sets inv_src */
  int lim_kind = 0, lim_i = -1, lim_j = -1; double lim_rho = 0, lim_T = 0, lim_rhoe = 0, lim_q = 0;
  double vmax = 0.0, vmax_rho = 0, vmax_T = 0, vmax_vr = 0, vmax_vz = 0; int vmax_i = -1, vmax_j = -1;
#define LIP_LIM(kind, val, q_) do { double _v = (val); if (_v > inv_src) { inv_src = _v; lim_kind = (kind); lim_i = i; lim_j = j; \
      lim_rho = rho; lim_T = T; lim_rhoe = rhoe; lim_q = (q_); } } while (0)
  const double F_E = 0.2, F_M = 0.5;
  (void)V;
  lip_init();
  if (grid->nproc[JDIR] != 1) { printLog("! LipSource: run with -dec N 1 (full z columns per rank)\n"); QUIT_PLUTO(1); }
  { extern void lip_wall_epoch(Data *, Grid *); if (g_inputParam[CROWN_ON] > 0.5) lip_wall_epoch(d, grid); }   /* S-v1a */
  replay_init(grid);
  if (rp_mode == 1) for (i = 0; i < NX1_TOT; i++) rp_m[i] = rp_E[i] = rp_pz[i] = 0.0;
  if (rp_mode == 2) replay_fetch(grid, dt_SI);
  int nz = grid->np_int[JDIR];
  if (q_las == NULL) {
    q_las = ARRAY_2D(NX2_TOT, NX1_TOT, double);
    q_rad = ARRAY_2D(NX2_TOT, NX1_TOT, double);
    T_cell = ARRAY_2D(NX2_TOT, NX1_TOT, double);
    trans = ARRAY_1D(NX1_TOT, double);
    pw_cell = ARRAY_1D(NX1_TOT, double);
    for (i = 0; i < NX1_TOT; i++) pw_cell[i] = 0.0;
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
  static double drop_done = 0.0;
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
        if (lip_solid_ij(grid, i, j)) continue;   /* S-v1a (astra 1217-E): weights only over cells the update loop sources */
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
  /* P2-PE v2 (astra 1209-B2): the target debits sum_k mdot_pe(t, r_k) A_k over its rings; point sampling at the gas
     cell centres need not integrate to the same mass. Rescale the gas-side PE flux each step so that the integrated
     credit equals the target debit (identical factor on all ranks). */
  double pe_norm = 1.0;
  if (s_mpe >= 0 && s_tpe >= 0 && g_inputParam[SRC_ON] > 0.5 && grid->lbound[JDIR] != 0) {
    double m_tgt = 0.0, m_gas = 0.0;
    for (int kk = 0; kk < lip_src.nr; kk++) {
      double rl = kk == 0 ? 0.0 : 0.5 * (lip_src.r[kk - 1] + lip_src.r[kk]);
      double rh = kk == lip_src.nr - 1 ? lip_src.r[kk] + 0.5 * (lip_src.r[kk] - lip_src.r[kk - 1]) : 0.5 * (lip_src.r[kk] + lip_src.r[kk + 1]);
      m_tgt += lip_src_get(&lip_src, s_mpe, t_SI, lip_src.r[kk]) * CONST_PI * (rh * rh - rl * rl);
    }
    IDOM_LOOP(i) {
      double rr = grid->x[IDIR][i] * LIP_LEN_SI, drr = grid->dx[IDIR][i] * LIP_LEN_SI;
      if (lip_solid_ij(grid, i, JBEG)) continue;
      m_gas += lip_src_get(&lip_src, s_mpe, t_SI, rr) * 2.0 * CONST_PI * rr * drr;
    }
#ifdef PARALLEL
    { double lg = m_gas; MPI_Allreduce(&lg, &m_gas, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD); }
#endif
    if (m_gas > 0.0 && m_tgt > 0.0) pe_norm = m_tgt / m_gas;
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
        qfm_c[j][i] = K_c[j][i] = 0.0;
        if (lip_solid_ij(grid, i, j)) continue;   /* S-v1a (astra 1217-E): covered cells hold stale primitives and get no source */
        NVAR_LOOP(nv) v[nv] = d->Vc[nv][k][j][i];
        double rho = v[RHO] * LIP_RHO_SI, Y = lip_Y(v), T = lip_T_from_prim(v);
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
    double A_s = lip_src_get(&lip_src, s_A, t_SI, r);
    double I_s, I_e;
    double absd = lip_laser_column(nz, dz, al, I_top, A_s, q, &I_s, &I_e);
    trans[i] = I_top > 0.0 ? I_s / I_top : 1.0;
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
    double rp_cm = 0.0, rp_cE = 0.0, rp_cpz = 0.0;   /* S-v1a read: straddle carry of this column */
    const char *audit_option = getenv("LIP_SOURCE_AUDIT");
    const int audit_source = audit_option && strcmp(audit_option, "1") == 0;
    for (j = JBEG; j <= JEND; j++) {
      double v[NVAR];
      int nv;
      if (lip_solid_ij(grid, i, j)) {
        if (rp_mode == 2 && j == JBEG && (rp_m[i] > 0.0 || rp_E[i] != 0.0 || rp_pz[i] != 0.0)) {   /* S-v1a: replayed source on a covered cell */
          if (++rp_redir_n[i] > RP_REDIR_MAX || rp_m[i] <= 0.0) {
            lip_replay_covered++;
            printLog("! S-v1a replay: active floor ring i=%d covered at t=%g for %d calls, m=%.3e (pair invalid)\n",
                     i, g_time, rp_redir_n[i], rp_m[i]); QUIT_PLUTO(1);
          }
          rp_cm = rp_m[i]; rp_cE = rp_E[i]; rp_cpz = rp_pz[i];          /* straddle: carry up the column */
          rp_m[i] = rp_E[i] = rp_pz[i] = 0.0;
        } else if (rp_mode == 2 && j == JBEG) rp_redir_n[i] = 0;
        q_las[j][i] = q_rad[j][i] = 0.0; continue;                     /* v1x4: no sources in walls */
      }
      NVAR_LOOP(nv) v[nv] = d->Vc[nv][k][j][i];
      double rho = v[RHO] * LIP_RHO_SI, Y = lip_Y(v), T = T_cell[j][i];
      double vr = v[VX1] * LIP_VEL_SI, vz = v[VX2] * LIP_VEL_SI;
      double rhoe = rho * lip_eos_e(&lip_eos, rho, T, Y);
      double audit_Ts = NAN, audit_wall = 0., audit_cond = 0.;
      double audit_effusive = 0., audit_pr = 0., audit_pz = 0.;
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
      double m = rho, mY = rho * v[TRC], pz = rho * vz, pr = rho * vr;   /* P1 polish: radial momentum tracked too */
      double E = rhoe + 0.5 * rho * (vr * vr + vz * vz) + (ql * dt_SI - dE_rad);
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
        if (rhoe + dEw < rhoe_floor) dEw = rhoe_floor - rhoe; /* cannot cool below T_floor */
        E += dEw;
        B[8] -= dEw * dV;
        if (audit_source) {
          audit_Ts = Ts;
          audit_wall = -dEw;
        }
      }
#endif
      int evap_now = 0;
      if (rp_mode == 2 && j == JBEG && g_inputParam[SRC_ON] > 0.5 && grid->lbound[JDIR] != 0) {
        pw_cell[i] = v[PRS] * LIP_PRS_SI;
        rp_redir_n[i] = 0;
        if (rp_m[i] > 0.0) evap_now = 1;
        m += rp_m[i] / dV; mY += rp_m[i] / dV; E += rp_E[i] / dV; pz += rp_pz[i] / dV;
        B[6] += rp_m[i]; B[7] += rp_E[i]; if (rp_pz[i] != 0.0) B_mom[0] += rp_pz[i];
      }
      if (rp_cm > 0.0) {                              /* S-v1a read: straddle amount into the first open cell above */
        m += rp_cm / dV; mY += rp_cm / dV; E += rp_cE / dV; pz += rp_cpz / dV;
        B[6] += rp_cm; B[7] += rp_cE; if (rp_cpz != 0.0) B_mom[0] += rp_cpz;
        lip_replay_redir[0] += rp_cm; lip_replay_redir[1] += rp_cE;
        replay_straddle(grid, i, j, dt_SI);
        printLog("> S-v1a replay: straddle at ring i=%d, t=%g: %.3e kg moved to j=%d\n", i, g_time, rp_cm, j);
        rp_cm = rp_cE = rp_cpz = 0.0;
      }
      if (rp_mode != 2 && j == JBEG && g_inputParam[SRC_ON] > 0.5 && grid->lbound[JDIR] != 0) {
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
          if (rp_mode == 1) { rp_m[i] += dm * dV; rp_E[i] += dm * hv * dV; }
          /* v1p (PREREG 2026-11-24): the vapour leaves the Knudsen layer with the Knight exit velocity u_v (normal to
             the face, +z), so it carries momentum dm*u_v. hv already contains u_v^2/2, so the energy is consistent; the
             mixing with the cell gas is inelastic and cannot make the internal energy negative. */
          if (g_inputParam[VMOM] > 0.5) { pz += dm * uv; B_mom[0] += dm * uv * dV; if (rp_mode == 1) rp_pz[i] += dm * uv * dV; }
          B[6] += dm * dV; B[7] += dm * hv * dV;
        }
      }
      /* P2-PE (PREREG_v0 'P2-PE', registry phase_explosion_v2_model): near-critical ejecta at (T_cap, rho_sat(T_cap)) with
         u = m_pe / rho_sat, mass and stagnation enthalpy only (as the Knight source, no direct momentum); none against a
         wall-cell pressure >= p_sat(T_cap). */
      if (rp_mode != 2 && j == JBEG && s_mpe >= 0 && g_inputParam[SRC_ON] > 0.5 && grid->lbound[JDIR] != 0) {
        double mpe = lip_src_get(&lip_src, s_mpe, t_SI, r) * pe_norm;   /* P2-PE v2: area-consistent credit */
        if (mpe > 0.0) {
          const double kB = 1.380649e-23, mCu = 63.546 * 1.66053906660e-27;   /* registry k_B, A_Cu, amu */
          double Tc = g_inputParam[DROP_TCAP], Tb = g_inputParam[COND_TB] > 0.0 ? g_inputParam[COND_TB] : 2835.0;
          if (s_tpe >= 0) { double tpe = lip_src_get(&lip_src, s_tpe, t_SI, r); if (tpe > Tc) Tc = tpe; }   /* P2-PE v2 */
          double psat = g_inputParam[P_AMB] * exp(mCu * g_inputParam[DROP_LV] / kB * (1.0 / Tb - 1.0 / Tc));
          if (s_tpe >= 0) {   /* v2: capacity re-applied at the interpolated T_pe (independent interpolation of mdot_pe and
                                  T_pe could exceed the sonic flux); the admission decision is the target's (relaxed
                                  p_wall), so the target debit and the gas credit stay consistent: no live gate */
            double cap = psat * mCu / (kB * Tc) * sqrt(5.0 / 3.0 * kB * Tc / mCu);
            if (mpe > cap) mpe = cap;
          }
          if (s_tpe >= 0 || v[PRS] * LIP_PRS_SI < psat) {
            double rs = psat * mCu / (kB * Tc), u = mpe / rs;
            double hpe = lip_eos_e(&lip_eos, rs, Tc, 1.0) + psat / rs + 0.5 * u * u;
            double dm = mpe / dz[0] * dt_SI;
            m += dm; mY += dm; E += dm * hpe; evap_now = 1;
            if (rp_mode == 1) { rp_m[i] += dm * dV; rp_E[i] += dm * hpe * dV; }
            B[6] += dm * dV; B[7] += dm * hpe * dV; B_pe[0] += dm * dV;
            /* v2 diagnostic only (astra 1209-C): M_pe_suppressed records the mass a live veto would have suppressed */
            if (s_tpe >= 0 && v[PRS] * LIP_PRS_SI >= psat) B_pe[1] += dm * dV;
          } else {
            B_pe[1] += mpe / dz[0] * dt_SI * dV;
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
        if (audit_source) audit_Ts = Ts;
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
          if (audit_source) {
            audit_cond = dmc;
            audit_effusive = dmc * ek;
            audit_pr = dmc * vrc;
            audit_pz = dmc * vzc;
          }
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
      double source_u[NVAR] = {0.};
      source_u[RHO] = m / LIP_RHO_SI;
      source_u[MX1] = pr / (LIP_RHO_SI * LIP_VEL_SI);
      source_u[MX2] = pz / (LIP_RHO_SI * LIP_VEL_SI);
      source_u[MX3] = source_u[RHO] * v[VX3];
      source_u[ENG] = E / LIP_PRS_SI + 0.5 * source_u[MX3] * v[VX3];
      int scalar;
      NSCL_LOOP(scalar) source_u[scalar] = rho * v[scalar] / LIP_RHO_SI;
      source_u[TRC] = mY / LIP_RHO_SI;
      double before_source[NVAR];
      if (audit_source) {
        const double density = v[RHO];
        before_source[RHO] = density;
        before_source[MX1] = density*v[VX1];
        before_source[MX2] = density*v[VX2];
        before_source[MX3] = density*v[VX3];
        before_source[ENG] = rhoe/LIP_PRS_SI
                           + 0.5*density*(v[VX1]*v[VX1]+v[VX2]*v[VX2]+v[VX3]*v[VX3]);
        NSCL_LOOP(scalar) before_source[scalar] = density*v[scalar];
      }
      if (audit_source)
        lip_source_audit_row(1, i, j, dt_SI, before_source, source_u,
                             T, audit_Ts, audit_wall, dE_rad, ql*dt_SI,
                             audit_cond, audit_effusive, audit_pr, audit_pz);
      lip_g_source_temperature(source_u, &T_new, i, j, grid);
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
          source_u[ENG] -= dEx / LIP_PRS_SI;
          if (audit_source)
            lip_source_audit_row(2, i, j, dt_SI, before_source, source_u,
                                 T, audit_Ts, audit_wall, dE_rad, ql*dt_SI,
                                 audit_cond, audit_effusive, audit_pr, audit_pz);
          lip_g_source_temperature(source_u, &T_new, i, j, grid);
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
    if (rp_cm > 0.0) { printLog("! S-v1a replay: straddle at ring i=%d found no open cell in its column (pair invalid)\n", i); QUIT_PLUTO(1); }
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
  /* PLUTO computes dt_next = cfl / invDt_hyp (code time units); fold the source constraint in */
  if (g_stepNumber % 1000 == 0)
    printLog("! lip vmax: step %ld [i,j=%d,%d] |v|=%.3e m/s vr=%.3e vz=%.3e rho=%.3e T=%.3e\n",
             g_stepNumber, vmax_i, vmax_j, vmax, vmax_vr, vmax_vz, vmax_rho, vmax_T);
  if (g_stepNumber % 1000 == 0 && inv_src * LIP_TIME_SI / RuntimeGet()->cfl > Dts->invDt_hyp)
    printLog("! lip dt-limit: step %ld kind %d (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=%d,%d] rho=%.3e T=%.3e rhoe=%.3e q=%.3e dt_src=%.3e s\n",
             g_stepNumber, lim_kind, lim_i, lim_j, lim_rho, lim_T, lim_rhoe, lim_q, 1.0 / inv_src);
  Dts->invDt_hyp = MAX(Dts->invDt_hyp, inv_src * LIP_TIME_SI / RuntimeGet()->cfl);
  if (rp_mode == 1) replay_write(grid, dt_SI);
  if (rp_mode >= 1) rp_tau += dt_SI;
  lip_apply_walls(d, grid);   /* v1x crater/crown (no-op unless CROWN_ON) */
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
  double tot[5] = {0, 0, 0, 0, 0}, glob[5], Bg[9], Bbpg[1], Bbdg[1], Bdrg[1], Bmomg[1], Bcdg[1], Bpeg[2];
  double inventory[3][2][3] = {{{0.}}};
  lip_init();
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
    tot[2] += rho * v[TRC] * dV;
    tot[3] += rho * dV;
    int region = j == JBEG ? 0 : (lip_solid_ij(grid,i-1,j) || lip_solid_ij(grid,i+1,j) ||
                                 lip_solid_ij(grid,i,j-1) || lip_solid_ij(grid,i,j+1) ? 1 : 2);
    double sample[] = {rho*dV,
                       (rho*lip_eos_e(&lip_eos,rho,T,Y)+0.5*rho*(vr*vr+vz*vz))*dV,
                       4.0*CONST_PI*lip_interp(&lip_opt,i_nec,log10(rho),log10(T),Y,1)*dV};
    for (int q = 0; q < 3; q++) {
      inventory[region][0][q] += sample[q];
      if (rho < 1.e-5 || T < 200.) inventory[region][1][q] += sample[q];
    }
#if NTRACER > 1
    {   /* v1m: current energy held in ionisation above LTE (the difference to E_bd_transfer is the hydro-step change) */
      tot[4] += 7.72638 * 1.602176634e-19 * fmax(v[TRC + 1], 0.0) * rho / (63.546 * 1.66053906660e-27) * dV;
    }
#endif
  }
  char residence[64];
  snprintf(residence, sizeof residence, "g_residence_%d.csv", prank);
  FILE *cold_file = fopen(residence, "a");
  if (!cold_file) QUIT_PLUTO(1);
  for (int region = 0; region < 3; region++)
    fprintf(cold_file, "%ld,%.17g,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",
            g_stepNumber,g_time,region,inventory[region][0][0],inventory[region][0][1],inventory[region][0][2],
            inventory[region][1][0],inventory[region][1][1],inventory[region][1][2]);
  fclose(cold_file);
#ifdef PARALLEL
  MPI_Allreduce(tot, glob, 5, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B, Bg, 9, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_bp, Bbpg, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_bd, Bbdg, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_dr, Bdrg, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_mom, Bmomg, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_cd, Bcdg, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
  MPI_Allreduce(B_pe, Bpeg, 2, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);
#else
  Bcdg[0] = B_cd[0]; Bpeg[0] = B_pe[0]; Bpeg[1] = B_pe[1];
  memcpy(glob, tot, sizeof(tot)); memcpy(Bg, B, sizeof(B)); memcpy(Bbpg, B_bp, sizeof(B_bp)); memcpy(Bbdg, B_bd, sizeof(B_bd)); memcpy(Bdrg, B_dr, sizeof(B_dr)); memcpy(Bmomg, B_mom, sizeof(B_mom));
#endif
  if (prank == 0) {
    FILE *fp = fopen("budget.csv", g_stepNumber == 0 ? "w" : "a");
    if (g_stepNumber == 0)
      fprintf(fp, "t_ns,E_internal,E_kinetic,M_Cu,M_total,E_inc,E_gas_abs,E_targ_abs,E_esc,E_rad,E_rad_limited,M_src,E_src,E_wall,M_bp_suppressed,E_bd_transfer,E_bd_store,M_drop_condensed,P_vap_mom,M_drop_airborne,M_recondensed,M_pe,M_pe_suppressed\n");
    fprintf(fp, "%.6e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e,%.10e\n", g_time,
            glob[0], glob[1], glob[2], glob[3], Bg[0], Bg[1], Bg[2], Bg[3], Bg[4], Bg[5], Bg[6], Bg[7], Bg[8], Bbpg[0], Bbdg[0], glob[4], Bdrg[0], Bmomg[0], B_par[0] - B_par[1], Bcdg[0], Bpeg[0], Bpeg[1]);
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
  if (trans != NULL && grid->lbound[JDIR] != 0) {
    char fn[64];
    sprintf(fn, "surftrans_%03d.txt", prank);
    FILE *fp = fopen(fn, "a");
    IDOM_LOOP(i) fprintf(fp, "%.6e %.6e %.6e %.6e\n", g_time * LIP_TIME_SI, grid->x[IDIR][i] * LIP_LEN_SI, trans[i], pw_cell[i]);
    fclose(fp);
  }
}
