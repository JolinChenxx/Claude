from pathlib import Path
import difflib
import json
import shutil
from fixture_build_helpers import tools, gcc, compile, digest

old = Path("D:/sim_tools/T117/obs_1221A_3b/build")
frozen = Path("D:/sim_tools/T117/source")
manifest = json.loads((tools / "build.json").read_text())

def inject(text, marker, addition, before=False):
    if text.count(marker) != 1:
        raise ValueError(f"unexpected marker count: {marker!r}")
    return text.replace(marker, addition + marker if before else marker + addition)

for variant in ("combined", "reference"):
    base = tools / f"{variant}_mpi"
    dest = tools / f"{variant}_dump14_observer"
    assert digest(base / "pluto.exe") == manifest["builds"][variant]["mpi"]["sha256"]
    shutil.copytree(base, dest, copy_function=shutil.copy2)
    diffs = []
    def save(name, original, updated):
        (dest / name).write_text(updated, encoding="utf-8")
        diffs.extend(difflib.unified_diff(original.splitlines(True), updated.splitlines(True),
                    f"{variant}/{name}", f"observer/{name}"))

    for name in ("rkl.c", "update_stage.c", "parabolic_update.c"):
        assert digest(base / name) == digest(frozen / name)
        save(name, (base / name).read_text(encoding="utf-8"), (old / name).read_text(encoding="utf-8"))

    name = "obs_1221a.h"
    observed = (old / name).read_text(encoding="utf-8")
    observed = observed.replace("<= 7807", "<= 7870")
    save(name, "", observed)

    name = "main.c"
    original = (base / name).read_text(encoding="utf-8")
    modified = inject(original, '#include "pluto.h"\n', '#include "obs_1221a.h"\n')
    oldmain = (old / name).read_text(encoding="utf-8").splitlines(keepends=True)
    for i, line in enumerate(oldmain):
        if "OBS(" not in line:
            continue
        if "reduce local" in line:
            modified = inject(modified, oldmain[i + 1], line, before=True)
        else:
            modified = inject(modified, oldmain[i - 1], line)
    save(name, original, modified)

    name = "lip_glue.c"
    original = (base / name).read_text(encoding="utf-8")
    modified = inject(original, '#include "lip_glue.h"\n', '#include "obs_1221a.h"\n')
    modified = inject(modified, '    h2_stop("PE-normalization", !isfinite(pe_norm));\n', r'''
    if (obs_window()) OBS("PE global %ld %B %B %B\n",g_stepNumber,m_gas,m_tgt,pe_norm);
''')
    modified = inject(modified, '    /* 3./4. update cells */\n', r'''
    if (obs_window() && grid->beg[IDIR]+i-IBEG==12) {
      OBS("column head %ld %B %B %B %B %B\n",g_stepNumber,I_top,A_s,I_s,I_e,absd);
      for (int cj=JBEG; cj<=JEND; ++cj) {
        int gj=grid->beg[JDIR]+cj-JBEG;
        double density=d->Vc[RHO][k][cj][i], tracer=d->Vc[TRC][k][cj][i];
        OBS("optical %ld %d %d %B %B %B %B %B %B %B %B %B\n",
            g_stepNumber,gj,lip_solid_ij(grid,i,cj),density,tracer,
            d->Vc[PRS][k][cj][i],temperature_next[cj][i],dz[cj-JBEG],
            al[cj-JBEG],q[cj-JBEG],Qc[cj],Qdep[cj]);
      }
    }
''', before=True)
    modified = inject(modified, '      budget_next[4] += dE_rad*dV; budget_next[5] += withheld*dV;\n', r'''
      if (obs_window() && grid->beg[IDIR]+i-IBEG==12)
        OBS("column rate %ld %d %B %B %B %B %B\n",g_stepNumber,grid->beg[JDIR]+j-JBEG,
            rhoe,ql,dE_rad,dt_SI,ql-dE_rad/dt_SI);
''')
    modified = inject(modified, '      if (trace.detailed && lip_source_cell_row(&trace,before_source,source_u,dV,packet_m,packet_E,packet_pz,\n', r'''
      if (obs_window() && trace.ig>=10 && trace.ig<=17 && trace.jg>=3 && trace.jg<=5) {
        FILE *out=obs_file();
        obs_format(out,"source cell %ld %d %d %d %u %B %B %B %B",
                   g_stepNumber,g_intStage,trace.ig,trace.jg,(unsigned)d->flag[k][j][i],
                   dV,packet_m,packet_E,packet_pz);
        for (int q=0;q<NVAR;q++) obs_format(out," %B %B",before_source[q],source_u[q]);
        fputc('\n',out); fflush(out);
      }
''', before=True)
    winner = next(line for line in modified.splitlines(True) if "Dts->invDt_hyp = MAX(Dts->invDt_hyp, inv_src" in line)
    modified = inject(modified, winner, r'''
  if (obs_window()) OBS("source winner %ld %d %d %d %B %B %B %B\n",g_stepNumber,lim_kind,
      lim_i<0?-1:grid->beg[IDIR]+lim_i-IBEG,lim_j<0?-1:grid->beg[JDIR]+lim_j-JBEG,
      inv_src,Dts->invDt_hyp,lim_rhoe,lim_q);
''', before=True)
    save(name, original, modified)

    patch = dest / "observation.diff"
    patch.write_text("".join(diffs), encoding="utf-8")
    record = compile([gcc / "mingw32-make.exe", "-j", "1"], dest, "observation")
    record.update(diff_sha256=digest(patch), parent=manifest["builds"][variant]["mpi"]["sha256"])
    (dest / "build.json").write_text(json.dumps(record, indent=2))
    print(json.dumps(record), flush=True)

