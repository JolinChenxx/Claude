#ifndef LIP_FLOOR_INTEGRATOR_H
#define LIP_FLOOR_INTEGRATOR_H

#include <float.h>
#include <math.h>
#include <stddef.h>
#include <string.h>

enum LipFloorComponent {
  LIP_FLOOR_RHO, LIP_FLOOR_CU, LIP_FLOOR_PR, LIP_FLOOR_PZ, LIP_FLOOR_ENERGY,
  LIP_FLOOR_COMPONENTS
};

enum LipFloorAccount {
  LIP_FLOOR_LASER, LIP_FLOOR_WALL, LIP_FLOOR_RAD, LIP_FLOOR_WITHHELD,
  LIP_FLOOR_MASS, LIP_FLOOR_IMPULSE_R, LIP_FLOOR_IMPULSE_Z,
  LIP_FLOOR_EFFUSION, LIP_FLOOR_KINETIC, LIP_FLOOR_ACCOUNTS
};

typedef struct {
  double u[LIP_FLOOR_COMPONENTS];
} LipFloorState;

typedef struct {
  double internal_energy, temperature, floor_energy;
  double wall, radiation, removal, specific_thermal;
  double wall_time, wall_gap;
  double signed_removal;
  int removal_eligible;
} LipFloorRates;

typedef struct {
  LipFloorState delta;
  double transfer[LIP_FLOOR_ACCOUNTS];
} LipFloorEuler;

typedef struct {
  LipFloorState state;
  double transfer[LIP_FLOOR_ACCOUNTS];
  double elapsed, covered, min_internal, min_temperature;
  double max_removed_fraction, max_relative_removal;
  unsigned attempted, accepted, rejected, limited_stages;
} LipFloorResult;

typedef const char *(*LipFloorValidate)(void *, const LipFloorState *, double *, double *);
typedef const char *(*LipFloorEvaluate)(void *, const LipFloorState *, double, double, LipFloorRates *);
typedef int (*LipFloorRecord)(void *, const char *, const char *, int, double, double,
                              const LipFloorState *, const LipFloorRates *, const LipFloorEuler *);

typedef struct {
  double active_fraction;
  int positive_stage;
  double transfer[LIP_FLOOR_ACCOUNTS];
} LipFloorPair;

typedef int (*LipFloorRecordPair)(void *, const char *, double, double,
                                  const LipFloorRates *, const LipFloorRates *,
                                  const LipFloorRates *, const LipFloorEuler *,
                                  const LipFloorEuler *, const LipFloorPair *);
typedef double (*LipFloorFixedStep)(void *, unsigned, double);

typedef struct {
  void *context;
  double interval, laser;
  LipFloorValidate validate;
  LipFloorEvaluate evaluate;
  LipFloorRecord record;
  LipFloorRecordPair record_pair;
  LipFloorFixedStep fixed_step;
} LipFloorProblem;

static inline void lip_floor_sum(double value, double *sum, double *error)
{
  const double increment = value - *error;
  const double next = *sum + increment;
  *error = (next - *sum) - increment;
  *sum = next;
}

static inline double lip_floor_gross(const LipFloorRates *rates, double laser)
{
  return fabs(laser) + fabs(rates->radiation) + fabs(rates->wall)
         + rates->removal*fabs(rates->specific_thermal);
}

static inline const char *lip_floor_evaluate(const LipFloorProblem *problem,
                                            const LipFloorState *state, LipFloorRates *rates)
{
  const char *reason = problem->evaluate(problem->context,state,rates->temperature,
                                         rates->internal_energy,rates);
  if (reason) return reason;
  if (!(rates->internal_energy > 0.0) || !isfinite(rates->internal_energy) ||
      !(rates->temperature > 0.0) || !isfinite(rates->temperature) ||
      !isfinite(rates->floor_energy) || !isfinite(rates->wall) ||
      !isfinite(rates->radiation) || !isfinite(rates->removal) || rates->removal < 0.0 ||
      !isfinite(rates->signed_removal) || !isfinite(rates->specific_thermal) || !isfinite(lip_floor_gross(rates,problem->laser)))
    return "invalid material rates";
  if (rates->wall != 0.0 && (!(rates->wall_time > 0.0) || !isfinite(rates->wall_time) ||
      !(rates->wall_gap >= 0.0) || !isfinite(rates->wall_gap)))
    return "invalid wall bracket";
  if (rates->removal > 0.0 && !(state->u[LIP_FLOOR_CU] > 0.0))
    return "active removal without Cu";
  return NULL;
}

static inline const char *lip_floor_euler(const LipFloorProblem *problem,
                                         const LipFloorState *state, const LipFloorRates *rates,
                                         double h, double laser, LipFloorEuler *update)
{
  if (h*lip_floor_gross(rates,problem->laser) > 0.02*rates->internal_energy)
    return "gross thermal change";
  const double removed = h*rates->removal;
  if (rates->removal > 0.0 && (removed > 0.02*state->u[LIP_FLOOR_RHO] ||
                              removed > 0.02*state->u[LIP_FLOOR_CU]))
    return "gross removal change";
  const double wall = h*rates->wall;
  if (rates->wall != 0.0 &&
      (h > 0.4*rates->wall_time ||
       fabs(wall) > rates->wall_gap + 32.0*DBL_EPSILON*rates->internal_energy))
    return "wall stability or bracket crossing";

  const double radiation = h*rates->radiation;
  const double debit = fmin(radiation,fmax(0.0,rates->internal_energy + laser +
                                          fmin(0.0,wall) - rates->floor_energy));
  const double vr = state->u[LIP_FLOOR_PR]/state->u[LIP_FLOOR_RHO];
  const double vz = state->u[LIP_FLOOR_PZ]/state->u[LIP_FLOOR_RHO];
  const double kinetic = removed > 0.0 ? 0.5*removed*(vr*vr+vz*vz) : 0.0;
  const double effusion = removed*rates->specific_thermal + kinetic;
  update->transfer[LIP_FLOOR_LASER] = laser;
  update->transfer[LIP_FLOOR_WALL] = wall;
  update->transfer[LIP_FLOOR_RAD] = debit;
  update->transfer[LIP_FLOOR_WITHHELD] = radiation - debit;
  update->transfer[LIP_FLOOR_MASS] = removed;
  update->transfer[LIP_FLOOR_IMPULSE_R] = removed*vr;
  update->transfer[LIP_FLOOR_IMPULSE_Z] = removed*vz;
  update->transfer[LIP_FLOOR_EFFUSION] = effusion;
  update->transfer[LIP_FLOOR_KINETIC] = kinetic;
  update->delta.u[LIP_FLOOR_RHO] = -removed;
  update->delta.u[LIP_FLOOR_CU] = -removed;
  update->delta.u[LIP_FLOOR_PR] = -update->transfer[LIP_FLOOR_IMPULSE_R];
  update->delta.u[LIP_FLOOR_PZ] = -update->transfer[LIP_FLOOR_IMPULSE_Z];
  update->delta.u[LIP_FLOOR_ENERGY] = laser - debit + wall - effusion;
  return NULL;
}

/* The Euler stages remain scratch states. Only the final quadrature changes. */
static inline void lip_floor_combine(const LipFloorState *entry, const LipFloorState *predictor,
                                    const LipFloorRates *start, const LipFloorRates *next,
                                    const LipFloorEuler *first, const LipFloorEuler *second,
                                    double h, LipFloorState *candidate, LipFloorPair *pair)
{
  pair->positive_stage = -1;
  pair->active_fraction = 0.0;
  for (size_t n=0;n<LIP_FLOOR_ACCOUNTS;n++)
    pair->transfer[n] = 0.5*(first->transfer[n]+second->transfer[n]);

  const double g0 = start->signed_removal, ga = next->signed_removal;
  if (!(start->removal_eligible && next->removal_eligible &&
        ((g0 < 0.0 && ga > 0.0) || (g0 > 0.0 && ga < 0.0)))) {
    for (size_t n=0;n<LIP_FLOOR_COMPONENTS;n++)
      candidate->u[n] = entry->u[n] + 0.5*(first->delta.u[n]+second->delta.u[n]);
    return;
  }

  const int positive = g0 > 0.0 ? 0 : 1;
  const LipFloorState *carrier = positive == 0 ? entry : predictor;
  const LipFloorRates *rates = positive == 0 ? start : next;
  const double a = fabs(positive == 0 ? ga : g0), b = rates->signed_removal;
  const double scale = fmax(a,b), scaled_b = b/scale;
  const double fraction = scaled_b/(a/scale+scaled_b);
  const double mass = (h*fraction)*b*0.5;
  const double vr = carrier->u[LIP_FLOOR_PR]/carrier->u[LIP_FLOOR_RHO];
  const double vz = carrier->u[LIP_FLOOR_PZ]/carrier->u[LIP_FLOOR_RHO];
  const double kinetic = 0.5*mass*(vr*vr+vz*vz);
  pair->positive_stage = positive;
  pair->active_fraction = fraction;
  pair->transfer[LIP_FLOOR_MASS] = mass;
  pair->transfer[LIP_FLOOR_IMPULSE_R] = mass*vr;
  pair->transfer[LIP_FLOOR_IMPULSE_Z] = mass*vz;
  pair->transfer[LIP_FLOOR_KINETIC] = kinetic;
  pair->transfer[LIP_FLOOR_EFFUSION] = mass*rates->specific_thermal+kinetic;

  const double heat0 = first->transfer[LIP_FLOOR_LASER]-first->transfer[LIP_FLOOR_RAD]+
                       first->transfer[LIP_FLOOR_WALL];
  const double heat_a = second->transfer[LIP_FLOOR_LASER]-second->transfer[LIP_FLOOR_RAD]+
                        second->transfer[LIP_FLOOR_WALL];
  candidate->u[LIP_FLOOR_RHO] = entry->u[LIP_FLOOR_RHO]-mass;
  candidate->u[LIP_FLOOR_CU] = entry->u[LIP_FLOOR_CU]-mass;
  candidate->u[LIP_FLOOR_PR] = entry->u[LIP_FLOOR_PR]-pair->transfer[LIP_FLOOR_IMPULSE_R];
  candidate->u[LIP_FLOOR_PZ] = entry->u[LIP_FLOOR_PZ]-pair->transfer[LIP_FLOOR_IMPULSE_Z];
  candidate->u[LIP_FLOOR_ENERGY] = entry->u[LIP_FLOOR_ENERGY]+0.5*(heat0+heat_a)-
                                 pair->transfer[LIP_FLOOR_EFFUSION];
}

static inline const char *lip_floor_terminal(const LipFloorProblem *problem, const char *reason,
                                             int stage, double elapsed, double h, const LipFloorState *state,
                                             const LipFloorRates *rates, const LipFloorEuler *update)
{
  if (problem->record && problem->record(problem->context,"terminal",reason,stage,elapsed,h,state,rates,update))
    return "source audit write failed";
  return reason;
}

static inline const char *lip_floor_integrate(const LipFloorProblem *problem,
                                              const LipFloorState *entry, LipFloorResult *output)
{
  LipFloorResult result = {0};
  result.state = *entry;
  result.min_internal = result.min_temperature = INFINITY;
  double errors[LIP_FLOOR_ACCOUNTS] = {0};
  double time_error = 0.0;
  const double interval = problem->interval;
  const double outer_laser = problem->laser*interval;
  if (!(interval > 0.0) || !isfinite(interval) || !isfinite(outer_laser))
    return lip_floor_terminal(problem,"invalid source interval",0,0.0,interval,entry,NULL,NULL);
  while (result.elapsed < interval) {
    const double remaining = interval - result.elapsed;
    LipFloorRates start = {0};
    const char *reason = problem->validate(problem->context,&result.state,&start.temperature,
                                            &start.internal_energy);
    if (!reason) reason = lip_floor_evaluate(problem,&result.state,&start);
    if (reason) return lip_floor_terminal(problem,reason,0,result.elapsed,0.0,&result.state,&start,NULL);
    result.min_internal = fmin(result.min_internal,start.internal_energy);
    result.min_temperature = fmin(result.min_temperature,start.temperature);
    if (result.accepted == 65536)
      return lip_floor_terminal(problem,"source substep limit",0,result.elapsed,0.0,&result.state,&start,NULL);
    const double gross = lip_floor_gross(&start,problem->laser);
    if (gross == 0.0 && start.removal == 0.0 && !problem->fixed_step) {
      lip_floor_sum(remaining,&result.covered,&time_error);
      result.elapsed = interval;
      result.accepted++;
      break;
    }
    double h = remaining;
    if (gross > 0.0) h = fmin(h,0.01*start.internal_energy/gross);
    if (start.removal > 0.0) {
      h = fmin(h,0.01*result.state.u[LIP_FLOOR_CU]/start.removal);
      h = fmin(h,0.01*result.state.u[LIP_FLOOR_RHO]/start.removal);
    }
    if (start.wall != 0.0) h = fmin(h,0.4*start.wall_time);
    if (problem->fixed_step) h = problem->fixed_step(problem->context,result.accepted,result.elapsed);
    for (unsigned halvings=0; ; halvings++) {
      const int last = h == remaining;
      if (!(h > 0.0) || !isfinite(h) || !(result.elapsed+h > result.elapsed) ||
          h > remaining || (!last && result.elapsed+h >= interval))
        return lip_floor_terminal(problem,"source time cannot advance",0,result.elapsed,h,&result.state,&start,NULL);
      const double laser = last ? outer_laser - result.transfer[LIP_FLOOR_LASER] : h*problem->laser;
      LipFloorEuler first = {0}, second = {0};
      LipFloorState predictor, second_euler, candidate;
      LipFloorRates next = {0};
      LipFloorPair pair = {0};
      int combined = 0;
      int attempted_stage = 0;
      const LipFloorState *failed_state = &result.state;
      const LipFloorRates *failed_rates = &start;
      const LipFloorEuler *failed_update = &first;
      double temperature_b = 0.0, internal_b = 0.0, temperature = 0.0, internal = 0.0;
      result.attempted++;
      reason = lip_floor_euler(problem,&result.state,&start,h,laser,&first);
      if (!reason) {
        for (size_t n=0;n<LIP_FLOOR_COMPONENTS;n++) predictor.u[n] = result.state.u[n] + first.delta.u[n];
        failed_state = &predictor;
        attempted_stage = 1;
        reason = problem->validate(problem->context,&predictor,&next.temperature,&next.internal_energy);
        if (!reason) {
          reason = lip_floor_evaluate(problem,&predictor,&next);
          if (reason) return lip_floor_terminal(problem,reason,attempted_stage,result.elapsed,h,&predictor,&next,&first);
          failed_rates = &next;
          failed_update = &second;
          reason = lip_floor_euler(problem,&predictor,&next,h,laser,&second);
        }
      }
      if (!reason) {
        for (size_t n=0;n<LIP_FLOOR_COMPONENTS;n++) second_euler.u[n] = predictor.u[n] + second.delta.u[n];
        failed_state = &second_euler;
        attempted_stage = 2;
        reason = problem->validate(problem->context,&second_euler,&temperature_b,&internal_b);
      }
      if (!reason) {
        lip_floor_combine(&result.state,&predictor,&start,&next,&first,&second,h,&candidate,&pair);
        combined = 1;
        failed_state = &candidate;
        attempted_stage = 3;
        reason = problem->validate(problem->context,&candidate,&temperature,&internal);
      }
      if (combined && problem->record_pair) {
        LipFloorRates endpoint = {0};
        const LipFloorRates *accepted_endpoint = NULL;
        if (!reason && !problem->evaluate(problem->context,&candidate,temperature,internal,&endpoint))
          accepted_endpoint = &endpoint;
        if (problem->record_pair(problem->context,reason ? "rejected" : "accepted",
                                 result.elapsed,h,&start,&next,accepted_endpoint,&first,&second,&pair))
          return "source audit write failed";
      }
      if (reason) {
        result.rejected++;
        if (problem->record && problem->record(problem->context,"rejected",reason,attempted_stage,result.elapsed,h,
                                              failed_state,failed_rates,failed_update))
          return "source audit write failed";
        if (halvings == 8)
          return lip_floor_terminal(problem,"source retries exhausted",attempted_stage,result.elapsed,h,
                                    failed_state,failed_rates,failed_update);
        h *= 0.5;
        continue;
      }
      for (size_t n=0;n<LIP_FLOOR_ACCOUNTS;n++)
        lip_floor_sum(pair.transfer[n],&result.transfer[n],&errors[n]);
      if (last) result.transfer[LIP_FLOOR_LASER] = outer_laser;
      result.limited_stages += (first.transfer[LIP_FLOOR_WITHHELD] > 0.0) +
                               (second.transfer[LIP_FLOOR_WITHHELD] > 0.0);
      result.min_internal = fmin(result.min_internal,fmin(internal,fmin(next.internal_energy,internal_b)));
      result.min_temperature = fmin(result.min_temperature,fmin(temperature,fmin(next.temperature,temperature_b)));
      if (start.removal > 0.0) {
        result.max_relative_removal = fmax(result.max_relative_removal,start.removal/result.state.u[LIP_FLOOR_CU]);
        result.max_removed_fraction = fmax(result.max_removed_fraction,h*start.removal/result.state.u[LIP_FLOOR_CU]);
      }
      if (next.removal > 0.0) {
        result.max_relative_removal = fmax(result.max_relative_removal,next.removal/predictor.u[LIP_FLOOR_CU]);
        result.max_removed_fraction = fmax(result.max_removed_fraction,h*next.removal/predictor.u[LIP_FLOOR_CU]);
      }
      if (problem->record &&
          (problem->record(problem->context,"accepted-stage-0",NULL,0,result.elapsed,h,&result.state,&start,&first) ||
           problem->record(problem->context,"accepted-stage-1",NULL,1,result.elapsed,h,&predictor,&next,&second)))
        return "source audit write failed";
      lip_floor_sum(h,&result.covered,&time_error);
      result.elapsed = last ? interval : result.elapsed+h;
      result.accepted++;
      result.state = candidate;
      break;
    }
  }
  if (fabs(result.covered-interval) > 8.0*DBL_EPSILON*interval)
    return lip_floor_terminal(problem,"source interval coverage",0,result.elapsed,0.0,&result.state,NULL,NULL);
  *output = result;
  return NULL;
}

#endif
