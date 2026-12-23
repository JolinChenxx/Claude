#ifndef LIP_G_H
#define LIP_G_H

#include "pluto.h"

#if EOS == PVTE_LAW
extern int lip_g_parabolic;
extern unsigned long lip_g_cap_hits, lip_g_vl_underflow;
extern unsigned long lip_g_retries, lip_g_depth, lip_g_plm[3];
extern double *lip_g_kface, *lip_g_cuface;
#if EOS == PVTE_LAW && THERMAL_CONDUCTION == RK_LEGENDRE
extern double *lip_rate_face_limiter, *lip_rate_face_heat_limiter;
extern double *lip_rate_face_energy, *lip_rate_face_copper;
extern int *lip_rate_face_wall;
int lip_rate_audit_enabled(void);
void lip_rate_audit_hydro(double inverse_hydro);
void lip_rate_audit_source(double inverse_source);
void lip_rate_audit_timestep(double cfl, double combined, double cap, double selected);
#endif

int lip_g_convert_array(double **, double **, int, int, uint16_t *);
int lip_g_pressure_temperature(const double *, double *);
int lip_g_pressure_state(const double *v);
void lip_g_summary(void);
void lip_g_attempt(int phase);   /* 0: remember the counters, 1: move everything counted since to the discarded attempts */
void lip_g_audit(const char *, const char *, const char *, int, int, int, const double *);
void lip_g_plm_event(int, int, int, const char *);
void lip_g_source_temperature(const double *, double *, int, int, Grid *);
const char *lip_g_source_status(const double *, double *, double *);
const char *lip_g_source_quality(const double *, double *, double *, int *);
int lip_g_hydro_c2p(Data_Arr u, Data_Arr v, uint16_t ***flag, RBox *box, Grid *grid);
#endif

#endif
