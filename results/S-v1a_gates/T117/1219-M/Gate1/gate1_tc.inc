extern int lip_wall_face(int,int,Grid *);
for(int f=beg-1;f<=end;f++) {
  if (lip_wall_face(g_dir,f,grid) && (sweep.tc_flux[f][TRC]!=0. || sweep.tc_flux[f][ENG]!=0.))
    gate_solid_tc_nonzero++;
}
for(int side=0;side<2;side++) {
  if (side ? grid->end[g_dir]!=grid->gend[g_dir] : grid->beg[g_dir]!=grid->gbeg[g_dir]) continue;
  const int f=side?end:beg-1;
  const double area=g_dir==IDIR?grid->A[IDIR][k][j][f]:grid->A[JDIR][k][f][i];
  gate_add(gate_tc_rhs,(side?1.L:-1.L)*area*sweep.tc_flux[f][TRC]);
  gate_add(gate_tc_rhs+1,(side?1.L:-1.L)*area*sweep.tc_flux[f][ENG]);
}
