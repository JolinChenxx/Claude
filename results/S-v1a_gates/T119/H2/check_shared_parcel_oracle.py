import csv,json,math
from pathlib import Path

root=Path("D:/sim_runs/T119/H2/shared_parcel_fixture/v1r_shared")
result={}
for p in sorted(root.glob("r*")):
    params={row[0]:float(row[1]) for line in (p/"pluto.ini").read_text().splitlines()
            if len(row:=line.split())>=2 and row[0] in ("DROP_A0","DROP_RL","DROP_LV")}
    with (p/"parcel_fixture_0.csv").open(newline="") as f:
        records=list(csv.reader(f))
    active={}
    comparisons=0
    exact=0
    sum_debits=[]
    for row in records:
        if row[0]=="coefficient":
            _,s,parcel,j,a,w,wq,m,dt,observed_d,observed_c=row
            a,w,wq,m,dt,observed_d,observed_c=map(float,(a,w,wq,m,dt,observed_d,observed_c))
            number=1e-14/(4.0/3.0*math.pi*math.pow(params["DROP_A0"],3)*params["DROP_RL"])
            coefficient=dt*number*4.0*math.pi*a*a/(w*params["DROP_LV"])
            demand=coefficient*wq
            if demand>m and demand>0:
                coefficient=coefficient*m/demand
            exact+=int(demand.hex()==observed_d.hex() and coefficient.hex()==observed_c.hex())
            comparisons+=1
            active[s,parcel]=m
        if row[0]=="debit":
            _,s,parcel,gross,debit,remaining=row
            gross,debit,remaining=map(float,(gross,debit,remaining))
            available=active.get((s,parcel),0.0)
            assert min(gross,available).hex()==debit.hex()
            assert (available-debit).hex()==remaining.hex()
            sum_debits.append(debit)
    assert exact==comparisons,(p,exact,comparisons)
    gas_credit=[]
    for ledger in p.glob("source_ledger_*.csv"):
        with ledger.open(newline="") as f:
            for row in csv.DictReader(f):
                amount=float(row["gas_drop_mass"])
                assert amount==float(row["gas_drop_cu"])
                assert amount==-float(row["opposite_drop_mass"])
                assert amount==-float(row["opposite_drop_cu"])
                gas_credit.append(amount)
    result[p.name]=dict(exact_demand_and_coefficient_checks=exact,
                        summed_parcel_debit_kg=math.fsum(sum_debits),summed_gas_credit_kg=math.fsum(gas_credit),
                        difference_kg=math.fsum(sum_debits)-math.fsum(gas_credit))
print(json.dumps(result,indent=2))
