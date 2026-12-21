"""Run all reviewed H.1 owner joins and two end-to-end negative controls."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys

from check_owner_ledgers import digest, verify_pair

raw=Path(sys.argv[1])
scratch=Path(sys.argv[2])
scratch.mkdir()
writer=raw/"active_pair_declared_start/writer"
seal=writer/"replay.seal"
seal_hash="0b21d2edee6c37407424063ca2ed9c40a48bd44d1d279de6fd01cce76df70a43"
legal=raw/"legal_straddle/writer"
legal_hash=sys.argv[3]
cases=[
    (writer,raw/"active_pair_declared_start/matched",seal,seal_hash),
    (writer,raw/"shifted_pair/shifted",seal,seal_hash),
    (writer,raw/"forced_retry/forced",seal,seal_hash),
    (legal,raw/"legal_straddle/reader",legal/"replay.seal",legal_hash),
    (raw/"native_split/write",raw/"native_split/read_tie",seal,seal_hash),
    (writer,raw/"native_split/read_partial",seal,seal_hash),
    (writer,raw/"native_split/continuous_partial",seal,seal_hash),
]
results={}
for w,r,s,h in cases:
    results[f"{w.parent.name}/{r.name}"]=verify_pair(w,r,s,h)

def copy_arm(source,name):
    target=scratch/name
    target.mkdir()
    for pattern in ("grid.out","pluto.ini","pluto.*.log","replay_*","source_ledger_*.csv"):
        for path in source.glob(pattern):
            if path.is_file():
                shutil.copyfile(path,target/path.name)
    return target

def reject(w,r,reason,s=seal):
    try:
        verify_pair(w,r,s,seal_hash)
    except ValueError as exc:
        if reason in str(exc):
            return str(exc)
        raise
    raise AssertionError(f"negative accepted: {reason}")

reader=raw/"active_pair_declared_start/matched"
bad_writer=copy_arm(writer,"wrong_destination")
receipt=bad_writer/"replay_receipts_0.csv"
with receipt.open(newline="") as stream:
    rows=list(csv.reader(stream))
active=next(row for row in rows if row[0]=="receipt" and float(row[5])>0)
assert active[3]=="3"
active[3]="4"
with receipt.open("w",newline="") as stream:
    csv.writer(stream).writerows(rows)
results["negative_wrong_positive_writer_destination"]=reject(
    bad_writer,reader,"wrong active writer destination")

bad_reader=copy_arm(reader,"changed_ledger")
ledger=bad_reader/"source_ledger_0.csv"
with ledger.open(newline="") as stream:
    rows=list(csv.DictReader(stream))
column="gas_packet_mass"
row=next(row for row in rows if float(row[column])>0)
row[column]=str(2*float(row[column]))
row["opposite_packet_mass"]=str(-float(row[column]))
with ledger.open("w",newline="") as stream:
    output=csv.DictWriter(stream,rows[0])
    output.writeheader()
    output.writerows(rows)
assert all(digest(path)==digest(reader/path.name) for path in bad_reader.glob("replay_receipts_*.csv"))
results["negative_changed_ledger_intact_receipts"]=reject(writer,bad_reader,"ledger mismatch")

bad_seal=scratch/"wrong.seal"
bad_seal.write_bytes(seal.read_bytes()+b"\0")
results["negative_changed_manifest"]=reject(writer,reader,"manifest hash mismatch before read",bad_seal)
print(json.dumps(results,indent=2))
