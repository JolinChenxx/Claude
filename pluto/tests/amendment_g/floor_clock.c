#include "../../lip/lip_floor_integrator.h"
#include <stdio.h>

static int partition(double H, const double *steps, unsigned count)
{
  double covered = 0.0, compensation = 0.0;
  for (unsigned n=0;n<count;n++) {
    const int last = n+1 == count;
    const double h = last ? H-covered : steps[n];
    double next, error;
    if (!lip_floor_advance_clock(H,covered,compensation,h,last,&next,&error)) return 1;
    covered = next;
    compensation = error;
  }
  return covered != H;
}

typedef struct {
  unsigned calls, count;
  int retry, zero_tail;
  double times[4];
} Fixture;

static const char *validate(void *context, const LipFloorState *state, double *temperature, double *internal)
{
  Fixture *fixture = context;
  *temperature = *internal = state->u[LIP_FLOOR_ENERGY];
  if (++fixture->calls == 7 && fixture->retry) return "forced near-end stage B";
  return *internal > 0.0 ? NULL : "invalid fixture energy";
}

static const char *rates(void *context, const LipFloorState *state, double temperature,
                         double internal, LipFloorRates *out)
{
  Fixture *fixture = context;
  (void)state;
  out->temperature = temperature;
  out->internal_energy = internal;
  out->radiation = fixture->zero_tail && internal >= 999.0 ? 10.0 : 0.0;
  return NULL;
}

static double fixed(void *context, unsigned accepted, double elapsed)
{
  Fixture *fixture = context;
  (void)elapsed;
  return accepted == 0 ? 0.9375 : accepted == 1 && fixture->retry ? 0.0625 : 0.03125;
}

static int record(void *context, const char *status, const char *reason, int stage, double s, double h,
                   const LipFloorState *state, const LipFloorRates *out, const LipFloorEuler *update,
                   const LipFloorResult *summary, double H, double laser)
{
  Fixture *fixture = context;
  (void)reason; (void)stage; (void)s; (void)state; (void)out;
  (void)update; (void)summary; (void)H; (void)laser;
  if (strcmp(status,"accepted-stage-0") == 0) {
    if (fixture->count == 4) return 1;
    fixture->times[fixture->count++] = h;
  }
  return 0;
}

int main(int argc, char **argv)
{
  const double H = 1.2874927488970705e-12;
  double steps[1024];
  for (unsigned n=0;n<536;n++) steps[n] = H/536.0;
  if (partition(H,steps,536)) return 1;
  puts("536-term case: 0 ulps");
  if (argc != 2) return 1;
  FILE *file = fopen(argv[1],"r");
  if (!file) return 1;
  double interval;
  unsigned layout, step, count, cases[2] = {0};
  int parsed;
  while ((parsed=fscanf(file,"%u%u%lf%u",&layout,&step,&interval,&count)) == 4) {
    if (count == 0 || count > 1024 || (layout != 15 && layout != 16)) return 1;
    for (unsigned n=0;n<count;n++) if (fscanf(file,"%lf",&steps[n]) != 1) return 1;
    if (partition(interval,steps,count)) { printf("partition miss %u step %u\n",layout,step); return 1; }
    cases[layout-15]++;
  }
  if (parsed != EOF || fclose(file) || cases[0] != 273 || cases[1] != 273) return 1;
  printf("archive cases: %u and %u at 0 ulps\n",cases[0],cases[1]);
  const LipFloorState entry = {{1.0,0.25,0.0,0.0,1000.0}};
  Fixture retry = {.retry=1}, clean = {0}, zero = {.zero_tail=1};
  const LipFloorProblem retry_problem = {&retry,1.0,1.0,validate,rates,record,NULL,fixed};
  const LipFloorProblem clean_problem = {&clean,1.0,1.0,validate,rates,record,NULL,fixed};
  const LipFloorProblem zero_problem = {&zero,2.0,0.0,validate,rates,record,NULL,NULL};
  LipFloorResult result, baseline, tail;
  if (lip_floor_integrate(&retry_problem,&entry,&result) ||
      lip_floor_integrate(&clean_problem,&entry,&baseline) ||
      result.rejected != 1 || baseline.rejected || result.attempted != 4 || result.accepted != 3 ||
      result.elapsed != 1.0 || result.covered != 1.0 || result.transfer[LIP_FLOOR_LASER] != 1.0 ||
      memcmp(result.state.u,baseline.state.u,sizeof result.state.u) ||
      memcmp(result.transfer,baseline.transfer,sizeof result.transfer) ||
      memcmp(retry.times,clean.times,sizeof retry.times)) return 1;
  puts("near-end B rejection: partition, clock and physical result match clean");
  if (lip_floor_integrate(&zero_problem,&entry,&tail) || tail.rejected || tail.accepted != 2 ||
      tail.covered != 2.0 || tail.elapsed != 2.0 || tail.attempted != 1 || zero.count != 2 ||
      zero.times[0] != 1.0 || zero.times[1] != 1.0 || tail.state.u[LIP_FLOOR_ENERGY] != 995.0 ||
      tail.transfer[LIP_FLOOR_RAD] != 5.0 || tail.transfer[LIP_FLOOR_LASER] != 0.0) return 1;
  puts("zero-RHS tail: compensated H, exact identity and closure");
  return 0;
}
