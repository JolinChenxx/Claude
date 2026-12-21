"""Reconstruct the observed PE folds with rounding after every addition."""
import argparse
import csv
import gzip
from bisect import bisect_right
from decimal import Decimal, localcontext
from functools import lru_cache
from math import pi as math_pi
import subprocess
import re
from collections import defaultdict
from fractions import Fraction
from hashlib import file_digest
import json
import struct
from pathlib import Path

STEPS=range(7682,7808)


class NativeMath:
    def __init__(self, executable):
        self.child = subprocess.Popen([str(executable.resolve())], stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE, text=True)
        self.environment = self.child.stdout.readline().strip()
        assert self.environment == "037f 00001f80 0", self.environment

    @lru_cache(maxsize=100000)
    def calculate(self, op, left, right):
        self.child.stdin.write(f"{op} {left} {right}\n")
        self.child.stdin.flush()
        result = self.child.stdout.readline().strip()
        assert len(result) == 16, (op, left, right, result)
        return floating(result)

    def close(self):
        self.child.stdin.close()
        assert self.child.wait() == 0


def sonic_pair(observer, objdump):
    m = sqrt(.5*(5./3.))
    with localcontext() as ctx:
        ctx.prec = 85
        x = Decimal.from_float(m)
        pi = Decimal("3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628")
        term = total = x
        for n in range(1, 100):
            term *= -x*x/n
            total += term/(2*n+1)
        complement = float(1 - 2*total/pi.sqrt())
    tr, rr = knight_state(1., complement)
    dump = subprocess.check_output([str(objdump), "-s", "--start-address=0x475bb0",
                                    "--stop-address=0x475bc0", str(observer)], text=True)
    row, = [line.split() for line in dump.splitlines() if line.strip().startswith("475bb0 ")]
    compiled = struct.unpack("<2d", bytes.fromhex("".join(row[1:5])))
    assert tuple(map(word, (rr, tr))) == tuple(map(word, compiled))
    return tr, rr, word(complement)


def floating(word):
    return struct.unpack(">d", bytes.fromhex(word))[0]


def word(number):
    return struct.pack(">d",number).hex()


def add(a,b):
    return float(Fraction(a)+Fraction(b))


def fold(terms):
    total=0.0
    for term in terms:
        total=add(total,term)
    return total


def norm(numerator,denominator):
    if numerator<=0. or denominator<=0.:
        return word(1.)
    return word(float(Fraction(numerator)/Fraction(denominator)))


def once(index,key,value):
    if key in index:
        raise ValueError(f"duplicate trace key {key}")
    index[key]=value


def read(directory,ranks):
    gate=json.loads((directory/"gate.json").read_text())
    outcome=json.loads((directory/"outcome.json").read_text())
    assert gate["prefix_bits"] and gate["prefix_rows"]==1373 and gate["last"]==7870
    assert outcome["exit_code"]==0
    if ranks==15:
        assert gate["first_cross_layout_miss"]==7861 and gate["reproduced_frozen_miss"]
    terms=defaultdict(list)
    channels=defaultdict(dict)
    partials={}
    globals_={}
    inputs={}
    captured_packets={}
    commits=set()
    for rank in range(ranks):
        path=directory/f"obs_{rank}.log"
        with path.open("rb") as f:
            inputs[path.name]=file_digest(f,"sha256").hexdigest()
        for line in path.read_text().splitlines():
            row=line.split()
            if row[:2]==["source","commit"]:
                commits.add((int(row[2]),rank))
            elif row[:2]==["source","cell"] and row[5]=="3":
                step,stage,ring=map(int,row[2:5])
                once(captured_packets,(step,ring),dict(rank=rank,stage=stage,volume=row[7],
                    packet=row[8:11],pre=row[11::2],post=row[12::2]))
            elif row and row[0]=="term":
                step,ring=map(int,row[1:3])
                terms[step,rank].append((ring,*row[3:]))
            elif row[:2]==["PE","local"]:
                once(partials,(int(row[2]),rank),row[3:])
            elif row[:2]==["PE","global"]:
                once(globals_,(int(row[2]),rank),row[3:])
            elif row and row[0] in ("PE","Knight") and row[1] in ("input","admitted"):
                step,ring=map(int,row[2:4])
                once(channels[step,ring],f"{row[0]}_{row[1]}",row[4:])

    assert set(step for step,_ in partials)==set(STEPS)
    per_call={}
    for step in STEPS:
        rings={}
        partial_words=[]
        numerator_words=set()
        global_words=set()
        for rank in range(ranks):
            raw=terms[step,rank]
            assert all(a[0]<b[0] for a,b in zip(raw,raw[1:]))
            total=0.
            for ring,radius,term,running in raw:
                total=add(total,floating(term))
                assert word(total)==running,(step,rank,ring,running,word(total))
                once(rings,ring,dict(owner=rank,radius=radius,term=term,local_prefix=running,
                                     operands=channels[step,ring]))
            local,numerator=partials[step,rank]
            assert word(total)==local
            partial_words.append(local)
            numerator_words.add(numerator)
            global_words.add(tuple(globals_[step,rank]))
        assert len(numerator_words)==len(global_words)==1
        old,numerator,observed=global_words.pop()
        assert numerator_words=={numerator}
        assert old==word(fold(map(floating,partial_words))),(ranks,step,old,partial_words)
        assert norm(floating(numerator),floating(old))==observed
        canonical=fold(floating(rings[ring]["term"]) for ring in sorted(rings))
        per_call[step]=dict(old=old,numerator=numerator,old_norm=observed,
                            serial=word(canonical),serial_norm=norm(floating(numerator),canonical),
                            partials=partial_words,rings=rings)
    assert len(captured_packets) == 1008
    for (step,ring),sample in captured_packets.items():
        assert (step,sample["rank"]) in commits
        words=per_call[step]["rings"][ring]["operands"]
        k=words.get("Knight_admitted", [word(0.)]*3)
        e=words.get("PE_admitted", [word(0.)]*3)
        km,kh,em,eh=map(floating,(k[1],k[2],e[1],e[2]))
        merged_mass=word(add(km,em))
        merged_energy=word(add(float(Fraction(km)*Fraction(kh)),
                               float(Fraction(em)*Fraction(eh))))
        assert sample["packet"]==[merged_mass,merged_energy,word(0.)], (ranks,step,ring,sample)
        per_call[step]["rings"][ring]["captured_merge"]=sample
    return per_call,inputs


def frozen_table(path):
    buf=path.read_bytes()
    assert buf[:8]==b"LIPTAB01" and struct.unpack_from("<i",buf,8)==(2,)
    pos=12
    axes=[]
    for _ in range(2):
        n,=struct.unpack_from("<i",buf,pos)
        pos+=20
        axes.append(struct.unpack_from(f"<{n}d",buf,pos))
        pos+=n*8
    nf,=struct.unpack_from("<i",buf,pos)
    pos+=4
    fields={}
    n=len(axes[0])*len(axes[1])
    for _ in range(nf):
        name=buf[pos:pos+16].split(b"\0",1)[0].decode("ascii")
        pos+=16
        fields[name]=struct.unpack_from(f"<{n}d",buf,pos)
        pos+=8*n
    assert pos==len(buf)
    return *axes,fields


def interval(axis,x):
    if x<=axis[0]:
        return 0,0.
    if x>=axis[-1]:
        return len(axis)-2,1.
    i=bisect_right(axis,x)-1
    return i,(x-axis[i])/(axis[i+1]-axis[i])


def sample(table,name,t,r):
    times,radii,fields=table
    if r>radii[-1]:
        return 0.
    i,wt=interval(times,t)
    j,wr=interval(radii,r)
    n=len(radii)
    values=fields[name]
    return ((1-wt)*((1-wr)*values[i*n+j]+wr*values[i*n+j+1])
            +wt*((1-wr)*values[(i+1)*n+j]+wr*values[(i+1)*n+j+1]))


def verify_geometry(directory, calls, ranks):
    def digest(name):
        with (directory/name).open("rb") as stream:
            return file_digest(stream,"sha256").hexdigest()

    def rows(name):
        return [line.split() for line in (directory/name).read_text().splitlines()
                if line.strip() and not line.startswith("#")]

    grid=rows("grid.out")
    nr=int(grid[0][0])
    edges=[(float(lo),float(hi)) for _,lo,hi in grid[1:nr+1]]
    centers=[(lo+hi)*.5 for lo,hi in edges]
    axial=grid[nr+2:nr+2+int(grid[nr+1][0])]
    z=sum(map(float,axial[0][1:]))*.5
    files=["wall_epochs.log","lip_tables/wall.bin","lip_tables/crater.txt","lip_tables/crown.txt"]
    owners={}
    for rank in range(ranks):
        name=f"pluto.{rank}.log"
        files.append(name)
        log=(directory/name).read_text().split("Local grid:",1)[1]
        for axis, size in ((1,nr),(2,len(axial))):
            match=re.search(rf"X{axis}: \[\s*([\d.eE+-]+),\s*([\d.eE+-]+)\],\s*(\d+) point",log)
            lo,hi=map(float,match.groups()[:2])
            count=int(match[3])
            if axis == 2:
                assert (lo,hi,count)==(float(axial[0][1]),float(axial[-1][2]),size)
            else:
                first,=[i for i,(edge,_) in enumerate(edges) if abs(edge-lo)<.000051]
                assert abs(edges[first+count-1][1]-hi)<.000051
                for ring in range(first+3,first+count+3):
                    once(owners,ring,rank)
        ledger=f"source_ledger_{rank}.csv"
        files.append(ledger)
        with (directory/ledger).open(newline="") as stream:
            clocks={int(row["step"]):(float(row["t_ns"])*((1e-4*1e-2)/(1e5*1e-2)),float(row["dt_s"]))
                    for row in csv.DictReader(stream) if int(row["step"]) in calls}
        if rank==0:
            common=clocks
        else:
            assert clocks==common,(rank,"clock")
    assert set(owners)==set(range(3,nr+3))
    epochs={}
    for row in rows("wall_epochs.log"):
        step=int(row[0])
        if row[-1]=="1" and step in calls:
            once(epochs,step,(float(row[1]),int(row[2])))
    assert set(epochs)==set(calls)

    wall=(directory/"lip_tables/wall.bin").read_bytes()
    magic,version,nframes,wr,wz,t0,stride=struct.unpack_from("<8s4i2d",wall)
    assert (magic,version)==(b"SV1AWAL2",2)
    r_table=struct.unpack_from(f"<{wr}d",wall,40)
    z_table=struct.unpack_from(f"<{wz}d",wall,40+8*wr)
    def table_index(axis,value):
        matches=[i for i,center in enumerate(axis) if abs(center-value)<1e-6*(1+abs(center))]
        assert len(matches)<=1
        return matches[0] if matches else None
    rm=[table_index(r_table,r) for r in centers]
    zi=table_index(z_table,z)
    offset=40+8*(wr+wz)
    assert len(wall)==offset+nframes*wr*wz*9
    crater=[list(map(float,row)) for row in rows("lip_tables/crater.txt")]
    crown=[list(map(float,row)) for row in rows("lip_tables/crown.txt")]
    params={row[0]:row[1] for row in rows("pluto.ini") if len(row)>=2}
    assert float(params["CROWN_ON"])==1 and float(params["CROWN_W"])>0 and float(params["CROWN_TB"])==0
    for step,call in calls.items():
        t,frame=epochs[step]
        assert frame==min(nframes-1,max(0,int((t-t0)/stride+.5)))
        i,w=interval([row[0] for row in crater],t)
        depth,radius=[crater[i][j]+w*(crater[i+1][j]-crater[i][j]) for j in (1,2)]
        i,w=interval([row[0] for row in crown],t)
        height=crown[i][1]+w*(crown[i+1][1]-crown[i][1])
        eligible={}
        for j,(r,(lo,hi),ri) in enumerate(zip(centers,edges,rm)):
            solid=depth>0 and radius>0 and radius<=r<radius+max(depth,hi-lo) and z<depth+height
            if not solid and z>=depth and zi is not None and ri is not None:
                solid=bool(wall[offset+frame*wr*wz*9+zi*wr+ri])
            ring=j+3
            if not solid:
                eligible[ring]=owners[ring]
        assert eligible=={ring:entry["owner"] for ring,entry in call["rings"].items()},step
        expected_clock=tuple(map(word,common[step]))
        assert expected_clock==(call["time_seconds"],call["dt_seconds"])
        call["phase1_frame"]=frame
        call["excluded_rings"]=sorted(set(owners)-set(eligible))
        for ring,entry in call["rings"].items():
            if "captured_merge" in entry:
                assert entry["captured_merge"]["rank"]==owners[ring]
                assert entry["captured_merge"]["stage"]==(2 if step%2==0 else 7)
    return {name:digest(name) for name in files}


def pe_inputs(directory,per_call):
    table=frozen_table(directory/"lip_tables/target_source.bin")
    pi=3.14159265358979
    unit=(1e-4*1e-2)/(1e5*1e-2)
    grid=[line.split() for line in (directory/"grid.out").read_text().splitlines()
          if line.strip() and not line.startswith("#")]
    first=int(grid[0][0])
    widths={int(i)+2:(float(hi)-float(lo))*(1e-4*1e-2) for i,lo,hi in grid[1:1+first]}
    path=directory/"source_ledger_0.csv"
    with path.open(newline="") as stream:
        clock={int(row["step"]):(float(row["t_ns"])*unit,float(row["dt_s"]))
               for row in csv.DictReader(stream) if int(row["step"]) in STEPS}
    inputs={}
    for name in ("grid.out","source_ledger_0.csv","lip_tables/target_source.bin","pluto.ini","droplets.csv","lip_tables/eos.bin","gate.json","outcome.json","launch.json"):
        with (directory/name).open("rb") as stream:
            inputs[name]=file_digest(stream,"sha256").hexdigest()
    radii=table[1]
    params={parts[0]:float(parts[1]) for line in (directory/"pluto.ini").read_text().splitlines()
            if len(parts:=line.split())>=2 and parts[0] in
            {"DROP_T0","DROP_TCAP","DROP_LV","P_AMB","COND_TB","VMOM"}}
    assert params["VMOM"]==0.
    assert all(t<params["DROP_T0"] for t,_ in clock.values())
    droplets=[line.split(",") for line in (directory/"droplets.csv").read_text().splitlines() if line.strip()]
    assert all(int(row[1])==0 and float(row[2])==float(row[3])==0 for row in droplets)
    caps=0
    for step,call in per_call.items():
        t,dt=clock[step]
        total=0.
        for i,r in enumerate(radii):
            lo=0. if i==0 else .5*(radii[i-1]+r)
            hi=r+.5*(r-radii[i-1]) if i==len(radii)-1 else .5*(r+radii[i+1])
            total=add(total,sample(table,"mdot_pe",t,r)*pi*(hi*hi-lo*lo))
        assert word(total)==call["numerator"],(step,word(total),call["numerator"])
        call["time_seconds"]=word(t)
        call["dt_seconds"]=word(dt)
        call["late_channels"]="inactive; before launch and no parcels"
        for ring,record in call["rings"].items():
            r=floating(record["radius"])
            flux=sample(table,"mdot_pe",t,r)
            assert word(flux*2.*pi*r*widths[ring])==record["term"],(step,ring)
            observed=record["operands"]
            pre=flux*floating(call["old_norm"])
            assert word(pre)==observed["PE_input"][0],(step,ring)
            assert word(sample(table,"mdot",t,r))==observed["Knight_input"][0],(step,ring)
            shadow=flux*floating(call["serial_norm"])
            record["table_pe_flux"]=word(flux)
            record["shadow_pe_input"]=word(shadow)
            if pre>0.:
                kB=1.380649e-23
                mCu=63.546*1.66053906660e-27
                tc=max(params["DROP_TCAP"],sample(table,"T_pe",t,r))
                tb=params["COND_TB"] if params["COND_TB"]>0. else 2835.
                psat=params["P_AMB"]*exp(mCu*params["DROP_LV"]/kB*(1./tb-1./tc))
                cap=psat*mCu/(kB*tc)*sqrt(5./3.*kB*tc/mCu)
                assert word(min(pre,cap))==observed["PE_admitted"][0],(step,ring)
                caps+=int(pre>cap)
                record["cap"]=word(cap)
                record["old_pe_admitted"]=word(min(pre,cap))
                record["shadow_pe_admitted"]=word(min(shadow,cap))
            if "captured_merge" in record:
                sample_row=record["captured_merge"]
                volume=floating(sample_row["volume"])
                sample_row["extensive_words"]=[word(floating(q)*volume) for q in sample_row["packet"]]
    return inputs,caps



def eos_load(path):
    buf=path.read_bytes()
    assert buf[:8]==b"LIPTAB01" and struct.unpack_from("<i",buf,8)==(3,)
    pos=12
    axes=[]
    for _ in range(3):
        n,=struct.unpack_from("<i",buf,pos)
        pos+=20
        axes.append(struct.unpack_from(f"<{n}d",buf,pos))
        pos+=n*8
    nf,=struct.unpack_from("<i",buf,pos)
    pos+=4
    size=len(axes[0])*len(axes[1])*len(axes[2])
    fields={}
    for _ in range(nf):
        name=buf[pos:pos+16].split(b"\0",1)[0].decode("ascii")
        pos+=16
        if name in ("e","p"):
            fields[name]=tuple(map(log10,struct.unpack_from(f"<{size}d",buf,pos)))
        pos+=size*8
    assert pos==len(buf) and set(fields)=={"e","p"}
    return axes,fields


def eos_value(table,field,rho,temp):
    axes,fields=table
    loc=[interval(axis,x) for axis,x in zip(axes,(log10(rho),log10(temp),1.))]
    (i,wa),(j,wb),(k,wc)=loc
    n,m=len(axes[1]),len(axes[2])
    val=0.
    for di in (0,1):
        for dj in (0,1):
            for dk in (0,1):
                weight=(wa if di else 1-wa)*(wb if dj else 1-wb)*(wc if dk else 1-wc)
                val=add(val,weight*fields[field][((i+di)*n+j+dj)*m+k+dk])
    return pow(10.,val)


def knight_state(mach, complement=None):
    g=5./3.
    sp=sqrt(math_pi)
    m=mach*sqrt(.5*g)
    b=(g-1.)/(g+1.)*.5*m
    st=sqrt(1.+math_pi*b*b)-sp*b
    er=exp(m*m)*(erfc(m) if complement is None else complement)
    tr=st*st
    rr=sqrt(1./tr)*((m*m+.5)*er-m/sp)+.5/tr*(1.-sp*m*er)
    return tr,rr


def knight_pressure(pr,tr1,rr1):
    if pr<=rr1*tr1:
        return 1.,tr1,rr1
    if pr>=1.:
        return 0.,1.,1.
    lo,hi=0.,1.
    for _ in range(60):
        mach=.5*(lo+hi)
        tr,rr=knight_state(mach)
        if rr*tr>pr:
            lo=mach
        else:
            hi=mach
    mach=.5*(lo+hi)
    return mach,*knight_state(mach)


def independent_admission(directory,per_call,sonic):
    source=frozen_table(directory/"lip_tables/target_source.bin")
    eos=eos_load(directory/"lip_tables/eos.bin")
    params={parts[0]:float(parts[1]) for line in (directory/"pluto.ini").read_text().splitlines()
            if len(parts:=line.split())>=2 and parts[0] in
            {"DROP_TCAP","DROP_LV","P_AMB","COND_TB","BACKP"}}
    grid=[line.split() for line in (directory/"grid.out").read_text().splitlines()
          if line.strip() and not line.startswith("#")]
    _,zlo,zhi=grid[int(grid[0][0])+2]
    dz=(float(zhi)-float(zlo))*(1e-4*1e-2)
    kB=1.380649e-23
    mCu=63.546*1.66053906660e-27
    tr1,rr1=sonic
    for step,call in per_call.items():
        t,dt=map(floating,(call["time_seconds"],call["dt_seconds"]))
        for ring,record in call["rings"].items():
            ops=record["operands"]
            kn=ops.get("Knight_admitted")
            pe=ops.get("PE_admitted")
            radius=floating(record["radius"])
            km=ke=om=oe=pm=pe_e=0.
            mdot=sample(source,"mdot",t,radius)
            pg=floating(ops["Knight_input"][1])
            assert (mdot>0.) == (kn is not None), (step, ring, "Knight branch")
            assert ("old_pe_admitted" in record) == (pe is not None), (step, ring, "PE branch")
            if mdot>0.:
                tv,rho,velocity=[sample(source,f,t,radius) for f in ("Tv","rhov","uv")]
                if params["BACKP"]>.5:
                    ts,rhos=tv/tr1,rho/rr1
                    psat=rhos*kB*ts/mCu
                    mach,tr,rr=knight_pressure(pg*1e6/psat,tr1,rr1)
                    tv,rho=tr*ts,rr*rhos
                    velocity=mach*sqrt(5./3.*kB*tv/mCu)
                    mdot=rho*velocity
                km=mdot/dz*dt
                enthalpy=eos_value(eos,"e",rho,tv)+eos_value(eos,"p",rho,tv)/rho+.5*velocity*velocity
                expected=list(map(word,(mdot,km,enthalpy)))
                if expected!=kn:
                    return dict(step=step,ring=ring,channel="Knight_admitted",oracle=expected,observed=kn)
                ke=km*enthalpy
                record["independent_knight"]=expected
            if "old_pe_admitted" in record:
                tc=max(params["DROP_TCAP"],sample(source,"T_pe",t,radius))
                tb=params["COND_TB"]
                psat=params["P_AMB"]*exp(mCu*params["DROP_LV"]/kB*(1./tb-1./tc))
                rs=psat*mCu/(kB*tc)
                enthalpy_base=eos_value(eos,"e",rs,tc)+psat/rs
                old,shadow=floating(record["old_pe_admitted"]),floating(record["shadow_pe_admitted"])
                old_speed=old/rs
                old_enthalpy=enthalpy_base+.5*old_speed*old_speed
                expected=list(map(word,(old,old/dz*dt,old_enthalpy)))
                if expected!=pe:
                    return dict(step=step,ring=ring,channel="PE_admitted",oracle=expected,observed=pe)
                om=old/dz*dt
                oe=om*old_enthalpy
                record["independent_old_pe"]=expected
                speed=shadow/rs
                pm=shadow/dz*dt
                shadow_enthalpy=enthalpy_base+.5*speed*speed
                pe_e=pm*shadow_enthalpy
                record["independent_shadow_pe"]=list(map(word,(shadow,pm,shadow_enthalpy)))
            record["independent_shadow_packet_density"]=list(map(word,(add(km,pm),add(ke,pe_e),0.)))
            if "captured_merge" in record:
                merge=record["captured_merge"]
                old_packet=[add(km,om),add(ke,oe),0.]
                assert list(map(word,old_packet)) == merge["packet"], (step,ring,"bottom merge")
                volume=floating(merge["volume"])
                for label, mass, energy in (("old",om,oe),("serial",pm,pe_e)):
                    record[f"{label}_merged_gas_extensive"]=list(map(word,(
                        add(km,mass)*volume,add(ke,energy)*volume,0.)))
                    record[f"{label}_replay_off_writer_prediction"]=list(map(word,(
                        add(km*volume,mass*volume),add(ke*volume,energy*volume),0.)))
    return None


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("raw",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("helper",type=Path)
    parser.add_argument("observer",type=Path)
    parser.add_argument("objdump",type=Path)
    args=parser.parse_args()
    native=NativeMath(args.helper)
    global exp, erfc, sqrt, log10, pow
    exp=lambda x: native.calculate("e",word(x),word(0.))
    erfc=lambda x: native.calculate("c",word(x),word(0.))
    sqrt=lambda x: native.calculate("s",word(x),word(0.))
    log10=lambda x: native.calculate("l",word(x),word(0.))
    pow=lambda x,y: native.calculate("p",word(x),word(y))
    tr1,rr1,sonic_erfc=sonic_pair(args.observer,args.objdump)
    a,hash16=read(args.raw/"cut_16",16)
    b,hash15=read(args.raw/"cut_15",15)
    info16,cap16=pe_inputs(args.raw/"cut_16",a)
    info15,cap15=pe_inputs(args.raw/"cut_15",b)
    hash16.update(info16)
    hash16.update(verify_geometry(args.raw/'cut_16',a,16))
    hash15.update(info15)
    hash15.update(verify_geometry(args.raw/'cut_15',b,15))
    for step in STEPS:
        left,right=a[step],b[step]
        for side in (left,right):
            assert len(side["rings"])==186
        left_terms={ring:(v["radius"],v["term"]) for ring,v in left["rings"].items()}
        right_terms={ring:(v["radius"],v["term"]) for ring,v in right["rings"].items()}
        assert left_terms==right_terms and left["numerator"]==right["numerator"]
        assert left["serial"]==right["serial"] and left["serial_norm"]==right["serial_norm"]
    diffs=[step for step in STEPS if a[step]["old"]!=b[step]["old"]]
    quotients=[step for step in STEPS if a[step]["old_norm"]!=b[step]["old_norm"]]
    assert diffs[0]==7684 and quotients[0]==7687
    admission16=independent_admission(args.raw/"cut_16",a,(tr1,rr1))
    assert admission16 is None, admission16
    admission15=independent_admission(args.raw/"cut_15",b,(tr1,rr1))
    assert admission15 is None, admission15
    native.close()
    args.output.mkdir(parents=True,exist_ok=True)
    for label,side in (("16",a),("15",b)):
        with gzip.open(args.output/f"pe_shadow_{label}.jsonl.gz","wt",encoding="ascii") as stream:
            for step in STEPS:
                stream.write(json.dumps(dict(step=step,**side[step]),separators=(",",":"))+"\n")
    summary=dict(prefix_gates="required and passed",calls=len(a),equal_ring_terms=186*len(a),
        first_grouping_difference=diffs[0],first_quotient_difference=quotients[0],
        grouping_differences=len(diffs),quotient_differences=len(quotients), caps_binding=[cap16,cap15], first_admission_mismatch={"16":admission16,"15":admission15},
        first_grouping_words=[a[7684]["old"],b[7684]["old"],a[7684]["serial"]],
        hashes={"16":hash16,"15":hash15},
        native_environment=native.environment, sonic_words=[word(rr1),word(tr1),sonic_erfc],
        tool_hashes={path.name:file_digest(path.open("rb"),"sha256").hexdigest()
                     for path in (args.helper,args.observer,Path(__file__),Path(__file__).with_name("native_math.c"))})
    (args.output/"pe_shadow_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="ascii")
    print(json.dumps({k:v for k,v in summary.items() if k!="hashes"}))
    return int(admission16 is not None or admission15 is not None)


if __name__=="__main__":
    raise SystemExit(main())



