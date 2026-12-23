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
#include "lip_e1.h"

#if INTERNAL_BOUNDARY_REFLECT == YES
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
  const State *stateC = &(sweep->stateC);
  static char *b;
  double **v;
  
  if (b == NULL) b = ARRAY_1D(NMAX_POINT, char);
  v  = stateC->v;
  
  for (i = MAX(beg-ngh, 0); i <= MIN(end+ngh, NMAX_POINT-1); i++){   /* lipsim v1x4: the fill loops read b[] up to NGHOST away */
    b[i] = (sweep->flag[i] & FLAG_INTERNAL_BOUNDARY);
  }

  if (lip_e1_on()) {
  /* lipsim E1: one mirror layer on each side of a wall is all the linear stencil reads, and i = beg-1, end+1 complete the cells
     next to a rank boundary. With the loop below, a wall one cell away from the boundary gave the two ranks different slopes in
     the cell they share, hence different fluxes through the same face: mass and energy were lost (test_e1_gas.py, test_ranks). */
    for (i = beg - 1; i <= end + 1; i++) {
      const int solid = b[i] ? i : i + 1, fluid = b[i] ? i + 1 : i;
      if (!b[i] == !b[i + 1]) continue;
      NVAR_LOOP(nv) v[solid][nv] = v[fluid][nv];
      v[solid][VXn] *= -1.0;
    }
    return;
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
        NVAR_LOOP(nv) v[i1][nv] = v[2*sbeg-i1-1][nv];
        v[i1][VXn] *= -1.0;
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
        NVAR_LOOP(nv) v[i1][nv] = v[2*sbeg-i1+1][nv];
        v[i1][VXn] *= -1.0;
      } 
    }
  }
}      
#endif
