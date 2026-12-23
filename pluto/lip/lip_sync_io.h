/* lip_sync_io.h -- blocking client of lipsim.target.sync_server (PLUTO-independent; message layout in sync_server.py). */
#ifndef LIP_SYNC_IO_H
#define LIP_SYNC_IO_H
#include "lip_physics.h"

/* Per-column arrays of one request: interval means of TRANS, PWALL and BLOCKED (time fraction above the PE block pressure),
 * interval sums of the rest (fluences in J/m^2, ledgers in kg and J), and the column area in m^2. */
enum { SYNC_TRANS, SYNC_PWALL, SYNC_BLOCKED, SYNC_I_SURF, SYNC_I_TOP, SYNC_KNIGHT_KG, SYNC_PE_KG, SYNC_KNIGHT_J, SYNC_PE_J, SYNC_WALL_J,
       SYNC_COND_KG, SYNC_COND_J, SYNC_AREA, SYNC_NV };
enum { SYNC_WALL_HEAT = 1, SYNC_KNIGHT_SETTLE = 2 };   /* hello flags */
enum { SYNC_HELLO, SYNC_ROW, SYNC_FINAL };   /* message types; FINAL closes the ledgers after the last step */

/* Both return 0 on success, otherwise a code > 0 (see lip_sync_error). Row values enter s; D and R in m. */
int lip_sync_hello(int port, int rows, double dt, int flags, LipSrcTable *s, double *p_block, double *D, double *R);
/* steps: solver steps in the interval; held: 1 if it is empty and the means repeat the previous message */
int lip_sync_send(int type, int n, int nc, int steps, int held, const double t[3], const double *rc, const double *v,
                  LipSrcTable *s, double *D, double *R);
void lip_sync_alloc(LipSrcTable *s, int nt, int nr, int nf);   /* every value NaN until its row arrives */
const char *lip_sync_error(int code);

/* ---- E1 protocol (docs/E1_WIRE.md, field contract docs/E1_INTERFACE.md); its own magic, so R1 and E1 never pair. */
enum { E1_VERSION = 2 };
enum { E1_TS, E1_ALPHA, E1_TLIM, E1_RHO, E1_H, E1_CS, E1_JP, E1_NF };                     /* packet fields per ring */
enum { E1_K_KG, E1_K_J, E1_K_KIN, E1_P_KG, E1_P_J, E1_P_KIN, E1_C_KG, E1_C_J, E1_C_KIN, E1_W_J, E1_L_J, E1_OPEN,
       E1_PMEAN, E1_TRANS, E1_NQ };                                                       /* receipt fields per ring */
typedef struct { long long first, count, steps; double from, to, covered; } LipE1Span;    /* source segments, gas steps; s */
typedef struct { int nc, no; const double *x, *edge, *area; const int *col, *ring; } LipE1Map;   /* global columns, m; ordered overlaps, m^2 */
enum { E1_SEG_W, E1_SEG_CKG, E1_SEG_CJ, E1_SEG_CKIN, E1_SEG_NQ };                         /* per overlap of a segment record */
/* All return 0 or a code for lip_sync_error. Every byte sent goes to e1_receipts.bin, every byte received to e1_served.bin;
 * with replay the replies come from lip_tables/e1_served.bin and nothing is connected. The hello sends nc, x and edge of the map. */
int  lip_e1_hello(int port, int replay, int intervals, double dt, const LipSat *sat, const LipE1Map *map, int *nr, double **r, double *s, double *p_b);
int  lip_e1_overlaps(const LipE1Map *map);   /* rest of that answer: the server's overlaps must be those of the map */
/* Closes interval n (-1: none yet, only open[nr] and now[nc] count) and receives packet[E1_NF][nr] for n + 1 (not after the last) and D, R in m.
 * seg: span->count records {duration, p[nc], trans[nc], open[nc], [E1_SEG_NQ][no]}. */
int  lip_e1_settle(int n, int last, int nr, const LipE1Map *map, const LipE1Span *span, const double *receipt, const double *open,
                   const double *now, const double *seg, double *packet, double *D, double *R);
int  lip_e1_terminal(int n, double t, int count, const double *totals);   /* after the last hydro and RKL update */
void lip_e1_send_failure(void);   /* and closes the connection */
/* After the confirmed terminal message: stop sending, wait (if asked) until the server has closed too, close.
 * 1: the server closed in turn; -1: anything else; 0: there was no connection (replay). */
int  lip_e1_close(int wait);
const char *lip_e1_phase(int *receiving, long long bytes[2]);   /* where the exchange stands; bytes sent and received so far */
#endif
