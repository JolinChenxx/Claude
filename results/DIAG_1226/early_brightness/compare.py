from common import *
import spectra as s
from gates import quant
folders={'it15':Path(r'D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15'),'C1':raw/'C1/run_16x1','S5r':raw/'S5r_TDM51_0020/run','S4r':run}
if __name__=='__main__':
 rows=[]
 for k in sys.argv[1:]:
  s.run=folders[k];g=s.pluto.read_grid(s.run/'grid.out')
  assert np.array_equal(g.x1_edges,s.g.x1_edges) and np.array_equal(g.x2_edges,s.g.x2_edges)
  for t in [30,80,150,200,300]:
   n=round((t+33)/2.5);key='b' if k=='S4r' else k
   if not Path(f'{key}_{n}.npz').exists():s.calc(n,key)
   d=np.load(f'{key}_{n}.npz');V=np.pi*np.diff(g.x1_edges[:s.nr+1]**2)[None,:]*np.diff(g.x2_edges)[:,None]
   for mode,j in [('sa','J'),('thin','U')]:
    w=d[mode].ravel();J=d[j]
    row=dict(run=k,t=t,ns=float(d['ns']),mode=mode,signal=w.sum(),V8=V[d['T']>=8000].sum()/1e6,V15=V[d['T']>=15000].sum()/1e6,**{el:J[d['groups']==i].sum()/J.sum() for i,el in enumerate(d['name'])})
    for v in ['T','ne','Y','z','r']:
     a=d[v];a=a[:,None] if v=='z' else a
     row[v+'50']=quant(np.broadcast_to(a,d['T'].shape).ravel(),w,[.5])[0]
    row['above8']=w[d['T'].ravel()>=8000].sum()/w.sum()
    rows.append(row)
 csv(rows,'compare_'+sys.argv[1]+'.csv')