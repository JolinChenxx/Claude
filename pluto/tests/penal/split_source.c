/* Test replacement: only the penalisation, at the place and with the arguments it has at the end of LipSource. */
#include "pluto.h"
#ifndef NO_PENAL
#include "lip_penal.h"
#endif
void SplitSource(Data *d, double dt, timeStep *Dts, Grid *grid)
{
  (void)d; (void)dt; (void)Dts; (void)grid;
#ifndef NO_PENAL
  lip_penal_step(d, dt, grid);
#endif
}
