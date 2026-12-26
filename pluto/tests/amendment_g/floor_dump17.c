#include "lip_floor_pvte.h"

enum { FLOOR_COMPARE_COUNT = 15 };

typedef struct {
  double start, h;
} FloorLeaf;

typedef struct {
  LipFloorPVTE floor;
  FloorLeaf leaves[65536], crossings[65536];
  unsigned leaf_count, crossing_count, refine;
  double interval;
  long double crossing_mass, crossing_total;
} FloorFixture;

static FloorFixture fixture;

static void reset_fixture(const LipFloorPVTE *floor, double interval)
{
  fixture.floor = *floor;
  fixture.interval = interval;
  fixture.leaf_count = fixture.crossing_count = fixture.refine = 0;
  fixture.crossing_mass = fixture.crossing_total = 0.0;
}

static double fixed_step(void *context, unsigned accepted, double elapsed)
{
  const FloorFixture *fixture = context;
  const unsigned leaf_index = accepted/fixture->refine;
  if (leaf_index >= fixture->leaf_count) return 0.0;
  const FloorLeaf *leaf = &fixture->leaves[leaf_index];
  const unsigned end = 1+accepted%fixture->refine;
  const double boundary = end < fixture->refine ? leaf->start + leaf->h*end/fixture->refine :
    leaf_index+1 < fixture->leaf_count ? fixture->leaves[leaf_index+1].start : fixture->interval;
  return boundary-elapsed;
}

static int record_local_pair(void *context, const char *status, double elapsed, double h,
                             const LipFloorRates *start, const LipFloorRates *predictor,
                             const LipFloorRates *endpoint, const LipFloorEuler *first,
                             const LipFloorEuler *second, const LipFloorPair *pair)
{
  FloorFixture *fixture = context;
  if (strcmp(status,"accepted") == 0 && !fixture->refine) {
    if (fixture->leaf_count == 65536) return 1;
    const FloorLeaf leaf = {elapsed,h};
    fixture->leaves[fixture->leaf_count++] = leaf;
    if (pair->positive_stage >= 0) {
      fixture->crossings[fixture->crossing_count++] = leaf;
      fixture->crossing_mass += pair->transfer[LIP_FLOOR_MASS];
      fixture->crossing_total += pair->transfer[LIP_FLOOR_EFFUSION];
    }
  }
  const double root = pair->positive_stage == 0 ? pair->active_fraction : 1.0-pair->active_fraction;
  print("G6C1 pair %s elapsed=%.17g h=%.17g g0=%.17g gA=%.17g g_end=%.17g "
        "T0=%.17g TA=%.17g eligible=%d/%d/%d active=%d lambda=%.17g switch_s=%.17g "
        "raw_mass=%.17g integrated_mass=%.17g raw_total=%.17g integrated_total=%.17g\n",
        status,elapsed,h,start->signed_removal,predictor->signed_removal,
        endpoint ? endpoint->signed_removal : NAN,start->temperature,predictor->temperature,
        start->removal_eligible,predictor->removal_eligible,endpoint ? endpoint->removal_eligible : 0,
        pair->positive_stage,pair->active_fraction,pair->positive_stage < 0 ? NAN : elapsed+h*root,
        0.5*(first->transfer[LIP_FLOOR_MASS]+second->transfer[LIP_FLOOR_MASS]),
        pair->transfer[LIP_FLOOR_MASS],
        0.5*(first->transfer[LIP_FLOOR_EFFUSION]+second->transfer[LIP_FLOOR_EFFUSION]),
        pair->transfer[LIP_FLOOR_EFFUSION]);
  return 0;
}

static int midpoint_delta(LipFloorPVTE *floor, const LipFloorState *state,
                          double laser, double h, LipFloorState *delta, double *transfer)
{
  double temperature, internal;
  if (lip_floor_pvte_validate(floor,state,&temperature,&internal)) return 1;
  LipFloorRates rates = {0};
  if (lip_floor_pvte_rates(floor,state,temperature,internal,&rates)) return 1;
  const double wall = h*rates.wall, removal = h*rates.removal;
  const double velocity_r = state->u[LIP_FLOOR_PR]/state->u[LIP_FLOOR_RHO];
  const double velocity_z = state->u[LIP_FLOOR_PZ]/state->u[LIP_FLOOR_RHO];
  const double impulse_r = removal*velocity_r, impulse_z = removal*velocity_z;
  const double kinetic = (impulse_r*velocity_r+impulse_z*velocity_z)*0.5;
  const double thermal = removal*rates.specific_thermal;
  const double radiation = fmin(h*rates.radiation,fmax(0.0,internal+h*laser+
                                                fmin(0.0,wall)-rates.floor_energy));
  *delta = (LipFloorState){{-removal,-removal,-impulse_r,-impulse_z,h*laser+wall-radiation-thermal-kinetic}};
  const double values[] = {removal,impulse_r,impulse_z,thermal+kinetic,kinetic,thermal,wall,radiation};
  memcpy(transfer,values,sizeof values);
  return 0;
}

static int midpoint_solution(LipFloorPVTE *floor, const LipFloorState *entry,
                             double laser, double interval, unsigned count,
                             double *values, double *absolute, FloorFixture *fixture,
                             double *crossing_mass, double *crossing_total)
{
  LipFloorState state = *entry;
  long double sum[8] = {0}, gross[8] = {0};
  const double h = interval/count;
  double temperature, internal;
  long double cross_mass = 0.0, cross_total = 0.0;
  unsigned crossing = 0;
  for (unsigned step=0;step<count;step++) {
    LipFloorState half, advance, midpoint;
    double transfer[8];
    if (midpoint_delta(floor,&state,laser,0.5*h,&half,transfer)) return 1;
    for (int n=0;n<LIP_FLOOR_COMPONENTS;n++) midpoint.u[n] = state.u[n]+half.u[n];
    if (midpoint_delta(floor,&midpoint,laser,h,&advance,transfer)) return 1;
    for (int n=0;n<LIP_FLOOR_COMPONENTS;n++) state.u[n] += advance.u[n];
    if (lip_floor_pvte_validate(floor,&state,&temperature,&internal)) return 1;
    for (int n=0;n<8;n++) { sum[n] += transfer[n]; gross[n] += fabs(transfer[n]); }
    const double left = step*h, right = (step+1)*h;
    while (crossing < fixture->crossing_count) {
      const FloorLeaf *leaf = &fixture->crossings[crossing];
      if (leaf->start >= right) break;
      const double end = leaf->start+leaf->h;
      const double fraction = fmax(0.0,fmin(end,right)-fmax(leaf->start,left))/h;
      cross_mass += fraction*transfer[0];
      cross_total += fraction*transfer[3];
      if (end > right) break;
      crossing++;
    }
  }
  memcpy(values,state.u,sizeof state.u);
  values[5] = internal; values[6] = temperature;
  for (int n=0;n<7;n++) absolute[n] = fabs(values[n]);
  for (int n=0;n<8;n++) { values[7+n] = sum[n]; absolute[7+n] = gross[n]; }
  *crossing_mass = (double)cross_mass;
  *crossing_total = (double)cross_total;
  return 0;
}

static double compare_solution(const LipFloorResult *result, double temperature, double internal,
                               const double *reference, const double *scales)
{
  const double *t = result->transfer;
  const double values[] = {result->state.u[0],result->state.u[1],result->state.u[2],result->state.u[3],
    result->state.u[4],internal,temperature,t[LIP_FLOOR_MASS],t[LIP_FLOOR_IMPULSE_R],t[LIP_FLOOR_IMPULSE_Z],
    t[LIP_FLOOR_EFFUSION],t[LIP_FLOOR_KINETIC],t[LIP_FLOOR_EFFUSION]-t[LIP_FLOOR_KINETIC],
    t[LIP_FLOOR_WALL],t[LIP_FLOOR_RAD]};
  double max_error = 0.0;
  for (int n=0;n<FLOOR_COMPARE_COUNT;n++) {
    const double error = fabs(values[n]-reference[n])/scales[n];
    print("T116 compare[%d] heun=%.17g reference=%.17g scaled=%.17g\n",n,values[n],reference[n],error);
    max_error = fmax(max_error,error);
  }
  return max_error;
}

static int dump17_reference(FloorFixture *fixture, const LipFloorState *entry, double laser,
                            double interval, const LipFloorResult *result,
                            double temperature, double internal, double entry_temperature,
                            double entry_internal)
{
  double scales[FLOOR_COMPARE_COUNT], reference[FLOOR_COMPARE_COUNT], absolute[FLOOR_COMPARE_COUNT];
  double previous[FLOOR_COMPARE_COUNT] = {0}, previous_changes[FLOOR_COMPARE_COUNT] = {0};
  double crossing_mass = 0.0, crossing_total = 0.0;
  const double density = entry->u[LIP_FLOOR_RHO], energy = entry->u[LIP_FLOOR_ENERGY];
  const double fraction = fmin(1.0,fmax(0.0,entry->u[LIP_FLOOR_CU]/density));
  const double speed = hypot(entry->u[LIP_FLOOR_PR],entry->u[LIP_FLOOR_PZ])/density;
  const double sound = sqrt(lip_eos_cs2(&lip_eos,density,entry_temperature,fraction));
  const double momentum = density*fmax(speed,sound), energy_scale = fabs(energy)+energy-entry_internal;
  const double unit[] = {density,density,momentum,momentum,energy_scale,energy_scale,entry_temperature,
                         density,momentum,momentum,energy_scale,energy_scale,energy_scale,energy_scale,energy_scale};
  int have_previous = 0, have_change = 0, converged = 0;
  for (unsigned count=64;count<=1048576;count*=2) {
    if (midpoint_solution(&fixture->floor,entry,laser,interval,count,reference,absolute,fixture,
                          &crossing_mass,&crossing_total)) {
      have_previous = have_change = 0;
      continue;
    }
    int settled = have_change;
    double max_change = 0.0;
    for (int n=0;n<FLOOR_COMPARE_COUNT;n++) {
      scales[n] = fmax(absolute[n],1e-12*unit[n]);
      const double change = fabs(reference[n]-previous[n])/scales[n];
      if (have_change) settled &= change <= 1e-5 && previous_changes[n] <= 1e-5 &&
                                   (change < previous_changes[n] || (change <= 1e-8 && previous_changes[n] <= 1e-8));
      previous_changes[n] = change;
      max_change = fmax(max_change,change);
      previous[n] = reference[n];
    }
    if (have_previous) print("T116 midpoint N=%u max_fine_change=%.17g\n",count,max_change);
    if (settled) { converged = 1; break; }
    have_change = have_previous;
    have_previous = 1;
  }
  if (!converged) { print("T116 midpoint reference inconclusive\n"); return 1; }
  double max_error = compare_solution(result,temperature,internal,reference,scales);
  print("T116 dump17 maximum_scaled_error=%.17g\n",max_error);
  if (fixture->crossing_count) {
    const double mass = (double)fixture->crossing_mass-crossing_mass;
    const double total = (double)fixture->crossing_total-crossing_total;
    print("G6C1 attribution brackets=%u mass_cross=%.17g mass_other=%.17g total_cross=%.17g total_other=%.17g\n",
          fixture->crossing_count,mass,result->transfer[LIP_FLOOR_MASS]-reference[7]-mass,
          total,result->transfer[LIP_FLOOR_EFFUSION]-reference[10]-total);
  }
  if (max_error > 1e-3) return 1;
  if (!getenv("T116_REFINE")) return 0;
  for (unsigned split=2;split<=8;split*=2) {
    fixture->refine = split;
    const LipFloorProblem problem = {fixture,interval,laser,lip_floor_pvte_validate,lip_floor_pvte_rates,
                                     NULL,record_local_pair,fixed_step};
    LipFloorResult refined;
    const char *reason = lip_floor_integrate(&problem,entry,&refined);
    if (reason) { print("G6C1 refinement split=%u failed: %s\n",split,reason); return 1; }
    if (refined.rejected || refined.accepted != fixture->leaf_count*split ||
        lip_floor_pvte_validate(&fixture->floor,&refined.state,&temperature,&internal)) return 1;
    const double error = compare_solution(&refined,temperature,internal,reference,scales);
    print("G6C2 refinement split=%u error=%.17g previous=%.17g\n",split,error,max_error);
    if (max_error > 5e-5 ? !(error < max_error) : !(error <= 5e-5)) return 1;
    if (split == 8 && !(error <= 5e-5)) return 1;
    max_error = error;
  }
  return 0;
}

static int run_local_rate_cases(const LipFloorPVTE *prototype)
{
  const struct {
    const char *name;
    double density, fraction, temp, surface, speed, duration;
    int wall, condense, veto, wall_time;
  } cases[] = {
    {"mixed_wall_heating",1.0,0.25,900.0,1800.0,0.0,0.5,1,0,0,1},
    {"mixed_wall_cooling",1.0,0.50,2600.0,1500.0,0.0,0.5,1,0,0,1},
    {"nearly_pure_positive_removal",1.0,1.0-1e-10,3500.0,900.0,0.0,1e-12,0,1,0,0},
    {"hot_high_kinetic",1.0,0.90,8000.0,1100.0,4e4,1e-12,1,1,0,0},
    {"cold_radiation_limit",1.0,0.10,200.0,900.0,0.0,1e-9,0,0,0,0},
    {"warm_radiation_unlimited",1.0,0.50,4000.0,900.0,0.0,1e-9,0,0,0,0},
    {"evaporation_veto",1.0,0.99,3500.0,900.0,0.0,1e-12,0,1,1,0},
    {"condensation_crossing",0.0,0.50,900.0,1800.0,0.0,1.0,1,1,0,1},
    {"more_than_half_cu",1.0,0.25,4000.0,900.0,0.0,2e-9,0,1,0,0},
    {"reverse_crossing",0.0,0.50,2700.0,1800.0,0.0,2.0,1,1,0,1}
  };
  for (size_t idx=0;idx<sizeof cases/sizeof *cases;idx++) {
    LipFloorPVTE floor = *prototype;
    memset(floor.preserved,0,sizeof floor.preserved);
    floor.wall_enabled = cases[idx].wall;
    floor.condensation_enabled = cases[idx].condense;
    floor.evaporation_veto = cases[idx].veto;
    floor.surface_temperature = cases[idx].surface;
    const double fraction = cases[idx].fraction;
    double density = cases[idx].density;
    if (density == 0.0) {
      const double gas_constant = 1.380649e-23/(63.546*1.66053906660e-27);
      const double midpoint = 0.5*(cases[idx].temp+cases[idx].surface);
      const double psat = g_inputParam[P_AMB]*exp((g_inputParam[DROP_LV]/gas_constant)*
                           (1.0/g_inputParam[COND_TB]-1.0/cases[idx].surface));
      density = psat/(gas_constant*fraction*sqrt(midpoint*cases[idx].surface));
    }
    const double speed = cases[idx].speed;
    const double internal0 = density*lip_eos_e(&lip_eos,density,cases[idx].temp,fraction);
    const LipFloorState entry = {{density,density*fraction,density*speed,-0.5*density*speed,
                                internal0+0.625*density*speed*speed}};
    LipFloorRates rates = {0}, final_rates = {0};
    double temperature, internal, entry_temperature, entry_internal;
    print("T116 case %s rho=%.17g Y=%.17g T=%.17g Ts=%.17g\n",
          cases[idx].name,density,fraction,cases[idx].temp,cases[idx].surface);
    if (lip_floor_pvte_validate(&floor,&entry,&entry_temperature,&entry_internal) ||
        lip_floor_pvte_rates(&floor,&entry,entry_temperature,entry_internal,&rates)) return 1;
    const double interval = cases[idx].duration*(cases[idx].wall_time ? rates.wall_time : 1.0);
    reset_fixture(&floor,interval);
    const LipFloorProblem problem = {&fixture,interval,0.0,lip_floor_pvte_validate,lip_floor_pvte_rates,
                                     NULL,record_local_pair,NULL};
    LipFloorResult result;
    const char *why = lip_floor_integrate(&problem,&entry,&result);
    if (why) { print("T116 case %s failed: %s\n",cases[idx].name,why); return 1; }
    if (lip_floor_pvte_validate(&floor,&result.state,&temperature,&internal) ||
        lip_floor_pvte_rates(&floor,&result.state,temperature,internal,&final_rates)) return 1;
    print("T116 case %s interval=%.17g accepted=%u rejected=%u initial_D=%.17g final_D=%.17g limited=%u\n",
          cases[idx].name,interval,result.accepted,result.rejected,rates.removal,final_rates.removal,result.limited_stages);
    if ((!floor.condensation_enabled || floor.evaporation_veto) &&
        result.transfer[LIP_FLOOR_MASS] != 0.0) return 1;
    if (strcmp(cases[idx].name,"condensation_crossing") == 0 &&
        (rates.removal != 0.0 || final_rates.removal <= 0.0 || !fixture.crossing_count)) return 1;
    if (strcmp(cases[idx].name,"more_than_half_cu") == 0 &&
        !(result.transfer[LIP_FLOOR_MASS] > 0.5*entry.u[LIP_FLOOR_CU])) {
      print("G6C1 half-Cu coverage miss: removed %.17g of entry %.17g\n",
            result.transfer[LIP_FLOOR_MASS],entry.u[LIP_FLOOR_CU]);
      return 1;
    }
    if (strcmp(cases[idx].name,"reverse_crossing") == 0 &&
        (rates.removal <= 0.0 || final_rates.removal != 0.0 || !fixture.crossing_count)) return 1;
    if (strcmp(cases[idx].name,"cold_radiation_limit") == 0 &&
        (result.transfer[LIP_FLOOR_RAD] != 0.0 || result.limited_stages == 0)) return 1;
    if (dump17_reference(&fixture,&entry,0.0,interval,&result,temperature,internal,
                         entry_temperature,entry_internal)) return 1;
  }
  return 0;
}

int floor_cold_reference(const LipFloorPVTE *floor, const LipFloorState *entry, double interval,
                         LipFloorResult *result, double *final_temperature)
{
  reset_fixture(floor,interval);
  const LipFloorProblem problem = {&fixture,interval,0.0,lip_floor_pvte_validate,lip_floor_pvte_rates,
                                   NULL,record_local_pair,NULL};
  double entry_temperature, entry_internal, final_internal;
  if (lip_floor_pvte_validate(&fixture.floor,entry,&entry_temperature,&entry_internal) ||
      lip_floor_integrate(&problem,entry,result) ||
      lip_floor_pvte_validate(&fixture.floor,&result->state,final_temperature,&final_internal))
    return 1;
  return dump17_reference(&fixture,entry,0.0,interval,result,*final_temperature,final_internal,
                          entry_temperature,entry_internal);
}

int lip_floor_dump17_fixture(void)
{
  LipFloorPVTE floor = {0};
  LipFloorState entry;
  double interval, laser, historic_temperature, recorded_internal;
  FILE *input = fopen("floor_dump17.input","r");
  if (!input) return 1;
  int ok = fscanf(input,"%lf%lf%lf%lf%lf%lf",&interval,&laser,&historic_temperature,
                 &recorded_internal,&floor.dz,&floor.surface_temperature) == 6;
  for (int nv=0;nv<NVAR;nv++) ok &= fscanf(input,"%lf",&floor.preserved[nv]) == 1;
  fclose(input);
  if (!ok) return 1;
  lip_init();
  floor.wall_enabled = floor.condensation_enabled = 1;
  floor.conductivity_field = lip_table_field(&lip_opt,"kappa");
  floor.radiation_field = lip_table_field(&lip_opt,"nec_thin");
  if (getenv("T116_RATE_CASES")) return run_local_rate_cases(&floor);
  entry.u[LIP_FLOOR_RHO] = floor.preserved[RHO]*LIP_RHO_SI;
  entry.u[LIP_FLOOR_CU] = floor.preserved[TRC]*LIP_RHO_SI;
  entry.u[LIP_FLOOR_PR] = floor.preserved[MX1]*LIP_RHO_SI*LIP_VEL_SI;
  entry.u[LIP_FLOOR_PZ] = floor.preserved[MX2]*LIP_RHO_SI*LIP_VEL_SI;
  entry.u[LIP_FLOOR_ENERGY] = floor.preserved[ENG]*LIP_PRS_SI;
  double temperature, internal;
  const char *why = lip_floor_pvte_validate(&floor,&entry,&temperature,&internal);
  if (why) { print("entry: %s\n",why); return 1; }
  LipFloorRates rates = {0};
  why = lip_floor_pvte_rates(&floor,&entry,historic_temperature,internal,&rates);
  if (why) { print("rates: %s\n",why); return 1; }
  const double rho = entry.u[LIP_FLOOR_RHO], cu = entry.u[LIP_FLOOR_CU];
  const double fraction = fmin(1.0,fmax(0.0,cu/rho));
  const double conductivity = lip_interp(&lip_opt,floor.conductivity_field,
       log10(rho),log10(historic_temperature),fraction,1);
  const double wall_factor = conductivity*interval/(0.5*floor.dz*floor.dz);
  double lo = fmin(historic_temperature,floor.surface_temperature);
  double hi = fmax(historic_temperature,floor.surface_temperature), midpoint = historic_temperature;
  const double specific = lip_eos_e(&lip_eos,rho,historic_temperature,fraction);
  for (int iteration=0;iteration<60 && hi-lo>1e-9*hi;iteration++) {
    midpoint = 0.5*(lo+hi);
    const double residual = rho*(lip_eos_e(&lip_eos,rho,midpoint,fraction)-specific) -
                            wall_factor*(floor.surface_temperature-midpoint);
    if (residual > 0.0) hi = midpoint; else lo = midpoint;
  }
  midpoint = 0.5*(lo+hi);
  const double historic_wall = fmax(wall_factor*(floor.surface_temperature-midpoint),
                                    rates.floor_energy-internal);
  const double radiation = interval*rates.radiation;
  const double limited = fmin(radiation,fmax(0.0,internal+interval*laser-rates.floor_energy));
  const double historic = internal + interval*laser-limited+historic_wall -
                          fmin(interval*rates.removal,0.5*cu)*rates.specific_thermal;
  print("T116 reconstruct T=%.17g historical_I=%.17g radiation=%.17g wall=%.17g\n",
        temperature,historic,radiation,historic_wall);
  if (fabs(historic-recorded_internal) > 1e-5 ||
      fabs(radiation/0.23869792435673709-1.0) > 1e-6) return 1;
  const double entry_temperature = temperature, entry_internal = internal;

  reset_fixture(&floor,interval);
  LipFloorProblem problem = {&fixture,interval,laser,lip_floor_pvte_validate,lip_floor_pvte_rates,
                             NULL,record_local_pair,NULL};
  LipFloorResult result;
  why = lip_floor_integrate(&problem,&entry,&result);
  if (why) { print("T116 local integration: %s\n",why); return 1; }
  why = lip_floor_pvte_validate(&floor,&result.state,&temperature,&internal);
  if (why) { print("T116 final: %s\n",why); return 1; }
  print("T116 local I=%.17g T=%.17g min_I=%.17g min_T=%.17g max_removal_fraction=%.17g "
        "elapsed=%.17g accepted=%u rejected=%u\n",
        internal,temperature,result.min_internal,result.min_temperature,result.max_removed_fraction,
        result.elapsed,result.accepted,result.rejected);
  for (int n=0;n<LIP_FLOOR_COMPONENTS;n++)
    print("T116 final_U[%d]=%.17g\n",n,result.state.u[n]);
  for (int n=0;n<LIP_FLOOR_ACCOUNTS;n++)
    print("T116 transfer[%d]=%.17g\n",n,result.transfer[n]);
  const double *transfer = result.transfer;
  const double changes[] = {-transfer[LIP_FLOOR_MASS],-transfer[LIP_FLOOR_MASS],
    -transfer[LIP_FLOOR_IMPULSE_R],-transfer[LIP_FLOOR_IMPULSE_Z],
    transfer[LIP_FLOOR_LASER]+transfer[LIP_FLOOR_WALL]-transfer[LIP_FLOOR_RAD]-transfer[LIP_FLOOR_EFFUSION]};
  for (int n=0;n<LIP_FLOOR_COMPONENTS;n++) {
    const double residual = result.state.u[n]-entry.u[n]-changes[n];
    print("T116 closure[%d]=%.17g\n",n,residual);
    if (fabs(residual)>1e-12*(fabs(result.state.u[n])+fabs(entry.u[n])+fabs(changes[n]))) return 1;
  }
  if (!(internal > 0.0 && transfer[LIP_FLOOR_MASS] > 0.0 && result.elapsed == interval)) return 1;
  return dump17_reference(&fixture,&entry,laser,interval,&result,temperature,internal,
                          entry_temperature,entry_internal);
}
