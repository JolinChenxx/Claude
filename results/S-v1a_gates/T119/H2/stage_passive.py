from pathlib import Path
import difflib
root=Path("D:/sim_tools/T119/H2/passive")
p=root/"lip_glue.c"
old=p.read_text(encoding="utf-8")
s=old
def change(a,b):
    global s
    assert s.count(a)==1, a
    s=s.replace(a,b)
change('#include "lip_h2_sum.h"', '#include "lip_h2_sum.h"\n#include <inttypes.h>')
change('  if (rp_mode == 1) for (i = 0; i < NX1_TOT; i++) rp_m[i] = rp_E[i] = rp_pz[i] = 0.0;', '''  if (rp_mode == 1) for (i = 0; i < NX1_TOT; i++) rp_m[i] = rp_E[i] = rp_pz[i] = 0.0;
  const char *observe_option=getenv("LIP_H2_PASSIVE_PACKETS");
  const int observe=observe_option && strcmp(observe_option,"1")==0;
  h2_agree("passive-observer-mode", &observe, sizeof observe);
  h2_stop("passive-observer-requires-replay-off", observe && rp_mode != 0);
  static double (*passive)[3];
  if (observe && !passive) passive=malloc((size_t)NX1_TOT*sizeof *passive);
  if (observe) {
    h2_stop("passive-observer-allocation", !passive);
    memset(passive,0,(size_t)NX1_TOT*sizeof *passive);
  }''')
change('          if (rp_mode == 1) { rp_m[i] += dm * dV; rp_E[i] += dm * hv * dV; }',
       '          if (rp_mode == 1) { rp_m[i] += dm * dV; rp_E[i] += dm * hv * dV; }\n          if (observe) { passive[i][0] += dm*dV; passive[i][1] += dm*hv*dV; }')
change('          if (g_inputParam[VMOM] > 0.5) { pz += dm * uv; injected_momentum_next[0] += dm * uv * dV; if (rp_mode == 1) rp_pz[i] += dm * uv * dV; }',
       '          if (g_inputParam[VMOM] > 0.5) { pz += dm * uv; injected_momentum_next[0] += dm * uv * dV; if (rp_mode == 1) rp_pz[i] += dm * uv * dV; if (observe) passive[i][2] += dm*uv*dV; }')
change('            if (rp_mode == 1) { rp_m[i] += dm * dV; rp_E[i] += dm * hpe * dV; }',
       '            if (rp_mode == 1) { rp_m[i] += dm * dV; rp_E[i] += dm * hpe * dV; }\n            if (observe) { passive[i][0] += dm*dV; passive[i][1] += dm*hpe*dV; }')
change('#undef LIP_SWAP\n', '''#undef LIP_SWAP
  if (observe) {
    static FILE *packets;
    if (!packets) {
      char name[80];
      snprintf(name,sizeof name,"h2_passive_packets_%d.log",prank);
      packets=fopen(name,"ab");
    }
    int failed=!packets;
    if (packets) {
      IDOM_LOOP(i) {
        uint64_t words[3];
        memcpy(words,passive[i],sizeof words);
        failed |= fprintf(packets,"%ld %d %d %016" PRIx64 " %016" PRIx64 " %016" PRIx64 "\\n",
                          g_stepNumber,g_intStage,grid->beg[IDIR]+i-IBEG,
                          words[0],words[1],words[2])<0;
      }
      failed |= fprintf(packets,"commit %ld %d\\n",g_stepNumber,g_intStage)<0;
      failed |= fflush(packets)!=0;
    }
    h2_stop("passive-observer-output",failed);
  }
''')
p.write_text(s,encoding="utf-8",newline="\n")
path=Path("results/S-v1a_gates/T119/H2/passive_reference.diff")
path.write_text("".join(difflib.unified_diff(old.splitlines(keepends=True),s.splitlines(keepends=True),
                fromfile="a/pluto/lip/lip_glue.c",tofile="b/pluto/lip/lip_glue.c")),encoding="utf-8",newline="\n")

