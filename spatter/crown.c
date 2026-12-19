/* Spatter v0 (panel 1215): axisymmetric two-phase VOF of the Cu melt pool driven by the plume pressure (one-way).
 *
 * Basilisk C (http://basilisk.fr). Build: qcc -O2 -Wall crown.c -o crown -lm  (add -fopenmp for threads)
 * Run:   ./crown drive.bin melt_history.csv [maxlevel=12] [t_end_ns=800] [A|B|C] [H_A_um=2] [rho_gas=1]
 *        mode C also needs env CROWN_GAS (gas table, NaN = wall) and CROWN_CRATER (it15 crater.txt); see load_gas()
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

int maxlevel = 12;
double t_end_ns = 800.;
char mode = 'A';
double H_A = 2.0;       /* mode A: pressure applied to interface cells below this height (um); declared, bracket 1/2/4 */
double rho_gas = 1.0;
#ifndef ALPHA_SOLID
# define ALPHA_SOLID 1e-6    /* 1/rho on wall faces relative to the liquid; bracket 1e-5 (compile -DALPHA_SOLID=1e-5) */
#endif   /* kg/m^3, numerical gas stand-in; declared bracket 0.5/2 */
#ifndef DTCAP
# define DTCAP 0.01          /* time-step cap in code units (0.01 = 0.1 ns); numerical robustness bracket via -DDTCAP */
#endif
double LDOM = 512.;     /* domain size (um) */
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

/* mode C (panel 1216 W3, PREREG S-v1 mode-C amendment): hybrid pressure. Below the original face (x < 0), the face
   drive as in mode A. Above it, the it15 gas pressure on the GAS SIDE of the interface: march from the interface
   along its unit normal (pointing into the gas) in steps of MC_STEP um up to MC_LMAX um, and take the first point
   where the PLUTO gas is valid. Frame: z_P = z_V + D_P(t), with D_P from the it15 crater.txt. Wall cells are NaN in
   the gas table. No valid gas point: zero pressure, booked in modeC.log. Never clamped to a nearby row.
   Gas table: env CROWN_GAS (same binary layout as the drive, NaN = wall). Crater: env CROWN_CRATER (t_ns D_um R_um). */
#define MC_STEP 0.25
#define MC_LMAX 8.0
static int gnt, gnz, gnr;
static double gt0, gdt, gz0, gdz, gr0, gdr;
static double * G = NULL;
static int ncr = 0;
static double crt[8192], crD[8192], crR[8192];
/* ledger (astra 1216-E): reconstructed interface length x radius (um^2, per radian) above the face branch: total,
   invalid, far field (outside the table, zero excess by registration); face branch; mean march distance; the
   solver time of the sampling step */
static double A_tot = 0., A_bad = 0., A_far = 0., A_face = 0., S_mean = 0., T_samp = 0.;

static void load_gas (void) {
  const char * fn = getenv ("CROWN_GAS"), * fc = getenv ("CROWN_CRATER");
  if (!fn || !fc) { fprintf (stderr, "mode C needs CROWN_GAS and CROWN_CRATER\n"); exit (1); }
  FILE * fp = fopen (fn, "rb");
  if (!fp) { perror (fn); exit (1); }
  double h[9];
  if (fread (h, sizeof(double), 9, fp) != 9) { fprintf (stderr, "bad gas header\n"); exit (1); }
  gnt = h[0], gnz = h[1], gnr = h[2]; gt0 = h[3]; gdt = h[4]; gz0 = h[5]; gdz = h[6]; gr0 = h[7]; gdr = h[8];
  if (gnt < 2 || gnz < 2 || gnr < 2 || !(gdt > 0.) || !(gdz > 0.) || !(gdr > 0.)) {
    fprintf (stderr, "bad gas table dimensions\n"); exit (1);
  }
  size_t n = (size_t) gnt*gnz*gnr;
  G = malloc (n*sizeof(double));
  if (fread (G, sizeof(double), n, fp) != n) { fprintf (stderr, "short gas file\n"); exit (1); }
  fclose (fp);
  fp = fopen (fc, "r");
  if (!fp) { perror (fc); exit (1); }
  while (ncr < 8192 && fscanf (fp, "%lf %lf %lf", &crt[ncr], &crD[ncr], &crR[ncr]) == 3) ncr++;
  fclose (fp);
  if (ncr < 2) { fprintf (stderr, "crater table needs >= 2 rows\n"); exit (1); }
  for (int q = 1; q < ncr; q++)
    if (!(crt[q] > crt[q-1]) || crD[q] < 0. || crR[q] < 0.) { fprintf (stderr, "crater table row %d invalid\n", q); exit (1); }
  if (gt0*1e9 > 0.5 || (gt0 + (gnt - 1)*gdt)*1e9 < t_end_ns - 1e-6) {
    fprintf (stderr, "gas table time range [%g, %g] ns does not cover [0, %g] ns\n", gt0*1e9, (gt0 + (gnt - 1)*gdt)*1e9, t_end_ns);
    exit (1);
  }
  fprintf (stderr, "mode C: gas table %d x %d x %d (dz %g dr %g um, dt %g ns), crater %d rows\n", gnt, gnz, gnr, gdz, gdr,
           gdt*1e9, ncr);
}

static double crater_lin (const double * v, double tns) {
  if (tns <= crt[0]) return v[0];
  for (int n = 1; n < ncr; n++)
    if (tns <= crt[n]) return v[n-1] + (tns - crt[n-1])/(crt[n] - crt[n-1])*(v[n] - v[n-1]);
  return v[ncr-1];
}
static double crater_DP (double tns) { return crater_lin (crD, tns); }
static double crater_RP (double tns) { return crater_lin (crR, tns); }

/* gas excess pressure (Pa) at PLUTO (z, r) and time ts (s): trilinear over valid corners only. Returns 0 and
   sets *ok = 0 if all corners are walls or z < 0; outside the table (far field) it returns 0 with *ok = 1. */
static double gas (double ts, double zP, double r, int * ok, int * far) {
  *ok = 1; *far = 0;
  if (zP < 0.) { *ok = 0; return 0.; }
  /* astra 1216-E B2: a query inside the it15 ring wall is never gas, whatever its corners say */
  double tns = ts*1e9, D = crater_DP (tns), R = crater_RP (tns);
  if (D > 0. && R > 0. && zP < D && r >= R && r < R + (D > 0.5 ? D : 0.5)) { *ok = 0; return 0.; }
  double a = (ts - gt0)/gdt, b = (zP - gz0)/gdz, c = (r - gr0)/gdr;
  if (b > gnz - 1 + 1e-9 || c > gnr - 1 + 1e-9) { *far = 1; return 0.; }   /* registered far field: zero excess */
  if (a > gnt - 1 + 1e-6) { *ok = 0; return 0.; }                           /* never past the table end */
  if (a < 0) a = 0; if (a > gnt - 1.000001) a = gnt - 1.000001;
  if (b < 0) b = 0; if (b > gnz - 1.000001) b = gnz - 1.000001;
  if (c < 0) c = 0; if (c > gnr - 1.000001) c = gnr - 1.000001;
  int i = a, j = b, k = c; double wa = a - i, wb = b - j, wc = c - k, s = 0., ws = 0.;
  for (int di = 0; di < 2; di++)
    for (int dj = 0; dj < 2; dj++)
      for (int dk = 0; dk < 2; dk++) {
        double v = G[((size_t)(i + di)*gnz + (j + dj))*gnr + (k + dk)];
        if (isnan (v)) continue;
        double w = (di ? wa : 1 - wa)*(dj ? wb : 1 - wb)*(dk ? wc : 1 - wc);
        s += w*v; ws += w;
      }
  if (ws < 1e-12) { *ok = 0; return 0.; }
  return s/ws;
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
/* CROWN_DIAG=<t0_ns>: diagnostics only (no effect on the solution). pediag holds the external jump pe (Pa) set on
   interfacial cells by the acceleration event, nodata elsewhere (|v| >= 1e20 counts as unset: mesh adaptation
   interpolates nodata into near-nodata values). */
static double diag_t0 = -1.;
/* CROWN_NOBUB=1 (numerical regularisation, PREREG mode C amendment 2): every step, enclosed gas pockets (gas regions
   other than the largest, exterior one; Basilisk remove_droplets(f, -1, 1e-4, bubbles = true)) are filled with
   liquid. An incompressible gas pocket a few cells across has no physical pressure here, and its collapse made the
   pressure Poisson solve diverge (F_L12 mode C, 262 ns). The added liquid volume is booked in V_bub (um^3). */
static int nobub = 0;
static double V_bub = 0.;
/* astra 1217-C follow-up (PREREG mode C amendment 3): three independent F controls, each off by default.
   CROWN_NOBUB=2      fill only UNDERRESOLVED ENCLOSED gas components. Gas = !solid && 1-f > 1e-4, tagged; a component
                      touching the open top (x) or side (r) boundary is exterior and never filled; an enclosed one is
                      filled only if its bounding box is <= NB*Delta_min in both directions (CROWN_NOBUB_N, default 4).
                      Resolved enclosed cavities are kept and counted. Added liquid volume, axial momentum, |momentum|
                      and kinetic energy (density change times the cell velocity, code units) are booked.
   CROWN_EXTONLY=1    keep pockets; mode C applies no plume pressure on interface cells whose gas neighbours all belong
                      to enclosed components (surface tension unchanged); booked as A_encl.
   CROWN_JETREF=1     keep pockets and forcing; force maxlevel in the axial jet strip r < 6 um, 0 < z < 150 um. */
static int extonly = 0, jetref = 0, nb_n = 4;
static double P_bub = 0., Pabs_bub = 0., K_bub = 0., V_keep = 0., A_encl = 0.;
static long n_fill = 0, n_keep_max = 0, n_keep_solid = 0;
scalar extg[];
scalar pediag[];
static double V_fix = 0.;     /* ledger: volume changed by the frozen-copper overwrite (um^3, should stay ~0) */

static double pool_depth (double r, double D, double R) { return r < R ? 2.*D*(1. - sq(r/R)) : 0.; }

int main (int argc, char * argv[]) {
  if (argc < 3) {
    fprintf (stderr, "usage: crown drive.bin melt.csv [maxlevel] [t_end_ns] [A|B] [H_A_um] [rho_gas]\n");
    return 1;
  }
  load_drive (argv[1]); load_melt (argv[2]);
  if (argc > 3) maxlevel = atoi (argv[3]);
  if (argc > 4) t_end_ns = atof (argv[4]);
  if (argc > 5) mode = argv[5][0];
  if (argc > 6) H_A = atof (argv[6]);
  if (argc > 7) rho_gas = atof (argv[7]);
  if (mode == 'B' && nz < 2) { fprintf (stderr, "mode B needs a (t, z, r) drive (nz > 1)\n"); return 1; }
  if ((mode == 'A' || mode == 'C') && nz != 1) { fprintf (stderr, "modes A and C need a face drive (nz = 1)\n"); return 1; }
  if (mode == 'C') load_gas ();
  { const char * ed = getenv ("CROWN_DIAG"); if (ed) diag_t0 = atof (ed); }
  { const char * eb = getenv ("CROWN_NOBUB"); nobub = eb ? atoi (eb) : 0; if (nobub) fprintf (stderr, "crown: CROWN_NOBUB %d\n", nobub); }
  { const char * en = getenv ("CROWN_NOBUB_N"); if (en) nb_n = atoi (en); }
  { const char * ee = getenv ("CROWN_EXTONLY"); extonly = ee && atoi (ee) > 0; if (extonly) fprintf (stderr, "crown: CROWN_EXTONLY on\n"); }
  { const char * ej = getenv ("CROWN_JETREF"); jetref = ej && atoi (ej) > 0; if (jetref) fprintf (stderr, "crown: CROWN_JETREF on\n"); }
  if (nobub == 2) fprintf (stderr, "crown: NOBUB_N %d (fill enclosed gas components with bbox <= %d Delta_min)\n", nb_n, nb_n);
  tend_nd = t_end_ns*1e-9/UT;
  size (LDOM);
  origin (-16., 0.);
  init_grid (1 << 8);
  rho1 = 1., rho2 = rho_gas/8000.;
  mu1 = 4e-3/(8000.*UV*UL), mu2 = 1e-4/(8000.*UV*UL);
  f.sigma = 1.30/(UP*UL);
  DT = DTCAP;                              /* default 0.1 ns cap */
  fprintf (stderr, "crown: maxlevel %d (dx %g um), t_end %g ns, mode %c, H_A %g um, rho_gas %g kg/m3, L0 %g um\n",
           maxlevel, LDOM/(1 << maxlevel), t_end_ns, mode, H_A, rho_gas, LDOM);
  run();
}

static void set_solid (double tns) {
  double D, R;
  melt_at (tns, &D, &R);
  foreach()
    solid[] = (x < 0. && x < -pool_depth (y, D, R)) ? 1. : 0.;
}

event init (t = 0) {
  /* t = 0: no melt yet; everything below the face is solid Cu */
  refine (x < 2. && x > -14. && y < 30. && level < maxlevel);
  fraction (f, -x);
  set_solid (0.);
  foreach() extg[] = 1.;
}

/* solid mask and melting, then interfacial pressure (runs before tension.h adds sigma kappa) */
event acceleration (i++) {
  set_solid (t*UT*1e9);
  /* same convention as tension.h / reduced.h: whoever allocates phi first sets it, the others add */
  bool fresh = !f.phi.i;
  if (fresh) { scalar phi = new scalar; f.phi = phi; }
  scalar phi = f.phi;
  double At = 0., Ab = 0., Af = 0., Afar = 0., Ss = 0., Ae = 0.;
  foreach(reduction(+:At) reduction(+:Ab) reduction(+:Af) reduction(+:Afar) reduction(+:Ss) reduction(+:Ae)) {
    bool itf = interfacial (point, f) && !solid[];
    double pe = 0.;
    if (itf && mode == 'C') {
      /* face branch: cells that touch or lie below the original face (x < Delta), so an aligned interface at x = 0
         gets one consistent value on both sides (astra 1216-E: no face/gas blending at x = 0) */
      double Lr = 0.;
      if (f[] > 1e-6 && f[] < 1. - 1e-6) {
        coord nl = interface_normal (point, f), sg[2];
        if (facets (nl, plane_alpha (f[], nl), sg) == 2)
          Lr = sqrt (sq(sg[1].x - sg[0].x) + sq(sg[1].y - sg[0].y))*Delta*y;
      }
      if (x < Delta) {
        pe = drive (t*UT, 0., y)/UP;
        Af += Lr;
      }
      else {
        coord n = interface_normal (point, f);
        double nn = sqrt (sq(n.x) + sq(n.y));

        int ok = 0, far = 0;
        double v = 0., DP = crater_DP (t*UT*1e9), sd = 0.;
        if (nn > 0.)
          for (sd = MC_STEP; sd <= MC_LMAX + 1e-9; sd += MC_STEP) {
            v = gas (t*UT, x + sd*n.x/nn + DP, fabs (y + sd*n.y/nn), &ok, &far);
            if (ok) break;
          }
        pe = ok ? v/UP : 0.;
        if (extonly) {                 /* amendment 3 control 1: no plume pressure on enclosed-gas interfaces */
          int extf = 0;
          foreach_neighbor(1)
            if (!solid[] && f[] < 0.5 && extg[] > 0.5) extf = 1;
          if (!extf) { pe = 0.; Ae += Lr; }
        }
#ifdef MC_DEBUG
        if (i < 3 && ok && !far)
          fprintf (stderr, "MC_DEBUG t %g zP %.6f r %.6f v %.6f\n", t*UT, x + sd*n.x/nn + DP, fabs (y + sd*n.y/nn), v);
#endif
        At += Lr;
        if (!ok) Ab += Lr;
        else { Ss += Lr*sd; if (far) Afar += Lr; }
      }
    }
    else if (itf)
      pe = ((mode == 'A') ? (x < H_A ? drive (t*UT, 0., y) : 0.) : drive (t*UT, x, y))/UP;
    pediag[] = itf ? pe*UP : nodata;
    if (fresh)
      phi[] = itf ? pe : nodata;
    else if (phi[] < nodata)
      phi[] += pe;
    else if (itf && pe != 0.)
      phi[] = pe;                      /* astra 1215-A N1: allocated but undefined here, own contribution valid */
  }
  A_encl = Ae;
  A_tot = At; A_bad = Ab; A_face = Af; A_far = Afar; S_mean = (At - Ab) > 0. ? Ss/(At - Ab) : 0.; T_samp = t*UT*1e9;
}

/* CROWN_DIAG: from t0 on, every step: dt, max |u| in liquid (f > 0.5) and gas (f < 0.5, not solid) with location,
   max |pe| and the max jump of pe between face-adjacent interfacial cells with location (diag.log). A field window
   (+-1.5 um) around the gas |u| maximum is written once it first exceeds 5 km/s, and around the largest pe jump at
   every whole ns (diagwin_*.txt: x y Delta f ux uy p pe_Pa solid). */
static void diag_window (const char * tag, double xc, double yc) {
  char fn[96]; sprintf (fn, "diagwin_%s_%.2f.txt", tag, t*UT*1e9);
  FILE * fp = fopen (fn, "w");
  fprintf (fp, "# t_ns %.5f centre %g %g\n# x y Delta f ux_mps uy_mps p_Pa pe_Pa solid\n", t*UT*1e9, xc, yc);
  foreach (serial)
    if (fabs (x - xc) < 1.5 && fabs (y - yc) < 1.5)
      fprintf (fp, "%g %g %g %g %g %g %g %g %g\n", x, y, Delta, f[], u.x[]*UV, u.y[]*UV, p[]*UP,
               fabs (pediag[]) < 1e20 ? pediag[] : NAN, solid[]);
  fclose (fp);
}
event diag (i++) {
  if (diag_t0 < 0. || t*UT*1e9 < diag_t0) return 0;
  static FILE * fp = NULL; static int fired = 0; static int last_ns = -1;
  if (!fp) { fp = fopen ("diag.log", "w");
    fprintf (fp, "t_ns i dt_ns ul_max xl yl ug_max xg yg pe_max_Pa xp yp dpe_max_Pa xj yj\n"); }
  double ul = 0., ug = 0., pm = 0., jm = 0., xl = 0, yl = 0, xg = 0, yg = 0, xp = 0, yp = 0, xj = 0, yj = 0;
  foreach (serial) {
    if (solid[]) continue;
    double s2 = sqrt (sq(u.x[]) + sq(u.y[]))*UV;
    if (f[] > 0.5) { if (s2 > ul) ul = s2, xl = x, yl = y; }
    else if (s2 > ug) ug = s2, xg = x, yg = y;
    if (fabs (pediag[]) < 1e20) {
      if (fabs (pediag[]) > pm) pm = fabs (pediag[]), xp = x, yp = y;
      foreach_dimension() {
        if (fabs (pediag[1]) < 1e20 && fabs (pediag[1] - pediag[]) > jm) jm = fabs (pediag[1] - pediag[]), xj = x, yj = y;
      }
    }
  }
  fprintf (fp, "%.5f %d %.4g %.4g %g %g %.4g %g %g %.4g %g %g %.4g %g %g\n", t*UT*1e9, i, dt*UT*1e9,
           ul, xl, yl, ug, xg, yg, pm, xp, yp, jm, xj, yj);
  fflush (fp);
  if (!fired && ug > 5000.) { diag_window ("ugas", xg, yg); fired = 1; }
  int ns = (int) floor (t*UT*1e9);
  if (ns != last_ns) { diag_window ("jump", xj, yj); diag_window ("umax", xg, yg); last_ns = ns; }
}

/* mode C ledger every 1 ns: interface length-weighted area (sum Delta*r, um^2 / 2pi) above the face, the invalid
   part, and the part below the face */
event modeC_log (t += 0.1; t <= tend_nd) {
  if (mode != 'C') return 0;
  static FILE * fp = NULL;
  if (!fp) { fp = fopen ("modeC.log", "w");
    fprintf (fp, "t_sample_ns D_P_um A_above A_invalid frac_invalid A_far frac_far A_face mean_march_um V_bub_um3 t_now_ns P_bub_x Pabs_bub K_bub n_fill n_keep_max n_keep_solid V_keep_um3 A_encl\n"); }
  /* values of the last completed acceleration step, stamped with its own solver time (astra 1216-E); frac = -1: N/A */
  fprintf (fp, "%.4f %g %g %g %g %g %g %g %g %g %.4f %g %g %g %ld %ld %ld %g %g\n", T_samp, crater_DP (T_samp), A_tot, A_bad,
           A_tot > 0. ? A_bad/A_tot : -1., A_far, A_tot > 0. ? A_far/A_tot : -1., A_face, S_mean, V_bub,
           t*UT*1e9, P_bub, Pabs_bub, K_bub, n_fill, n_keep_max, n_keep_solid, V_keep, A_encl);
  fflush (fp);
}

/* astra 1215-A B1: impermeable frozen copper. This user event runs before centered.h's projection (declared last):
   faces touching a solid cell carry zero flux (uf = 0) and an almost vanishing specific volume (1/rho -> 1e-6 of the
   liquid value), so the projection treats the solid as an infinitely dense, impermeable body. The VOF and momentum
   are transported with this uf (conserving.h), so no copper crosses the wall. */
event projection (i++) {
  face vector av = a;                  /* astra 1215-A r2 #1: the face acceleration must vanish on wall faces too */
  foreach_face()
    if (solid[] > 0.5 || solid[-1] > 0.5) {
      uf.x[] = 0.;
      av.x[] = 0.;
      alphav.x[] = ALPHA_SOLID*fm.x[];
    }
}

/* frozen solid: centred velocity zero; volume fraction kept at 1. With zero face flux f cannot change there except
   through mesh adaptation; the correction is booked in V_fix (ledger, reported). */
static void gas_components (void) {
  /* amendment 3: tag gas (non-solid, 1-f > 1e-4); exterior = touches the open top or side boundary */
  scalar g[];
  foreach() g[] = (!solid[] && 1. - f[] > 1e-4);
  int n = tag (g);
  int * ext = calloc (n + 1, sizeof(int)), * sol = calloc (n + 1, sizeof(int)), * fill = calloc (n + 1, sizeof(int));
  double * x0 = malloc ((n + 1)*sizeof(double)), * x1 = malloc ((n + 1)*sizeof(double));
  double * y0 = malloc ((n + 1)*sizeof(double)), * y1 = malloc ((n + 1)*sizeof(double));
  double * vol = calloc (n + 1, sizeof(double));
  for (int k = 0; k <= n; k++) x0[k] = y0[k] = HUGE, x1[k] = y1[k] = -HUGE;
  double Xt = X0 + L0, Yt = Y0 + L0;
  foreach (serial)
    if (g[] > 0) {
      int k = g[];
      if (x - Delta/2. < x0[k]) x0[k] = x - Delta/2.;
      if (x + Delta/2. > x1[k]) x1[k] = x + Delta/2.;
      if (y - Delta/2. < y0[k]) y0[k] = y - Delta/2.;
      if (y + Delta/2. > y1[k]) y1[k] = y + Delta/2.;
      vol[k] += (1. - f[])*dv()*2.*pi;
      if (x + Delta > Xt - 1e-9 || y + Delta > Yt - 1e-9) ext[k] = 1;
      int ts = 0;
      foreach_neighbor(1) if (solid[] > 0.5) ts = 1;
      if (ts) sol[k] = 1;
    }
  int anyext = 0;
  for (int k = 1; k <= n; k++) anyext |= ext[k];
  if (!anyext && n > 0) {            /* cannot happen with open boundaries; fail safe: keep the largest by volume */
    int kb = 1; for (int k = 2; k <= n; k++) if (vol[k] > vol[kb]) kb = k;
    ext[kb] = 1;
  }
  double dmin = L0/(1 << maxlevel), lim = nb_n*dmin + 1e-9;
  long nk = 0, nks = 0; double vk = 0.;
  for (int k = 1; k <= n; k++)
    if (!ext[k]) {
      if (nobub == 2 && x1[k] - x0[k] <= lim && y1[k] - y0[k] <= lim) fill[k] = 1;
      else { nk++; vk += vol[k]; if (sol[k]) nks++; }
    }
  if (nk > n_keep_max) n_keep_max = nk;
  if (nks > n_keep_solid) n_keep_solid = nks;
  V_keep = vk;
  double dv_ = 0., dp = 0., dpa = 0., dk = 0.; long nf = 0;
  foreach (serial) {
    int k = g[];
    extg[] = (k > 0 && ext[k]) ? 1. : 0.;
    if (k > 0 && fill[k]) {
      double dV = (1. - f[])*dv()*2.*pi, dm = dV*(1. - rho2), s2 = sq(u.x[]) + sq(u.y[]);
      dv_ += dV; dp += dm*u.x[]; dpa += dm*sqrt (s2); dk += 0.5*dm*s2; nf++;
      f[] = 1.;
    }
  }
  V_bub += dv_; P_bub += dp; Pabs_bub += dpa; K_bub += dk; n_fill += nf;
  free (ext); free (sol); free (fill); free (x0); free (x1); free (y0); free (y1); free (vol);
}

/* frozen solid first (astra 1217-C F1), then the bubble controls. */
event end_timestep (i++) {
  double dV = 0.;
  foreach(reduction(+:dV))
    if (solid[] > 0.5) {
      u.x[] = 0.; u.y[] = 0.;
      dV += (1. - f[])*dv()*2.*pi;
      f[] = 1.;
    }
  V_fix += dV;
  if (nobub == 1) {                  /* amendment 2 (superseded; kept as the record of F_L12_mC_nb / X_L12_mC_nb) */
    double v0 = 0., v1 = 0.;
    foreach(reduction(+:v0)) if (!solid[]) v0 += f[]*dv()*2.*pi;
    remove_droplets (f, -1, 1e-4, true);
    foreach(reduction(+:v1)) if (!solid[]) v1 += f[]*dv()*2.*pi;
    V_bub += v1 - v0;
  }
  if (nobub == 2 || extonly)
    gas_components ();
}

event adapt (i++) {
  adapt_wavelet ({f, u.x, u.y}, (double[]){1e-3, 2e-2, 2e-2}, maxlevel, 6);
  /* the pool zone stays at the finest level: a flat, face-aligned interface carries no wavelet error but must
     receive the surface pressure */
  refine (y < 30. && x > -14. && x < 4. && level < maxlevel);
  if (jetref)
    refine (y < 6. && x > 0. && x < 150. && level < maxlevel);
  set_solid (t*UT*1e9);
}

/* liquid accounting (astra 1215-A B6): every non-solid liquid region is tagged; the one reaching below the face is
   the pool-connected sheet; the others are detached pieces (axisymmetric: tori off the axis, not single drops). */
typedef struct { double V, x, y, ux, uy, xmax, Vbelow, rmax_up; } Piece;

static Piece * pieces (int * n, int * lab_pool) {
  scalar m[];
  foreach() m[] = (f[] > 1e-3 && !solid[]);
  int nd = tag (m);
  Piece * P = calloc (nd + 1, sizeof(Piece));
  foreach (serial)
    if (m[] > 0) {
      int k = m[];
      double w = f[]*dv()*2.*pi;
      P[k].V += w; P[k].x += w*x; P[k].y += w*y; P[k].ux += w*u.x[]; P[k].uy += w*u.y[];
      if (f[] > 0.5 && x > P[k].xmax) P[k].xmax = x;
      if (x < 0.) P[k].Vbelow += w;
      if (x > 0. && f[] > 0.5 && y > P[k].rmax_up) P[k].rmax_up = y;
    }
  /* astra 1215-A r2 #4: the pool component is the one with the largest liquid volume below the face */
  int lab = 0; double vb = 0.;
  for (int k = 1; k <= nd; k++)
    if (P[k].Vbelow > vb) { vb = P[k].Vbelow; lab = k; }
  for (int k = 1; k <= nd; k++)
    if (P[k].V > 0.) { P[k].x /= P[k].V; P[k].y /= P[k].V; P[k].ux /= P[k].V; P[k].uy /= P[k].V; }
  *n = nd; *lab_pool = lab;
  return P;
}

event logfile (t += 0.1; t <= tend_nd) { /* every 1 ns */
  static FILE * fp = NULL;
  if (!fp) {
    fp = fopen ("crown.log", "w");
    fprintf (fp, "t_ns V_up_um3 H_um M_ej_ng n_drops H_conn_um M_det_ng crater_um V_liq_um3 V_fix_um3 R_conn_um\n");
  }
  double V = 0., H = 0., Vl = 0., cr = 0.;
  foreach(reduction(+:V) reduction(max:H) reduction(+:Vl) reduction(min:cr))
    if (!solid[]) {
      if (x > 0.) {
        V += f[]*dv()*2.*pi;          /* axi.h: dv() is r dr dz; times 2 pi */
        if (f[] > 0.5 && x > H) H = x;
      }
      Vl += f[]*dv()*2.*pi;
      if (y < 1. && f[] > 0. && f[] < 1. && x < cr) cr = x;   /* crater bottom on the axis */
    }
  int nd, lp;
  Piece * P = pieces (&nd, &lp);
  double Hc = lp > 0 ? P[lp].xmax : 0., Rc = lp > 0 ? P[lp].rmax_up : 0., Vd = 0.;
  for (int k = 1; k <= nd; k++)
    if (k != lp) Vd += P[k].V;
  free (P);
  fprintf (fp, "%g %g %g %g %d %g %g %g %g %g %g\n", t*UT*1e9, V, H, V*1e-18*8000.*1e12, lp > 0 ? nd - 1 : nd, Hc,
           Vd*1e-18*8000.*1e12, -cr, Vl, V_fix, Rc);
  fflush (fp);
}

event snapshots (t += 1.; t <= tend_nd) { /* every 10 ns */
  char name[80];
  int tns = (int) (t*UT*1e9 + 0.5);
  sprintf (name, "facets_%04d.dat", tns);
  FILE * fp = fopen (name, "w"); output_facets (f, fp); fclose (fp);
  /* detached pieces: label, volume (um^3), centroid z r (um), mean u_z u_r (m/s), equivalent sphere radius (um) */
  int nd, lp;
  Piece * P = pieces (&nd, &lp);
  sprintf (name, "pieces_%04d.dat", tns);
  fp = fopen (name, "w");
  fprintf (fp, "# label V_um3 z_um r_um uz_ms ur_ms a_eq_um pool\n");
  for (int k = 1; k <= nd; k++)
    if (P[k].V > 0.)
      fprintf (fp, "%d %g %g %g %g %g %g %d\n", k, P[k].V, P[k].x, P[k].y, P[k].ux*UV, P[k].uy*UV,
               cbrt (3.*P[k].V/(4.*pi)), k == lp);
  fclose (fp);
  free (P);
  /* uniform-grid fields: near window (0.125 um over [-16, 112] x [0, 128]) and far window (0.5 um over [-16, 496]^2);
     about 42 MB per snapshot in total. CROWN_FIELDS=0 in the environment skips them (cloud previews). */
  const char * ev = getenv ("CROWN_FIELDS");
  if (ev && atoi (ev) == 0) return 0;
  if (ev && atoi (ev) == 2) {          /* only the figure times (solver clock, nearest 10 ns): S4 frames + 28 ns */
    static const int keep[] = {50, 80, 110, 130, 160, 180, 210, 230, 280, 330, 530, 760};
    bool hit = false;
    for (int q = 0; q < (int)(sizeof(keep)/sizeof(keep[0])); q++)
      if (tns == keep[q]) hit = true;
    if (!hit) return 0;
  }
  struct { int n; double L; const char * tag; } W[2] = {{1024, 128., "near"}, {1024, 512., "far"}};
  for (int w = 0; w < 2; w++) {
    sprintf (name, "fields_%s_%04d.bin", W[w].tag, tns);
    fp = fopen (name, "wb");
    int n = W[w].n; double x0 = -16., y0 = 0., h = W[w].L/n;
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
}

/* S-v1a input (astra 1216-C): pool-connected interface geometry every 1 ns, output only. Same event times as the
   logfile, so the time-step sequence is unchanged. Enabled by CROWN_POOLGEOM=1. One line per interface segment of
   the pool-connected piece: z1 r1 z2 r2 (um, solver frame: z = 0 at the original face) and the cell-centred
   liquid velocity uz ur (m/s). The pool piece is the one with the largest liquid volume below the face. */
event poolgeom (t += 0.1; t <= tend_nd) {
  const char * ev = getenv ("CROWN_POOLGEOM");
  if (!ev || atoi (ev) == 0) return 0;
  scalar m[];
  foreach() m[] = (f[] > 1e-3 && !solid[]);
  int nd = tag (m);
  double * vb = calloc (nd + 1, sizeof(double));
  foreach (serial)
    if (m[] > 0 && x < 0.) vb[(int) m[]] += f[]*dv();
  int lab = 0; double best = 0.;
  for (int k = 1; k <= nd; k++)
    if (vb[k] > best) { best = vb[k]; lab = k; }
  free (vb);
  char name[80];
  int tns = (int) (t*UT*1e9 + 0.5);
  sprintf (name, "poolgeom_%04d.dat", tns);
  FILE * fp = fopen (name, "w");
  fprintf (fp, "# t_ns %d pool label %d of %d; z1 r1 z2 r2 (um) uz ur (m/s, cell-centred)\n", tns, lab, nd);
  foreach (serial)
    if (lab > 0 && (int) m[] == lab && f[] > 1e-6 && f[] < 1. - 1e-6) {
      coord n = interface_normal (point, f);
      double alpha = plane_alpha (f[], n);
      coord seg[2];
      if (facets (n, alpha, seg) == 2)
        fprintf (fp, "%g %g %g %g %g %g\n", x + seg[0].x*Delta, y + seg[0].y*Delta,
                 x + seg[1].x*Delta, y + seg[1].y*Delta, u.x[]*UV, u.y[]*UV);
    }
  fclose (fp);
  /* CROWN_POOLGEOM=2 (2026-12-16): also the pool-connected liquid cells reaching above the face, for a conservative
     overlap raster. PLIC facets do not join across cells, so an even-odd ray test on them is unreliable. Binary:
     int32 count, then float32 z r Delta f uz ur per leaf cell (um, um, um, -, m/s, m/s). */
  if (atoi (ev) >= 2) {
    sprintf (name, "poolcells_%04d.bin", tns);
    fp = fopen (name, "wb");
    int cnt = 0;
    fwrite (&cnt, sizeof(int), 1, fp);
    foreach (serial)
      if (lab > 0 && (int) m[] == lab && x + Delta/2. > 0.) {
        float rec[6] = {x, y, Delta, f[], u.x[]*UV, u.y[]*UV};
        fwrite (rec, sizeof(float), 6, fp);
        cnt++;
      }
    fseek (fp, 0, SEEK_SET);
    fwrite (&cnt, sizeof(int), 1, fp);
    fclose (fp);
  }
}

event finish (t = tend_nd) {
  fprintf (stderr, "finished at %g ns, V_fix %g um^3, V_bub %g um^3, n_fill %ld, P_bub %g, K_bub %g\n", t*UT*1e9, V_fix,
           V_bub, n_fill, P_bub, K_bub);
}
