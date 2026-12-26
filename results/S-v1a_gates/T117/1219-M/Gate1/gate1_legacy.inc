/* Compare the actual legacy masks directly around the existing latch update. */
static int gate_legacy_before(Data *d, Grid *grid)
{
  if (lip_wall_table_on()) return 0;
  int i,j,k, changes=0;
  DOM_LOOP(k,j,i) {
    const int old=lip_solid_ij(grid,i,j);
    const double r=grid->x[IDIR][i], z=grid->x[JDIR][j];
    const int next=solid_w(r,grid->dx[IDIR][i],z,g_time);
    if (old==next) continue;
    double prim[NVAR], cons[NVAR], *v=prim, *u=cons;
    for(int n=0;n<NVAR;n++) v[n]=d->Vc[n][k][j][i];
    PrimToCons(&v,&u,0,0);
    const double V=grid->dV[k][j][i];
    printLog("T117_LEGACY %ld %.17g %.17g %.17g %.17g %d %d %.17g %.17g %.17g %.17g %.17g %.17g\n",
             (long)g_stepNumber,g_time,lip_control_wall_time(),r,z,old,next,V,
             u[RHO]*V,u[TRC]*V,u[MX1]*V,u[MX2]*V,u[ENG]*V);
    changes++;
  }
  if (changes) gate_snapshot("legacy_before",d,grid);
  return changes;
}
