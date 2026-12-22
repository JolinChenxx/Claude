import csv
import ctypes as C
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
import struct
import sys

from check_integrated_folds import parse

PI_PLUTO = 3.14159265358979
K_B = 1.380649e-23
M_CU = 63.546 * 1.66053906660e-27
M_AIR = 28.96 * 1.66053906660e-27

def exact(label, expected, observed):
    if isinstance(expected,float):
        if expected.hex()==float(observed).hex():
            return
        raise AssertionError((label,expected.hex(),float(observed).hex()))
    if expected!=observed:
        raise AssertionError((label,expected,observed))

def native(folder, library):
    api=C.CDLL(str(library))
    api.native_set_control_word.argtypes=[C.c_ushort]
    api.native_set_control_word(0x037f)
    api.open_tables.argtypes=[C.c_char_p,C.c_char_p]
    files=[str(folder/"lip_tables"/name).encode("ascii") for name in ("eos.bin","opt.bin")]
    exact("tables",0,api.open_tables(*files))
    for name,n in (("e",3),("p",3),("t",3),("k",3),("log10",1),("sqrt",1),("cbrt",1),("exp",1),("pow",2)):
        fun=getattr(api,f"native_{name}")
        fun.restype=C.c_double
        fun.argtypes=[C.c_double]*n
    return api

def heat(api,rho,T,Y,Tb):
    if T<=Tb or rho<=0.0:
        return 0.0,0.0
    mbar=1.0/(Y/M_CU+(1.0-Y)/M_AIR)
    eg=api.native_e(rho,T,Y)+0.5*api.native_p(rho,T,Y)/rho
    eb=api.native_e(rho,Tb,Y)+0.5*api.native_p(rho,Tb,Y)/rho
    deps=eg-eb
    qfm=0.25*rho*api.native_sqrt(8.0*K_B*T/(math.pi*mbar))*deps if deps>0 else 0.0
    lr=api.native_log10(rho)
    integral=prior=0.0
    for n in range(9):
        Tn=Tb+(T-Tb)*n/8
        kn=api.native_k(lr,api.native_log10(Tn),Y)
        if n:
            integral+=0.5*(prior+kn)*(T-Tb)/8
        prior=kn
    return qfm,integral

def verify(folder,library,mutate=None):
    api=native(folder,library)
    records=defaultdict(dict)
    owners={}
    traces=sorted(folder.glob("closure_*.csv"))
    for rankfile in traces:
        rank=int(rankfile.stem.split("_")[-1])
        with rankfile.open(newline="") as stream:
            for line in csv.reader(stream):
                tag,step,*payload=line
                nkey={"call":0,"inventory":0,"launch":1,"row":1,"coef":1,"debit":1,"input":2,"limit":2}[tag]
                key=tuple(map(int,[step,*payload[:nkey]]))
                assert key not in records[tag],(tag,key)
                values=tuple(map(float,payload[nkey:]))
                records[tag][key]=values
                if tag=="input":
                    owners[key]=rank
    if mutate:
        table,key,slot=mutate
        vals=list(records[table][key]); vals[slot]=math.nextafter(vals[slot],math.inf)
        records[table][key]=tuple(vals)
    folds={(x.step,x.site):x for x in parse(folder/"h2_terms.bin")}
    limiter_covered=unrestricted=exhausted=0
    debit_history={}
    balance={}
    witnesses=[]
    budget=None
    total_gas,total_debits=[],[]
    for (step,),call in sorted(records["call"].items()):
        t,dt,L,R,P,vd,a0,rhol,Lv,Tb,Tc,Tcond,Pamb,_=call
        rows={j:(z,dz) for (s,j),(z,dz) in records["row"].items() if s==step}
        parcels={p:val for (s,p),val in records["launch"].items() if s==step}
        if budget is None:
            original=parcels[0][1]
            budget=[3.0*original,original-parcels[0][2]]
        hit={}
        radius={}
        for p,(t0,initial,m) in parcels.items():
            if p in debit_history:
                exact(("history",step,p),debit_history[p],m)
            if m<=0:
                continue
            zp=max(vd*(t-t0)/L,0.0)
            radius[p]=a0*api.native_cbrt(m/initial)
            for j,(z,dz) in rows.items():
                lo=z-0.5*dz
                if lo<=zp<lo+dz:
                    hit.setdefault(j,[]).append(p)
                    break
        fold=folds[step,"par_W"]
        total=len(fold.entries)//(9*fold.width)
        expect_inputs={(step,i,j) for j in hit for i in range(total)}
        actual_inputs={k for k in records["input"] if k[0]==step}
        exact(("physical-input-coverage",step),expect_inputs,actual_inputs)
        W=[0.0]*(2*len(parcels))
        Evs=[0.0]*len(parcels)
        expected_slots={}
        ev_slots={}
        props={}
        for (s,i,j),(solid,r,p,y,xc,dx) in sorted(records["input"].items()):
            if s!=step:
                continue
            assert j in hit,(step,i,j)
            rho=r*R
            Y=min(1.0,max(0.0,y))
            if solid or Y<=0.5:
                continue
            T=api.native_t(rho,p*P,Y)
            qfm,K=heat(api,rho,T,Y,Tb)
            dz=rows[j][1]
            w=rho*Y*2.0*PI_PLUTO*xc*dx*dz*api.native_pow(L,3)
            q={parcel:1.0/(1.0/qfm+radius[parcel]/K) if qfm>0 and K>0 else 0.0 for parcel in hit[j]}
            for parcel,v in q.items():
                for slot,term in ((2*parcel,w),(2*parcel+1,w*v)):
                    expected_slots[i,slot]=term
                    W[slot]+=term
            props[i,j]=(rho,Y,xc,dx,dz,qfm,q)
        check_fold(step,folds[step,"par_W"],expected_slots,W)
        coefficients={}
        for j,ids in hit.items():
            for p in ids:
                if W[2*p]<=0:
                    continue
                _,initial,m=parcels[p]
                N=initial/(4.0/3.0*PI_PLUTO*api.native_pow(a0,3)*rhol)
                coefficient=dt*N*4.0*PI_PLUTO*radius[p]*radius[p]/(W[2*p]*Lv)
                demand=coefficient*W[2*p+1]
                if demand>m and demand>0:
                    exhausted+=1
                    coefficient=coefficient*m/demand
                coef=records["coef"][step,p]
                for k,expected in enumerate((j,radius[p],demand,coefficient)):
                    exact(("coef",step,p,k),float(expected),coef[k])
                coefficients[p]=coefficient
        sat=Pamb*api.native_exp(M_CU*Lv/K_B*(1.0/(Tcond if Tcond>0 else 2835.0)-1.0/Tc))
        einj=api.native_e(sat*M_CU/(K_B*Tc),Tc,1.0)-Lv
        limit_keys=set()
        for (i,j),(rho,Y,xc,dx,dz,qfm,q) in sorted(props.items()):
            if qfm<=0:
                continue
            dmd=0.0
            for p in sorted(q,reverse=True):
                dmd+=coefficients.get(p,0.0)*rho*Y*q[p]
            if dmd<=0:
                continue
            key=step,i,j
            limit_keys.add(key)
            m,mY,E,pr,pz,p3,volume,logged_dmd,logged_einj,logged_ok,logged_sc=records["limit"][key]
            ei=E-(pr*pr+pz*pz+p3*p3)/(2.0*m)
            dV=2.0*PI_PLUTO*(xc*L)*(dx*L)*(dz*L)
            exact(("volume",key),dV,volume)
            lo,hi=0.0,dmd
            def admissible(x):
                return ei+x*einj >= (m+x)*api.native_e(m+x,Tb,(mY+x)/(m+x))
            decisions=[]
            if admissible(hi):
                ok=dmd
            else:
                for _ in range(50):
                    mid=0.5*(lo+hi)
                    good=admissible(mid)
                    decisions.append(int(good))
                    if good:
                        lo=mid
                    else:
                        hi=mid
                ok=lo
            sc=ok/dmd
            for tag,v,w in (("dmd",dmd,logged_dmd),("einj",einj,logged_einj),("ok",ok,logged_ok),("sc",sc,logged_sc)):
                exact((tag,key),v,w)
            if 0<sc<1:
                limiter_covered+=1
                witnesses.append(dict(step=step,I=i,J=j,ei=ei.hex(),dmd=dmd.hex(),ok=ok.hex(),sc=sc.hex(),
                                      bisection="".join(map(str,decisions))))
            unrestricted+=int(sc==1)
            for p in sorted(q,reverse=True):
                term=sc*coefficients.get(p,0.0)*rho*Y*q[p]*dV
                ev_slots[i,p]=term
                Evs[p]+=term
            rank=owners[key]
            mass,energy=balance.get((step,rank),(0.0,0.0))
            balance[step,rank]=(mass+ok*dV,energy+ok*einj*dV)
        exact(("eligible-limiter",step),limit_keys,{k for k in records["limit"] if k[0]==step})
        check_fold(step,folds[step,"par_ev"],ev_slots,Evs)
        for p,(_,_,m) in parcels.items():
            debit=min(Evs[p],m)
            remaining=m-debit
            for k,(x,y) in enumerate(zip((Evs[p],debit,remaining),records["debit"][step,p])):
                exact(("inventory",step,p,k),x,y)
            debit_history[p]=remaining
            budget[1]+=debit
            total_debits.append(debit)
        for k,x in enumerate(records["inventory"][step,]):
            exact(("replicated-budget",step,k),budget[k],x)
    ledger_paths=sorted(folder.glob("source_ledger_*.csv"))
    exact("ledger-lane-count",len(traces),len(ledger_paths))
    for path in ledger_paths:
        rank=int(path.stem.split("_")[-1])
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                step=int(row["step"])
                mass,energy=balance.get((step,rank),(0.0,0.0))
                total_gas.append(mass)
                for name,expected in (("mass",mass),("cu",mass),("pr",0.0),("pz",0.0),("energy",energy)):
                    actual=float(row[f"gas_drop_{name}"])
                    exact(("owner-ledger",step,rank,name),expected,actual)
                    assert actual==-float(row[f"opposite_drop_{name}"])
    gas,debit=math.fsum(total_gas),math.fsum(total_debits)
    if total_gas:
        assert abs(gas-debit)<=8*math.ulp(max(gas,debit)),("single replicated debit vs gas credit",gas,debit)
    fingerprint=hashlib.sha256()
    for tag,values in sorted(records.items()):
        fingerprint.update(repr((tag,sorted(values.items()))).encode("ascii"))
    return dict(active=limiter_covered,unrestricted=unrestricted,inventory_limited=exhausted,
                canonical_sha256=fingerprint.hexdigest(),gas_credit_kg=gas,parcel_debit_kg=debit,witnesses=witnesses)

def check_fold(step,fold,expected,sums):
    for index,(eligible,value) in enumerate(struct.iter_unpack("<Bd",fold.entries)):
        index_tuple=divmod(index,fold.width)
        key=(step,fold.site,index_tuple)
        exact(("eligibility",key),int(index_tuple in expected),eligible)
        exact(("term",key),expected.get(index_tuple,0.0),value)
    exact(("fold",step,fold.site),struct.pack(f"<{len(sums)}d",*sums),fold.output)

if __name__=="__main__":
    folder,library=map(Path,sys.argv[1:3])
    try:
        report=verify(folder,library)
    except AssertionError as e:
        (folder/"first_mismatch.json").write_text(json.dumps({"detail":repr(e.args)},indent=2))
        raise
    (folder/"verification.json").write_text(json.dumps(report,indent=2))
    print({k:v for k,v in report.items() if k!="witnesses"},flush=True)




