#include "lip_g.h"

#if EOS == PVTE_LAW
#include <float.h>
#include "lip_glue.h"

int lip_g_parabolic;
unsigned long lip_g_cap_hits, lip_g_vl_underflow;
unsigned long lip_g_retries, lip_g_depth, lip_g_plm[3];
double *lip_g_kface, *lip_g_cuface;
static unsigned long rejected, edge, below;
static unsigned long *rejected_stage[2];
static size_t stage_slots[2];
static FILE *audit;
static long *plm_last[3];

void lip_g_audit(const char *action, const char *op, const char *reason,
                 int i, int j, int k, const double *state)
{
  if (!audit) {
    char name[64];
    snprintf(name, sizeof name, "g_audit_%d.csv", prank);
    audit = fopen(name, "a");
    if (!audit) QUIT_PLUTO(1);
    setvbuf(audit, NULL, _IOLBF, 0);
  }
  fprintf(audit, "%ld,%.17g,%d,%d,%d,%d,%d,%s,%s,%s",
          g_stepNumber, g_time, g_intStage, g_dir, i, j, k, op, action, reason);
  if (state) for (int n = 0; n < NVAR; n++) fprintf(audit, ",%.17g", state[n]);
  fputc('\n', audit);
  fflush(audit);
}

void lip_g_plm_event(int i, int j, int k, const char *reason)
{
  lip_g_audit("flatten", "PLM", reason, i, j, k, NULL);
  if (i < IBEG || i > IEND || j < JBEG || j > JEND || k < KBEG || k > KEND) return;
  if (!plm_last[g_dir]) {
    size_t size = (size_t)NX1_TOT * NX2_TOT * NX3_TOT;
    plm_last[g_dir] = malloc(size * sizeof(long));
    if (!plm_last[g_dir]) QUIT_PLUTO(1);
    for (size_t q = 0; q < size; q++) plm_last[g_dir][q] = -1;
  }
  long *last = &plm_last[g_dir][((size_t)k * NX2_TOT + j) * NX1_TOT + i];
  if (*last != g_stepNumber) {
    *last = g_stepNumber;
    lip_g_plm[g_dir]++;
  }
}

static void reject(int i, const double *u, const char *reason)
{
  const int op = lip_g_parabolic != 0;
  const int stage = MAX(0,g_intStage);
  if ((size_t)stage >= stage_slots[op]) {
    const size_t old = stage_slots[op], size = (size_t)stage + 1;
    unsigned long *counts = realloc(rejected_stage[op], size*sizeof(*counts));
    if (!counts) QUIT_PLUTO(1);
    memset(counts + old, 0, (size - old)*sizeof(*counts));
    rejected_stage[op] = counts;
    stage_slots[op] = size;
  }
  rejected_stage[op][stage]++;
  lip_g_audit("reject", op ? "RKL" : "hydro/remap", reason,
              g_dir == IDIR ? i : g_i, g_dir == JDIR ? i : g_j,
              g_dir == KDIR ? i : g_k, u);
  if (++rejected <= 20) {
    printLog("! Amendment G-1 reject operator=%s rank=%d step=%ld stage=%d reason=%s raw U:",
             op ? "RKL" : "hydro/remap", prank, g_stepNumber, g_intStage, reason);
    for (int n = 0; n < NVAR; n++) printLog(" %.17g", u[n]);
    Where(i, NULL);
  }
}

/* Counters of a parabolic attempt that is rolled back are not counters of the run. */
static unsigned long tried[5], attempts;
void lip_g_attempt(int phase)
{
  static unsigned long old[5], *stages;
  static size_t slots;
  unsigned long *now[5] = {&rejected, &edge, &below, &lip_g_retries, &lip_g_depth};
  if (phase == 0) {
    for (int n = 0; n < 5; n++) old[n] = *now[n];
    slots = stage_slots[1];
    stages = realloc(stages, (slots + 1)*sizeof *stages);
    if (!stages) QUIT_PLUTO(1);
    if (slots) memcpy(stages, rejected_stage[1], slots*sizeof *stages);
    return;
  }
  attempts++;
  for (int n = 0; n < 5; n++) { tried[n] = n == 4 ? MAX(tried[n], *now[n]) : tried[n] + *now[n] - old[n]; *now[n] = old[n]; }
  for (size_t n = 0; n < stage_slots[1]; n++) rejected_stage[1][n] = n < slots ? stages[n] : 0;
}

void lip_g_summary(void)
{
  printLog("> Amendment G rank=%d step=%ld rejected=%lu table_edge=%lu below=%lu retries=%lu depth=%lu plm=%lu/%lu/%lu",
           prank,g_stepNumber,rejected,edge,below,lip_g_retries,lip_g_depth,
           lip_g_plm[0],lip_g_plm[1],lip_g_plm[2]);
  for (int op=0;op<2;op++)
    for (size_t j=0;j<stage_slots[op];j++)
      if (rejected_stage[op][j]) printLog(" %s[%lu]=%lu",op?"RKL":"hydro/remap",(unsigned long)j,rejected_stage[op][j]);
  printLog(" cap_hits=%lu vl_underflow_candidates=%lu\n", lip_g_cap_hits, lip_g_vl_underflow);
  if (attempts) printLog("> implicit attempts rolled back=%lu rejected=%lu table_edge=%lu below=%lu retries=%lu depth=%lu (not in the line above)\n",
                         attempts, tried[0], tried[1], tried[2], tried[3], tried[4]);
}

int lip_g_hydro_c2p(Data_Arr u, Data_Arr v, uint16_t ***flag, RBox *box, Grid *grid)
{
  int error = ConsToPrim3D(u,v,flag,box,grid);
  if (error) {
    printLog("! Amendment G-1: rejecting hydro stage %d at step %ld\n",g_intStage,g_stepNumber);
    lip_g_summary();
    QUIT_PLUTO(1);
  }
  return error;
}

/* EOS inversion flags the lower endpoint. Distinguish it from a state
 * outside the table by checking the same interpolated endpoint values. */
static int table_temperature(const double *v, double value, int pressure,
                             double energy_tol, double *T, int *at_edge, int *out_below)
{
  lip_init();
  const LipTable *tab=&lip_eos.tab;
  const double rho=v[RHO]*LIP_RHO_SI, y=lip_Y(v);
  const double lo=pow(10.,tab->ax[1][0]), hi=pow(10.,tab->ax[1][tab->n[1]-1]);
  const double rmin=pow(10.,tab->ax[0][0]), rmax=pow(10.,tab->ax[0][tab->n[0]-1]);
  const double eps=32*DBL_EPSILON;
  *out_below=rho<rmin*(1.-eps);
  *at_edge=0;
  if (*out_below || rho>rmax*(1.+eps) || !isfinite(value)) return 0;
  const int status=pressure ? lip_eos_T_from_p(&lip_eos,rho,value,y,T)
                           : lip_eos_T_from_e(&lip_eos,rho,value,y,T);
  if (status==1 || status==2) {
    const double limit=status==1 ? lo : hi;
    const double endpoint=pressure ? lip_eos_p(&lip_eos,rho,limit,y) : lip_eos_e(&lip_eos,rho,limit,y);
    if (fabs(value-endpoint)>MAX(eps*endpoint, energy_tol)) {
      *out_below=status==1;
      return 0;
    }
    *T=limit;
  } else if (status!=0) return 0;
  *at_edge=fabs(rho-rmin)<=eps*rmin || fabs(rho-rmax)<=eps*rmax ||
           fabs(*T-lo)<=eps*lo || fabs(*T-hi)<=eps*hi;
  return isfinite(*T) && *T>=lo*(1.-eps) && *T<=hi*(1.+eps);
}

int lip_g_pressure_temperature(const double *v, double *temperature)
{
  int endpoint, low;
  for (int n=0;n<NVAR;n++) if (!isfinite(v[n])) return 0;
  if (v[RHO]<=0. || v[PRS]<=0.) return 0;
#if NTRACER > 0
  if (v[TRC]<-1.e-12 || v[TRC]>1.+1.e-12) return 0;
#endif
  return table_temperature(v,v[PRS]*LIP_PRS_SI,1,0.,temperature,&endpoint,&low);
}

int lip_g_pressure_state(const double *v)
{
  double temperature;
  return lip_g_pressure_temperature(v,&temperature);
}

static const char *convert(const double *u, double *v, double *temperature, int account, int *quality)
{
  for (int n=0;n<NVAR;n++) if (!isfinite(u[n])) return "nonfinite U";
  const double rho=u[RHO];
  if (rho<=0.) return "nonpositive density";
  if (u[ENG]<=0.) return "nonpositive total energy";
#if NTRACER > 0
  if (u[TRC]<-1.e-12*rho || u[TRC]>rho*(1.+1.e-12)) return "Cu outside conserved bounds";
#endif
  const double invrho=1./rho;
  const double kin=0.5*(u[MX1]*u[MX1]+u[MX2]*u[MX2]+u[MX3]*u[MX3])*invrho;
  const double rhoe=u[ENG]-kin;
  if (!(rhoe>0.) || !isfinite(rhoe)) return "invalid internal energy";
  v[RHO]=rho;
  v[VX1]=u[MX1]*invrho; v[VX2]=u[MX2]*invrho; v[VX3]=u[MX3]*invrho;
#if NSCL > 0
  int nv;
  NSCL_LOOP(nv) v[nv]=u[nv]*invrho;
#endif
  double T;
  int endpoint, low;
  const double to_si = LIP_PRS_SI/(rho*LIP_RHO_SI);
  const double uncertainty = 32*DBL_EPSILON*(fabs(u[ENG])+kin)*to_si;
  if (!table_temperature(v,rhoe*to_si,0,uncertainty,&T,&endpoint,&low)) {
    if (account) below += low;
    if (quality) *quality = low ? -1 : -2;
    return low ? "below EOS range" : "EOS inversion or upper range";
  }
  v[PRS]=Pressure(v,T);
  if (!(v[PRS]>0.) || !isfinite(v[PRS])) return "invalid EOS pressure";
  if (account) edge += endpoint;
  if (quality) *quality = endpoint;
  *temperature = T;
  return NULL;
}

const char *lip_g_source_status(const double *u, double *v, double *temperature)
{
  return convert(u,v,temperature,0,NULL);
}

const char *lip_g_source_quality(const double *u, double *v, double *temperature, int *quality)
{
  *quality = 0;
  return convert(u,v,temperature,0,quality);
}

void lip_g_source_temperature(const double *u, double *temperature, int i, int j, Grid *grid)
{
  double candidate[NVAR];
  const char *reason = convert(u, candidate, temperature, 1,NULL);
  if (!reason) return;
  rejected++;
  lip_g_audit("reject", "source", reason, i, j, KBEG, u);
  printLog("! Amendment G-1 reject operator=source rank=%d step=%ld stage=%d cell=(%d,%d) r=%.17g z=%.17g reason=%s raw U:",
           prank, g_stepNumber, g_intStage, i, j, grid->x[IDIR][i], grid->x[JDIR][j], reason);
  for (int n = 0; n < NVAR; n++) printLog(" %.17g", u[n]);
  printLog("\n");
  lip_g_summary();
  QUIT_PLUTO(1);
}

int lip_g_convert_array(double **u, double **v, int beg, int end, uint16_t *flag)
{
  int ifail=0;
  for (int i=beg;i<=end;i++) {
    /* Convert into scratch space so a rejected cell leaves both U and V intact. */
    double candidate[NVAR];
    double temperature;
    const char *reason=convert(u[i],candidate,&temperature,1,NULL);
    if (reason) {
      flag[i] |= FLAG_CONS2PRIM_FAIL;
      ifail=1;
      reject(i,u[i],reason);
    } else memcpy(v[i],candidate,sizeof candidate);
  }
  return ifail;
}
#endif
