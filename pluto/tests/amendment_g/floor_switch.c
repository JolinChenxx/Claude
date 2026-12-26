#include "../../lip/lip_floor_integrator.h"
#include <stdio.h>

static int close_transfer(double actual, double expected)
{
  return fabs(actual-expected) <= 1e-12*fabs(expected);
}

static void rates_at(LipFloorRates *rates, double g, int eligible)
{
  *rates = (LipFloorRates){0};
  rates->signed_removal = g;
  rates->removal_eligible = eligible;
  rates->removal = eligible ? fmax(0.0,g) : 0.0;
  rates->specific_thermal = 7.0;
  rates->internal_energy = 100.0;
  rates->wall = 0.125;
  rates->wall_time = 8.0;
  rates->wall_gap = 1.0;
  rates->radiation = 0.0625;
}

static int trial(const LipFloorState *entry, const LipFloorRates *start, const LipFloorRates *next,
                 double h, LipFloorEuler *first, LipFloorEuler *second,
                 LipFloorState *candidate, LipFloorPair *pair)
{
  const LipFloorProblem problem = {.laser = 0.25};
  LipFloorState predictor;
  if (lip_floor_euler(&problem,entry,start,h,h*problem.laser,first)) return 1;
  for (int i=0;i<LIP_FLOOR_COMPONENTS;i++) predictor.u[i] = entry->u[i]+first->delta.u[i];
  if (lip_floor_euler(&problem,&predictor,next,h,h*problem.laser,second)) return 1;
  lip_floor_combine(entry,&predictor,start,next,first,second,h,candidate,pair);
  return 0;
}

static int analytic(void)
{
  const double switches[] = {0,1.0/16,1.0/4,1.0/2,3.0/4,15.0/16,1};
  const int partitions[] = {1,3,8};
  const double amplitude = 0.001;
  for (int direction=-1;direction<=1;direction+=2)
    for (size_t event=0;event<sizeof switches/sizeof *switches;event++)
      for (size_t partition=0;partition<sizeof partitions/sizeof *partitions;partition++) {
        const double xi = switches[event], h = 1.0/partitions[partition];
        const LipFloorState entry = {{2,1,4,6*direction,113}};
        LipFloorState state = entry;
        double sums[LIP_FLOOR_ACCOUNTS] = {0}, time = 0.0;
        for (int i=0;i<partitions[partition];i++) {
          LipFloorRates start, next;
          LipFloorEuler first, second;
          LipFloorPair pair;
          rates_at(&start,direction*amplitude*((double)i/partitions[partition]-xi),1);
          rates_at(&next,direction*amplitude*((double)(i+1)/partitions[partition]-xi),1);
          if (trial(&state,&start,&next,h,&first,&second,&state,&pair)) return 1;
          if (start.signed_removal <= 0.0 && next.signed_removal <= 0.0 &&
              pair.transfer[LIP_FLOOR_MASS] != 0.0) return 1;
          for (int k=0;k<LIP_FLOOR_ACCOUNTS;k++) sums[k] += pair.transfer[k];
          time += h;
        }
        const double active = direction > 0 ? 1.0-xi : xi;
        const double mass = amplitude*active*active*0.5;
        const double target[] = {0.25,0.125,0.0625,0,mass,2*mass,3*direction*mass,13.5*mass,6.5*mass};
        for (int k=0;k<LIP_FLOOR_ACCOUNTS;k++)
          if (!close_transfer(sums[k],target[k])) {
            printf("analytic failed direction=%d xi=%.17g partitions=%d account=%d got=%.17g expected=%.17g\n",
                   direction,xi,partitions[partition],k,sums[k],target[k]);
            return 1;
          }
        const double change[] = {-mass,-mass,-2*mass,-3*direction*mass,0.3125-13.5*mass};
        for (int k=0;k<LIP_FLOOR_COMPONENTS;k++)
          if (fabs(state.u[k]-entry.u[k]-change[k]) >
              1e-12*(fabs(state.u[k])+fabs(entry.u[k])+fabs(change[k]))) return 1;
        if (fabs(time-1.0) > 8.0*DBL_EPSILON) return 1;
      }
  puts("analytic switch quadrature passed (42 configurations)");
  return 0;
}

static int invariance(void)
{
  const struct { double g0, ga; int eligible0, eligible_a; } cases[] = {
    {0.001,0.002,1,1},{-0.001,-0.002,1,1},{0,0.002,1,1},{0.001,0,1,1},
    {0,0,0,0},{-0.001,0.002,0,1},{0.001,-0.002,1,0}
  };
  const LipFloorState entry = {{2,1,4,-6,113}};
  for (size_t i=0;i<sizeof cases/sizeof *cases;i++) {
    LipFloorRates start, next;
    LipFloorEuler first, second;
    LipFloorPair pair;
    LipFloorState candidate, previous;
    double transfer[LIP_FLOOR_ACCOUNTS];
    rates_at(&start,cases[i].g0,cases[i].eligible0);
    rates_at(&next,cases[i].ga,cases[i].eligible_a);
    if (trial(&entry,&start,&next,1.0,&first,&second,&candidate,&pair)) return 1;
    for (int k=0;k<LIP_FLOOR_COMPONENTS;k++)
      previous.u[k] = entry.u[k]+0.5*(first.delta.u[k]+second.delta.u[k]);
    for (int k=0;k<LIP_FLOOR_ACCOUNTS;k++) transfer[k] = 0.5*(first.transfer[k]+second.transfer[k]);
    if (pair.positive_stage != -1 || memcmp(previous.u,candidate.u,sizeof previous.u) ||
        memcmp(transfer,pair.transfer,sizeof transfer)) return 1;
  }
  puts("ordinary pair invariance passed");
  return 0;
}

typedef struct {
  int validations, reject, rejected_brackets, accepted_pairs;
  double wall_time;
} Rollback;

static const char *validate(void *context, const LipFloorState *state, double *temperature,
                            double *internal)
{
  Rollback *fixture = context;
  *temperature = state->u[LIP_FLOOR_ENERGY];
  *internal = 100.0;
  if (++fixture->validations == 4 && fixture->reject) return "injected candidate rejection";
  return NULL;
}

static const char *evaluate(void *context, const LipFloorState *state, double temperature,
                            double internal, LipFloorRates *rates)
{
  const Rollback *fixture = context;
  (void)state;
  rates_at(rates,0.001*(temperature-113.078125),1);
  rates->temperature = temperature;
  rates->internal_energy = internal;
  rates->wall_time = fixture->wall_time;
  return NULL;
}

static int record_pair(void *context, const char *disposition, double elapsed, double h,
                       const LipFloorRates *start, const LipFloorRates *predictor,
                       const LipFloorRates *endpoint, const LipFloorEuler *first,
                       const LipFloorEuler *second, const LipFloorPair *pair)
{
  Rollback *fixture = context;
  (void)elapsed; (void)h; (void)start; (void)predictor; (void)endpoint;
  (void)first; (void)second;
  if (strcmp(disposition,"accepted") == 0) fixture->accepted_pairs++;
  else if (pair->positive_stage >= 0) fixture->rejected_brackets++;
  return 0;
}

static int rollback(void)
{
  for (int direction=-1;direction<=1;direction+=2) {
    const LipFloorState entry = {{2,1,4,6*direction,113}};
    Rollback rejected = {.reject = 1, .wall_time = 8.0};
    Rollback clean = {.wall_time = 1.25};
    LipFloorProblem problem = {&rejected,1.0,0.25,validate,evaluate,NULL,record_pair,NULL};
    LipFloorResult retried, baseline;
    const char *reason = lip_floor_integrate(&problem,&entry,&retried);
    if (reason) { printf("rollback retry failed: %s\n",reason); return 1; }
    problem.context = &clean;
    reason = lip_floor_integrate(&problem,&entry,&baseline);
    if (reason) { printf("rollback baseline failed: %s\n",reason); return 1; }
    if (rejected.rejected_brackets != 1 || rejected.accepted_pairs != 2 || clean.accepted_pairs != 2 ||
        retried.rejected != 1 || baseline.rejected || retried.elapsed != 1.0 ||
        memcmp(&retried.state,&baseline.state,sizeof baseline.state) ||
        memcmp(retried.transfer,baseline.transfer,sizeof baseline.transfer) ||
        !(direction*retried.transfer[LIP_FLOOR_IMPULSE_Z] > 0.0) ||
        !(direction*(retried.state.u[LIP_FLOOR_PZ]-entry.u[LIP_FLOOR_PZ]) < 0.0)) return 1;
  }
  puts("bracket rejection rollback passed for both axial signs");
  return 0;
}

int main(void)
{
  return analytic() || invariance() || rollback();
}
