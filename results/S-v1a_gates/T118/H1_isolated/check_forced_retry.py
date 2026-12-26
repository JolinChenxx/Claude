from pathlib import Path
from struct import unpack_from
from math import fsum
import json
import csv
import numpy as np

root=Path("D:/sim_runs/T118/H1")
result={}
for case,folder in [("clean", root/"active_pair_declared_start/matched"),("forced",root/"forced_retry/forced")]:
    dump=(folder/"dbl.out").read_text().splitlines()[-1].split()
    idx=int(dump[0])
    values=[]
    ledgers=[]
    for rank in (0,1):
        data=(folder/f"source_restart_{idx:04d}_{rank}.bin").read_bytes()
        assert data[:4]==b"RPC2"
        nx=unpack_from("<I",data,32)[0]
        offset=244+8+nx*4+4+(1+3*4096)*8
        values.append(unpack_from("<18d",data,offset))
        with (folder/f"source_ledger_{rank}.csv").open(newline="") as f:
            ledgers.extend(csv.DictReader(f))
    assert values[0][:2]==values[1][:2]
    launch,evap=values[0][:2]
    beam,gas,target,escape=[fsum(q[i] for q in values) for i in range(2,6)]
    assert all(q[15]==q[16]==0. for q in values)
    drop=fsum(float(r["gas_drop_mass"]) for r in ledgers)
    packet=fsum(float(r["gas_packet_mass"]) for r in ledgers)
    beam_error=abs(beam-fsum((gas,target,escape)))/fsum(map(abs,(beam,gas,target,escape)))
    parcel_error=abs(evap-drop)/(evap+drop)
    assert beam>0 and launch>evap>0 and beam_error<=1e-12 and parcel_error<=1e-12
    result[case]=dict(beam=beam,gas=gas,target=target,escape=escape,beam_error=beam_error,
                      launch=launch,evap=evap,drop=drop,parcel_error=parcel_error,packet=packet)
    arr=np.fromfile(folder/f"data.{idx:04d}.dbl",dtype="<f8").reshape(len(dump[6:]),-1)
    if case=="clean":
        ref=arr
    else:
        result["field_peak_relative"]={n:float(np.max(np.abs(a-b))/max(np.max(np.abs(a)),np.max(np.abs(b)),1e-300))
            for n,a,b in zip(dump[6:],ref,arr)}
assert result["clean"]["packet"]==result["forced"]["packet"]
assert result["clean"]["launch"]==result["forced"]["launch"]
print(json.dumps(result,indent=2))
