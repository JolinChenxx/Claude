/* lip_e1.h -- E1 exchange with the receding target: segments of the source step, overlap-wise surface transfers, receipts and
 * ledgers (results/SYNC_1223/astra_1223G_energy_spec.md, docs/E1_INTERFACE.md, docs/E1_WIRE.md). Active only when
 * lip_tables/e1.txt exists; every function is then collective in the order LipSource calls it. SI units unless noted. */
#ifndef LIP_E1_H
#define LIP_E1_H
#include "lip_glue.h"

int  lip_e1_on(void);
int  lip_e1_dark(void);                    /* test builds only: no radiation */
void lip_e1_init(void);                    /* checks the input deck, connects */
int  lip_e1_geom(double t_ns, double *D, double *R);   /* um, latest committed knot at or before t; 0 when off */

/* One source step [g_time, g_time + dt] (ns) is cut at every exchange knot. At offset off: exchange if an interval has just been
 * completed, then return in *len the length of the next segment; the return value is 1 for the last one. */
int  lip_e1_segment(Grid *grid, double dt, double off, double *len);
void lip_e1_sample(const double *trans, const double *pw, Grid *grid, double len);   /* end of a segment */
void lip_e1_walls(Grid *grid);             /* after lip_apply_walls: log the applied mask */

double lip_e1_absorptance(int i);          /* area-weighted over the rings under column i; zero outside the target */
void   lip_e1_laser(int i, double I_s, double dt);

typedef struct { int i; double dt, rho, T, Y, p, kappa, dz, V, available; } LipE1Cell;  /* pre-source state; available: J/m^3 */
typedef struct { double m, mY, pr, pz, E; } LipE1Cons;                                  /* per m^3, updated in place */
typedef struct { double K_kg, K_J, P_kg, P_J, P_kin, veto_kg, C_kg, C_J, W_J, cond_rate; } LipE1Sum;   /* cond_rate: unlimited, kg/m^2/s */
void   lip_e1_surface(const LipE1Cell *c, LipE1Cons *u, LipE1Sum *sum);   /* wall heat, Knight, phase explosion, condensation */

void lip_e1_clamp(int code, double lost_J);             /* temperature inversion of a source update left the table */
void lip_e1_repair(int code, double rho);               /* same in ConsToPrim (internal_energy.c); density outside the table */
void lip_e1_wall_speed(const Sweep *sweep, double *cmax, int beg, int end);   /* update_stage.c: faces shared with solid ghost cells */
void lip_e1_flux_hydro(const Sweep *sweep, int beg, int end, double dt, Grid *grid);        /* update_stage.c */
void lip_e1_flux_heat(int nv, const double *fA, int beg, int end, const Data *d, Grid *grid);   /* tc_rhs.c, F = +k grad T */
void lip_e1_flux_rkl(int stage, double mu, double nu, double a, double g);                  /* rkl.c; stage 0 commits */
extern double *lip_e1_dhfy;                             /* tc_flux.c: dh F_Y per face of the current line, NULL when off */

/* cumulative local sums kept by LipSource */
typedef struct { double L_inc, L_g, L_esc, R_g, R_withheld, D_kg, D_J; } LipE1Own;
void lip_e1_analysis(const Data *d, Grid *grid, const LipE1Own *own);     /* e1_ledger.csv; terminal message after the last step */
#endif
