#include "../../lip/lip_floor_integrator.h"
#include <stdio.h>

static const char *validate(void *context, const LipFloorState *state,
                            double *temperature, double *internal)
{
  (void)context;
  *temperature = *internal = state->u[LIP_FLOOR_ENERGY];
  return isfinite(*internal) && *internal > 0.0 ? NULL : "invalid smooth state";
}

static const char *evaluate(void *context, const LipFloorState *state, double temperature,
                            double internal, LipFloorRates *rates)
{
  (void)context;
  (void)state;
  rates->temperature = temperature;
  rates->internal_energy = internal;
  rates->wall = 1100.0-temperature;
  rates->wall_gap = fabs(rates->wall);
  rates->wall_time = 1.0;
  return NULL;
}

static double fixed(void *context, unsigned accepted, double elapsed)
{
  (void)accepted;
  (void)elapsed;
  return 1.0/ *(const unsigned *)context;
}

int main(void)
{
  const LipFloorState entry = {{1.0,0.25,0.0,0.0,1000.0}};
  const double exact = 1100.0-100.0*exp(-1.0);
  double previous = 0.0;
  for (unsigned steps=16;steps<=64;steps*=2) {
    const LipFloorProblem problem = {&steps,1.0,0.0,validate,evaluate,NULL,NULL,fixed};
    LipFloorResult result;
    const char *reason = lip_floor_integrate(&problem,&entry,&result);
    if (reason) { fprintf(stderr,"%s\n",reason); return 1; }
    const double error = fabs(result.state.u[LIP_FLOOR_ENERGY]-exact);
    const double ratio = previous/error;
    printf("N=%u T=%.17g exact=%.17g error=%.17g ratio=%.17g accepted=%u rejected=%u covered=%.17g\n",
           steps,result.state.u[LIP_FLOOR_ENERGY],exact,error,ratio,result.accepted,result.rejected,result.covered);
    if (result.accepted != steps || result.rejected || result.covered != 1.0 ||
        !(error > 0.0) || (steps != 16 && !(ratio >= 3.5))) return 1;
    previous = error;
  }
  return 0;
}
