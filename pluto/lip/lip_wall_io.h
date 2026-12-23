/* lip_wall_io.h -- PLUTO side of lip_wall.h: option file, side table, heat record walljump.bin. */
#ifndef LIP_WALL_IO_H
#define LIP_WALL_IO_H
#include "lip_glue.h"
#include "lip_wall.h"
int    lip_wall_on(void);
/* molecular share of the conductivity at this state (0: the cell keeps the law without a jump) */
double lip_wall_share(double rho, double T, double Y);
/* applied heat into the gas [J/m^3] for floor cell i with support temperature Tw; books it */
double lip_wall_cell(int i, double rho, double T, double Y, double vz, double kappa, double Tw, double dt, double dz, double dV, double available);
/* heat gas -> floor of a cell without molecular channel [J], applied and withheld */
void   lip_wall_book_other(int i, double T, double Tw, double J, double held);
void   lip_wall_bins(Grid *grid, double dt);                    /* end of LipSource: add the step to walljump.bin */
#endif
