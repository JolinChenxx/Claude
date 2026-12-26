from pathlib import Path
import shutil
import subprocess
import os
from hashlib import file_digest
import json

tools = Path(__file__).resolve().parent
base = tools.parent
source = base / "source"
build = tools / "build"
build.mkdir(exist_ok=True)
for file in source.iterdir():
    (build / file.name).write_bytes(file.read_bytes())
for name in ("makefile", "windows_compat.c", "windows_compat.h"):
    (build / name).write_bytes((base / "mpi" / name).read_bytes())
def edit(name, pairs):
    path = build / name
    text = path.read_bytes().decode("utf-8")
    for anchor, extra, after in pairs:
        if text.count(anchor) != 1:
            raise ValueError((name, anchor, text.count(anchor)))
        text = text.replace(anchor, anchor + extra if after else extra + anchor)
    path.write_bytes(text.encode("utf-8"))

header = r"""#ifndef OBS_1221A_H
#define OBS_1221A_H
#include <stdio.h>
static inline int obs_window(void) {
  return g_stepNumber >= 7682 && g_stepNumber <= 7807;
}
static inline int obs_clock(void) {
  return g_stepNumber >= 7803 && g_stepNumber <= 7807;
}
static inline FILE *obs_file(void) {
  static FILE *file;
  if (!file) {
    char name[64];
    snprintf(name,sizeof name,"obs_%d.log",prank);
    file = fopen(name,"a");
    if (!file) QUIT_PLUTO(1);
  }
  return file;
}
#define OBS(...) do { FILE *out = obs_file(); fprintf(out,__VA_ARGS__); fflush(out); } while (0)
#endif
"""
(build / "obs_1221a.h").write_text(header, encoding="ascii")
edit("lip_glue.c", [
    ('#include "lip_glue.h"', '\n#include "obs_1221a.h"', True),
    ('      m_gas += lip_src_get(&lip_src, s_mpe, t_SI, rr) * 2.0 * CONST_PI * rr * drr;',
     '''
      if (obs_window())
        OBS("term %ld %d %a %a %a\\n",g_stepNumber,grid->beg[IDIR]+i-IBEG,
            rr,lip_src_get(&lip_src,s_mpe,t_SI,rr)*2.0*CONST_PI*rr*drr,m_gas);''', True),
    ('#ifdef PARALLEL\n    { double lg = m_gas;',
     '    if (obs_window()) OBS("PE local %ld %a %a\\n",g_stepNumber,m_gas,m_tgt);\n', False),
    ('    if (m_gas > 0.0 && m_tgt > 0.0) pe_norm = m_tgt / m_gas;',
     '\n    if (obs_window()) OBS("PE global %ld %a %a %a\\n",g_stepNumber,m_gas,m_tgt,pe_norm);', True),
    ('        double mdot = lip_src_get(&lip_src, s_mdot, t_SI, r);',
     '\n        if (obs_window()) OBS("Knight input %ld %d %a %a\\n",g_stepNumber,grid->beg[IDIR]+i-IBEG,mdot,v[PRS]);', True),
    ('          double hv = lip_vapour_enthalpy(&lip_eos, rv, uv, Tv);',
     '\n          if (obs_window()) OBS("Knight admitted %ld %d %a %a %a\\n",g_stepNumber,grid->beg[IDIR]+i-IBEG,mdot,dm,hv);', True),
    ('        if (mpe > 0.0) {',
     '        if (obs_window()) OBS("PE input %ld %d %a %a\\n",g_stepNumber,grid->beg[IDIR]+i-IBEG,mpe,v[PRS]);\n', False),
    ('            double dm = mpe / dz[0] * dt_SI;',
     '\n            if (obs_window()) OBS("PE admitted %ld %d %a %a %a\\n",g_stepNumber,grid->beg[IDIR]+i-IBEG,mpe,dm,hpe);', True),
    ('  Dts->invDt_hyp = MAX(Dts->invDt_hyp, inv_src * LIP_TIME_SI / RuntimeGet()->cfl);',
     '''  if (obs_clock()) OBS("source winner %ld %d %d %d %a %a %a %a\\n",g_stepNumber,lim_kind,
      lim_i<0?-1:grid->beg[IDIR]+lim_i-IBEG,lim_j<0?-1:grid->beg[JDIR]+lim_j-JBEG,
      inv_src,Dts->invDt_hyp,lim_rhoe,lim_q);
''', False),
])
edit("main.c", [
    ('#include "pluto.h"', '\n#include "obs_1221a.h"', True),
    ('  xloc = Dts->invDt_hyp;',
     '  if (obs_clock()) OBS("reduce local %ld %a %a\\n",g_stepNumber,Dts->invDt_hyp,Dts->invDt_par);\n', False),
    ('  Dts->invDt_par = xglob;',
     '\n  if (obs_clock()) OBS("reduce global %ld %a %a\\n",g_stepNumber,Dts->invDt_hyp,Dts->invDt_par);', True),
    ('  dtnext = MIN(dtnext, runtime->cfl_max_var*g_dt);',
     '''
  if (obs_clock()) OBS("dt %ld %a %a %a\\n",g_stepNumber,g_dt,runtime->cfl_max_var*g_dt,dtnext);''', True),
])
edit("rkl.c", [
    ('#include "pluto.h"', '\n#include "obs_1221a.h"', True),
    ('  Dts->Nrkl = s_RKL;',
     '\n  if (obs_clock()) OBS("RKL stages %ld %a %a %d\\n",g_stepNumber,g_time,dt,s_RKL);', True),
    ('  const int invalid=rkl_trial(d,dt,Dts,grid);',
     '\n  if (obs_clock()) OBS("RKL trial %ld %a %a %u %d %d\\n",g_stepNumber,time,dt,depth,invalid,Dts->Nrkl);', True),
])
face = r"""
      if (obs_window()) {
        for (int face=nbeg-1; face<=nend; ++face) {
          const int left_i = g_dir==IDIR ? face : i;
          const int left_j = g_dir==JDIR ? face : j;
          const int right_i = left_i+(g_dir==IDIR), right_j = left_j+(g_dir==JDIR);
          const int ig = grid->beg[IDIR]+left_i-IBEG, jg = grid->beg[JDIR]+left_j-JBEG;
          if (ig < 10 || ig > 16 || jg < 2 || jg > 4) continue;
          FILE *out=obs_file();
          fprintf(out,"face %ld %d %d %d %d %u %u %a",
                  g_stepNumber,g_intStage,g_dir,ig,jg,(unsigned)d->flag[k][left_j][left_i],
                  (unsigned)d->flag[k][right_j][right_i],sweep.press[face]);
          for (int q=0;q<NVAR;q++) fprintf(out," %a %a %a %a %a",Uc[k][left_j][left_i][q],
              Uc[k][right_j][right_i][q],stateL->v[face][q],stateR->v[face][q],sweep.flux[face][q]);
          fputc('\n',out); fflush(out);
        }
      }
"""
cell = r"""
        if (obs_window()) {
          const int ig=grid->beg[IDIR]+i-IBEG, jg=grid->beg[JDIR]+j-JBEG;
          if (ig>=11 && ig<=16 && jg>=3 && jg<=4) {
            FILE *out=obs_file();
            fprintf(out,"cell %ld %d %d %d %d %u",g_stepNumber,g_intStage,g_dir,ig,jg,(unsigned)d->flag[k][j][i]);
            for (int q=0;q<NVAR;q++) fprintf(out," %a %a",Uc[k][j][i][q],sweep.rhs[*ip][q]);
            fputc('\n',out); fflush(out);
          }
        }
"""
edit("update_stage.c", [
    ('#include "pluto.h"', '\n#include "obs_1221a.h"', True),
    ('      RightHandSide (&sweep, Dts, nbeg, nend, dt, grid);',face,False),
    ('        #if RADIATION_NR\n        NMHD_LOOP(nv) {',
     cell.replace('"cell ', '"cell pre '),False),
    ('      #ifdef CHOMBO\n      for ((*ip) = nbeg-1;', '''
      if (obs_window()) for ((*ip)=nbeg;(*ip)<=nend;(*ip)++) {
''' + cell + '      }\n',False),
    ('    DOM_LOOP(k,j,i) Dts->invDt_hyp = MAX(Dts->invDt_hyp, C_dt[k][j][i]);',
     r'''
    if (obs_clock()) {
      double best=-1.0; int wi=-1,wj=-1;
      DOM_LOOP(k,j,i) if (C_dt[k][j][i]>best) {
        best=C_dt[k][j][i]; wi=grid->beg[IDIR]+i-IBEG; wj=grid->beg[JDIR]+j-JBEG;
      }
      OBS("hydro winner %ld %d %d %a\n",g_stepNumber,wi,wj,best);
    }
''', False),
])

edit("parabolic_update.c", [
    ('#include "pluto.h"', '\n#include "obs_1221a.h"', True),
    ('  if (rate_capture) {\n    double global_rate = scrh;',
     r"""
  if (rate_capture && obs_clock()) {
    double best=-1.0; int wi=-1,wj=-1,kind=0;
    BOX_LOOP(domBox,k,j,i) {
      const double thermal=C_dtp[TC_OP][k][j][i], cu=cu_rate[k][j][i];
      const double rate=fmax(thermal,cu);
      if (rate>best) {
        best=rate; wi=grid->beg[IDIR]+i-IBEG; wj=grid->beg[JDIR]+j-JBEG;
        kind=cu>thermal?2:1;
      }
    }
    OBS("par winner %ld %d %d %d %a %a\n",g_stepNumber,kind,wi,wj,best,scrh);
  }
""",False),
])
