GateSum gate_hydro[5], gate_tc_rhs[2], gate_tc_accepted[2];
unsigned long gate_solid_tc_nonzero;
static FILE *gate_file;

void gate_snapshot(const char *label, const Data *d, Grid *grid)
{
  extern int lip_solid_ij(Grid *, int, int);
  extern double lip_wall_ledger[5];
  const int ids[5]={RHO,TRC,MX1,MX2,ENG};
  GateSum q[5]={{0}};
  int i,j,k,n;
  DOM_LOOP(k,j,i) {
    if (lip_solid_ij(grid,i,j)) continue;
    double prim[NVAR], cons[NVAR], *v=prim, *u=cons;
    NVAR_LOOP(n) prim[n]=d->Vc[n][k][j][i];
    PrimToCons(&v,&u,0,0);
    for(n=0;n<5;n++) gate_add(q+n,(long double)u[ids[n]]*grid->dV[k][j][i]);
  }
  if (!gate_file) {
    char path[80];
    snprintf(path,sizeof path,"gate1_%d.csv",prank);
    gate_file=fopen(path,"w");
    if (!gate_file) QUIT_PLUTO(1);
    fprintf(gate_file,"step,t_ns,dt_ns,label,mass,cu,pr,pz,energy,Hmass,Hcu,Hpr,Hpz,HE,TCcu,TCE,wallIr,wallIz,wallW,bad_solid_tc\n");
  }
  fprintf(gate_file,"%ld,%.17g,%.17g,%s",(long)g_stepNumber,g_time,g_dt,label);
  for(n=0;n<5;n++) fprintf(gate_file,",%.17g",(double)q[n].sum);
  for(n=0;n<5;n++) fprintf(gate_file,",%.17g",(double)gate_hydro[n].sum);
  for(n=0;n<2;n++) fprintf(gate_file,",%.17g",(double)gate_tc_accepted[n].sum);
  for(n=0;n<3;n++) fprintf(gate_file,",%.17g",lip_wall_ledger[n]);
  fprintf(gate_file,",%lu\n",gate_solid_tc_nonzero);
  if (fflush(gate_file) || ferror(gate_file)) QUIT_PLUTO(1);
}
