from collections import defaultdict
from fractions import Fraction
import csv
import json
import math
import struct
import sys
from amendment_h_audit import audit_epochs
from amendment_h_table import ROOT, sha

record=struct.Struct("<ddi")
packet=struct.Struct("<iddd")

def load_packets(path):
    intervals=[]
    with path.open("rb") as stream:
        stream.read(16)
        while raw:=stream.read(record.size):
            t,dt,count=record.unpack(raw)
            intervals.append((t,t+dt,[packet.unpack(stream.read(packet.size)) for _ in range(count)]))
    return intervals

def receipts(case,rank):
    raw=(case/f"source_ledger_{rank}.csv").read_bytes().rsplit(b"\n",1)[0]
    return list(csv.DictReader(raw.decode().splitlines()))

def actual(row):
    return tuple(float(row[f"gas_packet_{q}"]) for q in ("mass","energy","pz"))

def compare(expected, observed):
    gross=max(abs(expected),abs(observed))
    error=abs(expected-observed)/gross if gross else 0.
    assert error<=1e-12,(expected,observed,error)
    return error

def reconcile(live=False):
    writer=ROOT/"diagnostic_writer_46"
    reader=ROOT/"matched_reader_46"
    manifest=json.loads((ROOT/"sealed_diagnostic.json").read_text())["files"]
    read_geometry,reader_epochs=audit_epochs(reader,terminal=not live)
    counts=dict(writer_calls=0,reader_calls=0,contributions=0,max_relative=0.,covered_contributions=0)
    for name,expected in manifest.items():
        assert sha(writer/name)==expected["sha256"]
    for rank in range(16):
        intervals=load_packets(writer/f"replay_{rank}.bin")
        output=receipts(writer,rank)
        assert len(intervals)==len(output)
        for (_,_,packets),row in zip(intervals,output):
            for q,observed in enumerate(actual(row)):
                expected=math.fsum(item[q+1] for item in packets)
                counts["max_relative"]=max(counts["max_relative"],compare(expected,observed))
            counts["writer_calls"]+=1
        cursor=0
        elapsed=0.
        reader_rows=receipts(reader,rank)
        if live:
            reader_rows=[row for row in reader_rows if int(row["step"])<max(reader_epochs)]
        for row in reader_rows:
            end=elapsed+float(row["dt_s"])
            assert elapsed<end<=intervals[-1][1],(rank,row,end)
            terms=[[],[],[]]
            floor=reader_epochs[int(row["step"])][1]
            while cursor<len(intervals) and intervals[cursor][1]<=elapsed:
                cursor+=1
            k=cursor
            while k<len(intervals) and intervals[k][0]<end:
                a,b,packets=intervals[k]
                start=max(a,elapsed)
                stop=min(b,end)
                if start<stop:
                    length=Fraction(b)-Fraction(a)
                    fraction=(Fraction(stop)-Fraction(start))/length
                    for ring,*values in packets:
                        counts["contributions"]+=1
                        if floor[ring-3]:
                            counts["covered_contributions"]+=1
                        for q,value in enumerate(values):
                            terms[q].append(float(fraction*Fraction(value)))
                k+=1
            for parts,observed in zip(terms,actual(row)):
                counts["max_relative"]=max(counts["max_relative"],compare(math.fsum(parts),observed))
            counts["reader_calls"]+=1
            elapsed=end
    (ROOT/("diagnostic_overlap_live.json" if live else "diagnostic_overlap.json")).write_text(json.dumps(counts,indent=2))
    print(counts,flush=True)
    if counts["covered_contributions"]:
        print("Per-ring straddle provenance must also be verified before clearance.",flush=True)

if __name__=="__main__":
    reconcile(live="--live" in sys.argv)
