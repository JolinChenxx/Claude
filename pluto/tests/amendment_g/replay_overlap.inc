int replay_overlap_fixture(Grid *grid)
{
  const char *mode = getenv("LIP_REPLAY");
  const char *clock = getenv("T116_REPLAY_CLOCK");
  if (!mode || !clock) return 1;
  const int second_clock = strcmp(clock,"second") == 0;
  const double start = second_clock ? 1e-7 : 5e-8;
  const double width = second_clock ? 1e-13 : 1e-12;
  const double middle = start+width, end = middle+width;
  replay_init(grid,0);
  if (rp_mode == 1) {
    if (replay_write(grid,start)) return 1;
    rp_tau += start;
    for (int n=0;n<2;n++) {
      rp_m[IBEG] = (n+1)*1.234567890123456e-18;
      rp_E[IBEG] = (n+1)*9.876543210987654e-11;
      rp_pz[IBEG] = (n ? 1.0 : -1.0)*3.456789012345678e-15;
      if (replay_write(grid,width)) return 1;
      rp_tau += width;
    }
    return rp_tau != end;
  }
  const int shifted = getenv("T116_REPLAY_SHIFT") != NULL;
  const double aligned[] = {start,middle,end};
  const double shift[] = {0.5*start,start+0.25*(middle-start),middle+0.75*(end-middle),end};
  const double *edges = shifted ? shift : aligned;
  long cursor = 0;
  for (int n=0;n<(shifted ? 4 : 3);n++) {
    const double dt = edges[n]-rp_tau;
    const char *reason = replay_fetch(grid,dt,&cursor);
    if (reason) {
      print("coverage error %s\n",reason);
      return 1;
    }
    if (replay_straddle(grid,IBEG,JBEG+1,dt,cursor)) return 1;
    print("overlap,%d,%.17g,%.17g,%.17g,%.17g,%.17g\n",
          n,rp_tau,rp_tau+dt,rp_m[IBEG],rp_E[IBEG],rp_pz[IBEG]);
    rp_tau += dt;
    if (rp_tau != edges[n]) return 1;
    g_stepNumber++;
  }
  return 0;
}
