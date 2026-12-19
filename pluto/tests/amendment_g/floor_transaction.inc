static const char *test_mode;
static unsigned test_validations;
static double *test_entry;
static double test_budgets[9];
static double test_clock, test_replay_clock, test_parcel_mass;
static double test_interval;
static long test_cursor, test_step;
static int test_parcels, test_cover;

static double test_fixed(void *context, unsigned accepted, double elapsed)
{
  (void)context;
  const double interval = test_interval;
  if (strcmp(test_mode,"nonprogress") == 0 && accepted == 1) return 0.0;
  if (strcmp(test_mode,"retry") == 0 && accepted == 1) return interval*0.5;
  return fmin(interval*0.25,interval-elapsed);
}

static const char *test_validate(void *context, const LipFloorState *state,
                                 double *temperature, double *internal)
{
  const unsigned call = ++test_validations;
  if (strcmp(test_mode,"exhaust") == 0 && call > 5)
    return "injected repeated stage rejection";
  if (strcmp(test_mode,"retry") == 0 && call == 7)
    return "injected second Euler rejection";
  return lip_floor_pvte_validate(context,state,temperature,internal);
}

static int test_target(int i, int j)
{
  return i == IBEG && j == JBEG;
}

static int test_state_io(Data *data, FILE *file)
{
  size_t pos = 0;
  int i,j,k;
  int unchanged = 1;
  DOM_LOOP(k,j,i) {
    for (int nv=0;nv<NVAR;nv++) {
      const double *value = &data->Vc[nv][k][j][i];
      if (file) {
        if (fwrite(value,sizeof *value,1,file) != 1) QUIT_PLUTO(1);
      } else unchanged &= memcmp(value,&test_entry[pos],sizeof *value) == 0;
      pos++;
    }
  }
  return unchanged;
}

static void test_gross_inventory(Data *data, Grid *grid, double *gross, int entry)
{
  size_t pos = 0;
  int i,j,k;
  DOM_LOOP(k,j,i) {
    double v[NVAR], temperature;
    for (int nv=0;nv<NVAR;nv++,pos++) v[nv] = entry ? test_entry[pos] : data->Vc[nv][k][j][i];
    if (!lip_g_pressure_temperature(v,&temperature)) QUIT_PLUTO(2);
    const double rho = v[RHO]*LIP_RHO_SI;
    const double pr = rho*v[VX1]*LIP_VEL_SI, pz = rho*v[VX2]*LIP_VEL_SI;
    const double pt = rho*v[VX3]*LIP_VEL_SI;
    const double energy = rho*lip_eos_e(&lip_eos,rho,temperature,lip_Y(v)) +
                          (pr*pr+pz*pz+pt*pt)/(2.0*rho);
    const double volume = 2.0*CONST_PI*grid->x[IDIR][i]*grid->dx[IDIR][i]*
                          grid->dx[JDIR][j]*LIP_LEN_SI*LIP_LEN_SI*LIP_LEN_SI;
    const double values[] = {rho,rho*v[TRC],pr,pz,energy};
    for (int n=0;n<LIP_FLOOR_COMPONENTS;n++) gross[n] += fabs(values[n])*volume;
  }
}

static void test_terminal(Data *data, const char *reason)
{
  const int gas = test_state_io(data,NULL);
  const int budget = memcmp(B,test_budgets,sizeof B) == 0;
  const int clocks = g_time == test_clock && g_stepNumber == test_step && rp_tau == test_replay_clock;
  const int replay = rp_cur == test_cursor && rp_redir_n[IBEG] == test_cover;
  const int parcel = np_par == test_parcels && par_m[0] == test_parcel_mass;
  FILE *row = fopen("transaction_terminal.csv","wb");
  if (!row) QUIT_PLUTO(1);
  const int written = fprintf(row,"terminal,%s,%d,%d,%d,%d,%d\n",
                              reason ? reason : "peer",gas,budget,clocks,replay,parcel);
  if (fclose(row) || written < 0 || !gas || !budget || !clocks || !replay || !parcel) QUIT_PLUTO(2);
}

int floor_transaction_fixture(Data *data, timeStep *dts, Grid *grid)
{
  test_mode = getenv("T116_TRANSACTION");
  if (!test_mode) return 1;
  lip_init();
  g_inputParam[CROWN_ON] = 0.0;
  g_inputParam[SRC_ON] = 1.0;
  g_inputParam[DROP_M] = 0.0;
  g_inputParam[DROP_A0] = 0.0;
  g_inputParam[BD_ON] = 0.0;
  g_time = 0.0;
  g_stepNumber = 0;
  rp_mode = 2;
  rp_m = calloc((size_t)NX1_TOT,sizeof *rp_m);
  rp_E = calloc((size_t)NX1_TOT,sizeof *rp_E);
  rp_pz = calloc((size_t)NX1_TOT,sizeof *rp_pz);
  rp_redir_n = calloc((size_t)NX1_TOT,sizeof *rp_redir_n);
  if (!rp_m || !rp_E || !rp_pz || !rp_redir_n) return 1;
  const double dt = 1e-12/LIP_TIME_SI;
  test_interval = dt*LIP_TIME_SI;
  int ring = grid->beg[IDIR];
  double mass = 1e-25, energy = 1e-19, axial = 1e-23;
  RpRec record = {0.0,dt*LIP_TIME_SI,1,&ring,&mass,&energy,&axial};
  if (strcmp(test_mode,"coverage") == 0) record.dt *= 0.5;
  rp_rec = &record;
  rp_nrec = 1;
  rp_redir_n[IBEG] = 1;
  np_par = 1;
  par_m[0] = par_m0[0] = 1e-20;
  B_par[0] = 1e-20;
  if (strcmp(test_mode,"invalid") == 0) data->Vc[PRS][KBEG][JBEG][IBEG] = 1e-30;
  const size_t cells = (size_t)(IEND-IBEG+1)*(JEND-JBEG+1)*(KEND-KBEG+1);
  test_entry = malloc(cells*NVAR*sizeof *test_entry);
  if (!test_entry) return 1;
  size_t pos = 0;
  int i,j,k;
  DOM_LOOP(k,j,i) for (int nv=0;nv<NVAR;nv++) test_entry[pos++] = data->Vc[nv][k][j][i];
  memcpy(test_budgets,B,sizeof B);
  test_clock = g_time; test_step = g_stepNumber;
  test_replay_clock = rp_tau; test_cursor = rp_cur; test_cover = rp_redir_n[IBEG];
  test_parcels = np_par; test_parcel_mass = par_m[0];
  LipSource(data,dt,dts,grid);
  if (strcmp(test_mode,"clean") != 0 && strcmp(test_mode,"retry") != 0) return 1;
  FILE *out = fopen("transaction_committed.bin","wb");
  if (!out) return 1;
  test_state_io(data,out);
#define TEST_WRITE(value) if (fwrite(&(value),sizeof(value),1,out) != 1) QUIT_PLUTO(1)
  TEST_WRITE(B); TEST_WRITE(B_bp); TEST_WRITE(B_mom); TEST_WRITE(B_cd);
  TEST_WRITE(B_pe); TEST_WRITE(B_dr); TEST_WRITE(B_bd); TEST_WRITE(B_par);
  TEST_WRITE(g_time); TEST_WRITE(g_stepNumber); TEST_WRITE(rp_tau); TEST_WRITE(rp_cur);
  TEST_WRITE(np_par); TEST_WRITE(par_m); TEST_WRITE(par_m0); TEST_WRITE(par_tL);
  TEST_WRITE(rp_m[IBEG]); TEST_WRITE(rp_E[IBEG]); TEST_WRITE(rp_pz[IBEG]); TEST_WRITE(rp_redir_n[IBEG]);
#undef TEST_WRITE
  if (fclose(out)) return 1;
  double gross[LIP_FLOOR_COMPONENTS] = {0.0};
  test_gross_inventory(data,grid,gross,1);
  test_gross_inventory(data,grid,gross,0);
  out = fopen("inventory_gross.txt","wb");
  if (!out) return 1;
  for (int n=0;n<LIP_FLOOR_COMPONENTS;n++) fprintf(out,"%.17g\n",gross[n]);
  return fclose(out) != 0;
}
