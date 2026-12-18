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
