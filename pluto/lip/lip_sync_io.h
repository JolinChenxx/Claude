/* lip_sync_io.h -- blocking client of lipsim.target.sync_server (PLUTO-independent; message layout in sync_server.py). */
#ifndef LIP_SYNC_IO_H
#define LIP_SYNC_IO_H
#include "lip_physics.h"

/* Per-column arrays of one request: interval means of TRANS, PWALL and BLOCKED (time fraction above the PE block pressure),
 * interval sums of the rest (fluences in J/m^2, ledgers in kg and J), and the column area in m^2. */
enum { SYNC_TRANS, SYNC_PWALL, SYNC_BLOCKED, SYNC_I_SURF, SYNC_I_TOP, SYNC_KNIGHT_KG, SYNC_PE_KG, SYNC_WALL_J, SYNC_COND_KG,
       SYNC_COND_J, SYNC_AREA, SYNC_NV };
enum { SYNC_HELLO, SYNC_ROW, SYNC_FINAL };   /* message types; FINAL closes the ledgers after the last step */

/* Both return 0 on success, otherwise a code > 0 (see lip_sync_error). Row values enter s; D and R in m. */
int lip_sync_hello(int port, int rows, double dt, int wall_heat, LipSrcTable *s, double *p_block, double *D, double *R);
int lip_sync_send(int type, int n, int nc, int samples, const double t[3], const double *rc, const double *v,
                  LipSrcTable *s, double *D, double *R);
void lip_sync_alloc(LipSrcTable *s, int nt, int nr, int nf);   /* every value NaN until its row arrives */
const char *lip_sync_error(int code);
#endif
