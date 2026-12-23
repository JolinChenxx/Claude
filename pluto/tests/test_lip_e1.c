/* test_lip_e1.c -- E1 packet states. usage: test_lip_e1 eos.bin p0 Lv Tb R points.txt; lines "P T" or "K Ts p".
 * Output: "P code rho h a psat" or "K code M T rho u J h pvte". */
#include "../lip/lip_physics.h"
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv)
{
  LipEOS eos;
  char kind[2];
  double a, b;
  if (argc != 7 || lip_eos_init(&eos, argv[1])) return 2;
  LipSat s = {atof(argv[2]), atof(argv[3]), atof(argv[4]), atof(argv[5])};
  FILE *fp = fopen(argv[6], "r");
  if (!fp) return 3;
  while (fscanf(fp, "%1s %lf", kind, &a) == 2) {
    if (kind[0] == 'P') {
      LipPeState v = {0, 0, 0};
      int code = lip_pe_state(&eos, &s, a, &v);
      printf("P %d %.17g %.17g %.17g %.17g\n", code, v.rho, v.h, v.a, lip_psat(&s, a));
    } else {
      LipKnightState v;
      if (fscanf(fp, "%lf", &b) != 1) return 4;
      int code = lip_knight_state(&eos, &s, a, b, &v);
      printf("K %d %.17g %.17g %.17g %.17g %.17g %.17g %.17g\n", code, v.M, v.T, v.rho, v.u, v.J, v.h, v.pvte);
    }
  }
  fclose(fp);
  return 0;
}
