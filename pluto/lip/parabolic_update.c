/* ///////////////////////////////////////////////////////////////////// */
/*! 
  \file  
  \brief Compute right hand side from parabolic (diffusion) terms.

  The ParabolicUpdate() function computes the right hand side of conservative
  variables using contributions coming from diffusion operators only.
  It is called by EXPLICIT methods only immediately after the hyerbolic
  rhs has been computed. 
  Note that this is \e not an operator split formalism since contributions
  are added as the same time level:
  \f[
    \begin{array}{llc}
      (1)\quad & \vec{R}^{n} &  =  - \Delta t\nabla\cdot\vec{F}_h^n
      \\ \noalign{\medskip}
      (2)\quad & \vec{R}^{n} & +=  + \Delta t\nabla\cdot\vec{F}_p^n
    \end{array}
  \f]
  Step (2) is the one performed by ParabolicUpdate().
  By convention, parabolic fluxes are written with the plus sign
  when they are on the right hand side.

  The ParabolicRHS() function does the actual computation of the right hand
  side, in divergence form, of the parabolic (diffusion) operators only:
  \f[
    \pd{U}{t} = \nabla\cdot\Big(D\nabla U\Big) + S
  \f]  
  Here \c U is a generic cell-centered quantity (like momentum, magnetic
  field or total energy) and \f$\vec{F} = D\nabla U\f$ is the corresponding
  flux and \c S is the source terms (including geometrical source terms).
  Contributions may simultaneously come from ambipolar diffusion, resistivity,
  thermal conduction and viscosity computed, respectively, by the functions
  AD_Flux(), ResistiveFlux(), TC_Flux() and ViscousFlux().
 
  For resistivity / ambipolar diffusion / Hall MHD, we use the divergence
  form of the induction equation when updating cell-centered magnetic fields:
  \f[
    \pd{\vec{B}}{t} = - \nabla\times\vec{E} \equiv -\nabla\cdot\tens{M}
    \qquad\mathrm{where}\qquad
    \tens{M} = \left(\begin{array}{ccc}
        0    &  E_z  & -E_y  \\ \noalign{\medskip}
       -E_z  &  0    &  E_x  \\ \noalign{\medskip}
        E_y  & -E_x  & 0
    \end{array}\right) \qquad\mathrm{or\quad also}\qquad
    \tens{M}_{ij} = (\vec{E}\times\hvec{e}_i)\cdot\hvec{e}_j
  \f]
  which is valid for any electric vector while \f$\tens{M}\f$ is an
  antisymmetric tensor.
  Note that in curvilinear geometries, the right hand side contains
  source terms.
  In cylindrical coordinates, for instance:
  \f[
     \begin{array}{lcl}
     (\nabla\cdot\tens{M})_r &=&\DS
                                   \frac{1}{r}\pd{}{r}(rM_{rr})
                                 + \frac{1}{r}\pd{M_{\phi r}}{\phi}
                                 +            \pd{M_{zr}}{z}
                                 - \frac{M_{\phi\phi}}{r}
     \\ \noalign{\medskip}
     (\nabla\cdot\tens{M})_\phi &=&\DS
                                   \frac{1}{r}\pd{}{r}(rM_{r\phi})
                                 + \frac{1}{r}\pd{M_{\phi\phi}}{\phi}
                                 +            \pd{M_{z\phi}}{z}
                                 + \frac{M_{\phi r}}{r}
     \\ \noalign{\medskip}
     (\nabla\cdot\tens{M})_z &=&\DS
                                   \frac{1}{r}\pd{}{r}(rM_{rz})
                                 + \frac{1}{r}\pd{M_{\phi z}}{\phi}
                                 +            \pd{M_{zz}}{z}
     \end{array}
  \f]

  This function is intended for operator split algorithms (STS, RKL) as well
  as explicit time stepping.
  
  This function also computes the inverse diffusion time step by adding, 
  for each diffusion equation, contributions coming from different directions:
  \f[ \Delta t_{p}^{-1} = 
      \max\left[\frac{D_{i+\HALF} + D_{i-\HALF}}{2\Delta x^2} +
                \frac{D_{j+\HALF} + D_{j-\HALF}}{2\Delta y^2} +
                \frac{D_{k+\HALF} + D_{k-\HALF}}{2\Delta z^2}\right]
  \f]
  where \f$\eta_{x,y,z}\f$ are the diffusion coefficients available at 
  cell interfaces in the three directions, respectively, and the maximum
  is taken over the local processor grid.
  
       
  \date    July 10, 2019
  \authors A. Mignone (andrea.mignone@unito.it)\n
           B. Vaidya
           Z. Ahmane
*/
/* ///////////////////////////////////////////////////////////////////// */
#include "pluto.h"
#include "lip_g.h"
#include "lip_wi.h"
#include <limits.h>
#if EOS == PVTE_LAW
#include "lip_glue.h"
#endif
#if PARABOLIC_FLUX != NO

#define MAX_OP   8   /* Maximum number of diffusion operators */

/* Define diffusion operator labels, in increasing order */
enum PARABOLIC_OPERATORS{
  AMB_DIFF_OP,      /* AMBIPOLAR DIFFUSION */
  HALL_OP,          /* HALL_MHD            */
  RES_OP,           /* RESISITIVITY  (3 operators since it's a tensor) */
  TC_OP = RES_OP+3, /* THERMAL CONDUCTION */
  VISC_OP,          /* VISCOSITY */
};

/* ********************************************************************* */
void ParabolicUpdate(const Data *d, Data_Arr dU, RBox *domBox, double **aflux,
                     double dt, timeStep *Dts, Grid *grid)
/*!
 * It is called only by explicit schemes.
 *
 * \note When the entropy switch is enabled, the right hand side is comuted
 *       as a combination of energy, momentum and magnetic feld rhs: 
 *       \f[
 *          \Delta\sigma = \Delta t\frac{\Gamma-1}{\rho^{\Gamma-1}}
 *                         \left[\Delta E - \vec{v}\cdot\Delta\vec{m}
 *                                        - \vec{B}\cdot\Delta{\vec{B}}
 *                                        \right]
 *       \f]
 *       where \f$\sigma = p/\rho^{\Gamma-1}\f$ is the conserved entropy.
 *       
 * \param [in]     d        Pointer to the PLUTO data structure.
 *                          When set to \c NULL, the right hand side is not
 *                          recomputed, and the most recent computed value
 *                          of rhs[] is employed (useful for CTU algorithms).
 * \param [in,out] dU       Array of conservative rhs to be updated
 * \param [in]     domBox   A pointer to an RBox structure defining
 *                          the zones of the domain to be updated
 * \param [in,out] aflux    A 2D pointer to store fluxes (needed by Chombo)
 * \param [in]     dt       The time step increment
 * \param [out]    Dts      Pointer to the timeStep structure
 * \param [in]     grid     Pointer to the grid structure
 *********************************************************************** */
{
  int    i,j,k,nv;
  int    beg_dir, end_dir;
  static uint16_t ***flag; 
  double invDt_par, *u;
  static double ****rhs;
  
/* --------------------------------------------------------
   0. Allocate memory
   -------------------------------------------------------- */

  if (rhs == NULL){
    rhs = ARRAY_4D(NX3_MAX, NX2_MAX, NX1_MAX, NVAR, double);
  }

/* --------------------------------------------------------
   1. Compute parabolic RHS when is d is not a NULL pointer
   -------------------------------------------------------- */

  if (d != NULL){
    invDt_par = ParabolicRHS(d, rhs, domBox, aflux, EXPLICIT,  1.0, grid);

    if (g_intStage == 1){
      #ifdef  CTU
      Dts->invDt_par = MAX(Dts->invDt_par, invDt_par);
      #else
      invDt_par /= (double) (INCLUDE_IDIR + INCLUDE_JDIR + INCLUDE_KDIR);
      Dts->invDt_par = MAX(Dts->invDt_par, invDt_par);
      #endif
    }
    flag = d->flag;  /* Take the address of d->flag for later re-use */
  }

/* --------------------------------------------------------
   2. Loop over computational Box and update conservative 
      variables.
   -------------------------------------------------------- */

  BOX_LOOP(domBox, k,j,i){

    #if VISCOSITY == EXPLICIT
    dU[k][j][i][MX1] += dt*rhs[k][j][i][MX1];
    dU[k][j][i][MX2] += dt*rhs[k][j][i][MX2];
    dU[k][j][i][MX3] += dt*rhs[k][j][i][MX3];
    #endif
    #if (AMBIPOLAR_DIFFUSION == EXPLICIT) || (RESISTIVITY == EXPLICIT)
    dU[k][j][i][BX1] += dt*rhs[k][j][i][BX1];
    dU[k][j][i][BX2] += dt*rhs[k][j][i][BX2];
    dU[k][j][i][BX3] += dt*rhs[k][j][i][BX3];
    #endif
    
    #if HAVE_ENERGY
    #if (AMBIPOLAR_DIFFUSION == EXPLICIT) ||\
        (RESISTIVITY        == EXPLICIT)  || \
        (THERMAL_CONDUCTION == EXPLICIT)  || \
        (VISCOSITY          == EXPLICIT) 

    dU[k][j][i][ENG] += dt*rhs[k][j][i][ENG];

    #endif
    #endif

  /* -- Entropy switch: recompute entropy from energy --  */
    #if ENTROPY_SWITCH && (EOS == IDEAL)
    if (flag[k][j][i] & FLAG_ENTROPY){
      double g1 = g_gamma - 1.0;
      double *R  = rhs[k][j][i];
      double rho = d->Vc[RHO][k][j][i];
      double vx1 = d->Vc[VX1][k][j][i];
      double vx2 = d->Vc[VX2][k][j][i];
      double vx3 = d->Vc[VX3][k][j][i];
      double vRm = vx1*R[MX1] + vx2*R[MX2] + vx3*R[MX3];
      #if PHYSICS == MHD
      double Bx1 = d->Vc[BX1][k][j][i];
      double Bx2 = d->Vc[BX2][k][j][i];
      double Bx3 = d->Vc[BX3][k][j][i];
      double BRB = Bx1*R[BX1] + Bx2*R[BX2] + Bx3*R[BX3];
      #else
      double BRB = 0.0;
      #endif
      
      dU[k][j][i][ENTR] += dt*g1*pow(rho, -g1)*(R[ENG] - vRm - BRB);
    }
    #endif
  } /* End BOX_LOOP() */

}

/* ********************************************************************* */
#if EOS == PVTE_LAW && THERMAL_CONDUCTION == RK_LEGENDRE
double *lip_rate_face_limiter, *lip_rate_face_heat_limiter;
double *lip_rate_face_energy, *lip_rate_face_copper;
int *lip_rate_face_wall;

typedef struct {
  double area, distance, thermal, copper, conductivity, rho_diffusion;
  double energy_flux, copper_flux, limiter, heat_limiter;
  int wall;
} LipRateFace;

static LipRateFace *rate_faces;
static int rate_capture;
static long rate_source_step = -1;
static double rate_source_inverse, rate_hydro_inverse;

int lip_rate_audit_enabled(void)
{
  static int enabled = -1;
  if (enabled < 0) {
    const char *value = getenv("LIP_RKL_RATE_AUDIT");
    enabled = value && strcmp(value,"1") == 0;
    if (enabled) {
      lip_rate_face_limiter = ARRAY_1D(NMAX_POINT,double);
      lip_rate_face_heat_limiter = ARRAY_1D(NMAX_POINT,double);
      lip_rate_face_energy = ARRAY_1D(NMAX_POINT,double);
      lip_rate_face_copper = ARRAY_1D(NMAX_POINT,double);
      lip_rate_face_wall = ARRAY_1D(NMAX_POINT,int);
    }
  }
  return enabled;
}

void lip_rate_audit_hydro(double inverse_hydro)
{
  if (lip_rate_audit_enabled()) rate_hydro_inverse = inverse_hydro;
}

void lip_rate_audit_source(double inverse_source)
{
  if (!lip_rate_audit_enabled()) return;
  if (rate_source_step != g_stepNumber) {
    rate_source_step = g_stepNumber;
    rate_source_inverse = 0.0;
  }
  rate_source_inverse = fmax(rate_source_inverse,inverse_source);
}

void lip_rate_audit_timestep(double cfl, double combined, double cap, double selected)
{
  if (!lip_rate_audit_enabled()) return;
  double inverse[] = {rate_hydro_inverse,rate_source_inverse};
#ifdef PARALLEL
  double global[2];
  MPI_Allreduce(inverse,global,2,MPI_DOUBLE,MPI_MAX,MPI_COMM_WORLD);
  memcpy(inverse,global,sizeof inverse);
#endif
  print("RKL rate audit dt step=%ld hydro=%.17g source=%.17g combined=%.17g cap=%.17g selected=%.17g\n",
        g_stepNumber,inverse[0] > 0.0 ? cfl/inverse[0] : INFINITY,
        inverse[1] > 0.0 ? 1.0/inverse[1] : INFINITY,combined,cap,selected);
}

static LipRateFace *rate_cell_faces(int k, int j, int i)
{
  return rate_faces+(((size_t)k*NX2_TOT+j)*NX1_TOT+i)*(2*DIMENSIONS);
}

static long rate_cell_key(const Grid *grid, int k, int j, int i)
{
  const long ig = grid->beg[IDIR]+i-IBEG-grid->gbeg[IDIR];
  const long jg = grid->beg[JDIR]+j-JBEG-grid->gbeg[JDIR];
  const long kg = grid->beg[KDIR]+k-KBEG-grid->gbeg[KDIR];
  const long nx = grid->gend[IDIR]-grid->gbeg[IDIR]+1;
  const long ny = grid->gend[JDIR]-grid->gbeg[JDIR]+1;
  return (kg*ny+jg)*nx+ig;
}

static void rate_report(const Data *d, Grid *grid, double thermal, double copper,
                        int k, int j, int i)
{
  int nv;
  double primitive[NVAR];
  NVAR_LOOP(nv) primitive[nv] = d->Vc[nv][k][j][i];
  printLog("RKL rate audit step=%ld t=%.17g owner=%d global=%ld ijk=%ld,%ld,%ld xyz=%.17g,%.17g,%.17g "
           "channel=%s thermal=%.17g copper=%.17g rho=%.17g T=%.17g Y=%.17g cv=%.17g vol=%.17g flag=%u\n",
           g_stepNumber,g_time,prank,rate_cell_key(grid,k,j,i),
           grid->beg[IDIR]+i-IBEG,grid->beg[JDIR]+j-JBEG,grid->beg[KDIR]+k-KBEG,
           grid->x[IDIR][i],DIMENSIONS >= 2 ? grid->x[JDIR][j] : 0.0,
           DIMENSIONS >= 3 ? grid->x[KDIR][k] : 0.0,thermal >= copper ? "thermal" : "Cu",
           thermal,copper,primitive[RHO],d->Tc[k][j][i],primitive[TRC],lip_cv_code(primitive),
           grid->dV[k][j][i],(unsigned)d->flag[k][j][i]);
  const LipRateFace *faces = rate_cell_faces(k,j,i);
  for (int dir=0;dir<DIMENSIONS;dir++) for (int side=0;side<2;side++) {
    const LipRateFace *face = &faces[2*dir+side];
    const int offset = side ? 1 : -1;
    const int ni = i+(dir == IDIR ? offset : 0);
    const int nj = j+(dir == JDIR ? offset : 0);
    const int nk = k+(dir == KDIR ? offset : 0);
    NVAR_LOOP(nv) primitive[nv] = d->Vc[nv][nk][nj][ni];
    printLog("RKL rate audit face step=%ld dir=%d side=%d area=%.17g distance=%.17g thermal=%.17g "
             "copper=%.17g kappa=%.17g rhoD=%.17g Fenergy=%.17g Fcu=%.17g limiter=%.17g "
             "heat_limiter=%.17g wall=%d neighbour_rho=%.17g neighbour_T=%.17g neighbour_Y=%.17g "
             "neighbour_cv=%.17g neighbour_flag=%u\n",
             g_stepNumber,dir,offset,face->area,face->distance,face->thermal,face->copper,
             face->conductivity,face->rho_diffusion,face->energy_flux,face->copper_flux,
             face->limiter,face->heat_limiter,face->wall,primitive[RHO],d->Tc[nk][nj][ni],
             primitive[TRC],lip_cv_code(primitive),(unsigned)d->flag[nk][nj][ni]);
  }
}

static void receiving_rate(const Data *d, Grid *grid, int k, int j, int i,
                           double *thermal, double *copper)
{
#if INTERNAL_BOUNDARY == YES
  if (d->flag[k][j][i] & FLAG_INTERNAL_BOUNDARY) return;
#endif
  int q=g_dir==IDIR ? i : g_dir==JDIR ? j : k;
  double *x=grid->x[g_dir], v[NVAR];
  for (int n=0;n<NVAR;n++) v[n]=d->Vc[n][k][j][i];
  const double rho=v[RHO], cv=lip_cv_code(v), vol=grid->dV[k][j][i];
  double area[2];
#if GEOMETRY == CARTESIAN
  area[0]=area[1]=vol/grid->dx[g_dir][q];
#else
  area[0]=g_dir==IDIR ? grid->A[IDIR][k][j][i-1] :
          g_dir==JDIR ? grid->A[JDIR][k][j-1][i] : grid->A[KDIR][k-1][j][i];
  area[1]=grid->A[g_dir][k][j][i];
#endif
  if (!(cv>0.) || !isfinite(cv)) { *thermal=INFINITY; return; }
  for (int side=0;side<2;side++) {
    const int face=q-1+side;
    const double factor=area[side]/(vol*rho*(x[face+1]-x[face]));
    *thermal += factor*lip_g_kface[face]/cv;
    *copper += factor*lip_g_cuface[face];
    if (rate_capture) {
      LipRateFace *saved = &rate_cell_faces(k,j,i)[2*g_dir+side];
      *saved = (LipRateFace){area[side],x[face+1]-x[face],factor*lip_g_kface[face]/cv,
        factor*lip_g_cuface[face],lip_g_kface[face],lip_g_cuface[face],
        lip_rate_face_energy[face],lip_rate_face_copper[face],lip_rate_face_limiter[face],
        lip_rate_face_heat_limiter[face],lip_rate_face_wall[face]};
    }
  }
}
#endif

double ParabolicRHS (const Data *d, Data_Arr dU, RBox *domBox, double **aflux,
                     int timeStepping, double dt, Grid *grid)
/*!  
 * \param [in]  d             Pointer to the PLUTO data structure.
 * \param [out] dU            3D array containing the conservative right hand sides 
 * \param [in]  domBox        A pointer to an RBox structure defining
 *                            the zones of the domain to be updated
 * \param [in]  aflux         A 2D pointer to store fluxes (needed by Chombo)
 * \param [in]  timeStepping  an integer specifying the time stepping
 *                            method (= EXPLICIT / STS / RKL)
 * \param [in]  dt            the time step
 * \param [in]  grid          pointer to Grid structure
 *
 * \return On output it returns the maximum diffusion coefficients 
 *         among all dissipative term over the local processor grid.
 *********************************************************************** */
{
  int     i, j, k, nv;
  int     nbeg, nend;
  int     includeDir[3], include[8];
  double  scrh;
  double  max_invDt_par = 0.0, invDt_par;
  static  double ***C_dtp[MAX_OP], *dcoeff, **dcoeff_res;
#if EOS == PVTE_LAW && THERMAL_CONDUCTION == RK_LEGENDRE
  static double ***cu_rate;
  if (cu_rate==NULL) cu_rate=ARRAY_3D(NX3_TOT,NX2_TOT,NX1_TOT,double);
  BOX_LOOP(domBox,k,j,i) cu_rate[k][j][i]=0.;
  rate_capture = timeStepping == RK_LEGENDRE && g_intStage == 1 && lip_rate_audit_enabled();
  if (rate_capture) {
    const size_t count = (size_t)NX3_TOT*NX2_TOT*NX1_TOT*(2*DIMENSIONS);
    if (!rate_faces) rate_faces = malloc(count*sizeof *rate_faces);
    if (!rate_faces) QUIT_PLUTO(1);
    memset(rate_faces,0,count*sizeof *rate_faces);
  }
#endif
  
/* --------------------------------------------------------
   0. Allocate storage memory for sweep structure,
      area-weighted flux and diffusion coefficients.
     
      We use C_dt[AMB_DIFF_OP] for ambipolar diffusion, 
             C_dt[RES_OP+IDIR/JDIR/KDIR] for resistivity (eta_x/y/z),
             C_dt[TC_OP] for thermal conduction, etc...
   -------------------------------------------------------- */

  if (dcoeff == NULL) {
    dcoeff     = ARRAY_1D(NMAX_POINT, double);
    dcoeff_res = ARRAY_2D(3, NMAX_POINT, double);

    if (AMBIPOLAR_DIFFUSION) {
      C_dtp[AMB_DIFF_OP] = ARRAY_3D(NX3_MAX, NX2_MAX, NX1_MAX, double);
    }
    if (HALL_MHD){
      C_dtp[HALL_OP] = ARRAY_3D(NX3_MAX, NX2_MAX, NX1_MAX, double);
    }
    if (RESISTIVITY) {
      C_dtp[RES_OP+0] = ARRAY_3D(NX3_MAX, NX2_MAX, NX1_MAX, double);
      C_dtp[RES_OP+1] = ARRAY_3D(NX3_MAX, NX2_MAX, NX1_MAX, double);
      C_dtp[RES_OP+2] = ARRAY_3D(NX3_MAX, NX2_MAX, NX1_MAX, double);
    }  
    if (THERMAL_CONDUCTION){
      C_dtp[TC_OP] = ARRAY_3D(NX3_MAX, NX2_MAX, NX1_MAX, double);
    }
    if (VISCOSITY){
      C_dtp[VISC_OP] = ARRAY_3D(NX3_MAX, NX2_MAX, NX1_MAX, double);
    }
  }
 
  for (nv = 0; nv < MAX_OP; nv++) {
    if (C_dtp[nv] != NULL) TOT_LOOP(k,j,i) C_dtp[nv][k][j][i] = 0.0;
  }

/* --------------------------------------------------------
   1. Select which operator(s) should be included during
      this call.
      When a diffusion operator is enabled, it may be
      called explicitly or using STS methods.
   -------------------------------------------------------- */

  include[AMB_DIFF_OP] = (AMBIPOLAR_DIFFUSION == timeStepping);
  include[RES_OP]      = (RESISTIVITY         == timeStepping);
  include[TC_OP]       = (THERMAL_CONDUCTION  == timeStepping);
  include[VISC_OP]     = (VISCOSITY           == timeStepping);

  includeDir[IDIR] = INCLUDE_IDIR;
  includeDir[JDIR] = INCLUDE_JDIR;
  includeDir[KDIR] = INCLUDE_KDIR;

  i = j = k = 0;

/* --------------------------------------------------------
   3. Compute current at cell edges before sweeping.
   -------------------------------------------------------- */
  
#if PHYSICS == MHD
  if (include[RES_OP] || include[AMB_DIFF_OP]) GetCurrent (d, grid);
#endif

#if THERMAL_CONDUCTION
  if (include[TC_OP]){   
    /* lipsim v1: true LTE temperature in K from the table EOS (upstream uses p/rho, valid only for an
       ideal gas). This is the only change to the upstream file. */
    TOT_LOOP(k,j,i) {
      double vtc[NVAR];
      int nvtc;
      NVAR_LOOP(nvtc) vtc[nvtc] = d->Vc[nvtc][k][j][i];
      d->Tc[k][j][i] = lip_T_from_prim(vtc);
    }
  }
#endif

/* --------------------------------------------------------
   4.  X1-Sweep (g_dir == IDIR)
   -------------------------------------------------------- */

  if (includeDir[IDIR]){

    g_dir = IDIR;

    KBOX_LOOP (domBox, k){ 
    JBOX_LOOP (domBox, j){ 

      g_j = j; g_k = k;
      nbeg = domBox->ibeg;
      nend = domBox->iend;

  /* -- Compute parabolic fluxes -- */

      #ifdef SHEARINGBOX
      /* With the shearingbox, diffusion terms are computed normally using
         grid and boundary values as they are and no symmetrization is
         implemented at present. */
      #endif

  /* -- Start main X1-sweep -- */
  
      ITOT_LOOP(i) NVAR_LOOP(nv) dU[k][j][i][nv] = 0.0;

  /* -- Compute total parabolic flux -- */

      #if RESISTIVITY
      if (include[RES_OP]){
        ResistiveRHS (d, dU, dcoeff_res, aflux, dt, nbeg, nend, grid);
        if (g_intStage == 1){
          double *inv_dl = GetInverse_dl(grid);
          IBOX_LOOP (domBox, i){  
            double inv_dl2 = inv_dl[i]*inv_dl[i];

            C_dtp[RES_OP+0][k][j][i] += 0.5*( dcoeff_res[0][i-1]
                                            + dcoeff_res[0][i])*inv_dl2;
            C_dtp[RES_OP+1][k][j][i] += 0.5*( dcoeff_res[1][i-1]
                                            + dcoeff_res[1][i])*inv_dl2;
            C_dtp[RES_OP+2][k][j][i] += 0.5*(  dcoeff_res[2][i-1]
                                             + dcoeff_res[2][i])*inv_dl2;

            invDt_par     = dcoeff_res[0][i]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);

            invDt_par     = dcoeff_res[1][i]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);

            invDt_par     = dcoeff_res[2][i]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);

          }  
        }  
      }
      #endif

      #if THERMAL_CONDUCTION 
      if (include[TC_OP]){
        TC_RHS (d, dU, dcoeff, aflux, dt, nbeg, nend, grid);
        if (g_intStage == 1){
          double *inv_dl = GetInverse_dl(grid);
          IBOX_LOOP (domBox, i){  
            double inv_dl2 = inv_dl[i]*inv_dl[i];
#if EOS == PVTE_LAW && THERMAL_CONDUCTION == RK_LEGENDRE
            receiving_rate(d,grid,k,j,i,&C_dtp[TC_OP][k][j][i],&cu_rate[k][j][i]);
#else
            C_dtp[TC_OP][k][j][i] += 0.5*(dcoeff[i-1] + dcoeff[i])*inv_dl2;
#endif
            invDt_par     = dcoeff[i]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);
          }  
        }  
      }
      #endif

      #if VISCOSITY
      if (include[VISC_OP]) { 
        ViscousRHS (d, dU, dcoeff, aflux, dt, nbeg, nend, grid);
        if (g_intStage == 1){
          double *inv_dl = GetInverse_dl(grid);
          IBOX_LOOP (domBox, i){  
            double inv_dl2 = inv_dl[i]*inv_dl[i];
            C_dtp[VISC_OP][k][j][i] += 0.5*(dcoeff[i-1] + dcoeff[i])*inv_dl2;
            invDt_par     = dcoeff[i]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);
          }  
        }  
      }
      #endif /* VISCOSITY */
    }}
  } /* end if (includeDir(IDIR)) */

/* --------------------------------------------------------
   5.  X2-Sweep (g_dir == JDIR)
   -------------------------------------------------------- */

  if (includeDir[JDIR]){

    g_dir = JDIR;

    KBOX_LOOP (domBox,k){
    IBOX_LOOP (domBox,i){

      g_i = i; g_k = k;
      nbeg = domBox->jbeg;
      nend = domBox->jend;

  /* -- Compute total parabolic flux -- */

      #if RESISTIVITY
      if (include[RES_OP]){
        ResistiveRHS (d, dU, dcoeff_res, aflux, dt, nbeg, nend, grid);
        if (g_intStage == 1){
          double *inv_dl = GetInverse_dl(grid);
          JBOX_LOOP (domBox, j){  
            double inv_dl2 = inv_dl[j]*inv_dl[j];

            C_dtp[RES_OP+0][k][j][i] += 0.5*( dcoeff_res[0][j-1]
                                            + dcoeff_res[0][j])*inv_dl2;
            C_dtp[RES_OP+1][k][j][i] += 0.5*( dcoeff_res[1][j-1]
                                            + dcoeff_res[1][j])*inv_dl2;
            C_dtp[RES_OP+2][k][j][i] += 0.5*(  dcoeff_res[2][j-1]
                                             + dcoeff_res[2][j])*inv_dl2;

            invDt_par     = dcoeff_res[0][j]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);

            invDt_par     = dcoeff_res[1][j]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);

            invDt_par     = dcoeff_res[2][j]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);

          }  
        }  
      }
      #endif
  
      #if THERMAL_CONDUCTION 
      if (include[TC_OP]){
        TC_RHS (d, dU, dcoeff, aflux, dt, nbeg, nend, grid);
        if (g_intStage == 1){  
          double *inv_dl = GetInverse_dl(grid);
          JBOX_LOOP (domBox, j){  
            double inv_dl2 = inv_dl[j]*inv_dl[j];
#if EOS == PVTE_LAW && THERMAL_CONDUCTION == RK_LEGENDRE
            receiving_rate(d,grid,k,j,i,&C_dtp[TC_OP][k][j][i],&cu_rate[k][j][i]);
#else
            C_dtp[TC_OP][k][j][i] += 0.5*(dcoeff[j-1] + dcoeff[j])*inv_dl2;
#endif
            invDt_par     = dcoeff[j]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);
          }  
        }  
      }
      #endif

      #if VISCOSITY
      if (include[VISC_OP]) { 
        ViscousRHS (d, dU, dcoeff, aflux, dt, nbeg, nend, grid);
        if (g_intStage == 1){  
          double *inv_dl = GetInverse_dl(grid);
          JBOX_LOOP (domBox, j){  
            double inv_dl2 = inv_dl[j]*inv_dl[j];
            C_dtp[VISC_OP][k][j][i] += 0.5*(dcoeff[j-1] + dcoeff[j])*inv_dl2;
            invDt_par     = dcoeff[j]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);
          }  
        }  
      }  
      #endif /* VISCOSITY */
    }}
  }  /* end JDIR   */

/* --------------------------------------------------------
   6.  X3-Sweep (g_dir == KDIR)
   -------------------------------------------------------- */

  if (includeDir[KDIR]){

    g_dir = KDIR;

    JBOX_LOOP (domBox, j){
    IBOX_LOOP (domBox, i){

      g_i = i; g_j = j;
      nbeg = domBox->kbeg;
      nend = domBox->kend;

  /* -- Compute total parabolic flux -- */

      #if RESISTIVITY
      if (include[RES_OP]){
        ResistiveRHS (d, dU, dcoeff_res, aflux, dt, nbeg, nend, grid);
        if (g_intStage == 1){
          double *inv_dl = GetInverse_dl(grid);
          KBOX_LOOP (domBox, k){  
            double inv_dl2 = inv_dl[k]*inv_dl[k];

            C_dtp[RES_OP+0][k][j][i] += 0.5*( dcoeff_res[0][k-1]
                                            + dcoeff_res[0][k])*inv_dl2;
            C_dtp[RES_OP+1][k][j][i] += 0.5*( dcoeff_res[1][k-1]
                                            + dcoeff_res[1][k])*inv_dl2;
            C_dtp[RES_OP+2][k][j][i] += 0.5*(  dcoeff_res[2][k-1]
                                             + dcoeff_res[2][k])*inv_dl2;

            invDt_par     = dcoeff_res[0][k]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);

            invDt_par     = dcoeff_res[1][k]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);

            invDt_par     = dcoeff_res[2][k]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);
          }  
        }  
      }
      #endif
  
      #if THERMAL_CONDUCTION 
      if (include[TC_OP]){
        TC_RHS (d, dU, dcoeff, aflux, dt, nbeg, nend, grid);
        if (g_intStage == 1){  
          double *inv_dl = GetInverse_dl(grid);
          KBOX_LOOP (domBox, k){  
            double inv_dl2 = inv_dl[k]*inv_dl[k];
#if EOS == PVTE_LAW && THERMAL_CONDUCTION == RK_LEGENDRE
            receiving_rate(d,grid,k,j,i,&C_dtp[TC_OP][k][j][i],&cu_rate[k][j][i]);
#else
            C_dtp[TC_OP][k][j][i] += 0.5*(dcoeff[k-1] + dcoeff[k])*inv_dl2;
#endif
            invDt_par     = dcoeff[k]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);
          }  
        }  
      }
      #endif

      #if VISCOSITY
      if (include[VISC_OP]) { 
        ViscousRHS (d, dU, dcoeff, aflux, dt, nbeg, nend, grid);
        if (g_intStage == 1){  
          double *inv_dl = GetInverse_dl(grid);
          KBOX_LOOP (domBox, k){  
            double inv_dl2 = inv_dl[k]*inv_dl[k];
            C_dtp[VISC_OP][k][j][i] += 0.5*(dcoeff[k-1] + dcoeff[k])*inv_dl2;
            invDt_par     = dcoeff[k]*inv_dl2;
            max_invDt_par = MAX(max_invDt_par, invDt_par);
          }  
        }  
      }
      #endif /* VISCOSITY */
    }}
  }  /* end KDIR */
  
/* --------------------------------------------------------
   7. Take the maximum of inverse dt over domain and zero 
      right hand side in the internal boundary zones.
      Note: for CTU or dimensionally split methods, we
            take the maximum at the cell interface
            (the same is done for hyperbolic terms).
   -------------------------------------------------------- */

  if (timeStepping == EXPLICIT){
    #ifdef CTU
    return max_invDt_par;
    #endif
  }

#ifdef LIP_WI
  if (g_intStage == 1) lip_wi_rates(C_dtp[TC_OP], cu_rate);
#endif
  scrh = 0.0;
  BOX_LOOP(domBox, k,j,i){
    #if AMBIPOLAR_DIFFUSION
    if (include[AMB_DIFF_OP]){
      scrh = MAX(scrh, C_dtp[AMB_DIFF_OP][k][j][i]);
    }
    #endif

    #if RESISTIVITY
    if (include[RES_OP]){
      scrh = MAX(scrh, C_dtp[RES_OP+0][k][j][i]);
      scrh = MAX(scrh, C_dtp[RES_OP+1][k][j][i]);
      scrh = MAX(scrh, C_dtp[RES_OP+2][k][j][i]);
    }
    #endif

    #if THERMAL_CONDUCTION
    if (include[TC_OP]) {
      scrh = MAX(scrh, C_dtp[TC_OP][k][j][i]);
#if EOS == PVTE_LAW && THERMAL_CONDUCTION == RK_LEGENDRE
      scrh = MAX(scrh, cu_rate[k][j][i]);
#endif
    }
    #endif

    #if VISCOSITY
    if (include[VISC_OP]) scrh = MAX(scrh, C_dtp[VISC_OP][k][j][i]);
    #endif

    #if INTERNAL_BOUNDARY == YES
    if (d->flag[k][j][i] & FLAG_INTERNAL_BOUNDARY) {
      NVAR_LOOP(nv) dU[k][j][i][nv] = 0.0;
    }
    #endif
  }
#if EOS == PVTE_LAW && THERMAL_CONDUCTION == RK_LEGENDRE
  if (rate_capture) {
    double global_rate = scrh;
#ifdef PARALLEL
    MPI_Allreduce(&scrh,&global_rate,1,MPI_DOUBLE,MPI_MAX,MPI_COMM_WORLD);
#endif
    long key = LONG_MAX;
    int owner_i = IBEG, owner_j = JBEG, owner_k = KBEG;
    if (global_rate > 0.0 && scrh == global_rate) {
      BOX_LOOP(domBox,k,j,i) {
        const double rate = fmax(C_dtp[TC_OP][k][j][i],cu_rate[k][j][i]);
        if (rate == global_rate && rate_cell_key(grid,k,j,i) < key) {
          key = rate_cell_key(grid,k,j,i);
          owner_i = i; owner_j = j; owner_k = k;
        }
      }
    }
    long global_key = key;
#ifdef PARALLEL
    MPI_Allreduce(&key,&global_key,1,MPI_LONG,MPI_MIN,MPI_COMM_WORLD);
#endif
    if (global_key != LONG_MAX && key == global_key)
      rate_report(d,grid,C_dtp[TC_OP][owner_k][owner_j][owner_i],
                  cu_rate[owner_k][owner_j][owner_i],owner_k,owner_j,owner_i);
  }
#endif
  return scrh;
}

#endif /* PARABOLIC_FLUX != NO */
