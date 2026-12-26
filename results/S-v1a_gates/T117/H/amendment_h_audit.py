from pathlib import Path
import math
import numpy as np
import struct
import json
from amendment_h_table import ROOT, sha

def grid_axes(path):
    lines=[line.split() for line in path.read_text().splitlines()
           if line.strip() and not line.lstrip().startswith("#")]
    axes=[]
    offset=0
    for _ in range(2):
        count=int(lines[offset][0])
        edges=np.array([[float(lo),float(hi)] for _,lo,hi in lines[offset+1:offset+1+count]])
        assert np.all(edges[:,1]>edges[:,0]) and np.array_equal(edges[:-1,1],edges[1:,0])
        axes.append(edges)
        offset+=count+1
    return axes

def audit_epochs(folder, terminal=True):
    ini={row.split()[0]:row.split()[1] for row in (folder/"pluto.ini").read_text().splitlines() if len(row.split())>=2}
    assert float(ini["CROWN_ON"])==1. and float(ini["CROWN_W"])>0.
    activation="moving-wall table lip_tables/wall.bin, 801 frames x 108 x 233, t0 0 dt 1 ns"
    assert any(activation in line for line in (folder/"pluto.0.log").open())
    r_edges,z_edges=grid_axes(folder/"grid.out")
    r,z=r_edges.mean(axis=1),z_edges.mean(axis=1)
    dr,dz=np.diff(r_edges,axis=1)[:,0],np.diff(z_edges,axis=1)[:,0]
    volume=dz[:,None]*(r*dr)[None,:]
    total_volume=math.fsum(volume.ravel())
    crater=np.loadtxt(folder/"lip_tables/crater.txt")
    crown=np.loadtxt(folder/"lip_tables/crown.txt")
    columns=np.loadtxt(folder/"wall_epochs.log")
    previous=None
    epochs={}
    max_volume=0.
    changes=[]
    for row in columns:
        step,t,frame,count=row[:4]
        assert int(frame)==math.floor(t+.5) and row[3]>=0
        assert not np.any(row[[7,11,12,13]]) and row[14]<=1e-12,row.tolist()
        phase=int(row[-1])
        if phase==1:
            depth,rim=[float(np.interp(t,crater[:,0],crater[:,i])) for i in (1,2)]
            height=0. if 0.<float(ini["CROWN_TB"])<=t else float(np.interp(t,crown[:,0],crown[:,1]))
            ring=((r>=rim)&(r<rim+np.maximum(depth,dr)))[None,:]&(z[:,None]<depth+height)
            if depth<=0. or rim<=0.:
                ring[:]=False
            assert int(step) not in epochs
            epochs[int(step)]=(t,ring[0].copy())
            if previous is not None:
                covers=int(np.count_nonzero(ring&~previous))
                releases=int(np.count_nonzero(previous&~ring))
                assert count==covers+releases,(step,count,covers,releases)
                if covers or releases:
                    assert row[9]-prior[9]==covers and row[10]-prior[10]==releases
                    changes.append(dict(step=int(step),time=t,covers=covers,releases=releases,
                                        order="source-first" if int(step)%2 else "hydro-first",frame=int(frame)))
            previous=ring
            prior=row
        if previous is not None:
            expected=total_volume-math.fsum(volume[previous])
            relative=abs(row[16]-expected)/expected
            assert relative<=1e-12,(step,phase,row[16],expected)
            max_volume=max(max_volume,relative)
    if terminal:
        assert len(epochs)>1 and columns[-1,-1]==2 and columns[-1,1]==46.
        assert any(x["covers"] and x["releases"] and x["step"]%2==0 for x in changes)
        assert any(x["covers"] and x["releases"] and x["step"]%2==1 for x in changes)
    result=dict(epochs=len(epochs),max_relative_ring_volume_error=max_volume,
                max_remap=float(columns[:,14].max()),changes=changes,terminal=columns[-1].tolist())
    return result,epochs

def seal_writer(folder,epochs):
    header=struct.Struct("<4i")
    record=struct.Struct("<ddi")
    packet=struct.Struct("<iddd")
    dtype=np.dtype([("step",int),("time",float),("dt",float)])
    common_clock=None
    manifest={}
    aggregate={"intervals":0,"packets":0,"empty_records":0}
    for rank in range(16):
        source=folder/f"source_ledger_{rank}.csv"
        ledger=np.loadtxt(source,delimiter=",",skiprows=1,usecols=(0,1,2),dtype=dtype,ndmin=1)
        f=folder/f"replay_{rank}.bin"
        meta=f.with_suffix(".inputs")
        assert meta.stat().st_size==8
        records=[]
        prior_end=0.
        with f.open("rb") as stream:
            magic,ranks,start,count=header.unpack(stream.read(header.size))
            assert magic==0x52504c31 and ranks==16
            for item in ledger:
                t,dt,n=record.unpack(stream.read(record.size))
                assert t==prior_end and dt==item["dt"] and dt>0.
                prior_end=t+dt
                assert 0<=n<=count
                assert epochs[int(item["step"])][0]==item["time"],(rank,item)
                floor=epochs[int(item["step"])][1]
                previous=-1
                for _ in range(n):
                    ring,m,e,p=packet.unpack(stream.read(packet.size))
                    assert start<=ring<start+count and ring>previous
                    assert all(math.isfinite(s) for s in (m,e,p)) and m>0 and e>=0
                    assert not floor[ring-3],(rank,item,ring)
                    previous=ring
                records.append((t,dt))
                aggregate["packets"]+=n
                aggregate["empty_records"]+=not n
            assert stream.read(1)==b""
        if common_clock is None:
            common_clock=records
        assert records==common_clock
        for q in (f,meta):
            manifest[q.name]={"bytes":q.stat().st_size,"sha256":sha(q)}
    aggregate["intervals"]=len(common_clock)
    aggregate["terminal_source_time_s"]=prior_end
    assert aggregate["packets"]>0
    return manifest,aggregate
