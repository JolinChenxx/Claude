#include "lip_g.h"
#include <float.h>

extern int fixed_stages;
extern int fixture_trial(const Data *, double, timeStep *, Grid *);

int fixture_mode;
static int stage_failed, transported;
static double baseline[2];

double fixture_rhs(const Data *data, Data_Arr rhs, RBox *box, Grid *grid)
{
  if (fixture_mode == 2)
    return ParabolicRHS(data, rhs, box, NULL, RK_LEGENDRE, 1.0, grid);
  int i,j,k,n;
  BOX_LOOP(box,k,j,i) NVAR_LOOP(n) rhs[k][j][i][n] = 0.0;
  return 1.0;
}

static void totals(Data_Arr state, Grid *grid, double *out)
{
  int i,j,k;
  long double cu = 0.0L, energy = 0.0L;
  DOM_LOOP(k,j,i) {
    const double volume = grid->dV[k][j][i];
    cu += (long double)state[k][j][i][TRC]*volume;
    energy += (long double)state[k][j][i][ENG]*volume;
  }
  out[0] = cu;
  out[1] = energy;
#ifdef PARALLEL
  MPI_Allreduce(MPI_IN_PLACE,out,2,MPI_DOUBLE,MPI_SUM,MPI_COMM_WORLD);
#endif
}

void fixture_stage(const Data *data, Data_Arr state, Grid *grid)
{
  int i,j,k;
  if (fixture_mode == 1) {
    DOM_LOOP(k,j,i) stage_failed |= memcmp(data->Uc[k][j][i], state[k][j][i], NVAR*sizeof(double)) != 0;
  } else if (fixture_mode == 2) {
    double now[2];
    totals(state, grid, now);
    const double cu = fabs(now[0]-baseline[0])/fabs(baseline[0]);
    const double energy = fabs(now[1]-baseline[1])/fabs(baseline[1]);
    DOM_LOOP(k,j,i) transported |= state[k][j][i][TRC] != data->Uc[k][j][i][TRC];
    print("T115 transport stage=%d Cu_residual=%.17g energy_residual=%.17g\n",g_intStage,cu,energy);
    stage_failed |= cu > 32*DBL_EPSILON || energy > 32*DBL_EPSILON;
  }
}

static int reset(Data *data, Grid *grid, double rho, double cu, int transport)
{
  int i,j,k,n;
  DOM_LOOP(k,j,i) {
    const double wave = cos(CONST_PI*grid->x[JDIR][j]);
    double primitive[NVAR] = {0.0};
    double *state = data->Uc[k][j][i];
    primitive[RHO] = rho;
    primitive[TRC] = transport ? 1.0 - 0.5e-10*(1.0 + wave) : cu/rho;
    NVAR_LOOP(n) state[n] = 0.0;
    state[RHO] = rho;
    state[TRC] = transport ? rho*primitive[TRC] : cu;
    state[ENG] = InternalEnergy(primitive, transport ? 2000.0 + 100.0*wave : 2000.0);
    double *up[] = {state}, *vp[] = {primitive};
    data->flag[k][j][i] = 0;
    if (ConsToPrim(up,vp,0,0,&data->flag[k][j][i])) return 1;
    NVAR_LOOP(n) data->Vc[n][k][j][i] = primitive[n];
  }
  return 0;
}

int fixture(Data *data, timeStep *dts, Grid *grid)
{
  if (getenv("T113_FIXTURE")) {
    extern int smooth_fixture(Data *,timeStep *,Grid *);
    return smooth_fixture(data,dts,grid);
  }
  const double density = 8.71891233509181;
  const double upper = density*(1.0 + 1e-12);
  const double bounds[] = {upper, nextafter(upper, -INFINITY), -1e-12*density};
  if (bounds[1] != 8.7189123351005282) return 1;
  fixture_mode = 1;
  for (int bound = 0; bound < 3; bound++) {
    for (fixed_stages = 2; fixed_stages <= 33; fixed_stages++) {
      g_time = 0.0;
      if (reset(data,grid,density,bounds[bound],0) ||
          fixture_trial(data,1e-5,dts,grid)) return 1;
    }
    print("T115 zero RHS Cu=%.17g stages=2..33 bitwise=%d\n",bounds[bound],!stage_failed);
  }
  fixture_mode = 2;
  fixed_stages = 6;
  g_time = 0.0;
  if (reset(data,grid,1.0,0.0,1)) return 1;
  totals(data->Uc,grid,baseline);
  if (fixture_trial(data,1e-5,dts,grid)) return 1;
#ifdef PARALLEL
  MPI_Allreduce(MPI_IN_PLACE,&transported,1,MPI_INT,MPI_MAX,MPI_COMM_WORLD);
#endif
  print("T115 transport nonzero=%d stage_gate=%d\n",transported,!stage_failed);
  return stage_failed || !transported;
}
