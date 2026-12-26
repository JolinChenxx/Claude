#include <limits.h>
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
#include "lip_floor_pvte.h"
#include "lip_replay_wire.h"
#include "lip_replay_digest.h"
#include <errno.h>
#include <fenv.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#include <sys/stat.h>
#endif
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
static double drop_done;

/* S-v1a source replay (PREREG S-v1a item 4 and H.1): env LIP_REPLAY=write|read.
   write: per LipSource call, the admitted Knight + PE extensive contributions of every owned floor ring (j = JBEG):
          mass (= Cu mass, kg), total energy (J) and z momentum (kg m/s, only if VMOM) are appended to
          replay_<rank>.bin in RPL2 format, with the full-step driver interval in ns and the
          physical source dt in seconds. Both binary64 endpoints are stored explicitly.
   read:  the same files (LIP_REPLAY_DIR, same -dec) are replayed: each call injects, per ring, the recorded amounts
          integrated over the intersection of the driver interval and each recorded interval. Back-pressure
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
static FILE *floor_audit;
static FILE *floor_ledger;
static FILE *source_cell_audit;

typedef struct {
  unsigned long accepted, rejected, accepted_endpoint, rejected_endpoint, accepted_range, rejected_range;
} LipFloorCounts;

enum LipSourceProcess {
  LIP_SOURCE_WALL, LIP_SOURCE_LASER, LIP_SOURCE_RADIATION, LIP_SOURCE_CONDENSATION,
  LIP_SOURCE_PACKET, LIP_SOURCE_DROP, LIP_SOURCE_ELECTRON, LIP_SOURCE_PROCESSES
};

static int lip_floor_ledger(double interval, double transfers[][LIP_FLOOR_COMPONENTS],
                            const double *observed, const LipFloorCounts *counts)
{
  if (!floor_ledger) {
    char path[64];
    snprintf(path,sizeof path,"source_ledger_%d.csv",prank);
    floor_ledger = fopen(path,"a");
    if (!floor_ledger) return 1;
    if (fseek(floor_ledger,0,SEEK_END)) return 1;
    if (ftell(floor_ledger) == 0) {
      const char *processes[] = {"wall","laser","radiation","condensation","packet","drop","electron"};
      const char *components[] = {"mass","cu","pr","pz","energy"};
      fprintf(floor_ledger,"step,t_ns,dt_s");
      for (int n=0;n<LIP_FLOOR_COMPONENTS;n++) fprintf(floor_ledger,",observed_%s",components[n]);
      for (int proc=0;proc<LIP_SOURCE_PROCESSES;proc++)
        for (int n=0;n<LIP_FLOOR_COMPONENTS;n++)
          fprintf(floor_ledger,",gas_%s_%s,opposite_%s_%s",
                  processes[proc],components[n],processes[proc],components[n]);
      fprintf(floor_ledger,",accepted_substeps,rejected_attempts,accepted_endpoint,rejected_endpoint,accepted_range,rejected_range");
      fputc('\n',floor_ledger);
    }
  }
  fprintf(floor_ledger,"%ld,%.17g,%.17g",g_stepNumber,g_time,interval);
  for (int n=0;n<LIP_FLOOR_COMPONENTS;n++) fprintf(floor_ledger,",%.17g",observed[n]);
  for (int proc=0;proc<LIP_SOURCE_PROCESSES;proc++)
    for (int n=0;n<LIP_FLOOR_COMPONENTS;n++)
      fprintf(floor_ledger,",%.17g,%.17g",transfers[proc][n],
              transfers[proc][n] == 0.0 ? 0.0 : -transfers[proc][n]);
  fprintf(floor_ledger,",%lu,%lu,%lu,%lu,%lu,%lu",counts->accepted,counts->rejected,
          counts->accepted_endpoint,counts->rejected_endpoint,counts->accepted_range,counts->rejected_range);
  fputc('\n',floor_ledger);
  const int flush = fflush(floor_ledger);
  return flush || ferror(floor_ledger);
}

typedef struct {
  LipFloorPVTE floor;
  int ig, jg, detailed;
  LipFloorCounts *counts;
  unsigned long pending_endpoint, pending_range;
} LipFloorTrace;

static const char *lip_floor_trace_validate(void *context, const LipFloorState *state,
                                           double *temperature, double *internal)
{
  LipFloorTrace *trace = context;
  int quality;
  const char *reason = lip_floor_pvte_status(&trace->floor,state,temperature,internal,&quality);
  trace->pending_endpoint += quality > 0;
  trace->pending_range += quality < 0;
  return reason;
}

static int lip_floor_record(void *context, const char *status, const char *reason,
                            int attempted_stage, double elapsed, double h, const LipFloorState *state,
                            const LipFloorRates *rates, const LipFloorEuler *update,
                            const LipFloorResult *clock, double interval, double outer_laser)
{
  LipFloorTrace *trace = context;
  const int terminal = strcmp(status,"terminal") == 0;
  const int rejected = strcmp(status,"rejected") == 0;
  if (rejected || terminal) {
    trace->counts->rejected_endpoint += trace->pending_endpoint;
    trace->counts->rejected_range += trace->pending_range;
    trace->pending_endpoint = trace->pending_range = 0;
  } else if (strcmp(status,"accepted-stage-0") == 0) {
    trace->counts->accepted_endpoint += trace->pending_endpoint;
    trace->counts->accepted_range += trace->pending_range;
    trace->pending_endpoint = trace->pending_range = 0;
  }
  if (!trace->detailed && !terminal && !rejected) return 0;
  if (!floor_audit) {
    char path[64];
    snprintf(path,sizeof path,"floor_audit_%d.csv",prank);
    floor_audit = fopen(path,"a");
    if (!floor_audit) return 1;
  }
  const double weight = strncmp(status,"accepted-stage-",15) == 0 ? 0.5 : 0.0;
  fprintf(floor_audit,"%ld,%.17g,%d,%d,%d,%s,%s,%.17g,%.17g,%.17g",
          g_stepNumber,g_time,g_intStage,trace->ig,trace->jg,status,reason ? reason : "",
          elapsed,h,weight);
  for (int n=0;n<LIP_FLOOR_COMPONENTS;n++) fprintf(floor_audit,",%.17g",state->u[n]);
  if (rates)
    fprintf(floor_audit,",%.17g,%.17g,%.17g,%.17g,%.17g,%.17g",
            rates->temperature,rates->internal_energy,rates->wall,rates->radiation,
            rates->removal,rates->specific_thermal);
  if (update)
    for (int n=0;n<LIP_FLOOR_ACCOUNTS;n++) fprintf(floor_audit,",%.17g",update->transfer[n]);
  fprintf(floor_audit,",%d,%s",attempted_stage,rejected ? "discard-and-retry" : status);
  if (terminal && clock) {
    fprintf(floor_audit,",H_s=%.17g,covered_s=%.17g,compensation_s=%.17g,residual_s=%.17g,"
                        "attempted=%u,accepted=%u,rejected=%u,last_s=%.17g,last_h=%.17g,LH=%.17g",
            interval,clock->covered,clock->compensation,clock->covered-interval,
            clock->attempted,clock->accepted,clock->rejected,clock->last_start,clock->last_h,outer_laser);
    if (isfinite(clock->tentative_covered))
      fprintf(floor_audit,",tentative_covered_s=%.17g,tentative_compensation_s=%.17g",
              clock->tentative_covered,clock->tentative_compensation);
    fprintf(floor_audit,",rate_T=%.17g,rate_I=%.17g,rate_W=%.17g,rate_Q=%.17g,rate_D=%.17g,"
                        "rate_eps=%.17g,rate_wall_time=%.17g,rate_wall_gap=%.17g,rate_floor_I=%.17g,"
                        "rate_signed_D=%.17g,rate_eligible=%d",
            rates ? rates->temperature : NAN,rates ? rates->internal_energy : NAN,
            rates ? rates->wall : NAN,rates ? rates->radiation : NAN,rates ? rates->removal : NAN,
            rates ? rates->specific_thermal : NAN,rates ? rates->wall_time : NAN,
            rates ? rates->wall_gap : NAN,rates ? rates->floor_energy : NAN,
            rates ? rates->signed_removal : NAN,rates ? rates->removal_eligible : 0);
    for (int n=0;n<LIP_FLOOR_ACCOUNTS;n++)
      fprintf(floor_audit,",accepted_transfer_%d=%.17g,trial_transfer_%d=%.17g",
              n,clock->transfer[n],n,update ? update->transfer[n] : NAN);
  }
  fputc('\n',floor_audit);
  const int flush = fflush(floor_audit);
  if (flush || ferror(floor_audit)) {
    fprintf(stderr,"G-6C floor audit write failure rank %d step %ld\n",prank,g_stepNumber);
    return 1;
  }
  return 0;
}

static int lip_floor_record_pair(void *context, const char *disposition, double elapsed, double h,
                                 const LipFloorRates *start, const LipFloorRates *predictor,
                                 const LipFloorRates *endpoint, const LipFloorEuler *first,
                                 const LipFloorEuler *second, const LipFloorPair *pair)
{
  static FILE *file;
  const LipFloorTrace *trace = context;
  if (!file) {
    char path[64];
    snprintf(path,sizeof path,"floor_pair_audit_%d.csv",prank);
    file = fopen(path,"a");
    if (!file || fseek(file,0,SEEK_END)) return 1;
    if (ftell(file) == 0) {
      fprintf(file,"step,t_ns,rk_stage,ig,jg,disposition,elapsed_s,h_s,g0,gA,eligible0,eligibleA,"
                   "T0,TA,positive_stage,active_fraction,g_end,eligible_end");
      const char *accounts[] = {"laser","wall","rad","withheld","mass","pr","pz","total","kinetic"};
      const char *vectors[] = {"raw0","rawA","integrated"};
      for (int k=0;k<3;k++) {
        for (int n=0;n<LIP_FLOOR_ACCOUNTS;n++) fprintf(file,",%s_%s",vectors[k],accounts[n]);
        fprintf(file,",%s_cu,%s_thermal",vectors[k],vectors[k]);
      }
      fputc('\n',file);
    }
  }
  fprintf(file,"%ld,%.17g,%d,%d,%d,%s,%.17g,%.17g,%.17g,%.17g,%d,%d,%.17g,%.17g,%d,%.17g,%.17g,%d",
          g_stepNumber,g_time,g_intStage,trace->ig,trace->jg,disposition,elapsed,h,
          start->signed_removal,predictor->signed_removal,start->removal_eligible,predictor->removal_eligible,
          start->temperature,predictor->temperature,pair->positive_stage,pair->active_fraction,
          endpoint ? endpoint->signed_removal : NAN,endpoint ? endpoint->removal_eligible : 0);
  const double *vectors[] = {first->transfer,second->transfer,pair->transfer};
  for (int k=0;k<3;k++) {
    const double *transfer = vectors[k];
    for (int n=0;n<LIP_FLOOR_ACCOUNTS;n++) fprintf(file,",%.17g",transfer[n]);
    fprintf(file,",%.17g,%.17g",transfer[LIP_FLOOR_MASS],
            transfer[LIP_FLOOR_EFFUSION]-transfer[LIP_FLOOR_KINETIC]);
  }
  fputc('\n',file);
  return fflush(file) || ferror(file);
}

static int lip_source_audit_row(int stage, int i, int j, double dt,
                                const double *before, const double *after,
                                double T, double Ts, double wall, double rad,
                                double laser, double dm, double effusive,
                                double dpr, double dpz)
{
  if (!source_audit) {
    char name[64];
    snprintf(name, sizeof name, "source_audit_%d.csv", prank);
    source_audit = fopen(name, "a");
    if (!source_audit) return 1;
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
  const int flush = fflush(source_audit);
  return flush || ferror(source_audit);
}

static int lip_source_cell_row(const LipFloorTrace *trace, const double *before, const double *after,
                               double volume, double packet_mass, double packet_energy, double packet_pz,
                               double drop_mass, double drop_energy, double electron_energy)
{
  if (!source_cell_audit) {
    char name[64];
    snprintf(name,sizeof name,"source_cell_audit_%d.csv",prank);
    source_cell_audit = fopen(name,"a");
    if (!source_cell_audit || fseek(source_cell_audit,0,SEEK_END)) return 1;
    if (ftell(source_cell_audit) == 0) {
      fprintf(source_cell_audit,"step,t_ns,rk_stage,ig,jg,status,volume_m3,packet_kg_m3,packet_J_m3,packet_pz_SI,drop_kg_m3,drop_J_m3,electron_J_m3");
      for (int nv=0;nv<NVAR;nv++) fprintf(source_cell_audit,",pre_U_%d",nv);
      for (int nv=0;nv<NVAR;nv++) fprintf(source_cell_audit,",final_U_%d",nv);
      fputc('\n',source_cell_audit);
    }
  }
  if (!trace) {
    fprintf(source_cell_audit,"%ld,%.17g,%d,-1,-1,commit\n",g_stepNumber,g_time,g_intStage);
    return fflush(source_cell_audit) || ferror(source_cell_audit);
  }
  fprintf(source_cell_audit,"%ld,%.17g,%d,%d,%d,pending,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g",
          g_stepNumber,g_time,g_intStage,trace->ig,trace->jg,volume,packet_mass,packet_energy,packet_pz,
          drop_mass,drop_energy,electron_energy);
  for (int nv=0;nv<NVAR;nv++) fprintf(source_cell_audit,",%.17g",before[nv]);
  for (int nv=0;nv<NVAR;nv++) fprintf(source_cell_audit,",%.17g",after[nv]);
  fputc('\n',source_cell_audit);
  return ferror(source_cell_audit);
}

static int source_site_count = -1;
static double source_sites[16][2];

int lip_source_audit_sites_enabled(void)
{
  if (source_site_count < 0) {
    source_site_count = 0;
    const char *sites = getenv("LIP_SOURCE_AUDIT_SITES");
    while (sites && *sites) {
      char *end;
      const double radius = strtod(sites,&end);
      if (end == sites || *end != ',' || !isfinite(radius) || source_site_count == 16) {
        printLog("! invalid LIP_SOURCE_AUDIT_SITES\n");
        QUIT_PLUTO(1);
      }
      sites = end+1;
      const double height = strtod(sites,&end);
      if (end == sites || (*end && *end != ';') || !isfinite(height)) {
        printLog("! invalid LIP_SOURCE_AUDIT_SITES\n");
        QUIT_PLUTO(1);
      }
      source_sites[source_site_count][0] = radius;
      source_sites[source_site_count++][1] = height;
      sites = *end ? end+1 : end;
    }
  }
  return source_site_count != 0;
}

int lip_source_audit_site(const Grid *grid, int i, int j)
{
  if (!lip_source_audit_sites_enabled()) return 0;
  for (int n=0;n<source_site_count;n++)
    if (grid->x[IDIR][i] == source_sites[n][0] && grid->x[JDIR][j] == source_sites[n][1]) return 1;
  return 0;
}
static double rp_boundary = 0.0;
static uint64_t rp_input_fingerprint;
static double *rp_m = NULL, *rp_E = NULL, *rp_pz = NULL;   /* per local column i: this call's amounts */
static int    *rp_redir_n = NULL;               /* read: consecutive calls in which ring i was redirected */
double lip_replay_redir[2] = {0.0, 0.0};        /* read: straddle mass (kg) and energy (J) moved up past a covered floor cell */
typedef struct { size_t record; uint32_t ring; double value[3]; } RpPacket;
typedef struct { LipReplayInterval interval; size_t first, count; } RpRec;
typedef struct { size_t record; uint32_t ring; double lo, hi, amount[3]; } RpShare;
typedef struct { int j; double volume, density[3]; } RpReceipt;
static RpRec *rp_rec;
static RpPacket *rp_packets;
static RpShare *rp_shares;
static RpReceipt *rp_receipts;
static FILE *rp_audit, *rp_straddle_audit;
static unsigned char rp_seal_sha[32];
static uint64_t rp_first_step;
static LipReplayHeader rp_header;
static size_t rp_nrec, rp_cur, rp_npackets, rp_nshares;
static size_t rp_record_cap, rp_packet_cap, rp_share_cap;
long lip_replay_covered = 0;

static void replay_io_fail(const char *operation, const char *path, int error)
{
  fprintf(stderr,"! replay %s: path=%s errno=%d (%s) rank=%d\n",
          operation,path,error,strerror(error),prank);
  fflush(stderr);
  printLog("! replay %s: path=%s errno=%d (%s)\n",operation,path,error,strerror(error));
  lip_g_audit("terminal","replay-init",operation,-1,-1,-1,NULL);
  lip_g_summary();
  QUIT_PLUTO(1);
}

static int rp_driver_mode;
static int rp_source_committed;
static int rp_driver_resumed, rp_driver_seed, rp_driver_has_step;
static double rp_driver_start;
static double rp_driver_boundary;
static uint64_t rp_driver_next_step;

void lip_replay_driver_init(int resumed)
{
  const char *mode = getenv("LIP_REPLAY");
  rp_driver_mode = !mode ? 0 : !strcmp(mode,"write") ? 1 : !strcmp(mode,"read") ? 2 : -1;
#ifdef PARALLEL
  int first_mode = rp_driver_mode;
  MPI_Bcast(&first_mode,1,MPI_INT,0,MPI_COMM_WORLD);
  if (first_mode != rp_driver_mode) replay_io_fail("rank replay mode mismatch",".",EINVAL);
#endif
  if (rp_driver_mode < 0) replay_io_fail("invalid replay mode",".",EINVAL);
  if (!rp_driver_mode) return;
  rp_driver_resumed = resumed;
  rp_driver_has_step = 0;
  const char *start = getenv("LIP_REPLAY_START_NS");
  const char *seed = getenv("LIP_REPLAY_SEED");
  if (seed && (strcmp(seed,"1") || !resumed || !start))
    replay_io_fail("invalid replay seed declaration",".",EINVAL);
  rp_driver_seed = seed != NULL;
#ifdef PARALLEL
  int root_seed = rp_driver_seed;
  MPI_Bcast(&root_seed,1,MPI_INT,0,MPI_COMM_WORLD);
  if (root_seed != rp_driver_seed) replay_io_fail("rank replay seed mismatch",".",EINVAL);
#endif
  if (start) {
    char *end;
    errno = 0;
    rp_driver_start = strtod(start,&end);
    if (errno || end == start || *end || !isfinite(rp_driver_start))
      replay_io_fail("invalid declared replay start",".",EINVAL);
  }
  if (fegetround() != FE_TONEAREST)
    replay_io_fail("replay requires nearest rounding",".",EINVAL);
}

void lip_replay_driver_begin(void)
{
  if (!rp_driver_mode) return;
  const LipReplayStep s = lip_replay_step;
  rp_source_committed = 0;
  const LipReplaySpan span = {rp_driver_start,s.stop};
  const LipReplayInterval interval = {(uint64_t)s.step,s.left,s.right,s.dt,s.dt*LIP_TIME_SI};
  if (!rp_driver_has_step) {
    if (rp_driver_resumed && !rp_driver_seed)
      replay_io_fail("missing validated source restart clock",".",EINVAL);
    rp_driver_boundary = span.start;
    rp_driver_next_step = (uint64_t)s.step;
  }
  if (s.step < 0 ||
      !lip_replay_interval_valid(span,interval,rp_driver_next_step,rp_driver_boundary,LIP_TIME_SI) ||
      (!!s.physical_final != (s.right == s.stop)))
    replay_io_fail("invalid full-step replay clock",".",EINVAL);
#ifdef PARALLEL
  unsigned char local[64], root_bytes[64];
  lip_replay_interval_bytes(local,interval,0);
  lip_replay_put_real(local+44,span.start);
  lip_replay_put_real(local+52,span.stop);
  lip_replay_put_le(local+60,(uint64_t)s.physical_final,4);
  memcpy(root_bytes,local,sizeof local);
  MPI_Bcast(root_bytes,sizeof root_bytes,MPI_BYTE,0,MPI_COMM_WORLD);
  if (memcmp(root_bytes,local,sizeof local))
    replay_io_fail("rank full-step replay clock mismatch",".",EINVAL);
#endif
}

void lip_replay_driver_complete(int integration_error)
{
  if (!rp_driver_mode) return;
  if (integration_error || !rp_source_committed || g_time != lip_replay_step.right ||
      rp_boundary != g_time)
    replay_io_fail("full-step replay clock did not commit",".",EINVAL);
  if (rp_driver_mode == 2) {
    const LipReplayCursor cursor = {rp_cur,rp_boundary};
    if (!lip_replay_reader_end(cursor,rp_nrec,g_time,lip_replay_step.stop))
      replay_io_fail("replay reader hydro commit coverage",".",EINVAL);
  }
  if (fprintf(rp_audit,"hydro_commit,%ld,%.17g,%d\n",g_stepNumber,g_time,
              lip_replay_step.physical_final) < 0 || fflush(rp_audit) || ferror(rp_audit))
    replay_io_fail("write hydro replay commit","replay_receipts",EIO);
  rp_driver_has_step = 1;
  rp_driver_boundary = g_time;
  rp_driver_next_step = (uint64_t)lip_replay_step.step + 1;
}

static FILE *replay_create(const char *path)
{
#ifdef _WIN32
  const int fd = _open(path,_O_RDWR|_O_CREAT|_O_EXCL|_O_BINARY,_S_IREAD|_S_IWRITE);
  if (fd < 0) return NULL;
  FILE *file = _fdopen(fd,"w+b");
  if (!file) {
    const int error = errno;
    _close(fd);
    errno = error;
  }
  return file;
#else
  return fopen(path,"w+bx");
#endif
}

static uint64_t replay_fingerprint_bytes(uint64_t digest, const void *buffer, size_t length)
{
  const unsigned char *bytes = buffer;
  for (size_t n=0;n<length;n++) digest = (digest ^ bytes[n])*UINT64_C(1099511628211);
  return digest;
}

static uint64_t replay_fingerprint(Grid *grid)
{
  uint64_t digest = UINT64_C(14695981039346656037);
  const char *inputs[] = {"eos.bin","opt.bin","target_source.bin","pulse.txt","preion.txt"};
  for (size_t n=0;n<sizeof inputs/sizeof *inputs;n++) {
    char path[128];
    snprintf(path,sizeof path,"lip_tables/%s",inputs[n]);
    FILE *file = fopen(path,"rb");
    const unsigned char present = file != NULL;
    digest = replay_fingerprint_bytes(digest,&present,sizeof present);
    if (!file) {
      if (n < 3 || errno != ENOENT) replay_io_fail("open common input",path,errno);
      continue;
    }
    unsigned char block[8192];
    size_t length;
    while ((length=fread(block,1,sizeof block,file)) != 0)
      digest = replay_fingerprint_bytes(digest,block,length);
    if (ferror(file)) replay_io_fail("read common input",path,errno ? errno : EIO);
    if (fclose(file) != 0) replay_io_fail("close common input",path,errno);
  }
  for (int dir=0;dir<DIMENSIONS;dir++) {
    digest = replay_fingerprint_bytes(digest,&grid->np_int_glob[dir],sizeof grid->np_int_glob[dir]);
    for (int idx=grid->gbeg[dir];idx<=grid->gend[dir];idx++) {
      digest = replay_fingerprint_bytes(digest,&grid->x_glob[dir][idx],sizeof(double));
      digest = replay_fingerprint_bytes(digest,&grid->dx_glob[dir][idx],sizeof(double));
    }
  }
  return digest;
}

static void *replay_grow(void *array, size_t *capacity, size_t width)
{
  if (*capacity > SIZE_MAX / 2) return NULL;
  const size_t next = *capacity ? 2 * *capacity : 1024;
  if (next > SIZE_MAX / width) return NULL;
  void *resized = realloc(array,next*width);
  if (resized) *capacity = next;
  return resized;
}

typedef struct {
  size_t cursor;
  uint32_t first_ring, end_ring;
  int first_lane;
} LipReplayLaneStore;

static int replay_store_interval(void *context, LipReplayInterval interval, uint32_t packets)
{
  LipReplayLaneStore *store = context;
  (void)packets;
  if (store->first_lane) {
    if (rp_nrec == rp_record_cap) {
      RpRec *larger = replay_grow(rp_rec,&rp_record_cap,sizeof *rp_rec);
      if (!larger) return 0;
      rp_rec = larger;
    }
    rp_rec[rp_nrec++] = (RpRec){interval,0,0};
  } else {
    unsigned char actual[44], reference[44];
    if (store->cursor >= rp_nrec) return 0;
    lip_replay_interval_bytes(actual,interval,0);
    lip_replay_interval_bytes(reference,rp_rec[store->cursor].interval,0);
    if (memcmp(actual,reference,sizeof actual)) return 0;
  }
  ++store->cursor;
  return 1;
}

static int replay_store_packet(void *context, uint32_t ring, const double values[3])
{
  const LipReplayLaneStore *store = context;
  if (ring < store->first_ring || ring >= store->end_ring) return 1;
  if (rp_npackets == rp_packet_cap) {
    RpPacket *larger = replay_grow(rp_packets,&rp_packet_cap,sizeof *rp_packets);
    if (!larger) return 0;
    rp_packets = larger;
  }
  RpPacket *packet = &rp_packets[rp_npackets++];
  packet->record = store->cursor-1;
  packet->ring = ring;
  memcpy(packet->value,values,sizeof packet->value);
  return 1;
}

static int replay_packet_order(const void *left, const void *right)
{
  const RpPacket *a = left, *b = right;
  if (a->record != b->record) return a->record < b->record ? -1 : 1;
  return (a->ring > b->ring) - (a->ring < b->ring);
}

static LipReplayInterval replay_current_interval(void)
{
  const LipReplayStep step = lip_replay_step;
  return (LipReplayInterval){
    (uint64_t)step.step,step.left,step.right,step.dt,step.dt*LIP_TIME_SI
  };
}

/* Seal v2: 32-byte header, then a 96-byte entry per writer lane.
   Immutable entries bind first step, count, stream and sidecar bytes. */
typedef struct {
  uint64_t first_step, records, lane_size, sidecar_size;
  unsigned char lane_sha[32], sidecar_sha[32];
} LipReplaySealEntry;

static int replay_digest_matches(FILE *file, const unsigned char expected[32], uint64_t expected_size)
{
  unsigned char actual[32];
  uint64_t size;
  return lip_replay_digest(file,actual,&size) && size == expected_size &&
         memcmp(actual,expected,sizeof actual) == 0;
}

static FILE *replay_open_seal(const char *folder, LipReplaySpan expected, uint32_t *ranks)
{
  char path[1024];
  const int n = snprintf(path,sizeof path,"%s/replay.seal",folder);
  if (n < 0 || (size_t)n >= sizeof path)
    replay_io_fail("build replay seal path",folder,ENAMETOOLONG);
  const char *identity = getenv("LIP_REPLAY_SEAL_SHA256");
  if (!identity || strlen(identity) != 64)
    replay_io_fail("missing replay seal identity",path,EINVAL);
  FILE *file = fopen(path,"rb");
  if (!file) replay_io_fail("open replay seal",path,errno);
  unsigned char digest[32], bytes[32], span[16];
  uint64_t size;
  char actual[65];
  if (!lip_replay_digest(file,digest,&size))
    replay_io_fail("hash replay seal",path,EIO);
  for (size_t i = 0; i < sizeof digest; ++i)
    snprintf(actual+2*i,3,"%02x",(unsigned)digest[i]);
  if (strcmp(actual,identity))
    replay_io_fail("wrong replay seal identity",path,EINVAL);
  memcpy(rp_seal_sha,digest,sizeof rp_seal_sha);
#ifdef PARALLEL
  unsigned char root_digest[32];
  memcpy(root_digest,digest,sizeof digest);
  MPI_Bcast(root_digest,sizeof root_digest,MPI_BYTE,0,MPI_COMM_WORLD);
  if (memcmp(digest,root_digest,sizeof digest))
    replay_io_fail("rank replay seal identity mismatch",path,EINVAL);
#endif
  lip_replay_put_real(span,expected.start);
  lip_replay_put_real(span+8,expected.stop);
  if (fread(bytes,1,sizeof bytes,file) != sizeof bytes ||
      memcmp(bytes,"RPS2",4) || lip_replay_get_le(bytes+4,4) != 2 ||
      memcmp(bytes+8,"ns\0\0",4) ||
      memcmp(bytes+16,span,sizeof span))
    replay_io_fail("invalid replay seal header",path,EINVAL);
  *ranks = (uint32_t)lip_replay_get_le(bytes+12,4);
  if (!*ranks || size != 32+UINT64_C(96)*(*ranks))
    replay_io_fail("invalid replay seal length",path,EINVAL);
  return file;
}

static LipReplaySealEntry replay_seal_entry(FILE *file, const char *path)
{
  unsigned char entry[96];
  if (fread(entry,1,sizeof entry,file) != sizeof entry)
    replay_io_fail("read replay seal lane entry",path,EIO);
  LipReplaySealEntry result = {
    lip_replay_get_le(entry,8), lip_replay_get_le(entry+8,8),
    lip_replay_get_le(entry+16,8), lip_replay_get_le(entry+24,8), {0}, {0}
  };
  memcpy(result.lane_sha,entry+32,32);
  memcpy(result.sidecar_sha,entry+64,32);
  if (!result.records || result.sidecar_size != 8)
    replay_io_fail("invalid replay seal lane counts",path,EINVAL);
  return result;
}

static void replay_load_sealed(const char *folder, const Grid *grid, LipReplayHeader reader)
{
  uint32_t writers;
  FILE *manifest = replay_open_seal(folder,reader.span,&writers);
  const uint32_t floor_first = (uint32_t)grid->gbeg[IDIR];
  const uint32_t floor_end = (uint32_t)grid->gend[IDIR]+1;
  if (writers > floor_end-floor_first)
    replay_io_fail("invalid sealed writer decomposition",folder,EINVAL);
  uint32_t next_ring = floor_first;
  for (uint32_t rank = 0; rank < writers; ++rank) {
    const LipReplaySealEntry entry = replay_seal_entry(manifest,folder);
    char path[1024], sidecar[1024];
    const int n = snprintf(path,sizeof path,"%s/replay_%u.bin",folder,(unsigned)rank);
    const int m = snprintf(sidecar,sizeof sidecar,"%s/replay_%u.inputs",folder,(unsigned)rank);
    if (n < 0 || m < 0 || (size_t)n >= sizeof path || (size_t)m >= sizeof sidecar)
      replay_io_fail("build sealed lane paths",folder,ENAMETOOLONG);
    FILE *file = fopen(path,"rb");
    if (!file) replay_io_fail("open sealed writer lane",path,errno);
    LipReplayHeader writer;
    if (!replay_digest_matches(file,entry.lane_sha,entry.lane_size) ||
        lip_replay_read_header(file,&writer) != 1 ||
        writer.rank != rank || writer.ranks != writers || writer.radial_ranks != writers ||
        writer.axial_ranks != 1 || writer.ring_first != next_ring ||
        writer.ring_end <= next_ring || writer.ring_end > floor_end ||
        writer.fingerprint != reader.fingerprint)
      replay_io_fail("validate sealed writer header",path,EINVAL);
    next_ring = writer.ring_end;
    writer.span = reader.span;
    FILE *meta = fopen(sidecar,"rb");
    if (!meta) replay_io_fail("open sealed writer inputs",sidecar,errno);
    unsigned char bytes[8];
    if (!replay_digest_matches(meta,entry.sidecar_sha,entry.sidecar_size) ||
        fread(bytes,1,sizeof bytes,meta) != sizeof bytes ||
        lip_replay_get_le(bytes,sizeof bytes) != reader.fingerprint)
      replay_io_fail("validate sealed writer inputs",sidecar,EINVAL);
    if (fclose(meta)) replay_io_fail("close sealed writer inputs",sidecar,errno);
    LipReplayLaneStore store = {0,reader.ring_first,reader.ring_end,rank == 0};
    const LipReplayVisitor visitor = {replay_store_interval,replay_store_packet,&store};
    size_t count = 0;
    if (fseek(file,0,SEEK_SET) ||
        !lip_replay_read_lane(file,writer,entry.first_step,LIP_TIME_SI,visitor,&count) ||
        count != rp_nrec || count != entry.records)
      replay_io_fail("validate replay lane",path,EINVAL);
    if (fclose(file)) replay_io_fail("close sealed writer lane",path,errno);
  }
  if (next_ring != floor_end || fgetc(manifest) != EOF || ferror(manifest))
    replay_io_fail("incomplete sealed writer partition",folder,EINVAL);
  if (fclose(manifest)) replay_io_fail("close replay seal",folder,errno);
  if (rp_npackets) qsort(rp_packets,rp_npackets,sizeof *rp_packets,replay_packet_order);
  size_t packet = 0;
  for (size_t rec = 0; rec < rp_nrec; ++rec) {
    rp_rec[rec].first = packet;
    while (packet < rp_npackets && rp_packets[packet].record == rec) ++packet;
    rp_rec[rec].count = packet-rp_rec[rec].first;
  }
}

static void replay_init(Grid *grid, int resumed)
{
  if (rp_mode >= 0) return;
  const char *e = getenv("LIP_REPLAY");
  rp_mode = !e ? 0 : !strcmp(e, "write") ? 1 : !strcmp(e, "read") ? 2 : -2;
  if (rp_mode == -2) replay_io_fail("LIP_REPLAY must be write or read",".",EINVAL);
  if (rp_mode == 0) return;
  char fn[1024]; const char *dir = getenv("LIP_REPLAY_DIR");
  const char *folder = (rp_mode == 2 && dir) ? dir : ".";
  const int stream_len = snprintf(fn,sizeof fn,"%s/replay_%d.bin",folder,prank);
  char meta[1024];
  const int meta_len = snprintf(meta,sizeof meta,"%s/replay_%d.inputs",folder,prank);
  if (stream_len < 0 || meta_len < 0 || (size_t)stream_len >= sizeof fn || (size_t)meta_len >= sizeof meta)
    replay_io_fail("build replay path",folder,ENAMETOOLONG);
  rp_m = calloc(NX1_TOT,sizeof *rp_m); rp_E = calloc(NX1_TOT,sizeof *rp_E);
  rp_pz = calloc(NX1_TOT,sizeof *rp_pz); rp_redir_n = calloc(NX1_TOT,sizeof *rp_redir_n);
  rp_receipts = calloc(NX1_TOT,sizeof *rp_receipts);
  if (!rp_m || !rp_E || !rp_pz || !rp_redir_n || !rp_receipts)
    replay_io_fail("allocate replay arrays",fn,ENOMEM);
  rp_input_fingerprint = replay_fingerprint(grid);
  const uint64_t fingerprint = rp_input_fingerprint;
  const LipReplayHeader header = {
    {rp_driver_start,RuntimeGet()->tstop},(uint32_t)prank,
    (uint32_t)grid->nproc[IDIR],(uint32_t)grid->nproc[IDIR],
    (uint32_t)grid->nproc[JDIR],(uint32_t)grid->beg[IDIR],
    (uint32_t)(grid->beg[IDIR]+grid->np_int[IDIR]),fingerprint
  };
  rp_header = header;
  rp_first_step = (uint64_t)g_stepNumber;
  rp_boundary = header.span.start;
  char audit_path[64];
  snprintf(audit_path,sizeof audit_path,"replay_receipts_%d.csv",prank);
  rp_audit = resumed ? fopen(audit_path,"r+b") : replay_create(audit_path);
  if (!rp_audit) replay_io_fail("open replay receipts",audit_path,errno);
  if (rp_mode == 2) {
    if (resumed) {
      snprintf(audit_path,sizeof audit_path,"replay_straddle_%d.csv",prank);
      rp_straddle_audit = fopen(audit_path,"r+b");
      if (!rp_straddle_audit && errno != ENOENT)
        replay_io_fail("open replay straddle audit",audit_path,errno);
    }
    replay_load_sealed(folder,grid,header);
    return;
  }

  unsigned char fingerprint_bytes[8];
  lip_replay_put_le(fingerprint_bytes,fingerprint,sizeof fingerprint_bytes);
  FILE *metadata = resumed ? fopen(meta,"rb") : replay_create(meta);
  if (!metadata) replay_io_fail("open writer input metadata",meta,errno);
  if (!resumed) {
    if (fwrite(fingerprint_bytes,1,sizeof fingerprint_bytes,metadata) != sizeof fingerprint_bytes)
      replay_io_fail("write input metadata",meta,errno ? errno : EIO);
  } else {
    unsigned char stored[sizeof fingerprint_bytes];
    if (fread(stored,1,sizeof stored,metadata) != sizeof stored ||
        memcmp(stored,fingerprint_bytes,sizeof stored) || fgetc(metadata) != EOF || ferror(metadata))
      replay_io_fail("validate resumed input metadata",meta,EINVAL);
  }
  if (fclose(metadata)) replay_io_fail("close input metadata",meta,errno);
  rp_fp = resumed ? fopen(fn,"r+b") : replay_create(fn);
  if (!rp_fp) replay_io_fail("open writer lane",fn,errno);
  if (!resumed) {
    unsigned char bytes[60];
    lip_replay_header_bytes(bytes,header);
    if (fwrite(bytes,1,sizeof bytes,rp_fp) != sizeof bytes || fflush(rp_fp))
      replay_io_fail("write replay header",fn,errno ? errno : EIO);
  }
}

static int replay_seek_end(FILE *file)
{
#ifdef _WIN32
  return _fseeki64(file,0,SEEK_END) == 0;
#else
  return fseeko(file,0,SEEK_END) == 0;
#endif
}

static int replay_checkpoint_digest(FILE *file, unsigned char digest[32], uint64_t *size)
{
  if (!file) {
    memset(digest,0,32);
    *size = 0;
    return 1;
  }
  return fflush(file) == 0 && lip_replay_digest(file,digest,size) && replay_seek_end(file);
}

static size_t replay_unique_cursor(double boundary)
{
  size_t lo = 0, hi = rp_nrec;
  while (lo < hi) {
    const size_t mid = lo + (hi-lo)/2;
    if (rp_rec[mid].interval.b <= boundary) lo = mid+1;
    else hi = mid;
  }
  return lo;
}

void lip_source_checkpoint(Grid *grid, int index, int restore)
{
  const char *mode = getenv("LIP_REPLAY");
  if (!mode || (restore && rp_driver_seed)) return;
  replay_init(grid,restore);
  char name[96];
  snprintf(name,sizeof name,"source_restart_%04d_%d.bin",index,prank);
  FILE *file = restore ? fopen(name,"rb") : replay_create(name);
  if (!file) {
    printLog("! G-6C source checkpoint unavailable: %s\n",name);
    QUIT_PLUTO(1);
  }
  /* RPC2 fixed header: clock and ownership, then file identities. */
  unsigned char expected[244] = {0}, header[sizeof expected];
  uint64_t stream_end, audit_end, straddle_end;
  if (!replay_checkpoint_digest(rp_fp,expected+108,&stream_end) ||
      !replay_checkpoint_digest(rp_audit,expected+140,&audit_end) ||
      !replay_checkpoint_digest(rp_straddle_audit,expected+180,&straddle_end))
    replay_io_fail("hash replay checkpoint files",name,EIO);
  if (restore) {
    if (fread(header,1,sizeof header,file) != sizeof header)
      replay_io_fail("read source checkpoint header",name,EINVAL);
    rp_first_step = lip_replay_get_le(header+100,8);
    rp_boundary = g_time;
    if (g_stepNumber < 0 || rp_first_step > (uint64_t)g_stepNumber ||
        !isfinite(g_time) || g_time < rp_driver_start || g_time > RuntimeGet()->tstop)
      replay_io_fail("invalid source checkpoint clock",name,EINVAL);
    if (rp_mode == 1) {
      const LipReplayVisitor skip = {0};
      if (fseek(rp_fp,0,SEEK_SET) ||
          !lip_replay_read_prefix(rp_fp,rp_header,rp_first_step,LIP_TIME_SI,g_time,skip,&rp_cur) ||
          rp_cur != (uint64_t)g_stepNumber-rp_first_step || !replay_seek_end(rp_fp))
        replay_io_fail("validate writer checkpoint prefix",name,EINVAL);
    } else {
      rp_cur = replay_unique_cursor(g_time);
      const LipReplayCursor cursor = {rp_cur,g_time};
      if (!lip_replay_reader_end(cursor,rp_nrec,g_time,RuntimeGet()->tstop) ||
          (rp_cur < rp_nrec && !(rp_rec[rp_cur].interval.a <= g_time &&
                                 g_time < rp_rec[rp_cur].interval.b)))
        replay_io_fail("validate reader checkpoint cursor",name,EINVAL);
    }
  }
  lip_replay_put_le(expected+172,straddle_end,8);
  memcpy(expected+212,rp_seal_sha,sizeof rp_seal_sha);
  memcpy(expected,"RPC2",4);
  const uint32_t fields[] = {
    2, (uint32_t)rp_mode, (uint32_t)prank, (uint32_t)grid->nproc[IDIR],
    (uint32_t)grid->nproc[JDIR], (uint32_t)grid->beg[IDIR],
    (uint32_t)(grid->beg[IDIR]+grid->np_int[IDIR]), (uint32_t)NX1_TOT
  };
  for (size_t i = 0; i < sizeof fields/sizeof fields[0]; ++i)
    lip_replay_put_le(expected+4+4*i,fields[i],4);
  lip_replay_put_real(expected+36,rp_driver_start);
  lip_replay_put_real(expected+44,RuntimeGet()->tstop);
  lip_replay_put_real(expected+52,rp_boundary);
  lip_replay_put_le(expected+60,(uint64_t)g_stepNumber,8);
  lip_replay_put_le(expected+68,rp_cur,8);
  lip_replay_put_le(expected+76,(uint64_t)stream_end,8);
  lip_replay_put_le(expected+84,(uint64_t)audit_end,8);
  lip_replay_put_le(expected+92,rp_input_fingerprint,8);
  lip_replay_put_le(expected+100,rp_first_step,8);
  int bad = rp_boundary != g_time;
  if (restore) {
    if (memcmp(header,expected,sizeof header))
      replay_io_fail("validate source checkpoint header",name,EINVAL);
  } else {
    bad |= fwrite(expected,1,sizeof expected,file) != sizeof expected;
  }
  unsigned char covered_bytes[8];
  if (restore) {
    if (fread(covered_bytes,1,sizeof covered_bytes,file) != sizeof covered_bytes ||
        lip_replay_get_le(covered_bytes,sizeof covered_bytes) > LONG_MAX)
      replay_io_fail("read source checkpoint covered count",name,EINVAL);
    lip_replay_covered = (long)lip_replay_get_le(covered_bytes,sizeof covered_bytes);
  } else {
    if (lip_replay_covered < 0)
      replay_io_fail("invalid source checkpoint covered count",name,EINVAL);
    lip_replay_put_le(covered_bytes,(uint64_t)lip_replay_covered,sizeof covered_bytes);
    bad |= fwrite(covered_bytes,1,sizeof covered_bytes,file) != sizeof covered_bytes;
  }
  int *integers[] = {rp_redir_n, &np_par};
  const size_t integer_counts[] = {NX1_TOT, 1};
  for (size_t block = 0; block < sizeof integers/sizeof integers[0]; ++block) {
    for (size_t i = 0; i < integer_counts[block]; ++i) {
      unsigned char bytes[4];
      if (restore) {
        if (fread(bytes,1,sizeof bytes,file) != sizeof bytes ||
            lip_replay_get_le(bytes,sizeof bytes) > INT_MAX)
          replay_io_fail("read source checkpoint count",name,EINVAL);
        integers[block][i] = (int)lip_replay_get_le(bytes,sizeof bytes);
      } else {
        if (integers[block][i] < 0)
          replay_io_fail("invalid source checkpoint count",name,EINVAL);
        lip_replay_put_le(bytes,(uint32_t)integers[block][i],sizeof bytes);
        bad |= fwrite(bytes,1,sizeof bytes,file) != sizeof bytes;
      }
    }
  }
  double *reals[] = {
    &drop_done, par_tL, par_m0, par_m, B_par, B, B_bp, B_mom,
    B_cd, B_pe, B_dr, B_bd, lip_replay_redir
  };
  const size_t real_counts[] = {1, LIP_NPAR, LIP_NPAR, LIP_NPAR, 2, 9, 1, 1, 1, 2, 1, 1, 2};
  for (size_t block = 0; block < sizeof reals/sizeof reals[0]; ++block) {
    for (size_t i = 0; i < real_counts[block]; ++i) {
      unsigned char bytes[8];
      if (restore) {
        if (fread(bytes,1,sizeof bytes,file) != sizeof bytes)
          replay_io_fail("read source checkpoint value",name,EINVAL);
        reals[block][i] = lip_replay_get_real(bytes);
      } else {
        lip_replay_put_real(bytes,reals[block][i]);
        bad |= fwrite(bytes,1,sizeof bytes,file) != sizeof bytes;
      }
    }
  }
  if (restore)
    bad |= fgetc(file) != EOF || ferror(file) || np_par > LIP_NPAR;
  bad |= fclose(file) != 0;
  if (bad) replay_io_fail("validate source checkpoint payload",name,EINVAL);
  if (restore) {
    rp_driver_boundary = rp_boundary;
    rp_driver_next_step = (uint64_t)g_stepNumber;
    rp_driver_has_step = 1;
  }
}
/* Stage actual shares once, then use the same amounts for fetch and audit. */
static const char *replay_fetch(Grid *grid, LipReplayCursor *cursor)
{
  const LipReplayInterval reader = replay_current_interval();
  if (cursor->point != reader.a) return "replay cursor differs from reader interval";
  rp_nshares = 0;
  for (int i = 0; i < NX1_TOT; i++) rp_m[i] = rp_E[i] = rp_pz[i] = 0.0;
  while (cursor->point < reader.b) {
    const size_t q = cursor->record;
    if (q >= rp_nrec) return "missing replay interval";
    const RpRec *record = &rp_rec[q];
    double lo, hi;
    if (!lip_replay_intersection(cursor,record->interval,reader,&lo,&hi))
      return "incomplete or overlapping replay coverage";
    for (size_t n = 0; n < record->count; ++n) {
      const RpPacket *packet = &rp_packets[record->first+n];
      const int i = (int)packet->ring - grid->beg[IDIR] + IBEG;
      if (i < IBEG || i > IEND) return "replay ring outside owned grid";
      if (rp_nshares == rp_share_cap) {
        RpShare *larger = replay_grow(rp_shares,&rp_share_cap,sizeof *rp_shares);
        if (!larger) return "allocate staged replay shares";
        rp_shares = larger;
      }
      RpShare *share = &rp_shares[rp_nshares++];
      share->record = q;
      share->ring = packet->ring;
      share->lo = lo;
      share->hi = hi;
      if (!lip_replay_share(record->interval,lo,hi,packet->value,share->amount))
        return "unrepresentable replay contribution";
      rp_m[i] += share->amount[0];
      rp_E[i] += share->amount[1];
      rp_pz[i] += share->amount[2];
      if (!isfinite(rp_m[i]) || !isfinite(rp_E[i]) || !isfinite(rp_pz[i]))
        return "nonfinite accumulated replay contribution";
    }
  }
  if (!lip_replay_reader_end(*cursor,rp_nrec,reader.b,lip_replay_step.stop))
    return "replay cursor not exhausted at the declared stop";
  return NULL;
}
static int replay_straddle(Grid *grid, int i, int j)
{
  if (!rp_straddle_audit) {
    char name[64];
    snprintf(name,sizeof name,"replay_straddle_%d.csv",prank);
    rp_straddle_audit = replay_create(name);
    if (!rp_straddle_audit) return 1;
  }
  FILE *fp = rp_straddle_audit;
  const uint32_t ig = (uint32_t)(grid->beg[IDIR] + i - IBEG);
  const int jg = grid->beg[JDIR] + j - JBEG;
  for (size_t q = 0; q < rp_nshares; ++q) {
    const RpShare *share = &rp_shares[q];
    if (share->ring != ig) continue;
    const LipReplayInterval interval = rp_rec[share->record].interval;
    fprintf(fp,"%ld,%u,%d,%.17g,%.17g,%zu,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",
            g_stepNumber,(unsigned)ig,jg,g_time,rp_boundary,share->record,interval.a,interval.b,
            share->lo,share->hi,share->amount[0],share->amount[1],share->amount[2]);
  }
  const int flushed = fflush(fp);
  return flushed || ferror(fp);
}

static int replay_write(Grid *grid)
{
  uint32_t n = 0;
  for (int i = IBEG; i <= IEND; ++i) {
    if (rp_m[i] == 0.0 && rp_E[i] == 0.0 && rp_pz[i] == 0.0) continue;
    if (!(isfinite(rp_m[i]) && rp_m[i] > 0.0 && isfinite(rp_E[i]) &&
          rp_E[i] >= 0.0 && isfinite(rp_pz[i]))) return 1;
    ++n;
  }
  unsigned char record[44];
  lip_replay_interval_bytes(record,replay_current_interval(),n);
  int bad = fwrite(record,1,sizeof record,rp_fp) != sizeof record;
  for (int i = IBEG; i <= IEND; ++i) {
    if (rp_m[i] == 0.0) continue;
    const uint32_t ring = (uint32_t)(grid->beg[IDIR] + i - IBEG);
    const double value[] = {rp_m[i],rp_E[i],rp_pz[i]};
    unsigned char bytes[28];
    lip_replay_packet_bytes(bytes,ring,value);
    bad |= fwrite(bytes,1,sizeof bytes,rp_fp) != sizeof bytes;
  }
  bad |= fflush(rp_fp) != 0;
  return bad || ferror(rp_fp);
}

static int replay_audit_pending(Grid *grid, LipReplayCursor cursor)
{
  const LipReplayInterval call = replay_current_interval();
  int bad = fprintf(rp_audit,"call,%ld,%.17g,%.17g,%.17g,%.17g,%.17g,%zu,%.17g,%zu\n",
                    g_stepNumber,call.a,call.b,call.dt,call.a*LIP_TIME_SI,call.dt_si,
                    cursor.record,cursor.point,rp_nshares) < 0;
  for (size_t i = 0; i < rp_nshares; ++i) {
    const RpShare *share = &rp_shares[i];
    const int column = (int)share->ring - grid->beg[IDIR] + IBEG;
    const RpReceipt *receipt = &rp_receipts[column];
    if (receipt->j < 0 || !(receipt->density[0] > 0.0)) return 1;
    bad |= fprintf(rp_audit,"share,%ld,%zu,%u,%d,%.17g,%.17g,%.17g,%.17g,%.17g\n",
                   g_stepNumber,share->record,(unsigned)share->ring,receipt->j,
                   share->lo,share->hi,share->amount[0],share->amount[1],share->amount[2]) < 0;
  }
  for (int i = IBEG; i <= IEND; ++i) {
    const RpReceipt *receipt = &rp_receipts[i];
    const int ring = grid->beg[IDIR] + i - IBEG;
    bad |= fprintf(rp_audit,"receipt,%ld,%d,%d,%.17g,%.17g,%.17g,%.17g\n",
                   g_stepNumber,ring,receipt->j,receipt->volume,
                   receipt->density[0],receipt->density[1],receipt->density[2]) < 0;
  }
  return bad || fflush(rp_audit) || ferror(rp_audit);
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

static const char *lip_source_candidate(const double *entry, double density, double copper,
                                        double pr, double pz, double energy,
                                        double *conservative, double *primitive, double *temperature)
{
  LipFloorPVTE cell = {0};
  memcpy(cell.preserved,entry,sizeof cell.preserved);
  const LipFloorState state = {{density,copper,pr,pz,energy}};
  lip_floor_code_state(&cell,&state,conservative);
  return lip_g_source_status(conservative,primitive,temperature);
}

void LipSource(Data *d, double dt, timeStep *Dts, Grid *grid)
{
  LipFloorCounts source_counts = {0};
  const char *audit_option = getenv("LIP_SOURCE_AUDIT");
  const int audit_source = audit_option && strcmp(audit_option,"1") == 0;
  const int audit_sites = lip_source_audit_sites_enabled();
  double transfers[LIP_SOURCE_PROCESSES][LIP_FLOOR_COMPONENTS] = {{0}};
  double observed[LIP_FLOOR_COMPONENTS] = {0};
  double budget_next[sizeof B/sizeof *B];
  memcpy(budget_next,B,sizeof B);
  double backpressure_next[sizeof B_bp/sizeof *B_bp];
  memcpy(backpressure_next,B_bp,sizeof B_bp);
  double injected_momentum_next[sizeof B_mom/sizeof *B_mom];
  memcpy(injected_momentum_next,B_mom,sizeof B_mom);
  double condensation_next[sizeof B_cd/sizeof *B_cd];
  memcpy(condensation_next,B_cd,sizeof B_cd);
  double pe_next[sizeof B_pe/sizeof *B_pe];
  memcpy(pe_next,B_pe,sizeof B_pe);
  double drop_limited_next[sizeof B_dr/sizeof *B_dr];
  memcpy(drop_limited_next,B_dr,sizeof B_dr);
  double electron_next[sizeof B_bd/sizeof *B_bd];
  memcpy(electron_next,B_bd,sizeof B_bd);
  double parcel_budget_next[sizeof B_par/sizeof *B_par];
  memcpy(parcel_budget_next,B_par,sizeof B_par);
  double drop_done_next = drop_done;
  int parcel_count_next = np_par;
  double parcel_launch_next[sizeof par_tL/sizeof *par_tL];
  memcpy(parcel_launch_next,par_tL,sizeof par_tL);
  double parcel_original_next[sizeof par_m0/sizeof *par_m0];
  memcpy(parcel_original_next,par_m0,sizeof par_m0);
  double parcel_mass_next[sizeof par_m/sizeof *par_m];
  memcpy(parcel_mass_next,par_m,sizeof par_m);
  double redirect_budget_next[sizeof lip_replay_redir/sizeof *lip_replay_redir];
  memcpy(redirect_budget_next,lip_replay_redir,sizeof lip_replay_redir);
  long covered_next = lip_replay_covered;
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
  replay_init(grid,0);
  if (rp_driver_mode && (rp_source_committed || g_stepNumber != lip_replay_step.step ||
                        g_time != lip_replay_step.left || dt != lip_replay_step.dt))
    replay_io_fail("LipSource clock differs from full-step replay latch",".",EINVAL);
  LipReplayCursor staged_cursor = {rp_cur,rp_boundary};
  const char *source_failure = NULL;
  double failure_u[NVAR] = {0.0};
  int failure_i = IBEG, failure_j = JBEG;
  if (rp_mode >= 1)
    for (i = IBEG; i <= IEND; ++i) rp_receipts[i] = (RpReceipt){.j = -1};
  if (rp_mode == 1) for (i = 0; i < NX1_TOT; i++) rp_m[i] = rp_E[i] = rp_pz[i] = 0.0;
  if (rp_mode == 2) source_failure = replay_fetch(grid,&staged_cursor);
  if (!source_failure) IDOM_LOOP(i) {
    JDOM_LOOP(j) {
      if (lip_solid_ij(grid,i,j)) continue;
      double primitive[NVAR], temperature;
      for (int nv=0;nv<NVAR;nv++) primitive[nv] = d->Vc[nv][k][j][i];
      if (!lip_g_pressure_temperature(primitive,&temperature)) {
        source_failure = "inadmissible source entry primitive";
        failure_i = i; failure_j = j;
        memcpy(failure_u,primitive,sizeof failure_u);
        break;
      }
    }
    if (source_failure) break;
  }
  {
    int bad_entry = source_failure != NULL;
#ifdef PARALLEL
    MPI_Allreduce(MPI_IN_PLACE,&bad_entry,1,MPI_INT,MPI_MAX,MPI_COMM_WORLD);
#endif
    if (bad_entry) {
      if (source_failure)
        lip_g_audit("terminal","G-6C-entry",source_failure,failure_i,failure_j,KBEG,failure_u);
      lip_g_summary();
      QUIT_PLUTO(1);
    }
  }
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
  static double **laser_next, **radiation_next, **temperature_next, **intensity_next, **electron_temperature_next;
  static double *transmission_next, *wall_pressure_next;
  static int *redirect_count_next;
  if (!laser_next) {
    laser_next = ARRAY_2D(NX2_TOT,NX1_TOT,double);
    radiation_next = ARRAY_2D(NX2_TOT,NX1_TOT,double);
    temperature_next = ARRAY_2D(NX2_TOT,NX1_TOT,double);
    intensity_next = ARRAY_2D(NX2_TOT,NX1_TOT,double);
    electron_temperature_next = ARRAY_2D(NX2_TOT,NX1_TOT,double);
    transmission_next = ARRAY_1D(NX1_TOT,double);
    wall_pressure_next = ARRAY_1D(NX1_TOT,double);
    redirect_count_next = ARRAY_1D(NX1_TOT,int);
  }
  memcpy(wall_pressure_next,pw_cell,NX1_TOT*sizeof *pw_cell);
  if (rp_mode == 2) memcpy(redirect_count_next,rp_redir_n,NX1_TOT*sizeof *rp_redir_n);
  for (j=0;j<NX2_TOT;j++) {
    memcpy(temperature_next[j],T_cell[j],NX1_TOT*sizeof **T_cell);
    memcpy(intensity_next[j],I_cell[j],NX1_TOT*sizeof **I_cell);
    memcpy(electron_temperature_next[j],Te_cell[j],NX1_TOT*sizeof **Te_cell);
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
  if (g_inputParam[DROP_M] > 0.0 && t_SI + dt_SI > g_inputParam[DROP_T0] && drop_done_next < g_inputParam[DROP_M]) {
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
      drop_dm = target - drop_done_next;
      if (drop_dm < 0.0) drop_dm = 0.0;
      drop_done_next += drop_dm;
    }
  }
  /* v1r (PREREG 2026-11-25): the step's launched mass joins the parcel of its launch bin. Every droplet of a parcel
     flies at the measured spatter speed DROP_VD from the face (drag-free: Stokes time >> 1 us) and loses mass by the
     gas heat flux in the row it is in, shared over that row's Cu-core cells in proportion to rho*Y (as v1n/v1q). */
  if (v1r && drop_dm > 0.0) {
    int b = (int)floor((t_SI + dt_SI - g_inputParam[DROP_T0]) / LIP_PAR_BIN);
    if (b < 0) b = 0;
    if (b >= LIP_NPAR) b = LIP_NPAR - 1;
    while (parcel_count_next <= b) { parcel_launch_next[parcel_count_next] = g_inputParam[DROP_T0] + (parcel_count_next + 0.5) * LIP_PAR_BIN; parcel_original_next[parcel_count_next] = parcel_mass_next[parcel_count_next] = 0.0; parcel_count_next++; }
    parcel_original_next[b] += drop_dm; parcel_mass_next[b] += drop_dm; parcel_budget_next[0] += drop_dm;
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
  if (v1r && parcel_count_next > 0) {
    if (qfm_c == NULL) { qfm_c = ARRAY_2D(NX2_TOT, NX1_TOT, double); K_c = ARRAY_2D(NX2_TOT, NX1_TOT, double); row_head = ARRAY_1D(NX2_TOT, int); }
    for (j = 0; j < NX2_TOT; j++) row_head[j] = -1;
    for (int p = 0; p < parcel_count_next; p++) {
      par_j[p] = -1; par_ev[p] = 0.0; par_W[2 * p] = par_W[2 * p + 1] = 0.0; par_C[p] = 0.0;
      if (parcel_mass_next[p] <= 0.0) continue;
      double zp = g_inputParam[DROP_VD] * (t_SI - parcel_launch_next[p]) / LIP_LEN_SI;
      if (zp < 0.0) zp = 0.0;
      par_a[p] = g_inputParam[DROP_A0] * cbrt(parcel_mass_next[p] / parcel_original_next[p]);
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
    { static double tmp[2 * LIP_NPAR]; memcpy(tmp, par_W, 2 * parcel_count_next * sizeof(double));
      MPI_Allreduce(tmp, par_W, 2 * parcel_count_next, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD); }
#endif
    for (int p = 0; p < parcel_count_next; p++) {
      if (par_j[p] < 0 || par_W[2 * p] <= 0.0) continue;
      double N = parcel_original_next[p] / (4.0 / 3.0 * CONST_PI * pow(g_inputParam[DROP_A0], 3) * g_inputParam[DROP_RL]);
      double c = dt_SI * N * 4.0 * CONST_PI * par_a[p] * par_a[p] / (par_W[2 * p] * g_inputParam[DROP_LV]);
      double D = c * par_W[2 * p + 1];                               /* parcel demand this step (kg) */
      par_C[p] = (D > parcel_mass_next[p] && D > 0.0) ? c * parcel_mass_next[p] / D : c;  /* never more than the parcel holds */
    }
  }
  static double (*pending)[NVAR];
  static int *straddle_destination;
  if (!pending) pending = malloc((size_t)NX1_TOT*NX2_TOT*sizeof *pending);
  if (!straddle_destination) straddle_destination = malloc((size_t)NX1_TOT*sizeof *straddle_destination);
  if (!pending || !straddle_destination) QUIT_PLUTO(1);
  if (source_failure) goto source_checked;
  const int radiation_mode = (int)(g_inputParam[NEC_LIMIT]+0.5);
  for (i=IBEG;i<=IEND;i++) straddle_destination[i] = -1;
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
      temperature_next[j][i] = T;
      double rho = v[RHO] * LIP_RHO_SI, Y = lip_Y(v);
      dz[j - JBEG] = grid->dx[JDIR][j] * LIP_LEN_SI;
      al[j - JBEG] = lip_interp(&lip_opt, i_alpha, log10(rho), log10(T), Y, 1);
      if (lip_solid_ij(grid, i, j)) al[j - JBEG] = 0.0;  /* v1x: the beam crosses the solid to the target surface model */
      if (preion_K > 1.0 && Y < 0.5 && v[PRS] * LIP_PRS_SI > 1.2 * g_inputParam[P_AMB])
        al[j - JBEG] *= preion_K * preion_K;  /* v1y bracket: n_e x K in shocked air, inverse bremsstrahlung alpha ~ n_e^2 */
      electron_temperature_next[j][i] = T;
#if NTRACER > 1
      if (bd_active) {
        double neL = lip_interp(&lip_eos.tab, lip_eos.ine, log10(rho), log10(T), Y, 1);
        double neN = neL + fmax(v[TRC + 1], 0.0) * rho / mCu_bd;     /* LTE electrons + stored excess (seed = LTE) */
        if (Y > 1e-3) {
          double n0 = fmax(rho * Y / mCu_bd - neN, 0.0) + rho * (1.0 - Y) / mAir_bd;
          double Te = lip_te_qs(intensity_next[j][i], neN, n0, T, g_inputParam[SIG_EN], g_inputParam[LOTZ_A]);
          double a2 = lip_alpha_2t(neN, Te, n0, g_inputParam[SIG_EN]);
          if (a2 > al[j - JBEG]) al[j - JBEG] = a2;
          electron_temperature_next[j][i] = Te;
        }
      }
#endif
    }
    /* 2. laser */
    double I_top = laser_I(r, t_SI);
    double A_s = lip_src_get(&lip_src, s_A, t_SI, r);
    double I_s, I_e;
    double absd = lip_laser_column(nz, dz, al, I_top, A_s, q, &I_s, &I_e);
    transmission_next[i] = I_top > 0.0 ? I_s / I_top : 1.0;
    for (j = JBEG; j <= JEND; j++)   /* local intensity for the next step's quasi-steady Te (v1m), I ~ q / alpha */
      intensity_next[j][i] = al[j - JBEG] > 0.0 ? q[j - JBEG] / al[j - JBEG] : I_top;
    budget_next[0] += I_top * ring * dt_SI; budget_next[1] += absd * ring * dt_SI;
    budget_next[2] += A_s * I_s * ring * dt_SI; budget_next[3] += I_e * ring * dt_SI;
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
        double rho = vv[RHO] * LIP_RHO_SI, Y = lip_Y(vv), T = temperature_next[j][i];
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
    for (j = JBEG; j <= JEND; j++) {
      double v[NVAR];
      int nv;
      if (lip_solid_ij(grid, i, j)) {
        if (rp_mode == 2 && j == JBEG && (rp_m[i] > 0.0 || rp_E[i] != 0.0 || rp_pz[i] != 0.0)) {   /* S-v1a: replayed source on a covered cell */
          if (++redirect_count_next[i] > RP_REDIR_MAX || rp_m[i] <= 0.0) {
            covered_next++;
            printLog("! S-v1a replay: active floor ring i=%d covered at t=%g for %d calls, m=%.3e (pair invalid)\n",
                     i, g_time, redirect_count_next[i], rp_m[i]);
            source_failure = "replay cover limit or invalid covered packet";
            failure_i = i; failure_j = j;
            goto source_checked;
          }
          rp_cm = rp_m[i]; rp_cE = rp_E[i]; rp_cpz = rp_pz[i];          /* straddle: carry up the column */
          rp_m[i] = rp_E[i] = rp_pz[i] = 0.0;
        } else if (rp_mode == 2 && j == JBEG) redirect_count_next[i] = 0;
        laser_next[j][i] = radiation_next[j][i] = 0.0; continue;                     /* v1x4: no sources in walls */
      }
      NVAR_LOOP(nv) v[nv] = d->Vc[nv][k][j][i];
      double rho = v[RHO] * LIP_RHO_SI, Y = lip_Y(v), T = temperature_next[j][i];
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
      double m = 0.0, mY = 0.0, pz = 0.0, pr = 0.0, E = 0.0;
      double dE_rad = 0.0, before_source[NVAR] = {0.0}, source_u[NVAR] = {0.0};
      double primitive[NVAR], T_new;
      int scalar;
      before_source[RHO] = v[RHO];
      before_source[MX1] = v[RHO]*v[VX1];
      before_source[MX2] = v[RHO]*v[VX2];
      before_source[MX3] = v[RHO]*v[VX3];
      before_source[ENG] = rhoe/LIP_PRS_SI +
          0.5*v[RHO]*(v[VX1]*v[VX1]+v[VX2]*v[VX2]+v[VX3]*v[VX3]);
      NSCL_LOOP(scalar) before_source[scalar] = v[RHO]*v[scalar];
      failure_i = i; failure_j = j;
      memcpy(failure_u,before_source,sizeof failure_u);
      source_failure = lip_g_source_status(before_source,primitive,&T_new);
      if (source_failure) goto source_checked;
      int evap_now = 0;
      if (rp_mode == 2 && j == JBEG && g_inputParam[SRC_ON] > 0.5 && grid->lbound[JDIR] != 0) {
        wall_pressure_next[i] = v[PRS] * LIP_PRS_SI;
        redirect_count_next[i] = 0;
        if (rp_m[i] > 0.0) evap_now = 1;
        m += rp_m[i] / dV; mY += rp_m[i] / dV; E += rp_E[i] / dV; pz += rp_pz[i] / dV;
        budget_next[6] += rp_m[i]; budget_next[7] += rp_E[i]; if (rp_pz[i] != 0.0) injected_momentum_next[0] += rp_pz[i];
      }
      if (rp_cm > 0.0) {                              /* S-v1a read: straddle amount into the first open cell above */
        m += rp_cm / dV; mY += rp_cm / dV; E += rp_cE / dV; pz += rp_cpz / dV;
        budget_next[6] += rp_cm; budget_next[7] += rp_cE; if (rp_cpz != 0.0) injected_momentum_next[0] += rp_cpz;
        redirect_budget_next[0] += rp_cm; redirect_budget_next[1] += rp_cE;
        straddle_destination[i] = j;
        rp_cm = rp_cE = rp_cpz = 0.0;
      }
      if (rp_mode != 2 && j == JBEG && g_inputParam[SRC_ON] > 0.5 && grid->lbound[JDIR] != 0) {
        double mdot = lip_src_get(&lip_src, s_mdot, t_SI, r);
        wall_pressure_next[i] = v[PRS] * LIP_PRS_SI;          /* wall-cell gas pressure, Picard input of the target model */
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
            backpressure_next[0] += (lip_src_get(&lip_src, s_mdot, t_SI, r) - mdot) * ring * dt_SI;   /* suppressed mass */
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
          if (g_inputParam[VMOM] > 0.5) { pz += dm * uv; injected_momentum_next[0] += dm * uv * dV; if (rp_mode == 1) rp_pz[i] += dm * uv * dV; }
          budget_next[6] += dm * dV; budget_next[7] += dm * hv * dV;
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
            budget_next[6] += dm * dV; budget_next[7] += dm * hpe * dV; pe_next[0] += dm * dV;
            /* v2 diagnostic only (astra 1209-C): M_pe_suppressed records the mass a live veto would have suppressed */
            if (s_tpe >= 0 && v[PRS] * LIP_PRS_SI >= psat) pe_next[1] += dm * dV;
          } else {
            pe_next[1] += mpe / dz[0] * dt_SI * dV;
          }
        }
      }
      const double packet_m = m, packet_E = E, packet_pz = pz;
      if (!isfinite(packet_m) || !isfinite(packet_E) || !isfinite(packet_pz) ||
          packet_m < 0.0 || packet_E < 0.0 ||
          (packet_m == 0.0 && (packet_E != 0.0 || packet_pz != 0.0))) {
        source_failure = "invalid admitted source packet";
        goto source_checked;
      }
      if (rp_mode >= 1 && (j == JBEG || straddle_destination[i] == j)) {
        rp_receipts[i] = (RpReceipt){
          grid->beg[JDIR]+j-JBEG,dV,{packet_m,packet_E,packet_pz}
        };
      }
      LipFloorTrace trace = {0};
      LipFloorPVTE *floor = &trace.floor;
      trace.ig = grid->beg[IDIR]+i-IBEG;
      trace.jg = grid->beg[JDIR]+j-JBEG;
      trace.detailed = audit_source && (!audit_sites || lip_source_audit_site(grid,i,j));
      trace.counts = &source_counts;
      memcpy(floor->preserved,before_source,sizeof before_source);
      floor->dz = dz[j-JBEG];
      floor->radiation_field = i_nec;
      floor->conductivity_field = i_kappa;
      floor->evaporation_veto = evap_now;
      if (j == JBEG && grid->lbound[JDIR] != 0 && s_Ts >= 0) {
#if THERMAL_CONDUCTION != NO
        floor->wall_enabled = 1;
#endif
        floor->condensation_enabled = g_inputParam[COND_SIG] > 0.0;
      }
      LipFloorState state = {{rho,rho*v[TRC],rho*vr,rho*vz,before_source[ENG]*LIP_PRS_SI}};
      double withheld = 0.0;
      if (floor->wall_enabled || floor->condensation_enabled) {
        if (radiation_mode >= 2) {
          source_failure = "G-6C column NEC integration is not implemented";
          goto source_checked;
        }
        const double surface = lip_src_get(&lip_src,s_Ts,t_SI,r);
        floor->surface_temperature = isfinite(surface) ? fmax(g_inputParam[T_AMB],surface) : surface;
        LipFloorProblem problem = {&trace,dt_SI,ql,lip_floor_trace_validate,lip_floor_pvte_rates,
                                   lip_floor_record,trace.detailed ? lip_floor_record_pair : NULL,NULL};
        LipFloorResult result;
        source_failure = lip_floor_integrate(&problem,&state,&result);
        if (source_failure) goto source_checked;
        source_counts.accepted += result.accepted;
        source_counts.rejected += result.rejected;
        source_counts.accepted_endpoint += trace.pending_endpoint;
        source_counts.accepted_range += trace.pending_range;
        state = result.state;
        audit_Ts = floor->surface_temperature;
        audit_wall = -result.transfer[LIP_FLOOR_WALL];
        dE_rad = result.transfer[LIP_FLOOR_RAD];
        withheld = result.transfer[LIP_FLOOR_WITHHELD];
        audit_cond = result.transfer[LIP_FLOOR_MASS];
        audit_effusive = result.transfer[LIP_FLOOR_EFFUSION];
        audit_pr = result.transfer[LIP_FLOOR_IMPULSE_R];
        audit_pz = result.transfer[LIP_FLOOR_IMPULSE_Z];
        budget_next[6] -= audit_cond*dV; budget_next[7] -= audit_effusive*dV;
        condensation_next[0] += audit_cond*dV; budget_next[8] += audit_wall*dV;
        LIP_LIM(3,result.max_relative_removal/F_M,-audit_cond/dt_SI);
      } else {
        const double requested_rad = Q*dt_SI;
        dE_rad = requested_rad;
        if (rhoe + ql*dt_SI - dE_rad < rhoe_floor)
          dE_rad = fmax(0.0,rhoe + ql*dt_SI-rhoe_floor);
        withheld = requested_rad-dE_rad;
        state.u[LIP_FLOOR_ENERGY] += ql*dt_SI-dE_rad;
      }
      budget_next[4] += dE_rad*dV; budget_next[5] += withheld*dV;
      laser_next[j][i] = ql; radiation_next[j][i] = dE_rad/dt_SI;
      transfers[LIP_SOURCE_WALL][LIP_FLOOR_ENERGY] -= audit_wall*dV;
      transfers[LIP_SOURCE_LASER][LIP_FLOOR_ENERGY] += ql*dt_SI*dV;
      transfers[LIP_SOURCE_RADIATION][LIP_FLOOR_ENERGY] -= dE_rad*dV;
      transfers[LIP_SOURCE_CONDENSATION][LIP_FLOOR_RHO] -= audit_cond*dV;
      transfers[LIP_SOURCE_CONDENSATION][LIP_FLOOR_CU] -= audit_cond*dV;
      transfers[LIP_SOURCE_CONDENSATION][LIP_FLOOR_PR] -= audit_pr*dV;
      transfers[LIP_SOURCE_CONDENSATION][LIP_FLOOR_PZ] -= audit_pz*dV;
      transfers[LIP_SOURCE_CONDENSATION][LIP_FLOOR_ENERGY] -= audit_effusive*dV;
      m = state.u[LIP_FLOOR_RHO];
      mY = state.u[LIP_FLOOR_CU];
      pr = state.u[LIP_FLOOR_PR];
      pz = state.u[LIP_FLOOR_PZ];
      E = state.u[LIP_FLOOR_ENERGY];
      source_failure = lip_source_candidate(before_source,m,mY,pr,pz,E,failure_u,primitive,&T_new);
      if (source_failure) goto source_checked;
      if (packet_m != 0.0) {
        m += packet_m; mY += packet_m; pz += packet_pz; E += packet_E;
        transfers[LIP_SOURCE_PACKET][LIP_FLOOR_RHO] += packet_m*dV;
        transfers[LIP_SOURCE_PACKET][LIP_FLOOR_CU] += packet_m*dV;
        transfers[LIP_SOURCE_PACKET][LIP_FLOOR_PZ] += packet_pz*dV;
        transfers[LIP_SOURCE_PACKET][LIP_FLOOR_ENERGY] += packet_E*dV;
        source_failure = lip_source_candidate(before_source,m,mY,pr,pz,E,failure_u,primitive,&T_new);
        if (source_failure) goto source_checked;
      }
      const double transverse_momentum = before_source[MX3]*LIP_RHO_SI*LIP_VEL_SI;
      const double before_drop_mass = m, before_drop_energy = E;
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
          double KE = (pr*pr+pz*pz+transverse_momentum*transverse_momentum)/(2.0*m);
          double ei = E - KE;                                             /* internal energy per volume now */
          double lo = 0.0, hi = dmd;
          double Yd = (mY + hi) / (m + hi);
          if (ei + hi * einj < (m + hi) * lip_eos_e(&lip_eos, m + hi, g_inputParam[DROP_TB], Yd)) {
            for (int it = 0; it < 50; it++) {
              double mid = 0.5 * (lo + hi), Ym = (mY + mid) / (m + mid);
              if (ei + mid * einj >= (m + mid) * lip_eos_e(&lip_eos, m + mid, g_inputParam[DROP_TB], Ym)) lo = mid; else hi = mid;
            }
            drop_limited_next[0] += (dmd - lo) * dV;
            dmd = lo;
          }
        }
        m += dmd; mY += dmd; E += dmd * einj;
        budget_next[6] += dmd * dV; budget_next[7] += dmd * einj * dV;
        transfers[LIP_SOURCE_DROP][LIP_FLOOR_RHO] += dmd*dV;
        transfers[LIP_SOURCE_DROP][LIP_FLOOR_CU] += dmd*dV;
        transfers[LIP_SOURCE_DROP][LIP_FLOOR_ENERGY] += dmd*einj*dV;
      }
      if (par_any && row_head[j] >= 0 && Y > 0.5 && qfm_c[j][i] > 0.0) {
        /* v1r: each parcel in this row evaporates C_p * rho*Y * q(a_p) kg/m^3; the sum is energy-limited (T_boil) and the
           withheld mass stays on the droplets (airborne), not condensed */
        double dmd = 0.0;
        for (int p = row_head[j]; p >= 0; p = par_next[p]) dmd += par_C[p] * rho * Y * lip_drop_q(qfm_c[j][i], K_c[j][i], par_a[p]);
        if (dmd > 0.0) {
          double einj = drop_einj();
          double ok = drop_energy_limit(m, mY, E - (pr*pr+pz*pz+transverse_momentum*transverse_momentum)/(2.0*m), dmd, einj);
          double sc = ok / dmd;
          for (int p = row_head[j]; p >= 0; p = par_next[p])
            par_ev[p] += sc * par_C[p] * rho * Y * lip_drop_q(qfm_c[j][i], K_c[j][i], par_a[p]) * dV;
          m += ok; mY += ok; E += ok * einj;
          budget_next[6] += ok * dV; budget_next[7] += ok * einj * dV;
          transfers[LIP_SOURCE_DROP][LIP_FLOOR_RHO] += ok*dV;
          transfers[LIP_SOURCE_DROP][LIP_FLOOR_CU] += ok*dV;
          transfers[LIP_SOURCE_DROP][LIP_FLOOR_ENERGY] += ok*einj*dV;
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
      const double drop_mass = m-before_drop_mass, drop_energy = E-before_drop_energy;
      double electron_energy = 0.0;
      double rhoe_new = E - (pr*pr+pz*pz+transverse_momentum*transverse_momentum)/(2.0*m);
      double Y_new = mY/m;
      source_failure = lip_source_candidate(before_source,m,mY,pr,pz,E,source_u,primitive,&T_new);
      memcpy(failure_u,source_u,sizeof failure_u);
      if (trace.detailed &&
          lip_source_audit_row(1,i,j,dt_SI,before_source,source_u,T,audit_Ts,
                               audit_wall,dE_rad,ql*dt_SI,audit_cond,audit_effusive,audit_pr,audit_pz))
        source_failure = "source audit write failed";
      if (source_failure) goto source_checked;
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
          neN_new = lip_ne_step(ne_s, m * Y_new / mCu_bd, electron_temperature_next[j][i], dt_SI, g_inputParam[LOTZ_A]);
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
        }
        source_u[TRC+1] = (Ex_old+dEx)*mCu_bd/(chiJ_bd*LIP_RHO_SI);
        memcpy(failure_u,source_u,sizeof failure_u);
        source_failure = lip_g_source_status(source_u,primitive,&T_new);
        if (trace.detailed &&
            lip_source_audit_row(2,i,j,dt_SI,before_source,source_u,T,audit_Ts,
                                 audit_wall,dE_rad,ql*dt_SI,audit_cond,audit_effusive,audit_pr,audit_pz))
          source_failure = "source audit write failed";
        if (source_failure) goto source_checked;
        electron_next[0] += dEx*dV;
        electron_energy = dEx;
        transfers[LIP_SOURCE_ELECTRON][LIP_FLOOR_ENERGY] -= dEx*dV;
      }
#endif
      if (trace.detailed && lip_source_cell_row(&trace,before_source,source_u,dV,packet_m,packet_E,packet_pz,
                                               drop_mass,drop_energy,electron_energy)) {
        source_failure = "source cell audit write failed";
        goto source_checked;
      }
      memcpy(pending[(size_t)j*NX1_TOT+i],primitive,sizeof primitive);
      observed[LIP_FLOOR_RHO] += (source_u[RHO]-before_source[RHO])*LIP_RHO_SI*dV;
      observed[LIP_FLOOR_CU] += (source_u[TRC]-before_source[TRC])*LIP_RHO_SI*dV;
      observed[LIP_FLOOR_PR] += (source_u[MX1]-before_source[MX1])*LIP_RHO_SI*LIP_VEL_SI*dV;
      observed[LIP_FLOOR_PZ] += (source_u[MX2]-before_source[MX2])*LIP_RHO_SI*LIP_VEL_SI*dV;
      observed[LIP_FLOOR_ENERGY] += (source_u[ENG]-before_source[ENG])*LIP_PRS_SI*dV;
      temperature_next[j][i] = T_new;
    }
    if (rp_cm > 0.0) {
      source_failure = "replay straddle has no open receiver";
      failure_i = i; failure_j = JBEG;
      goto source_checked;
    }
  }
source_checked:
  {
    int failed = source_failure != NULL;
#ifdef PARALLEL
    MPI_Allreduce(MPI_IN_PLACE,&failed,1,MPI_INT,MPI_MAX,MPI_COMM_WORLD);
#endif
    if (failed) {
      if (source_failure) {
        lip_g_audit("terminal","G-6C",source_failure,failure_i,failure_j,KBEG,failure_u);
        printLog("! G-6C source transaction rejected: rank=%d cell=(%d,%d) %s\n",
                 prank,failure_i,failure_j,source_failure);
      }
      lip_g_summary();
      QUIT_PLUTO(1);
    }
  }
  FreeArray1D(dz); FreeArray1D(al); FreeArray1D(q);
  if (par_any) {
#ifdef PARALLEL
    { static double tmp[LIP_NPAR]; memcpy(tmp, par_ev, parcel_count_next * sizeof(double));
      MPI_Allreduce(tmp, par_ev, parcel_count_next, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD); }
#endif
    for (int p = 0; p < parcel_count_next; p++) {
      double e = par_ev[p] < parcel_mass_next[p] ? par_ev[p] : parcel_mass_next[p];
      parcel_mass_next[p] -= e; parcel_budget_next[1] += e;
    }
  }
  {
    int io_failed = lip_floor_ledger(dt_SI,transfers,observed,&source_counts);
    if (audit_source && source_cell_audit) io_failed |= fflush(source_cell_audit) || ferror(source_cell_audit);
    if (rp_mode == 1) io_failed |= replay_write(grid);
    if (rp_mode >= 1) {
      /* Writer records advance once per successful call, including zero packets. */
      if (rp_mode == 1) {
        staged_cursor.record++;
        staged_cursor.point = lip_replay_step.right;
      }
      io_failed |= replay_audit_pending(grid,staged_cursor);
    }
    IDOM_LOOP(i) {
      if (straddle_destination[i] >= 0)
        io_failed |= replay_straddle(grid,i,straddle_destination[i]);
    }
#ifdef PARALLEL
    MPI_Allreduce(MPI_IN_PLACE,&io_failed,1,MPI_INT,MPI_MAX,MPI_COMM_WORLD);
#endif
    if (io_failed) {
      fprintf(stderr,"G-6C source ledger/replay output failed at step %ld rank %d\n",g_stepNumber,prank);
      QUIT_PLUTO(1);
    }
  }
  rp_cur = staged_cursor.record;
  memcpy(B,budget_next,sizeof B);
  memcpy(B_bp,backpressure_next,sizeof B_bp);
  memcpy(B_mom,injected_momentum_next,sizeof B_mom);
  memcpy(B_cd,condensation_next,sizeof B_cd);
  memcpy(B_pe,pe_next,sizeof B_pe);
  memcpy(B_dr,drop_limited_next,sizeof B_dr);
  memcpy(B_bd,electron_next,sizeof B_bd);
  memcpy(B_par,parcel_budget_next,sizeof B_par);
  drop_done = drop_done_next;
  np_par = parcel_count_next;
  memcpy(par_tL,parcel_launch_next,sizeof par_tL);
  memcpy(par_m0,parcel_original_next,sizeof par_m0);
  memcpy(par_m,parcel_mass_next,sizeof par_m);
  memcpy(lip_replay_redir,redirect_budget_next,sizeof lip_replay_redir);
  lip_replay_covered = covered_next;
  IDOM_LOOP(i) {
    JDOM_LOOP(j) {
      if (lip_solid_ij(grid,i,j)) continue;
      for (int nv=0;nv<NVAR;nv++) d->Vc[nv][k][j][i] = pending[(size_t)j*NX1_TOT+i][nv];
    }
  }
  if (rp_mode == 2) memcpy(rp_redir_n,redirect_count_next,NX1_TOT*sizeof *rp_redir_n);
#define LIP_SWAP(type, live, pending) do { type prior = live; live = pending; pending = prior; } while (0)
  LIP_SWAP(double **,q_las,laser_next);
  LIP_SWAP(double **,q_rad,radiation_next);
  LIP_SWAP(double **,T_cell,temperature_next);
  LIP_SWAP(double **,I_cell,intensity_next);
  LIP_SWAP(double **,Te_cell,electron_temperature_next);
  LIP_SWAP(double *,trans,transmission_next);
  LIP_SWAP(double *,pw_cell,wall_pressure_next);
#undef LIP_SWAP
  /* PLUTO computes dt_next = cfl / invDt_hyp (code time units); fold the source constraint in */
  if (g_stepNumber % 1000 == 0)
    printLog("! lip vmax: step %ld [i,j=%d,%d] |v|=%.3e m/s vr=%.3e vz=%.3e rho=%.3e T=%.3e\n",
             g_stepNumber, vmax_i, vmax_j, vmax, vmax_vr, vmax_vz, vmax_rho, vmax_T);
  if (g_stepNumber % 1000 == 0 && inv_src * LIP_TIME_SI / RuntimeGet()->cfl > Dts->invDt_hyp)
    printLog("! lip dt-limit: step %ld kind %d (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=%d,%d] rho=%.3e T=%.3e rhoe=%.3e q=%.3e dt_src=%.3e s\n",
             g_stepNumber, lim_kind, lim_i, lim_j, lim_rho, lim_T, lim_rhoe, lim_q, 1.0 / inv_src);
#if EOS == PVTE_LAW && THERMAL_CONDUCTION == RK_LEGENDRE
  lip_rate_audit_source(inv_src * LIP_TIME_SI);
#endif
  Dts->invDt_hyp = MAX(Dts->invDt_hyp, inv_src * LIP_TIME_SI / RuntimeGet()->cfl);
  if (rp_mode >= 1) rp_boundary = lip_replay_step.right;
  lip_apply_walls(d, grid);   /* v1x crater/crown (no-op unless CROWN_ON) */
  if (audit_source && source_cell_audit &&
      lip_source_cell_row(NULL,NULL,NULL,0.0,0.0,0.0,0.0,0.0,0.0,0.0))
    replay_io_fail("write source cell commit marker","source_cell_audit",EIO);
  if (rp_driver_mode) {
    if (fprintf(rp_audit,"source_commit,%ld\n",g_stepNumber) < 0 ||
        fflush(rp_audit) || ferror(rp_audit))
      replay_io_fail("write source replay commit","replay_receipts",EIO);
    rp_source_committed = 1;
  }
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
