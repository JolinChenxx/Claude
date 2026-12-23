"""Diagnostic, not a gate: P1 with sheets of 1-40 cells. python thickness.py WORKDIR (after run_gates.py)"""
import sys; import run_gates as g; from pathlib import Path
W=Path(sys.argv[1])
for n in (400,800):
    for c in (1,2,4,8,16,40):
        o=g.run(W,f"th{c}_{n}",n,tend=.3,z=(-.25,1.),u=(0.,.5),bc=("outflow","outflow"),body=(.4,.4+c/n))
        r=g.barrier(o,.3,.4,.4+c/n); print(n,c,"cells",*(f"{q} {v:.3f}" for q,v,_ in r))
