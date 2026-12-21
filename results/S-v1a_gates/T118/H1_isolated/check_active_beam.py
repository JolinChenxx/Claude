from pathlib import Path
from struct import unpack_from
from math import fsum
import json
root=Path("D:/sim_runs/T118/H1/active_pair_declared_start")
result={}
for case in ("writer","matched"):
    folder=root/case
    idx=int((folder/"dbl.out").read_text().splitlines()[-1].split()[0])
    quantities=[]
    for rank in (0,1):
        data=(folder/f"source_restart_{idx:04d}_{rank}.bin").read_bytes()
        assert data[:4]==b"RPC2"
        nx=unpack_from("<I",data,32)[0]
        offset=244+8+nx*4+4+(1+3*4096)*8
        quantities.append(unpack_from("<11d",data,offset))
    left,right=quantities
    assert left[:2]==right[:2]
    launch,evap=left[:2]
    beam,gas,target,escape=[fsum(q[i] for q in quantities) for i in range(2,6)]
    residual=abs(beam-fsum((gas,target,escape)))/fsum(map(abs,(beam,gas,target,escape)))
    result[case]=dict(beam=beam,gas=gas,target=target,escape=escape,closure=residual,launch=launch,evap=evap)
print(json.dumps(result,indent=2))
