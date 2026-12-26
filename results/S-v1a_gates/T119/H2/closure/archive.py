import hashlib,json,sys,zipfile
from pathlib import Path
from verify import verify

root,library,out=map(Path,sys.argv[1:4])
reports={}
with zipfile.ZipFile(out/"raw_operands.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for mode in ("limited","free"):
        reference=None
        for variant in ("combined","reference"):
            for ranks in (1,16,15):
                name=f"{mode}_{variant}_{ranks}"
                case=root/name
                observed=json.loads((case/"verification.json").read_text())
                report=verify(case,library)
                assert observed["canonical_sha256"]==report["canonical_sha256"]
                snapshots={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in case.glob("data.*.dbl")}
                exact=(report["canonical_sha256"],snapshots)
                if reference is None: reference=exact
                assert exact==reference
                report["snapshots_sha256"]=snapshots
                report["pid"]=json.loads((case/"outcome.json").read_text())["pid"]
                reports[name]=report
                paths=[case/n for n in ("h2_terms.bin","inputs.json","outcome.json","pluto.ini","dbl.out")]
                paths.extend(sorted(case.glob("closure_*.csv")))
                paths.extend(sorted(case.glob("source_ledger_*.csv")))
                raw={}
                for path in paths:
                    raw[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
                    z.write(path,f"{name}/{path.name}")
                report["raw_sha256"]=raw
(out/"matrix.json").write_text(json.dumps(reports,indent=2)+"\n")
print({k:(r["active"],r["unrestricted"],r["gas_credit_kg"],r["parcel_debit_kg"]) for k,r in reports.items()})

