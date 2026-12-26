"""Compare only gate-accepted Step 3b runs and preserve exact observer words."""
from collections import defaultdict
from pathlib import Path
import json
import math
import struct
import sys

ROOT=Path("D:/sim_runs/T117/obs_1221A_3b")
WORD=struct.Struct(">d")

def decode(word):
    if len(word)!=16:
        raise ValueError(f"Invalid binary64 word {word}")
    return WORD.unpack(bytes.fromhex(word))[0]

def encode(value):
    return WORD.pack(value).hex()

def require_gates():
    for n in (16,15):
        path=ROOT/f"cut_{n}"
        status=json.loads((path/"gate.json").read_text())
        outcome=json.loads((path/"outcome.json").read_text())
        if (outcome["exit_code"] or status["ranks"]!=n or status["prefix_rows"]!=1373
            or not status["prefix_bits"] or status["last"]!=7870
            or (n==15 and not status.get("reproduced_frozen_miss",False))):
            raise RuntimeError(f"Invalid observer gate {n}: {status}")

def inventory(n):
    path=ROOT/f"cut_{n}"
    data=defaultdict(lambda:defaultdict(set))
    terms=defaultdict(dict)
    partials=defaultdict(dict)
    commits=set()
    observed_cells=[]
    halo_copies=defaultdict(dict)
    def add(tag, key, value):
        data[tag][tuple(map(int,key))].add(tuple(value))
    for rank in range(n):
        with (path/f"obs_{rank}.log").open() as stream:
            for line in stream:
                t=line.split()
                if t[0]=="term":
                    step,ring=map(int,t[1:3])
                    terms[step].setdefault(rank,[]).append((ring,*t[4:6]))
                    add("ring_terms",(step,ring),t[4:5])
                elif t[:2]==["PE","local"]:
                    partials[int(t[2])][rank]=t[3]
                elif t[:2]==["PE","global"]:
                    add("PE_global",t[2:3],t[3:])
                elif t[0] in ("PE","Knight") and t[1] in ("input","admitted"):
                    add("_".join(t[:2]),t[2:4],t[4:])
                elif t[0]=="face":
                    add("face_flags",t[1:6],t[6:8])
                    add("face_flux",t[1:6],t[8:9]+t[13::5])
                elif t[0]=="halo":
                    key=tuple(map(int,t[1:5]))
                    halo_copies[key][rank]=(bool(int(t[5])),tuple(t[6:]))
                elif t[0]=="cell":
                    k=2 if t[1]=="pre" else 1
                    direction="pre" if k==2 else "post"
                    add(f"hydro_{direction}_U",t[k:k+5],t[k+6::2])
                    add(f"hydro_{direction}_rhs",t[k:k+5],t[k+7::2])
                elif t[:2]==["source","cell"]:
                    observed_cells.append((rank,t))
                elif t[:2]==["source","commit"]:
                    commits.add((rank,int(t[2])))
                elif t[:2] in (["source","winner"],["reduce","local"],["reduce","global"],
                               ["RKL","trial"],["hydro","winner"],["par","winner"]):
                    add("_".join(t[:2]),(t[2],rank),t[3:])
                elif t[0]=="dt":
                    add("dt",t[1:2],t[2:])
    for rank,t in observed_cells:
        if (rank,int(t[2])) not in commits:
            raise RuntimeError(f"Uncommitted source row on rank {rank}: {t[:7]}")
        key=[t[2],t[4],t[5]]
        add("source_packet",key,t[8:11])
        add("source_pre",key,t[11::2])
        add("source_post",key,t[12::2])
    ownership_issues=[]
    for key,copies in halo_copies.items():
        owners=[(r,words) for r,(owner,words) in copies.items() if owner]
        if len(owners)!=1:
            ownership_issues.append((key,"owner count",len(owners)))
            continue
        owner,words=owners[0]
        add("halo_owner_primitive",key,words[1:])
        for rank,(is_owner,other) in copies.items():
            if not is_owner and words[1:]!=other[1:]:
                ownership_issues.append((key,owner,rank,words,other))
    fold_issues=[]
    for step,by_rank in terms.items():
        for rank,rows in by_rank.items():
            acc=0.0
            for ring,word,expected in rows:
                acc+=decode(word)
                if encode(acc)!=expected:
                    fold_issues.append((step,rank,ring,encode(acc),expected))
            if encode(acc)!=partials[step][rank]:
                fold_issues.append((step,rank,"final",encode(acc),partials[step][rank]))
    return data,terms,partials,ownership_issues,fold_issues

def summarize(a,b):
    left,right=a[0],b[0]
    for tag in sorted(left.keys()|right.keys()):
        x,y=left[tag],right[tag]
        common=sorted(x.keys()&y.keys())
        different=[key for key in common if x[key]!=y[key]]
        print(json.dumps(dict(tag=tag,common=len(common),only16=len(x.keys()-y.keys()),
                              only15=len(y.keys()-x.keys()),different=len(different),
                              first=([different[0],sorted(x[different[0]]),sorted(y[different[0]])]
                                     if different else None))))
    for n,part in ((16,a),(15,b)):
        print(json.dumps(dict(layout=n,halo_issues=len(part[3]),halo_examples=part[3][:2],
                              local_fold_issues=len(part[4]),local_fold_examples=part[4][:2])))
    x,y=left["PE_global"],right["PE_global"]
    first=next((k for k in sorted(x.keys()&y.keys()) if x[k]!=y[k]),None)
    if first:
        step=first[0]
        for n,part in ((16,a),(15,b)):
            terms,partials=part[1:3]
            print(json.dumps(dict(layout=n,first_global_fold_step=step,values=sorted(part[0]["PE_global"][first]),
                nonzero_terms={r:[v for v in rows if decode(v[1])] for r,rows in terms[step].items()
                               if any(decode(v[1]) for v in rows)},
                nonzero_partials={r:w for r,w in partials[step].items() if decode(w)})))

if __name__=="__main__":
    require_gates()
    summarize(inventory(16),inventory(15))
