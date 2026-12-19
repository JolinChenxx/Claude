#include "lip_glue.h"

static int test_state(const char *name, const double *state, int expected)
{
  double u[NVAR], v[NVAR];
  memcpy(u,state,sizeof u);
  memset(v,0,sizeof v);
  double *up[]={u}, *vp[]={v};
  uint16_t flag=0;
  const int rc=ConsToPrim(up,vp,0,0,&flag);
  const int unchanged=memcmp(u,state,sizeof u)==0;
  const int flagged=(flag & FLAG_CONS2PRIM_FAIL)!=0;
  const int ok=(rc==expected) && unchanged && flagged==expected;
  printLog("T110 unit %s %s rc=%d flag=%d U_unchanged=%d\n",name,ok?"PASS":"FAIL",rc,flagged,unchanged);
  return !ok;
}

int lip_g_unit(void)
{
  lip_init();
  const LipTable *tab=&lip_eos.tab;
  double u[NVAR]={0}, v[NVAR]={0};
  int failed=0;
  for (int side=0;side<2;side++) {
    const int ir=side ? tab->n[0]-1 : 0, it=side ? tab->n[1]-1 : 0;
    const double temp=pow(10.,tab->ax[1][it]);
    u[RHO]=v[RHO]=pow(10.,tab->ax[0][ir])/LIP_RHO_SI;
    u[TRC]=0.25*u[RHO];
    v[TRC]=0.25;
    u[ENG]=InternalEnergy(v,temp);
    failed+=test_state(side?"upper endpoint":"lower endpoint",u,0);
    const double internal = u[ENG];
    const double kinetic = 1.e6 * internal;
    u[MX1] = sqrt(2.0 * u[RHO] * kinetic);
    const double actual_kinetic = 0.5 * u[MX1] * u[MX1] / u[RHO];
    u[ENG] = actual_kinetic + internal;
    failed += test_state(side ? "upper high-K endpoint" : "lower high-K endpoint", u, 0);
    const double inward = side ? -1.0 : 1.0;
    u[ENG] = actual_kinetic + internal * (1.0 + inward * 1.e-7);
    failed += test_state(side ? "upper high-K inside" : "lower high-K inside", u, 0);
    u[ENG] = actual_kinetic + internal * (1.0 - inward * 1.e-7);
    failed += test_state(side ? "upper high-K outside" : "lower high-K outside", u, 1);
    u[MX1] = 0.0;
    u[ENG] = internal;
  }
  u[TRC]=u[RHO]*(1.+1.e-9);
  failed+=test_state("Cu above density",u,1);
  u[TRC]=0.25*u[RHO];
  u[ENG]=-1.;
  failed+=test_state("negative total energy",u,1);
  u[ENG]=NAN;
  failed+=test_state("nonfinite energy",u,1);
  return failed!=0;
}
