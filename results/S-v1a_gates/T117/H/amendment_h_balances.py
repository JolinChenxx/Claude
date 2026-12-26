from pathlib import Path

local=Path(__file__).parent
text=(local/"gate1_collect.py").read_text(encoding="utf-8-sig")
text=text[:text.index('if __name__=="__main__":')]
text=text.replace('D:/sim_runs/T117/gate1_pvte_v2','D:/sim_runs/T117/amendment_h_ledger')
text=text.replace('D:/sim_runs/T117/inherited_f','D:/sim_runs/T117/amendment_h')
# The stable observer measures non-pressure wall flux and the pressure
# gradient directly. Its independent wall book is kept for comparison,
# and is not an additional input to that same discrete balance.
old="        delta[[2,3,4]]+=dw"
assert text.count(old)==1
text=text.replace(old,"        # Wall terms are already in the stable discrete hydro ledger.")
old='exact=["dbl.out","wall_epochs.log","data.0018.dbl"]+[f"source_ledger_{r}.csv" for r in range(count)]'
new='exact=["dbl.out","wall_epochs.log"]+[p.name for p in parent.glob("data.*.dbl")]+[f"source_ledger_{r}.csv" for r in range(count)]'
assert text.count(old)==1
text=text.replace(old,new)
exec(text)
if __name__=="__main__":
    raise SystemExit(collect("diagnostic_writer_46",16))
