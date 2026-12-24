"""Log-brightness, width and saturation differences of every plume run against the experiment (table 4 of docs/PAPER_OUTLINE_1225.md)."""
import sys; sys.path.insert(0,"scripts")
import numpy as np,pandas as pd,paper_runs as pr
em=pr.exp_metrics(); K=[k for k in pr.DEFAULT+["S1r","S3r","S4r","S3W-lo","S3W-hi","S4W-lo","S4W-hi","S5r","S5W-lo","S5W-hi"] if "metrics" in pr.resolve(k)]; rows={}
for k in K:
    m=pr.table(pr.resolve(k)["metrics"],k).set_index("t_ns"); t=em.index.intersection(m.index); L=m.L/m.L.loc[300]; E=em.L/em.L.loc[300]
    r={}
    for a,b in ((0,60),(60,180),(180,300),(301,500),(501,800)):
        q=[x for x in t if a<=x<=b and x!=300 and L[x]>0]
        r[f"lnL rms {a}-{b}"]=np.sqrt(np.mean([np.log(L[x]/E[x])**2 for x in q]))
    q=[x for x in t if x!=300 and L[x]>0]; r["lnL rms all"]=np.sqrt(np.mean([np.log(L[x]/E[x])**2 for x in q]))
    for c in ("sigma_x2_um2","sigma_z2_um2"):
        for a,b in ((0,180),(180,500),(501,800)):
            q=[x for x in t if a<=x<=b]; r[c[:7]+f" rms um {a}-{b}"]=np.sqrt(np.mean([(np.sqrt(max(m[c][x],0))-np.sqrt(em[c][x]))**2 for x in q]))
    r["sat px 80"]=m.n_sat.get(80); r["sat px 150"]=m.n_sat.get(150); r["sat px 200"]=m.n_sat.get(200); rows[k]=r
print(pd.DataFrame(rows).round(3).to_string()); print("exp sat",em.n_sat.reindex([60,80,150,200]).tolist() if "n_sat" in em else list(em.columns))
