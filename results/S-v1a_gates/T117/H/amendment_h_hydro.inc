/* Sum the same discrete pressure operator before its cylindrical face
 * divergence and geometry terms are combined. This preserves exact zero
 * for a constant pressure without dropping any physical boundary flux. */
const int gate_vars[5]={RHO,TRC,MX1,MX2,ENG};
const int gate_normal=g_dir==IDIR?2:3;
const int gate_k=g_k;
for(int c=nbeg;c<=nend;c++) {
  if (sweep.flag[c]&FLAG_INTERNAL_BOUNDARY) continue;
  const int i=g_dir==IDIR?c:g_i, j=g_dir==JDIR?c:g_j;
  const long double coefficient=.5L*dt*grid->dV[gate_k][j][i]/grid->dx[g_dir][c];
  gate_add(gate_hydro+gate_normal,-coefficient*(sweep.press[c]-sweep.press[c-1]));
  for(int side=0;side<2;side++) {
    const int near=side?c+1:c-1;
    const int face=side?c:c-1;
    const int physical=side?(c==nend && grid->end[g_dir]==grid->gend[g_dir]):
                             (c==nbeg && grid->beg[g_dir]==grid->gbeg[g_dir]);
    const int wall=(sweep.flag[near]&FLAG_INTERNAL_BOUNDARY)!=0;
    if (!(physical||wall)) continue;
    const double area=g_dir==IDIR?grid->A[IDIR][gate_k][j][face]:grid->A[JDIR][gate_k][face][i];
    for(int n=0;n<5;n++)
      gate_add(gate_hydro+n,(side?-.5L:.5L)*dt*area*sweep.flux[face][gate_vars[n]]);
  }
}
