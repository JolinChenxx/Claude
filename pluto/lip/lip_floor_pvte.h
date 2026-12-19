#ifndef LIP_FLOOR_PVTE_H
#define LIP_FLOOR_PVTE_H

#include "lip_floor_integrator.h"
#include "lip_glue.h"
#include "lip_g.h"

typedef struct {
  double preserved[NVAR];
  double dz, surface_temperature;
  int wall_enabled, condensation_enabled, evaporation_veto;
  int conductivity_field, radiation_field;
} LipFloorPVTE;

static inline void lip_floor_code_state(const LipFloorPVTE *cell, const LipFloorState *state,
                                        double *code)
{
  memcpy(code,cell->preserved,sizeof cell->preserved);
  code[RHO] = state->u[LIP_FLOOR_RHO]/LIP_RHO_SI;
  code[TRC] = state->u[LIP_FLOOR_CU]/LIP_RHO_SI;
  code[MX1] = state->u[LIP_FLOOR_PR]/(LIP_RHO_SI*LIP_VEL_SI);
  code[MX2] = state->u[LIP_FLOOR_PZ]/(LIP_RHO_SI*LIP_VEL_SI);
  code[ENG] = state->u[LIP_FLOOR_ENERGY]/LIP_PRS_SI;
}

static inline const char *lip_floor_pvte_status(void *context, const LipFloorState *state,
                                                double *temperature, double *internal, int *quality)
{
  const LipFloorPVTE *cell = context;
  double code[NVAR], primitive[NVAR];
  lip_floor_code_state(cell,state,code);
  const char *reason = quality ? lip_g_source_quality(code,primitive,temperature,quality) :
                                lip_g_source_status(code,primitive,temperature);
  if (reason) return reason;
  const double momentum_axis = cell->preserved[MX3]*LIP_RHO_SI*LIP_VEL_SI;
  const double pr = state->u[LIP_FLOOR_PR], pz = state->u[LIP_FLOOR_PZ];
  *internal = state->u[LIP_FLOOR_ENERGY] -
              (pr*pr+pz*pz+momentum_axis*momentum_axis)/(2.0*state->u[LIP_FLOOR_RHO]);
  return NULL;
}

static inline const char *lip_floor_pvte_validate(void *context, const LipFloorState *state,
                                                  double *temperature, double *internal)
{
  return lip_floor_pvte_status(context,state,temperature,internal,NULL);
}

static inline double lip_floor_cv_towards(double density, double temperature,
                                          double surface_temperature, double fraction)
{
  const double *axis = lip_eos.tab.ax[1];
  const int last = lip_eos.tab.n[1]-1;
  const double logged_temperature = log10(temperature);
  int lower = 0;
  while (lower+1 < last && (axis[lower+1] < logged_temperature ||
         (axis[lower+1] == logged_temperature && surface_temperature > temperature))) lower++;
  const double lo = lip_eos_e(&lip_eos,density,pow(10.0,axis[lower]),fraction);
  const double hi = lip_eos_e(&lip_eos,density,pow(10.0,axis[lower+1]),fraction);
  return lip_eos_e(&lip_eos,density,temperature,fraction)*
         (log10(hi)-log10(lo))/((axis[lower+1]-axis[lower])*temperature);
}

static inline const char *lip_floor_pvte_rates(void *context, const LipFloorState *state,
                                               double temperature, double internal,
                                               LipFloorRates *rates)
{
  const LipFloorPVTE *cell = context;
  const double density = state->u[LIP_FLOOR_RHO];
  const double fraction = fmin(1.0,fmax(0.0,state->u[LIP_FLOOR_CU]/density));
  const double logged_density = log10(density), logged_temperature = log10(temperature);
  const double surface = cell->surface_temperature;
  if (!(cell->dz > 0.0) || !isfinite(cell->dz) || !(surface > 0.0) || !isfinite(surface) ||
      cell->radiation_field < 0 || (cell->wall_enabled && cell->conductivity_field < 0))
    return "invalid floor inputs";
  rates->internal_energy = internal;
  rates->temperature = temperature;
  rates->radiation = 4.0*CONST_PI*lip_interp(&lip_opt,cell->radiation_field,
                                            logged_density,logged_temperature,fraction,1);
  rates->floor_energy = density*lip_eos_e(&lip_eos,density,g_inputParam[T_FLOOR],fraction);
  if (cell->wall_enabled) {
    const double logged_surface = log10(surface);
    if (logged_surface < lip_eos.tab.ax[1][0] || logged_surface > lip_eos.tab.ax[1][lip_eos.tab.n[1]-1])
      return "surface temperature outside EOS";
    const double conductivity = lip_interp(&lip_opt,cell->conductivity_field,
                                            logged_density,logged_temperature,fraction,1);
    if (!isfinite(conductivity) || conductivity < 0.0) return "invalid conductivity";
    rates->wall = 2.0*conductivity*(surface-temperature)/(cell->dz*cell->dz);
    if (rates->wall != 0.0) {
      const double energy = lip_eos_e(&lip_eos,density,temperature,fraction);
      rates->wall_gap = density*fabs(lip_eos_e(&lip_eos,density,surface,fraction)-energy);
      if (fabs(surface-temperature) <= 1e-7*fmax(surface,temperature)) {
        const double cv = lip_floor_cv_towards(density,temperature,surface,fraction);
        rates->wall_time = density*cv*cell->dz*cell->dz/(2.0*conductivity);
        rates->wall_gap = density*cv*fabs(surface-temperature);
      } else rates->wall_time = rates->wall_gap/fabs(rates->wall);
    }
  }
  if (cell->condensation_enabled && !cell->evaporation_veto && fraction > 1e-6) {
    const double gas_constant = 1.380649e-23/(63.546*1.66053906660e-27);
    const double psat = g_inputParam[P_AMB]*exp((g_inputParam[DROP_LV]/gas_constant)*
                         (1.0/g_inputParam[COND_TB]-1.0/surface));
    const double copper_density = density*fraction;
    const double outgoing = copper_density*sqrt(gas_constant*temperature/(2.0*CONST_PI));
    const double incoming = psat/sqrt(2.0*CONST_PI*gas_constant*surface);
    if (!isfinite(outgoing) || !isfinite(incoming)) return "invalid Hertz-Knudsen rate";
    const double driver = outgoing-incoming;
    rates->removal_eligible = 1;
    rates->signed_removal = g_inputParam[COND_SIG]*driver/cell->dz;
    if (!isfinite(rates->signed_removal)) return "invalid Hertz-Knudsen rate";
    rates->removal = fmax(0.0,rates->signed_removal);
    if (rates->removal > 0.0) {
      const double lookup = fmax(copper_density,pow(10.0,lip_eos.tab.ax[0][0]));
      rates->specific_thermal = lip_eos_e(&lip_eos,lookup,temperature,1.0) +
                                0.5*lip_eos_p(&lip_eos,lookup,temperature,1.0)/lookup;
    }
  }
  return NULL;
}

#endif
