/* Spatter v0 (panel 1215): axisymmetric two-phase VOF of the Cu melt pool driven by the plume pressure (one-way).
 *
 * Basilisk C (http://basilisk.fr). Build: qcc -O2 -Wall crown.c -o crown -lm  (add -fopenmp for threads)
 * Run:   ./crown drive.bin melt_history.csv [maxlevel=11] [t_end_ns=800] [mode=A|B]
 *
 * Units: length 1 um, velocity 100 m/s, density 8000 kg/m^3 (liquid Cu = 1)
 *        -> time 10 ns, pressure rho U^2 = 80 MPa.
 * Axisymmetric (axi.h): x = axial coordinate z (target face at x = 0, plume side x > 0), y = radius r.
 *
 * Physics, no free parameter:
 * - Incompressible liquid Cu (rho 8000, mu 4e-3 Pa s, sigma 1.30 N/m: registry) and a light gas phase
 *   (rho_g = 1 kg/m^3, mu_g = 1e-4 Pa s: numerical stand-ins for the hot plume; their effect on the liquid is
 *   checked by halving/doubling, see the PREREG entry).
 * - Plume pressure on the liquid surface as an interfacial pressure jump (phi of iforce.h; tension.h adds sigma
 *   kappa on top):  p_liquid - p_gas = sigma kappa + p_ext.
 *     mode A: p_ext = p_wall(r, t) of the plume model (target-face feedback, it15), applied to interface cells
 *             below z = H_A (2 um) above the original face; ambient elsewhere.
 *     mode B: p_ext = PLUTO gas pressure p(z, r, t) of it15 interpolated at the interface cell (one-way, plume
 *             unchanged by the liquid).
 *   p_ext is the excess over ambient (1 atm), so the reference gas pressure is zero.
 * - Melt pool: the target model's melt history D(t) (area-mean depth), R(t) (melt radius), as a paraboloid
 *   d(r, t) = 2 D(t) (1 - r^2 / R(t)^2) (area mean = D). Cells below the face and outside d(r, t) are solid:
 *   velocity forced to zero every step (penalisation), volume fraction 1 (frozen Cu, not counted as liquid).
 *   The pool grows as the history says; cells become liquid when the paraboloid passes them.
 *
 * Output (every 10 ns of physical time): interface facets (facets_<t>.dat, x y pairs), fields on a uniform
 * grid (fields_<t>.bin: 5 doubles header n n x0 y0 h, then f, ux, uy, p, solid as float32 [y][x], 384^2 over the window x in [-16, 240], y in [0, 256] um),
 * and the log (crown.log: t_ns, liquid volume above the face, max height of liquid with f > 0.5, ejected mass,
 * number of detached liquid pieces, max height of the liquid connected to the pool).
 */
#include "axi.h"
#include "navier-stokes/centered.h"
#include "two-phase.h"
#include "navier-stokes/conserving.h"
#include "tension.h"
#include "tag.h"

u.n[right] = neumann (0.);
p[right] = dirichlet (0.);
u.n[top] = neumann (0.);
p[top] = dirichlet (0.);

#define UL 1e-6      /* m */
#define UV 100.0     /* m/s */
#define UT (UL/UV)   /* s */
#define UP (8000.0*UV*UV) /* Pa */
#define H_A 2.0      /* mode A: pressure applied to the interface below this height (um) */

int maxlevel = 11;
double t_end_ns = 800.;
char mode = 'A';
double tend_nd = 80.;   /* end time in code units (10 ns) */

/* drive: p_ext(t, [z,] r) in Pa on a regular grid. Binary layout (little-endian doubles):
   nt nz nr t0 dt z0 dz r0 dr  then nt*nz*nr values, r fastest. Mode A has nz = 1. */
static int nt, nz, nr;
static double t0d, dtd, z0d, dzd, r0d, drd;
static double * P = NULL;

static void load_drive (const char * fn) {
  FILE * fp = fopen (fn, "rb");
  if (!fp) { perror (fn); exit (1); }
  double h[9];
  if (fread (h, sizeof(double), 9, fp) != 9) { fprintf (stderr, "bad drive header\n"); exit (1); }
  nt = h[0], nz = h[1], nr = h[2]; t0d = h[3]; dtd = h[4]; z0d = h[5]; dzd = h[6]; r0d = h[7]; drd = h[8];
  size_t n = (size_t) nt*nz*nr;
  P = malloc (n*sizeof(double));
  if (fread (P, sizeof(double), n, fp) != n) { fprintf (stderr, "short drive file\n"); exit (1); }
  fclose (fp);
}

static double drive (double ts, double zum, double rum) { /* ts in s, z r in um -> Pa (excess) */
  double a = (ts - t0d)/dtd, b = nz > 1 ? (zum - z0d)/dzd : 0., c = (rum - r0d)/drd;
  if (a < 0) a = 0; if (a > nt - 1.000001) a = nt - 1.000001;
  if (b < 0) b = 0; if (b > nz - 1.000001) b = nz > 1 ? nz - 1.000001 : 0;
  if (c < 0) c = 0; if (c > nr - 1.000001) return 0.;
  int i = a, j = b, k = c; double wa = a - i, wb = b - j, wc = c - k, s = 0.;
  for (int di = 0; di < 2; di++)
    for (int dj = 0; dj < (nz > 1 ? 2 : 1); dj++)
      for (int dk = 0; dk < 2; dk++) {
        double w = (di ? wa : 1 - wa)*(nz > 1 ? (dj ? wb : 1 - wb) : 1.)*(dk ? wc : 1 - wc);
        s += w*P[((size_t)(i + di)*nz + (j + dj))*nr + (k + dk)];
      }
  return s;
}

/* melt history: t_ns, D_m, R_m (non-decreasing enforced) */
static int nm = 0;
static double * mt, * mD, * mR;
static void load_melt (const char * fn) {
  FILE * fp = fopen (fn, "r");
  if (!fp) { perror (fn); exit (1); }
  char line[256]; int cap = 1024; mt = malloc (cap*sizeof(double)); mD = malloc (cap*sizeof(double)); mR = malloc (cap*sizeof(double));
  if (!fgets (line, 256, fp)) exit (1);
  double a, b, c;
  while (fscanf (fp, "%lf,%lf,%lf", &a, &b, &c) == 3) {
    if (nm == cap) { cap *= 2; mt = realloc (mt, cap*sizeof(double)); mD = realloc (mD, cap*sizeof(double)); mR = realloc (mR, cap*sizeof(double)); }
    mt[nm] = a; mD[nm] = nm && b < mD[nm-1] ? mD[nm-1] : b; mR[nm] = nm && c < mR[nm-1] ? mR[nm-1] : c; nm++;
  }
  fclose (fp);
}
static void melt_at (double tns, double * D, double * R) {
  if (tns <= mt[0]) { *D = mD[0]*1e6; *R = mR[0]*1e6; return; }
  for (int i = 1; i < nm; i++)
    if (tns <= mt[i]) { double w = (tns - mt[i-1])/(mt[i] - mt[i-1]);
      *D = ((1 - w)*mD[i-1] + w*mD[i])*1e6; *R = ((1 - w)*mR[i-1] + w*mR[i])*1e6; return; }
  *D = mD[nm-1]*1e6; *R = mR[nm-1]*1e6;
}

scalar solid[];

static double pool_depth (double r, double D, double R) { return r < R ? 2.*D*(1. - sq(r/R)) : 0.; }

int main (int argc, char * argv[]) {
  if (argc < 3) { fprintf (stderr, "usage: crown drive.bin melt.csv [maxlevel] [t_end_ns] [A|B]\n"); return 1; }
  load_drive (argv[1]); load_melt (argv[2]);
  if (argc > 3) maxlevel = atoi (argv[3]);
  if (argc > 4) t_end_ns = atof (argv[4]);
  if (argc > 5) mode = argv[5][0];
  tend_nd = t_end_ns*1e-9/UT;
  size (256.);
  origin (-16., 0.);
  init_grid (1 << 8);
  rho1 = 1., rho2 = 1./8000.;             /* liquid, gas (1 kg/m^3) */
  mu1 = 4e-3/(8000.*UV*UL), mu2 = 1e-4/(8000.*UV*UL);
  f.sigma = 1.30/(UP*UL);
  DT = 0.01;                               /* 0.1 ns cap */
  run();
}

event init (t = 0) {
  /* t = 0: no melt yet; everything below the face is solid Cu */
  refine (x < 2. && x > -14. && y < 30. && level < maxlevel);
  fraction (f, -x);
  foreach() solid[] = x < 0.;
}

/* solid mask and melting, then interfacial pressure (runs before tension.h adds sigma kappa) */
event acceleration (i++) {
  double tns = t*UT*1e9, D, R;
  melt_at (tns, &D, &R);
  foreach() {
    solid[] = (x < 0. && x < -pool_depth (y, D, R)) ? 1. : 0.;
  }
  /* same convention as tension.h / reduced.h: whoever allocates phi first sets it, the others add */
  bool fresh = !f.phi.i;
  if (fresh) { scalar phi = new scalar; f.phi = phi; }
  scalar phi = f.phi;
  foreach() {
    bool itf = interfacial (point, f) && !solid[];
    double pe = 0.;
    if (itf)
      pe = ((mode == 'A') ? (x < H_A ? drive (t*UT, 0., y) : 0.) : drive (t*UT, x, y))/UP;
    if (fresh)
      phi[] = itf ? pe : nodata;
    else if (phi[] < nodata)
      phi[] += pe;
  }
}

/* penalisation: frozen solid */
event end_timestep (i++) {
  foreach()
    if (solid[]) { u.x[] = 0.; u.y[] = 0.; f[] = 1.; }
  boundary ({u.x, u.y, f});
}

event adapt (i++) {
  adapt_wavelet ({f, u.x, u.y}, (double[]){1e-3, 2e-2, 2e-2}, maxlevel, 6);
  /* the pool zone stays at the finest level: a flat, face-aligned interface carries no wavelet error but must
     receive the surface pressure */
  refine (y < 30. && x > -14. && x < 4. && level < maxlevel);
}

/* remove tiny satellite debris below the grid scale only for output accounting (no change to the solution) */
event logfile (t += 0.1; t <= tend_nd) { /* every 1 ns */
  static FILE * fp = NULL;
  if (!fp) { fp = fopen ("crown.log", "w"); fprintf (fp, "t_ns V_up_um3 H_um M_ej_ng n_drops H_conn_um\n"); }
  double V = 0., H = 0.;
  foreach(reduction(+:V) reduction(max:H))
    if (x > 0. && !solid[]) {
      V += f[]*dv()*2.*pi;          /* axi.h: dv() is r dr dz; times 2 pi */
      if (f[] > 0.5 && x > H) H = x;
    }
  /* connected liquid: tag every non-solid liquid region; the one that reaches into the pool (x < 0) is the
     connected crown/sheet; the others are detached drops or ligaments */
  scalar m[];
  foreach() m[] = (f[] > 1e-3 && !solid[]);
  int nd = tag (m);
  double lab = 0.;
  foreach(reduction(max:lab))
    if (x < -0.2 && m[] > lab) lab = m[];
  double Hc = 0.;
  foreach(reduction(max:Hc))
    if (lab > 0. && m[] == lab && f[] > 0.5 && x > Hc) Hc = x;
  fprintf (fp, "%g %g %g %g %d %g\n", t*UT*1e9, V, H, V*1e-18*8000.*1e12, lab > 0. ? nd - 1 : nd, Hc);
  fflush (fp);
}

event snapshots (t += 1.; t <= tend_nd) { /* every 10 ns */
  char name[80];
  int tns = (int) (t*UT*1e9 + 0.5);
  sprintf (name, "facets_%04d.dat", tns);
  FILE * fp = fopen (name, "w"); output_facets (f, fp); fclose (fp);
  sprintf (name, "fields_%04d.bin", tns);
  fp = fopen (name, "wb");
  int n = 384; double x0 = -16., y0 = 0., L = 256., h = L/n;
  double hdr[5] = {n, n, x0, y0, h}; fwrite (hdr, sizeof(double), 5, fp);
  scalar * list = {f, u.x, u.y, p, solid};
  for (scalar s in list)
    for (int j = 0; j < n; j++)
      for (int i = 0; i < n; i++) {
        float v = interpolate (s, x0 + (i + 0.5)*h, y0 + (j + 0.5)*h);
        fwrite (&v, sizeof(float), 1, fp);
      }
  fclose (fp);
}

event finish (t = tend_nd) {
  fprintf (stderr, "finished at %g ns\n", t*UT*1e9);
}
