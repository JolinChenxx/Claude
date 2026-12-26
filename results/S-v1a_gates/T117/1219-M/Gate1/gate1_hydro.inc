const int gate_vars[5]={RHO,TRC,MX1,MX2,ENG};
const int gate_normal=g_dir==IDIR?2:3;
const int gate_k=g_k;
for(int gate_side=0;gate_side<2;gate_side++) {
  const int cell=gate_side?nend:nbeg;
  const int f=gate_side?nend:nbeg-1;
  const int p=g_dir==IDIR?g_j:cell;
  const int r=g_dir==IDIR?cell:g_i;
  const int physical=gate_side?grid->end[g_dir]==grid->gend[g_dir]:grid->beg[g_dir]==grid->gbeg[g_dir];
  if (!physical || (sweep.flag[cell]&FLAG_INTERNAL_BOUNDARY)) continue;
  const double area=g_dir==IDIR?grid->A[IDIR][gate_k][p][f]:grid->A[JDIR][gate_k][f][r];
  for(int n=0;n<5;n++) {
    const double flux=sweep.flux[f][gate_vars[n]]+(n==gate_normal?sweep.press[f]:0.);
    gate_add(gate_hydro+n,(gate_side?-.5L:.5L)*dt*area*flux);
  }
}
if (g_dir==IDIR) {
  for(int c=nbeg;c<=nend;c++) {
    if (sweep.flag[c]&FLAG_INTERNAL_BOUNDARY) continue;
    const double mean_area=grid->dV[gate_k][g_j][c]/grid->dx[IDIR][c];
    const double am=grid->A[IDIR][gate_k][g_j][c-1], ap=grid->A[IDIR][gate_k][g_j][c];
    gate_add(gate_hydro+2,.5L*dt*((ap-mean_area)*sweep.press[c]+(mean_area-am)*sweep.press[c-1]));
  }
}
