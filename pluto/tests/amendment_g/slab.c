#include "lip_glue.h"

extern void RKL(const Data *, double, timeStep *, Grid *);

static void slab_initialise(Data *d, Grid *grid)
{
  int i,j,k;
  DOM_LOOP(k,j,i) {
    const int hot=grid->x[JDIR][j]>=0.5;
    double v[NVAR]={0};
    v[RHO]=hot ? 10. : 0.001;
    v[TRC]=0.25;
    v[PRS]=Pressure(v,hot ? 30000. : 300.);
    for (int n=0;n<NVAR;n++) d->Vc[n][k][j][i]=v[n];
    d->flag[k][j][i]=0;
  }
}

static void slab_advance(Data *d, timeStep *dts, Grid *grid, double dt, int steps)
{
  slab_initialise(d,grid);
  for(int n=0;n<steps;n++) {
    g_stepNumber=n;
    g_time=n*dt;
    g_dt=dt;
    RKL(d,dt,dts,grid);
  }
}

int lip_g_slab(Data *d, timeStep *dts, Grid *grid)
{
  int i,j,k;
  const double dt=1.e-5;
  static double ***reference;
  reference=ARRAY_3D(NX3_TOT,NX2_TOT,NX1_TOT,double);
  double error[2]={0.,0.}, min_pressure=INFINITY, min_density=INFINITY;
  slab_advance(d,dts,grid,dt/16.,16);
  DOM_LOOP(k,j,i) reference[k][j][i]=d->Uc[k][j][i][ENG];
  for(int level=0;level<2;level++) {
    const int steps=1<<level;
    slab_advance(d,dts,grid,dt/steps,steps);
    DOM_LOOP(k,j,i) {
      const double delta=fabs(d->Uc[k][j][i][ENG]-reference[k][j][i]);
      error[level]=MAX(error[level],delta);
      min_pressure=MIN(min_pressure,d->Vc[PRS][k][j][i]);
      min_density=MIN(min_density,d->Vc[RHO][k][j][i]);
    }
  }
#ifdef PARALLEL
  MPI_Allreduce(MPI_IN_PLACE,error,2,MPI_DOUBLE,MPI_MAX,MPI_COMM_WORLD);
  MPI_Allreduce(MPI_IN_PLACE,&min_pressure,1,MPI_DOUBLE,MPI_MIN,MPI_COMM_WORLD);
  MPI_Allreduce(MPI_IN_PLACE,&min_density,1,MPI_DOUBLE,MPI_MIN,MPI_COMM_WORLD);
#endif
  printLog("T110 slab dt=%.17g dt_error=%.17g half_error=%.17g ratio=%.17g minimum_rho=%.17g minimum_p=%.17g\n",
           dt,error[0],error[1],error[0]/error[1],min_density,min_pressure);
  return !(min_density>0. && min_pressure>0. && error[0]>0. && error[1]>0. && error[0]/error[1]>=3.5);
}
