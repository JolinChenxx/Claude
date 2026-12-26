from pathlib import Path
import csv, json, math, struct
import numpy as np
from amendment_h_audit import grid_axes
from amendment_h_table import ROOT

p=ROOT/"diagnostic_writer_46"
raw=(p/"wall_epochs.log").read_bytes().rsplit(b"\n",1)[0]
r,z=grid_axes(p/"grid.out")
rr,zz=r.mean(axis=1),z.mean(axis=1)
dr=np.diff(r,axis=1).ravel()
area=(rr*dr)[None,:]*np.diff(z,axis=1)
domain=math.fsum(area.ravel())
crater=np.loadtxt(p/"lip_tables/crater.txt")
crown=np.loadtxt(p/"lip_tables/crown.txt")
epochs={}
prior=None
maxv=maxremap=0.
for line in raw.splitlines():
    row=line.split()
    if len(row)!=25 or row[-1]!=b"1":
        continue
    step,t,frame,count=int(row[0]),float(row[1]),int(row[2]),int(row[3])
    D,R=(np.interp(t,crater[:,0],crater[:,i]) for i in (1,2))
    H=np.interp(t,crown[:,0],crown[:,1])
    mask=((rr>=R)&(rr<R+np.maximum(D,dr)))[None,:]&(zz[:,None]<D+H) if D>0 and R>0 else np.zeros(area.shape,dtype=bool)
    if prior is not None:
        assert np.count_nonzero(mask!=prior)==count,(step,count)
    prior=mask
    assert frame==math.floor(t+.5)
    assert all(float(row[x])==0 for x in (7,11,12,13))
    remap=float(row[14])
    assert remap<=1e-12
    volume=domain-math.fsum(area[mask])
    dv=abs(volume-float(row[16]))/volume
    assert dv<=1e-12,(step,volume,row[16])
    maxv=max(maxv,dv)
    maxremap=max(maxremap,remap)
    epochs[step]=t,mask[0].copy()
header=struct.Struct("<4i")
prefix=struct.Struct("<ddi")
packet=struct.Struct("<iddd")
terminal=(p/"outcome.json").exists() and json.loads((p/"outcome.json").read_text())["exit_code"]==0
target=max(epochs) if terminal else max(epochs)-1
common=None
results=[]
for rank in range(16):
    data=(p/f"source_ledger_{rank}.csv").read_bytes().rsplit(b"\n",1)[0].decode()
    rows=list(csv.DictReader(data.splitlines()))
    rows=[row for row in rows if int(row["step"])<=target]
    assert int(rows[-1]["step"])==target
    max_error=0.
    n_packet=0
    n_empty=0
    partition=[]
    with (p/f"replay_{rank}.bin").open("rb") as f:
        magic,ranks,lo,ncell=header.unpack(f.read(header.size))
        assert magic==0x52504c31 and ranks==16 and ncell>0
        assert (p/f"replay_{rank}.inputs").stat().st_size==8
        expected_t=0.
        for row in rows:
            step=int(row["step"])
            time,solid=epochs[step]
            start,dt,n=prefix.unpack(f.read(prefix.size))
            assert time==float(row["t_ns"]) and start==expected_t and dt==float(row["dt_s"]) and dt>0.,(rank,step)
            expected_t=start+dt
            partition.append((start,dt))
            assert 0<=n<=ncell
            entries=[]
            previous=-1
            for _ in range(n):
                ring,*transfer=packet.unpack(f.read(packet.size))
                assert lo<=ring<lo+ncell and ring>previous and not solid[ring-3],(rank,step,ring)
                assert all(math.isfinite(x) for x in transfer) and transfer[0]>0 and transfer[1]>=0
                previous=ring
                entries.append(transfer)
            for q,label in enumerate(("mass","energy","pz")):
                a=math.fsum(x[q] for x in entries)
                b=float(row[f"gas_packet_{label}"])
                gross=max(abs(a),abs(b))
                error=abs(a-b)/gross if gross else 0.
                assert error<=1e-12,(rank,step,label,error)
                max_error=max(max_error,error)
            n_packet+=n
            n_empty+=not n
        if terminal:
            assert f.read(1)==b""
    if common is None:
        common=partition
    assert common==partition
    results.append(dict(rank=rank,intervals=len(partition),packets=n_packet,empty=n_empty,max_relative=max_error))
report=dict(epochs=len(epochs),last_epoch=max(epochs),t_ns=epochs[max(epochs)][0],
            max_relative_ring_volume=maxv,max_remap=maxremap,packet_prefix_end_step=target,
            source_clock_end_s=sum(common[-1]),ranks=results)
(ROOT/("writer_terminal_open_intervals.json" if terminal else "writer_live_open_intervals.json")).write_text(json.dumps(report,indent=2))
print(json.dumps(report))
