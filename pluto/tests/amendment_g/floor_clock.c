#include "../../lip/lip_floor_integrator.h"
#include <stdio.h>
#include <stdint.h>

static void print_bits(double value)
{
  uint64_t bits;
  memcpy(&bits,&value,sizeof bits);
  printf(" %08lx%08lx",(unsigned long)(bits>>32),(unsigned long)(bits&UINT32_MAX));
}

static int partition(double H, const double *steps, unsigned count, unsigned layout)
{
  double covered = 0.0, compensation = 0.0;
  printf("lengths %u",layout);
  print_bits(H);
  for (unsigned n=0;n<count;n++) {
    const int last = n+1 == count;
    const double remaining = H-covered;
    const double h = last ? remaining : steps[n];
    double next, error;
    if (lip_floor_advance_clock(H,covered,compensation,remaining,h,last,&next,&error)) return 1;
    print_bits(h);
    covered = next;
    compensation = error;
  }
  putchar('\n');
  return covered != H;
}

typedef struct {
  unsigned calls, count;
  int retry, zero_tail;
  double times[536];
  const double *prefix;
  unsigned prefix_count;
  LipFloorProblem *tail_problem;
  const double *invalid_h;
  unsigned terminal_seen;
} Fixture;

static const char *validate(void *context, const LipFloorState *state, double *temperature, double *internal)
{
  Fixture *fixture = context;
  *temperature = *internal = state->u[LIP_FLOOR_ENERGY];
  const unsigned rejected_call = fixture->prefix ? 3+4*fixture->prefix_count : 7;
  if (++fixture->calls == rejected_call && fixture->retry) return "forced near-end stage B";
  return *internal > 0.0 ? NULL : "invalid fixture energy";
}

static const char *rates(void *context, const LipFloorState *state, double temperature,
                         double internal, LipFloorRates *out)
{
  Fixture *fixture = context;
  (void)state;
  out->temperature = temperature;
  out->internal_energy = internal;
  out->radiation = fixture->zero_tail == 1 && internal >= 999.0 ? 10.0 : 0.0;
  return NULL;
}

static double fixed(void *context, unsigned accepted, double elapsed)
{
  Fixture *fixture = context;
  if (fixture->prefix)
    return accepted < fixture->prefix_count ? fixture->prefix[accepted] :
      fixture->invalid_h ? *fixture->invalid_h : fixture->tail_problem->interval-elapsed;
  return accepted == 0 ? 0.9375 : accepted == 1 && fixture->retry ? 0.0625 : 0.03125;
}

static int record(void *context, const char *status, const char *reason, int stage, double s, double h,
                   const LipFloorState *state, const LipFloorRates *out, const LipFloorEuler *update,
                   const LipFloorResult *summary, double H, double laser)
{
  Fixture *fixture = context;
  (void)reason; (void)stage; (void)s; (void)state; (void)out;
  (void)update; (void)H; (void)laser;
  if (strcmp(status,"terminal") == 0) {
    if (!summary || summary->attempted != 2 || summary->accepted != 2 || summary->rejected) return 1;
    fixture->terminal_seen++;
    puts("invalid clock proposal: terminal before third Euler attempt");
    return fflush(stdout);
  }
  if (strcmp(status,"accepted-stage-0") == 0) {
    if (fixture->count == 536) return 1;
    fixture->times[fixture->count++] = h;
  }
  if (fixture->zero_tail && fixture->prefix && fixture->count == fixture->prefix_count &&
      strcmp(status,"accepted-stage-1") == 0) fixture->tail_problem->fixed_step = NULL;
  return 0;
}

static int integrated(double H, const double *prefix, unsigned count, int tail,
                      int head_ulps, double compensation_ulps, unsigned label)
{
  const double u = nextafter(H,INFINITY)-H;
  const LipFloorState entry = {{1.0,0.25,0.0,0.0,1000.0}};
  Fixture fixture = {.prefix=prefix,.prefix_count=count,.zero_tail=tail ? 2 : 0};
  LipFloorProblem problem = {&fixture,H,tail ? 0.0 : 1.0,validate,rates,record,NULL,fixed};
  fixture.tail_problem = &problem;
  LipFloorResult result;
  const char *reason = lip_floor_integrate(&problem,&entry,&result);
  if (reason) { printf("integration %u: %s\n",label,reason); return 1; }
  if (result.elapsed != H || result.covered != H+head_ulps*u ||
      result.compensation != compensation_ulps*u || result.accepted != count+1 ||
      result.attempted != count+1-tail || result.rejected || fixture.count != count+1 ||
      result.transfer[LIP_FLOOR_LASER] != problem.laser*H) return 1;
  if (tail && (memcmp(result.state.u,entry.u,sizeof entry.u) ||
               memcmp(result.transfer,(double[LIP_FLOOR_ACCOUNTS]){0},sizeof result.transfer))) return 1;
  printf("lengths %u",label);
  print_bits(H);
  for (unsigned n=0;n<fixture.count;n++) print_bits(fixture.times[n]);
  putchar('\n');
  printf("integrated %u accepted=%u (head and compensation bits)",label,result.accepted);
  print_bits(result.covered);
  print_bits(result.compensation);
  putchar('\n');
  return 0;
}

static int tie_retry(double H, const double *prefix)
{
  const LipFloorState entry = {{1.0,0.25,0.0,0.0,1000.0}};
  const double half = 0.5*(H-(prefix[0]+prefix[1]));
  const double clean_prefix[] = {prefix[0],prefix[1],half};
  Fixture retry = {.prefix=prefix,.prefix_count=2,.retry=1};
  Fixture clean = {.prefix=clean_prefix,.prefix_count=3};
  LipFloorProblem retry_problem = {&retry,H,1.0,validate,rates,record,NULL,fixed};
  LipFloorProblem clean_problem = {&clean,H,1.0,validate,rates,record,NULL,fixed};
  retry.tail_problem = &retry_problem;
  clean.tail_problem = &clean_problem;
  LipFloorResult result, baseline;
  if (lip_floor_integrate(&retry_problem,&entry,&result) ||
      lip_floor_integrate(&clean_problem,&entry,&baseline) ||
      result.rejected != 1 || result.attempted != 5 || result.accepted != 4 ||
      baseline.rejected || baseline.attempted != 4 || baseline.accepted != 4 ||
      result.covered != baseline.covered || result.compensation != baseline.compensation ||
      result.elapsed != H || result.transfer[LIP_FLOOR_LASER] != H ||
      memcmp(result.state.u,baseline.state.u,sizeof result.state.u) ||
      memcmp(result.transfer,baseline.transfer,sizeof result.transfer) ||
      memcmp(retry.times,clean.times,sizeof retry.times)) return 1;
  puts("rejected tie remainder: both clock words and accepted effects match clean halves");
  return 0;
}

static int invalid_trial(double H, const double *prefix, double h)
{
  const LipFloorState entry = {{1.0,0.25,0.0,0.0,1000.0}};
  Fixture fixture = {.prefix=prefix,.prefix_count=2,.invalid_h=&h};
  LipFloorProblem problem = {&fixture,H,1.0,validate,rates,record,NULL,fixed};
  fixture.tail_problem = &problem;
  LipFloorResult result;
  memset(&result,0x5a,sizeof result);
  unsigned char before[sizeof result];
  memcpy(before,&result,sizeof before);
  const char *reason = lip_floor_integrate(&problem,&entry,&result);
  return !reason || strcmp(reason,"source time cannot advance") != 0 ||
         fixture.terminal_seen != 1 || memcmp(&result,before,sizeof before);
}

static int ties(void)
{
  const double H = 0x1.6849b86a12b9dp-46;
  const double u = nextafter(H,INFINITY)-H;
  const double S = 0x1.0ae282a9205bep-46;
  const double R = H-S;
  const double above[] = {0x1.0a46bdb6d8d83p-47,0x1.0b7e479b67dfap-47};
  const double below[] = {0x1.0a46bdb6d8d83p-47,0x1.0b7e479b67df8p-47};
  const double same[] = {1.0000000000000002e-14,1.0e-14};
  if (integrated(H,above,2,0,1,0.5,1) || integrated(H,above,2,1,1,0.5,2) ||
      integrated(H,below,2,0,-1,-0.5,3) || integrated(H,below,2,1,-1,-0.5,4) ||
      integrated(H,same,2,0,-1,-0.5,5) || integrated(H,same,2,1,-1,-0.5,6)) return 1;
  if (tie_retry(H,above)) return 1;
  const double invalid[] = {nextafter(R,INFINITY),nextafter(R,0.0),R,R/2,NAN,0.0,DBL_TRUE_MIN};
  const int flags[] = {0,0,0,1,0,0,0};
  for (unsigned n=0;n<sizeof invalid/sizeof invalid[0];n++) {
    double next,error;
    if (!lip_floor_advance_clock(H,S,-u/2,R,invalid[n],flags[n],&next,&error)) return 1;
  }
  if (invalid_trial(H,above,invalid[0]) || invalid_trial(H,above,invalid[1]) ||
      invalid_trial(H,above,NAN) || invalid_trial(H,above,0.0) ||
      invalid_trial(H,above,DBL_TRUE_MIN)) return 1;
  for (int sign=-1;sign<=1;sign+=2)
    if (!lip_floor_coverage_ok(H,H+sign*11*u) || lip_floor_coverage_ok(H,H+sign*12*u)) return 1;
  puts("ties, true violations and symmetric predicate passed");
  return 0;
}

int main(int argc, char **argv)
{
  const double H = 1.2874927488970705e-12;
  double steps[1024];
  for (unsigned n=0;n<536;n++) steps[n] = H/536.0;
  if (ties() || partition(H,steps,536,536)) return 1;
  double covered = 0.0, compensation = 0.0;
  for (unsigned n=0;n<535;n++) lip_floor_sum(steps[n],&covered,&compensation);
  lip_floor_sum(H-covered,&covered,&compensation);
  if (integrated(H,steps,535,0,0,compensation/(nextafter(H,INFINITY)-H),537)) return 1;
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
    if (partition(interval,steps,count,layout)) { printf("partition miss %u step %u\n",layout,step); return 1; }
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
