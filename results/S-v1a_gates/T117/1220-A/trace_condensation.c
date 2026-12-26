#include "lip_tables.h"
#include <math.h>
#include <stdio.h>

static double specific_thermal(LipEOS *eos, double rho, double temperature)
{
  return lip_eos_e(eos,rho,temperature,1.0) +
         0.5*lip_eos_p(eos,rho,temperature,1.0)/rho;
}

int main(int argc, char **argv)
{
  LipEOS eos;
  if (argc != 2 || lip_eos_init(&eos,argv[1])) return 1;
  const double minimum = pow(10.0,eos.tab.ax[0][0]);
  const double old_minimum = 1e-5;
  const struct { int dump; double rho, fraction, temperature; } samples[] = {
    {18,4.420948045812349,1.7049875701253736e-6,1357.7967565112165},
    {19,4.259037640501207,2.0603172240324187e-6,1330.295879228487}
  };
  puts("dump,bulk_rho,Cu_fraction,temperature,Cu_rho,new_lookup,old_lookup,new_J_per_kg,old_J_per_kg,relative_change");
  for (size_t i=0; i<sizeof samples/sizeof samples[0]; ++i) {
    const double copper = samples[i].rho*samples[i].fraction;
    const double current = fmax(copper,minimum), legacy = fmax(copper,old_minimum);
    const double a = specific_thermal(&eos,current,samples[i].temperature);
    const double b = specific_thermal(&eos,legacy,samples[i].temperature);
    if (!isfinite(a) || !isfinite(b) || b == 0.0) return 1;
    printf("%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",
           samples[i].dump,samples[i].rho,samples[i].fraction,samples[i].temperature,
           copper,current,legacy,a,b,(a-b)/b);
  }
  lip_table_free(&eos.tab);
  return 0;
}
