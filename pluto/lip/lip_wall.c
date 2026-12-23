/* lip_wall.c -- see lip_wall.h. */
#include "lip_wall.h"
#include <math.h>

double lip_wall_hfm(double alpha, double T, const double n[3])
{
  const double kB = 1.380649e-23, amu = 1.66053906660e-27, pi = 3.14159265358979323846;   /* registry k_B, amu */
  const double A[3] = {2 * 14.007, 2 * 15.999, 14.007 + 15.999};                          /* registry atomic_weights_air */
  double h = 0.0;
  for (int s = 0; s < 3; s++) if (n[s] > 0.0) h += n[s] * sqrt(kB * T / (2.0 * pi * A[s] * amu)) * 3.0 * kB;
  return 2.0 * alpha / (2.0 - alpha) * h;
}

double lip_wall_series(double km, double hfm, double delta)
{
  return km > 0.0 && hfm > 0.0 ? 1.0 / (delta / km + 1.0 / hfm) : 0.0;
}

int lip_wall_step(const LipEOS *eos, double rho, double T, double Y, int n, const double *Tw, const double *am, const double *ao,
                  double available, double *Wm, double *Wo, double *Tnew, double *scale)
{
  double lo = T, hi = T, e0 = lip_eos_e(eos, rho, T, Y), a = 0.0, net = 0.0;
  for (int i = 0; i < n; i++) {
    a += am[i] + ao[i];
    if (am[i] + ao[i] > 0.0) { lo = fmin(lo, Tw[i]); hi = fmax(hi, Tw[i]); }
  }
  *Tnew = T; *scale = 1.0;
  if (a > 0.0 && hi > lo) {
    if (hi - lo > 1e-9 * hi && !(lip_eos_e(eos, rho, hi, Y) > lip_eos_e(eos, rho, lo, Y))) return 1;   /* num: e not resolved closer */
    for (;;) {                                 /* bisection to round-off: e rises with T, so the root is unique */
      double Tn = 0.5 * (lo + hi), f = rho * (lip_eos_e(eos, rho, Tn, Y) - e0);
      if (Tn <= lo || Tn >= hi) break;
      for (int i = 0; i < n; i++) f += (am[i] + ao[i]) * (Tn - Tw[i]);
      if (f > 0.0) hi = Tn; else lo = Tn;
    }
    *Tnew = 0.5 * (lo + hi);
  }
  for (int i = 0; i < n; i++) {
    Wm[i] = am[i] * (Tw[i] - *Tnew);
    Wo[i] = ao[i] * (Tw[i] - *Tnew);
    net -= Wm[i] + Wo[i];
  }
  if (net > available) {
    *scale = available / net;
    for (int i = 0; i < n; i++) { Wm[i] *= *scale; Wo[i] *= *scale; }
  }
  return 0;
}
