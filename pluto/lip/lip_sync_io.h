/* lip_sync_io.h -- blocking client of lipsim.target.sync_server (PLUTO-independent; message layout in sync_server.py). */
#ifndef LIP_SYNC_IO_H
#define LIP_SYNC_IO_H
#include "lip_physics.h"

/* Per-column arrays of one request: interval means of TRANS, PWALL and BLOCKED (time fraction above the PE block pressure),
 * interval sums of the rest (fluences in J/m^2, ledgers in kg and J), and the column area in m^2. */
enum { SYNC_TRANS, SYNC_PWALL, SYNC_BLOCKED, SYNC_I_SURF, SYNC_I_TOP, SYNC_KNIGHT_KG, SYNC_PE_KG, SYNC_KNIGHT_J, SYNC_PE_J, SYNC_WALL_J,
       SYNC_COND_KG, SYNC_COND_J, SYNC_AREA, SYNC_NV };
enum { SYNC_WALL_HEAT = 1, SYNC_KNIGHT_SETTLE = 2, SYNC_ROLLBACK = 4 };   /* hello flags */
enum { SYNC_HELLO, SYNC_ROW, SYNC_FINAL, SYNC_TRIAL };   /* message types; FINAL closes the ledgers after the last step */

/* Both return 0 on success, otherwise a code > 0 (see lip_sync_error). Row values enter s; D and R in m. */
int lip_sync_hello(int port, int rows, double dt, int flags, LipSrcTable *s, double *p_block, double *D, double *R);
/* steps: solver steps in the interval; held: 1 if it is empty and the means repeat the previous message */
int lip_sync_send(int type, int n, int nc, int steps, int held, const double t[3], const double *rc, const double *v,
                  LipSrcTable *s, double *D, double *R);
/* Rollback: the means and sums of one trial of the interval of rows first..n; moves: signature of the wall transitions. *again = 0: accepted.
 * 1: rows first..n are new in s, D[k] and R[k] belong to row first + k. */
int lip_sync_send_trial(int n, int first, int trial, unsigned long long moves, int nc, int steps, const double t[3], const double *rc,
                        const double *v, LipSrcTable *s, int *again, double *D, double *R);
void lip_sync_alloc(LipSrcTable *s, int nt, int nr, int nf);   /* every value NaN until its row arrives */
const char *lip_sync_error(int code);
#endif
