from pathlib import Path
import difflib
import shutil

root=Path("D:/sim_tools/T119/H2")
frozen=Path("D:/sim_tools/T117/source")
h1=Path("D:/sim_tools/T118/H1/source")
archive=Path("results/S-v1a_gates/T119/H2")
archive.mkdir(exist_ok=True)
header=(root/"lip_h2_sum.h").read_text()

def edit(before):
    def change(old,new):
        nonlocal before
        if before.count(old)!=1:
            raise ValueError(f"unexpected anchor count for {old!r}: {before.count(old)}")
        before=before.replace(old,new)
    change('#include "lip_floor_pvte.h"','#include "lip_floor_pvte.h"\n#include "lip_h2_sum.h"')
    start=before.index('  if (grid->nproc[JDIR] != 1)',before.index('void LipSource('))
    end=before.index('\n',start)
    before=before[:start]+'  h2_plan(grid);'+before[end:]
    change('  replay_init(grid,0);','''  replay_init(grid,0);
  {
    const int metadata[] = {rp_mode, s_mpe, s_tpe, s_mdot, lip_src.nr,
                            grid->lbound[JDIR] != 0, g_intStage, parcel_count_next};
    const double clock[] = {g_time, dt, t_SI, dt_SI, drop_done_next};
    h2_agree("call-step", &g_stepNumber, sizeof g_stepNumber);
    h2_agree("call-clock", clock, sizeof clock);
    h2_agree("source-mode", metadata, sizeof metadata);
    h2_agree("source-parameters", g_inputParam, USER_DEF_PARAMETERS*sizeof(double));
    h2_stop("replicated-parcel-count", parcel_count_next < 0 || parcel_count_next > LIP_NPAR);
    for (int p=0; p<parcel_count_next; p+=16) {
      double values[48];
      int n=parcel_count_next-p < 16 ? parcel_count_next-p : 16;
      for (int q=0; q<n; ++q) {
        values[3*q]=parcel_launch_next[p+q];
        values[3*q+1]=parcel_original_next[p+q];
        values[3*q+2]=parcel_mass_next[p+q];
      }
      h2_agree("replicated-parcels", values, (size_t)(3*n)*sizeof(double));
    }
  }''')
    change('    if (!v1r) IDOM_LOOP(i) {','''    if (!v1r) {
      h2_begin("drop_W", nz);
      IDOM_LOOP(i) {''')
    change('        if (Yc > 0.5 && in_row) drop_W += d->Vc[RHO][k][j][i] * LIP_RHO_SI * Yc * 2.0 * CONST_PI * rr * dr * grid->dx[JDIR][j] * LIP_LEN_SI;', '''        if (Yc > 0.5 && in_row)
          h2_put("drop_W", i, j-JBEG, d->Vc[RHO][k][j][i] * LIP_RHO_SI * Yc * 2.0 * CONST_PI * rr * dr * grid->dx[JDIR][j] * LIP_LEN_SI);''')
    change('''#ifdef PARALLEL
    { double wl = drop_W; MPI_Allreduce(&wl, &drop_W, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD); }
#endif''','''      h2_fold("drop_W", &drop_W, 1);
    }''')
    left=before.index('  double pe_norm = 1.0;')
    right=before.index('    double m_tgt',left)
    condition=before[left:right]
    before=before[:left]+condition.replace('if (','if (rp_mode != 2 && ',1) + before[right:]
    change('''    IDOM_LOOP(i) {
      double rr = grid->x[IDIR][i] * LIP_LEN_SI, drr = grid->dx[IDIR][i] * LIP_LEN_SI;
      if (lip_solid_ij(grid, i, JBEG)) continue;
      m_gas += lip_src_get(&lip_src, s_mpe, t_SI, rr) * 2.0 * CONST_PI * rr * drr;
    }
#ifdef PARALLEL
    { double lg = m_gas; MPI_Allreduce(&lg, &m_gas, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD); }
#endif''','''    h2_stop("PE-target-finite", !isfinite(m_tgt));
    h2_agree("PE-target", &m_tgt, sizeof m_tgt);
    h2_begin("PE-m_gas", 1);
    IDOM_LOOP(i) {
      double rr = grid->x[IDIR][i] * LIP_LEN_SI, drr = grid->dx[IDIR][i] * LIP_LEN_SI;
      if (lip_solid_ij(grid, i, JBEG)) continue;
      h2_put("PE-m_gas", i, 0, lip_src_get(&lip_src, s_mpe, t_SI, rr) * 2.0 * CONST_PI * rr * drr);
    }
    h2_fold("PE-m_gas", &m_gas, 1);''')
    change('    if (m_gas > 0.0 && m_tgt > 0.0) pe_norm = m_tgt / m_gas;',
           '    if (m_gas > 0.0 && m_tgt > 0.0) pe_norm = m_tgt / m_gas;\n    h2_stop("PE-normalization", !isfinite(pe_norm));')
    change('  if (v1r && parcel_count_next > 0) {','''  if (v1r && parcel_count_next > 0) {
    h2_begin("par_W", 2*parcel_count_next);''')
    change('''          par_W[2 * p] += w;
          par_W[2 * p + 1] += w * lip_drop_q(qfm_c[j][i], K_c[j][i], par_a[p]);''','''          h2_put("par_W", i, 2*p, w);
          h2_put("par_W", i, 2*p+1, w * lip_drop_q(qfm_c[j][i], K_c[j][i], par_a[p]));''')
    change('''#ifdef PARALLEL
    { static double tmp[2 * LIP_NPAR]; memcpy(tmp, par_W, 2 * parcel_count_next * sizeof(double));
      MPI_Allreduce(tmp, par_W, 2 * parcel_count_next, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD); }
#endif''','''    h2_fold("par_W", par_W, 2*parcel_count_next);
    h2_agree("parcel-row-activity", &par_any, sizeof par_any);''')
    idx=before.index('  static double (*pending)[NVAR];',before.index('void LipSource('))
    before=before[:idx]+'''  if (par_any) h2_begin("par_ev", parcel_count_next);
'''+before[idx:]
    change('            par_ev[p] += sc * par_C[p] * rho * Y * lip_drop_q(qfm_c[j][i], K_c[j][i], par_a[p]) * dV;',
           '            h2_put("par_ev", i, p, sc * par_C[p] * rho * Y * lip_drop_q(qfm_c[j][i], K_c[j][i], par_a[p]) * dV);')
    change('''#ifdef PARALLEL
    { static double tmp[LIP_NPAR]; memcpy(tmp, par_ev, parcel_count_next * sizeof(double));
      MPI_Allreduce(tmp, par_ev, parcel_count_next, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD); }
#endif''','''    h2_fold("par_ev", par_ev, parcel_count_next);''')
    return before

def diff(old,new,name):
    return "".join(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),
                 fromfile=f"a/pluto/lip/{name}" if old else "/dev/null",tofile=f"b/pluto/lip/{name}"))

for label,base in (("reference",frozen),("combined",h1)):
    old=(base/"lip_glue.c").read_text(encoding="utf-8")
    new=edit(old)
    directory=root/label
    directory.mkdir(exist_ok=True)
    for path in base.iterdir():
        if path.is_file(): shutil.copyfile(path,directory/path.name)
    (directory/"lip_glue.c").write_text(new,encoding="utf-8",newline="\n")
    (directory/"lip_h2_sum.h").write_text(header,encoding="ascii",newline="\n")
    (archive/f"H2_on_{label}.diff").write_text(diff(old,new,"lip_glue.c")+diff("",header,"lip_h2_sum.h"),
                                                 encoding="utf-8",newline="\n")
