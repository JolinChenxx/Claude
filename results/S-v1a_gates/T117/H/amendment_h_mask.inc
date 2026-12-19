/* Observational evidence only: hash the actual owned committed ring. */
static unsigned long h_wall_repeats;
static void h_mask_record(Grid *grid, int frame)
{
  unsigned long long digest=14695981039346656037ULL;
  unsigned long nonzero_velocity=0;
  for(int j=JBEG;j<=JEND;j++) for(int i=IBEG;i<=IEND;i++) {
    digest=(digest ^ (unsigned char)solid_c[j][i])*1099511628211ULL;
    nonzero_velocity+=(wall_wr[j][i]!=0. || wall_wz[j][i]!=0.);
  }
  printLog("H_MASK %ld %.17g %d %d %d %d %d %016llx %lu %lu\n",
    (long)g_stepNumber,g_time,frame,grid->beg[IDIR]-grid->gbeg[IDIR],
    grid->end[IDIR]-grid->gbeg[IDIR],grid->beg[JDIR]-grid->gbeg[JDIR],
    grid->end[JDIR]-grid->gbeg[JDIR],digest,nonzero_velocity,h_wall_repeats);
  h_wall_repeats=0;
}
