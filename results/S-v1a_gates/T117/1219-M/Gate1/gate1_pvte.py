from pathlib import Path
local=Path(__file__).parent
text=(local/"inherited_stencils.py").read_text(encoding="utf-8-sig")
exec(text[:text.index("exe=build(")].replace('inherited_stencils")','gate1_pvte_v2")'))
exec(text[text.index("def batch("):text.index("def flux(")])

def inc(name):
    return (local/name).read_text(encoding="ascii")

patches=[]
def change(filename, old, new):
    patches.append((filename,old,new))
def after(filename, anchor, extra):
    change(filename,anchor,anchor+"\n"+extra)
def before(filename, anchor, extra):
    change(filename,anchor,extra+"\n"+anchor)

for name in ("main.c","split_source.c","rkl.c","tc_rhs.c","wall_move.c","update_stage.c","init.c"):
    after(name,'#include "lip_glue.h"' if name=="init.c" else '#include "pluto.h"',inc("gate1_observer.h")+
          (inc("gate1_snapshot.inc") if name=="main.c" else ""))
before("main.c","    if (cmd_line.jet != -1) SetJetDomain (&data, cmd_line.jet, runtime.log_freq, grd);",
       '    if (first_step && !lip_wall_table_on()) gate_snapshot("entry",&data,grd);')
after("main.c","    g_time += g_dt;",'    gate_snapshot("step_exit",&data,grd);')
# The four calls in the full-step branch are the physical parity order.
old="""  if ((g_stepNumber%2) == 0){
    err = AdvanceStep (d, Dts, grid);
    SplitSource (d, g_dt, Dts, grid);
  }else{
    SplitSource (d, g_dt, Dts, grid);
    err = AdvanceStep (d, Dts, grid);
  }"""
new="""  if ((g_stepNumber%2) == 0){
    err = AdvanceStep (d, Dts, grid);
    gate_snapshot("hydro_exit",d,grid);
    SplitSource (d, g_dt, Dts, grid);
  }else{
    SplitSource (d, g_dt, Dts, grid);
    err = AdvanceStep (d, Dts, grid);
    gate_snapshot("hydro_exit",d,grid);
  }"""
change("main.c",old,new)
before("split_source.c","  LipSource (d, dt, Dts, grid);",'  gate_snapshot("source_entry",d,grid);')
after("split_source.c","  LipSource (d, dt, Dts, grid);",'  gate_snapshot("source_exit",d,grid);')
after("split_source.c","  RKL (d, dt, Dts, grid);",'  gate_snapshot("rkl_exit",d,grid);')
before("wall_move.c","  if (!first && nchg > 0.0) transaction(d, grid, snew);",
       '  if (!first && (restarted || nchg>0.)) gate_snapshot(restarted?"entry":"remap_before",d,grid);')
before("wall_move.c","  epoch_record(grid, k, nchg, 1, first);",
       '  if (!first && nchg>0.) gate_snapshot("remap_after",d,grid);')
after("update_stage.c","        lip_wall_flux (&sweep, nbeg-1, nend, dt, grid);",inc("gate1_hydro.inc"))
after("tc_rhs.c","  TC_Flux (d->Tc, &sweep, dcoeff, beg-1, end, grid);",inc("gate1_tc.inc"))
before("rkl.c","  Dts->invDt_par  = ParabolicRHS(d, MY_0, &box, NULL, RK_LEGENDRE, 1.0, grid);",
       '  memset(gate_tc_rhs,0,sizeof gate_tc_rhs);')
after("rkl.c","  Dts->invDt_par  = ParabolicRHS(d, MY_0, &box, NULL, RK_LEGENDRE, 1.0, grid);",
      '  const long double gate_rhs0[2]={gate_tc_rhs[0].sum,gate_tc_rhs[1].sum};')
before("rkl.c","  if (rkl_stage_invalid(Y_jm1,d,&box,grid)) { g_time=t0; return 1; }\n  /* s loop */",
       '  long double gate_prev[2]={0}, gate_now[2]={mu_tilde_j*tau*gate_rhs0[0],mu_tilde_j*tau*gate_rhs0[1]};')
before("rkl.c","    ParabolicRHS (d, MY_jm1, &box, NULL, RK_LEGENDRE, 1.0, grid);",
       '    memset(gate_tc_rhs,0,sizeof gate_tc_rhs);')
after("rkl.c","    ParabolicRHS (d, MY_jm1, &box, NULL, RK_LEGENDRE, 1.0, grid);",r'''
    for(int q=0;q<2;q++) {
      const long double next=mu_j*gate_now[q]+nu_j*gate_prev[q]
        +tau*mu_tilde_j*gate_tc_rhs[q].sum+gamma_j*tau*gate_rhs0[q];
      gate_prev[q]=gate_now[q];
      gate_now[q]=next;
    }
''')
after("rkl.c","  DOM_LOOP (k,j,i) NVAR_LOOP(nv) d->Uc[k][j][i][nv] = Y_jm1[k][j][i][nv];",
      '  for(int q=0;q<2;q++) gate_add(gate_tc_accepted+q,gate_now[q]);')
before("init.c","void lip_apply_walls(Data *d, Grid *grid)",inc("gate1_legacy.inc"))
change("init.c","""  if (!lip_wall_table_on())
    t_wall = g_time;   /* legacy: the only place the wall geometry advances (once per full step) */
  wall_update(d, grid);""","""  const int changes=gate_legacy_before(d,grid);
  if (!lip_wall_table_on())
    t_wall = g_time;   /* legacy: the only place the wall geometry advances (once per full step) */
  wall_update(d, grid);
  if (changes) gate_snapshot("legacy_after",d,grid);""")
exe=build("gate1_pvte_observer_v2",patches)

# Check the independently pinned common inputs before preparing the real legacy control.
common=Path("D:/sim_runs/T117/X_restart_90/lip_tables")
legacy=Path("D:/sim_runs/T109/ctrlW800")
pins={"eos.bin":"9c1d07ff811d3106ed6580ffdac6ccc12f7ef2c119a8f7608a75d8cf4626d1bd",
      "opt.bin":"66f620dc97f7312b0d41d24b101b227c8641055f29ebfaf3833f046d80f3af27",
      "target_source.bin":"5deaf73ee85fbe21fdbd06a178853fca2a7feda6f194c551a775d19afe9c044c",
      "crater.txt":"047c9731eaf750ea9274e81ee5c4875579234154e30fe4b49cad3bc2ebed957f",
      "crown.txt":"ad8569955a0869fb7b46a79ab58c3fe00e1c8bddb097882c2f62962c674088cf"}
dest=root/"legacy_control"
dest.mkdir()
(dest/"lip_tables").mkdir()
for name,digest in pins.items():
    source=(common if name in ("eos.bin","opt.bin") else legacy/"lip_tables")/name
    assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
    shutil.copy2(source,dest/"lip_tables"/name)
ini=(legacy/"pluto.ini").read_text()
for key,val in (("NEC_LIMIT",0),("BD_ON",0),("CROWN_ON",1)):
    assert re.search(rf"(?m)^{key}\s+{val}(?:\s|$)",ini),key
ini,n=re.subn(r"(?m)^tstop\s+\S+","tstop 46",ini)
assert n==1
(dest/"pluto.ini").write_text(ini)
env["LIP_REPLAY"]="write"
env["LIP_SOURCE_AUDIT"]="1"
env["LIP_RKL_RATE_AUDIT"]="1"
print("Starting the isolated 46 ns legacy write-path diagnostic",flush=True)
batch(exe,[(dest.name,(16,1),())])
