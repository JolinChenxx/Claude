from pathlib import Path
import difflib

tools = Path(__file__).resolve().parent
prior = tools.parent / "obs_1221A" / "build"
frozen = tools.parent / "source"
build = tools / "build"
build.mkdir(exist_ok=True)
for path in frozen.iterdir():
    (build / path.name).write_bytes((prior / path.name).read_bytes())
for name in ("makefile", "windows_compat.c", "windows_compat.h", "obs_1221a.h"):
    (build / name).write_bytes((prior / name).read_bytes())

def save(name, text):
    (build / name).write_text(text, encoding="utf-8", newline="\n")

def edit(name, pairs):
    text = (build / name).read_text(encoding="utf-8")
    for old, new in pairs:
        if text.count(old) != 1:
            raise RuntimeError((name, old, text.count(old)))
        text = text.replace(old, new)
    save(name, text)

for name in ("lip_glue.c","main.c","rkl.c","update_stage.c","parabolic_update.c"):
    path = build / name
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    for i,line in enumerate(lines):
        if "%a" in line:
            if "OBS(" not in line and "fprintf(out," not in line:
                raise RuntimeError((name, line))
            lines[i] = line.replace("%a","%B").replace("fprintf(out,","obs_format(out,")
    save(name, "".join(lines))

header = r"""
static inline void obs_word(FILE *file, double value) {
  uint64_t bits;
  memcpy(&bits,&value,sizeof bits);
  fprintf(file,"%016" PRIx64,bits);
}
static inline void obs_format(FILE *file, const char *format, ...) {
  va_list args;
  va_start(args,format);
  for (; *format; ++format) {
    if (*format!='%') { fputc(*format,file); continue; }
    ++format;
    switch (*format) {
      case 'B': obs_word(file,va_arg(args,double)); break;
      case 'd': fprintf(file,"%d",va_arg(args,int)); break;
      case 'u': fprintf(file,"%u",va_arg(args,unsigned)); break;
      case 'l':
        if (*++format!='d') QUIT_PLUTO(1);
        fprintf(file,"%ld",va_arg(args,long));
        break;
      default: QUIT_PLUTO(1);
    }
  }
  va_end(args);
}
"""
edit("obs_1221a.h", [
    ("#include <stdio.h>", "#include <stdio.h>\n#include <stdarg.h>\n#include <stdint.h>\n#include <inttypes.h>\n#include <string.h>"),
    ("#define OBS(...) do { FILE *out = obs_file(); fprintf(out,__VA_ARGS__); fflush(out); } while (0)",
     header + "\n#define OBS(...) do { FILE *out = obs_file(); obs_format(out,__VA_ARGS__); fflush(out); } while (0)"),
])
halo = r"""
  if (obs_window()) {
    FILE *out=obs_file();
    for (int aj=JBEG; aj<=JEND; ++aj) {
      const int jg=grid->beg[JDIR]+aj-JBEG;
      if (jg<3 || jg>5) continue;
      for (int ai=0; ai<NX1_TOT; ++ai) {
        const int ig=grid->beg[IDIR]+ai-IBEG;
        if (ig<10 || ig>17) continue;
        fprintf(out,"halo %ld %d %d %d %d %u",g_stepNumber,g_intStage,ig,jg,
                ai>=IBEG && ai<=IEND,(unsigned)d->flag[KBEG][aj][ai]);
        for (int q=0;q<NVAR;q++) obs_format(out," %B",d->Vc[q][KBEG][aj][ai]);
        fputc('\n',out);
      }
    }
    fflush(out);
  }
"""
edit("update_stage.c",[
    ("  State *stateL = &(sweep.stateL);",halo+"  State *stateL = &(sweep.stateL);"),
    ("          if (ig < 10 || ig > 16 || jg < 2 || jg > 4) continue;",
     """          if (g_dir==IDIR) {
            if (ig<9 || ig>17 || jg<3 || jg>5) continue;
          } else {
            if (ig<10 || ig>17 || jg<2 || jg>5) continue;
          }"""),
])
p=build/"update_stage.c"
s=p.read_text(encoding="utf-8")
old="if (ig>=11 && ig<=16 && jg>=3 && jg<=4)"
assert s.count(old)==2
save(p.name,s.replace(old,"if (ig>=10 && ig<=17 && jg>=3 && jg<=5)"))

source = r"""
      if (obs_window() && trace.ig>=10 && trace.ig<=17 && trace.jg>=3 && trace.jg<=5) {
        FILE *out=obs_file();
        obs_format(out,"source cell %ld %d %d %d %u %B %B %B %B",
                   g_stepNumber,g_intStage,trace.ig,trace.jg,(unsigned)d->flag[k][j][i],
                   dV,packet_m,packet_E,packet_pz);
        for (int q=0;q<NVAR;q++) obs_format(out," %B %B",before_source[q],source_u[q]);
        fputc('\n',out); fflush(out);
      }
"""
anchor="      if (trace.detailed && lip_source_cell_row(&trace,before_source,source_u,dV,packet_m,packet_E,packet_pz,"
edit("lip_glue.c",[(anchor,source+anchor),
    ('    replay_io_fail("write source cell commit marker","source_cell_audit",EIO);',
     '    replay_io_fail("write source cell commit marker","source_cell_audit",EIO);\n  if (obs_window()) OBS("source commit %ld\\n",g_stepNumber);')])
names=("lip_glue.c","main.c","rkl.c","update_stage.c","parabolic_update.c","obs_1221a.h")
for origin,label in ((frozen,"observation"),(prior,"format_and_coverage")):
    with (tools/f"{label}.diff").open("w",encoding="utf-8",newline="\n") as out:
        for name in names:
            original = origin / name
            before=original.read_text(encoding="utf-8").splitlines(keepends=True) if original.exists() else []
            after=(build/name).read_text(encoding="utf-8").splitlines(keepends=True)
            out.writelines(difflib.unified_diff(before,after,f"a/{name}" if before else "/dev/null",f"b/{name}"))

