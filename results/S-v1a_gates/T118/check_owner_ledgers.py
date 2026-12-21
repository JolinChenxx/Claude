"""Offline H.1 owner qualification from a trusted RPS2 seal."""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
from struct import Struct, unpack_from

from replay_exact import (
    RECORD, SEAL_ENTRY, SEAL_HEADER, component_error, expected_shares,
    read_receipt_audit, reconcile_reader, verify_sealed_lanes,
)

UNIT_SECONDS = (1e-4*1e-2)/(1e5*1e-2)
COMPONENTS = ("mass", "cu", "pr", "pz", "energy")


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def seal_entries(raw):
    magic, version, units, ranks, start, stop = SEAL_HEADER.unpack_from(raw)
    if (magic, version, units) != (b"RPS2", 2, b"ns\0\0") or not ranks:
        raise ValueError("invalid manifest header")
    if len(raw) != SEAL_HEADER.size + ranks*SEAL_ENTRY.size:
        raise ValueError("invalid manifest size")
    entries = {}
    first_steps = []
    for rank in range(ranks):
        first, count, size, side_size, lane, side = SEAL_ENTRY.unpack_from(
            raw, SEAL_HEADER.size + rank*SEAL_ENTRY.size)
        first_steps.append(first)
        entries[f"replay_{rank}.bin"] = dict(bytes=size, sha256=lane.hex(), records=count)
        entries[f"replay_{rank}.inputs"] = dict(bytes=side_size, sha256=side.hex())
    return ranks, (start, stop), entries, first_steps


def grid_ownership(directory, ranks):
    grid = [line.split() for line in (directory/"grid.out").read_text().splitlines()
            if line.strip() and not line.startswith("#")]
    nr = int(grid[0][0])
    nz = int(grid[nr+1][0])
    radial = [tuple(map(float,row[1:])) for row in grid[1:nr+1]]
    axial = [tuple(map(float,row[1:])) for row in grid[nr+2:nr+2+nz]]
    owners = []
    for rank in range(ranks):
        log = (directory/f"pluto.{rank}.log").read_text().split("Local grid:", 1)[1]
        selected = {}
        for axis, edges in ((1, radial), (2, axial)):
            match = re.search(rf"X{axis}: \[\s*([\d.eE+-]+),\s*([\d.eE+-]+)\],\s*(\d+) point", log)
            lo, hi = map(float, match.groups()[:2])
            count = int(match[3])
            first, = [i for i, (edge, _) in enumerate(edges) if abs(edge-lo)<.000051]
            if abs(edges[first+count-1][1]-hi)>=.000051:
                raise ValueError(f"rank {rank} ownership does not match grid")
            selected[axis] = (first+3, first+count+3)
        if selected[2] != (3,nz+3):
            raise ValueError("expected full axial columns")
        owners.append(selected[1])
    if (owners[0][0] != 3 or owners[-1][1] != nr+3
            or any(a[1] != b[0] for a,b in zip(owners,owners[1:]))):
        raise ValueError("ownership does not cover the grid exactly")
    return owners, radial, axial


def fixture_floor(directory, radial, axial, calls):
    """Reconstruct the isolated CROWN_ON=0 fixture, with optional VOF."""
    ini = (directory/"pluto.ini").read_text()
    settings = {row[0]:row[1] for line in ini.splitlines()
                if len(row:=line.split())>=2 and row[0] in ("CROWN_ON","CRATER_D","CRATER_R","CROWN_W")}
    flat = float(settings["CROWN_ON"]) == 0
    flat |= (not (directory/"lip_tables/crater.txt").exists()
             and float(settings["CRATER_D"]) == float(settings["CROWN_W"]) == 0
             and radial[-1][1] <= float(settings["CRATER_R"]))
    if not flat:
        raise ValueError("production geometry requires independently verified epoch/open-floor input")
    path = directory/"lip_tables/wall.bin"
    if not path.is_file():
        return lambda step, ring: 3
    wall = path.read_bytes()
    header = Struct("<8s4i2d")
    magic,version,frames,nr,nz,_,_ = header.unpack_from(wall)
    if (magic,version) != (b"SV1AWAL2",2):
        raise ValueError("invalid fixture wall table")
    radii = unpack_from(f"<{nr}d",wall,header.size)
    heights = unpack_from(f"<{nz}d",wall,header.size+8*nr)
    offset = header.size+8*(nr+nz)
    if len(wall) != offset+frames*nr*nz*9:
        raise ValueError("invalid wall table size")
    phase = {}
    for line in (directory/"wall_epochs.log").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            row=line.split()
            if row[-1]=="1":
                step=int(row[0])
                if step in phase:
                    raise ValueError("duplicate phase-1 epoch")
                phase[step]=(float(row[1]),int(row[2]))
    for call in calls:
        time,frame=phase[call.step]
        if time!=call.left or not 0<=frame<frames:
            raise ValueError("mismatched committed fixture epoch")
    def index(axis,center):
        matching=[i for i,x in enumerate(axis) if abs(x-center)<1e-6*(1+abs(x))]
        if len(matching)>1:
            raise ValueError("nonunique wall coordinate")
        return matching[0] if matching else None
    ri=[index(radii,(lo+hi)*.5) for lo,hi in radial]
    zi=[index(heights,(lo+hi)*.5) for lo,hi in axial]
    def destination(step,ring):
        i=ri[ring-3]
        mask=offset+phase[step][1]*nr*nz*9
        return next(j+3 for j,k in enumerate(zi) if i is None or k is None or not wall[mask+k*nr+i])
    return destination


def clock_bits(call):
    return RECORD.pack(call.step,call.left,call.right,call.dt,call.dt*UNIT_SECONDS,0)


def verify_owner_ledger(path, calls, expected):
    with path.open(newline="") as stream:
        rows=list(csv.DictReader(stream))
    if len(rows)!=len(calls):
        raise ValueError(f"ledger length mismatch for {path.name}")
    max_error=Fraction(0)
    for row,call in zip(rows,calls,strict=True):
        if (int(row["step"]),float(row["t_ns"]),float(row["dt_s"])) != (
                call.step,call.left,call.dt*UNIT_SECONDS):
            raise ValueError(f"ledger clock mismatch for {path.name} at {call.step}")
        amounts=expected.get(call.step,())
        targets=(0,0,None,2,1)
        for component,index in zip(COMPONENTS,targets,strict=True):
            terms=tuple(triple[index] for triple in amounts) if index is not None else ()
            for label,sign in (("gas",1),("opposite",-1)):
                try:
                    error=component_error(float(row[f"{label}_packet_{component}"]),
                                          (sign*amount for amount in terms))
                except ValueError as exc:
                    raise ValueError(f"ledger mismatch at step {call.step} {label} {component}: {exc}") from exc
                max_error=max(max_error,error)
    return max_error


def verify_writer_rank(calls,packets,audit,destination):
    measured,shares,receipts=audit
    if shares or len(measured)!=len(calls):
        raise ValueError("writer audit size or share mismatch")
    expected={}
    for index,(call,row,rings) in enumerate(zip(calls,measured,receipts,strict=True)):
        if (clock_bits(row[0]),row[1],row[2])!=(clock_bits(call),index+1,call.right):
            raise ValueError("writer clock or cursor mismatch")
        expected[call.step]=[tuple(map(Fraction,triple)) for triple in packets[index].values()]
        for ring,(cell,triple) in rings.items():
            packet=packets[index].get(ring)
            if packet is not None and cell!=destination(call.step,ring):
                raise ValueError(f"wrong active writer destination at {call.step}, ring {ring}")
            for value,amount in zip(triple,packet or (0.,0.,0.),strict=True):
                component_error(value,(Fraction(amount),))
    return expected


def verify_pair(writer,reader,seal,manifest_hash):
    raw=seal.read_bytes()
    if sha256(raw).hexdigest()!=manifest_hash:
        raise ValueError("manifest hash mismatch before read")
    ranks,span,entries,first_steps=seal_entries(raw)
    ownership,radial,axial=grid_ownership(writer,ranks)
    reader_owners,reader_r,reader_z=grid_ownership(reader,ranks)
    if (reader_owners,reader_r,reader_z)!=(ownership,radial,axial):
        raise ValueError("reader and writer grids or ownership differ")
    lanes=verify_sealed_lanes(writer,entries,ownership,span,UNIT_SECONDS)
    maximum=Fraction(0)
    clocks=None
    counts=[0,0]
    for rank,((calls,packets),owned) in enumerate(zip(lanes,ownership,strict=True)):
        if calls[0].step!=first_steps[rank]:
            raise ValueError("manifest first step mismatch")
        writer_audit=read_receipt_audit(writer/f"replay_receipts_{rank}.csv",owned,UNIT_SECONDS)
        reader_audit=read_receipt_audit(reader/f"replay_receipts_{rank}.csv",owned,UNIT_SECONDS)
        read_calls=[row[0] for row in reader_audit[0]]
        rank_clocks=tuple(map(clock_bits,read_calls))
        if clocks is None:
            clocks=rank_clocks
        elif rank_clocks!=clocks:
            raise ValueError("reader clocks differ between ranks")
        expected=verify_writer_rank(calls,packets,writer_audit,fixture_floor(writer,radial,axial,calls))
        maximum=max(maximum,verify_owner_ledger(writer/f"source_ledger_{rank}.csv",calls,expected))
        reconcile_reader(calls,packets,reader_audit,span,fixture_floor(reader,radial,axial,read_calls))
        expected=defaultdict(list)
        for key,triple in expected_shares(calls,read_calls,packets,*span):
            expected[key[1]].append(triple)
        maximum=max(maximum,verify_owner_ledger(reader/f"source_ledger_{rank}.csv",read_calls,expected))
        counts[0]+=len(calls)
        counts[1]+=len(read_calls)
    if digest(seal)!=manifest_hash or any(digest(writer/name)!=entry["sha256"]
                                          for name,entry in entries.items()):
        raise ValueError("manifest or sealed lane changed while reading")
    return dict(owner_rows=counts,max_ledger_relative_error=float(maximum),seal_sha256=manifest_hash)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("writer",type=Path)
    parser.add_argument("reader",type=Path)
    parser.add_argument("seal",type=Path)
    parser.add_argument("manifest_hash")
    args=parser.parse_args()
    print(json.dumps(verify_pair(args.writer,args.reader,args.seal,args.manifest_hash),indent=2))
