/* ///////////////////////////////////////////////////////////////////// */
/*!
  \file
  \brief Reflect local 1D states across an internal boundary 

  This function should be called prior to any reconstruction 
  method in order to correctly symmetrize or anti-symmetrize 
  variables (\c sweep->v[]) across a fluid-solid interface boundary.
  Zones immediately to the left or to the right of an interface 
  are reconstructed in a symmetric way for all variables except 
  for the normal velocity which is anti-symmetric.
  
  \author A. Mignone (andrea.mignone@unito.it)
  \date   Aug 29 Dec, 2021

  \b References
*/
/* ///////////////////////////////////////////////////////////////////// */
#include "pluto.h"

#if INTERNAL_BOUNDARY_REFLECT == YES
extern double lip_wall_wn(int);
extern int lip_wall_table_on(void);
/* S-v1a mirror of the normal velocity in the wall frame; exact v1x4 negation for w = 0 (signed zero, astra 1217-D) */
static void mirror_vn(double *vv, int idx) { double w = lip_wall_wn(idx); if (w == 0.0) vv[VXn] *= -1.0; else vv[VXn] = 2.0*w - vv[VXn]; }
/* ********************************************************************* */
void FluidInterfaceBoundary(const Sweep *sweep, int beg, int end, Grid *grid)
/*! 
 *
 *
 *********************************************************************** */
{
  int i, i1, nv;
  int sbeg, send;
  int ngh = GetNghost();
  int npoints = grid->np_int[g_dir];
  int tab = lip_wall_table_on();
  if (tab) npoints = grid->np_tot[g_dir] - 1;   /* S-v1a (astra 1217-D B1): last valid sweep index; legacy bound kept otherwise */
  const State *stateC = &(sweep->stateC);
  static char *b;
  double **v;
  
  if (b == NULL) b = ARRAY_1D(NMAX_POINT, char);
  v  = stateC->v;
  
  for (i = MAX(beg-ngh, 0); i <= MIN(end+ngh, NMAX_POINT-1); i++){   /* lipsim v1x4: the fill loops read b[] up to NGHOST away */
    b[i] = (sweep->flag[i] & FLAG_INTERNAL_BOUNDARY);
  }

  for (i = beg; i <= end; i++){
    
  /* --------------------------------------------
     Fluid (i) | Solid (i+1) interface.
     Loop on solid cells and symmetrize profiles.
     -------------------------------------------- */
     
    if (!b[i] && b[i+1]){  /* Fluid (i) |  Solid (i+1) */
      sbeg = i+1;
      send = sbeg + ngh - 1;
      send = MIN(send, npoints);
      for (i1 = sbeg; i1 <= send; i1++){
        if (!b[i1]) break;   /* lipsim v1x4: fill solid cells only (thin walls) */
        if (tab && 2*sbeg-i1-1 < 0) break;
        NVAR_LOOP(nv) v[i1][nv] = v[2*sbeg-i1-1][nv];
        mirror_vn(v[i1], i1);
      } 
    }

  /* --------------------------------------------
     Solid (i) | Fluid (i+1) interface
     Loop on solid cells and symmetrize profiles.
     -------------------------------------------- */

    if (b[i] && !b[i+1]){   /* Solid (i) |  Fluid (i+1) */
      sbeg = i;
      send = sbeg - ngh + 1;
      send = MAX(send, 0);   /* lipsim v1x4: upstream had MAX(sbeg, 0) */
      for (i1 = sbeg; i1 >= send; i1--){
        if (!b[i1]) break;   /* lipsim v1x4: fill solid cells only (thin walls) */
        if (tab && 2*sbeg-i1+1 > npoints) break;   /* reflected source bounded too */
        NVAR_LOOP(nv) v[i1][nv] = v[2*sbeg-i1+1][nv];
        mirror_vn(v[i1], i1);
      } 
    }
  }
}      
#endif
