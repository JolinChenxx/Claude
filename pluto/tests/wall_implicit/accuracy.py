"""Error of the switch-on and switch-off runs of run_gates.py (--only full) against a small-step explicit reference.\nRun inside the --work directory: python accuracy.py"""
import shutil, subprocess, sys, numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
W=Path('.').resolve()
def go(j):
    c,src,exe,cfl,par=j; d=W/f"a_{c}"; shutil.rmtree(d,ignore_errors=True); d.mkdir()
    for x in ("lip_tables","remap_in"): shutil.copytree(W/src/x,d/x)
    t=(W/src/"pluto.ini").read_text().replace("CFL              0.4",f"CFL              {cfl}").replace("rmax_par         1000",f"rmax_par         {par}").replace("-1.0  5   single","0.2  -1   single")
    (d/"pluto.ini").write_text(t); r=subprocess.run([W/exe/"pluto"],cwd=d,capture_output=True,text=True,timeout=100)
    f=sorted(d.glob("data.*.dbl"))[-1]; return c,(d/"dbl.out").read_text().splitlines()[-1].split()[3],np.frombuffer(f.read_bytes(),"<f8").reshape(-1,576)
J=[]
for w in ("low","wall"):
    J+=[(w+"_ref",f"f_{w}_base","base",0.002,1000),(w+"_ref2",f"f_{w}_base","base",0.004,1000)]
    for cfl in (0.4,0.1,0.025,0.00625): J+=[(f"{w}_off_{cfl}",f"f_{w}_off","new",cfl,1000),(f"{w}_on_{cfl}",f"f_{w}_on","new",cfl,1000)]
R={}
with ThreadPoolExecutor(2) as ex:
    for c,s,a in ex.map(go,J): R[c]=(s,a)
for c in R:
    w=c.split("_")[0]; a=R[c][1]; b=R[w+"_ref"][1]
    rel=lambda v:(np.max(np.abs(a[v]/b[v]-1)), np.sum(np.abs(a[v]-b[v]))/np.sum(np.abs(b[v])))
    log=W/f"a_{c}/wall_implicit.log"; n=len(log.read_text().splitlines())-1 if log.exists() else 0
    print(c,"steps",R[c][0],"stiff steps",n,"rho max %.2e L1 %.2e p max %.2e L1 %.2e"%(*rel(0),*rel(4)))
