from frames import *
from lipsim.io import pluto
from functools import lru_cache
g=pluto.read_grid(run/'grid.out')
archive=load('S4r')
gt=[30,50,60,70,80,150,160,180,200,300]
sel=[30,80,150,200,300]
@lru_cache(16)
def snap(n):
 with np.load(f'b_{n}.npz') as z:return dict(z)
def gate(t,off=28,width=10):
 start=t+off
 if width==0:
  n=round(start/2.5);return [(1.,snap(n))]
 nums=np.arange(int(np.floor(start/2.5)),int(np.ceil((start+width)/2.5))+1)
 tt=np.array([float(snap(n)['ns']) for n in nums])
 weights=cam.gate_exact(tt,np.eye(len(tt)),start,width)
 return [(q,snap(n)) for q,n in zip(weights,nums)]
def agg(p,k):return sum(q*d[k] for q,d in p)
def quant(x,w,p):
 s=np.argsort(x);return np.interp(np.array(p)*w.sum(),np.cumsum(w[s]),x[s])
bins={'T':[0,5e3,8e3,10e3,12e3,15e3,20e3,30e3,50e3,np.inf],'ne':[0,1e22,1e23,1e24,1e25,1e26,1e27,np.inf],
 'Y':[0,.1,.5,.9,.99,1.001],'z':[0,10,50,100,150,200,300,np.inf],'r':[0,10,25,50,100,150,200,np.inf]}
def data(d,k):
 a=d[k]
 if k=='z':a=a[:,None]
 return np.broadcast_to(a,d['sa'].shape)
if __name__=='__main__':
 rows=[];states=[];lines=[];checks=[];signals=[];timing=[];volumes=[]
 for t in gt:
  p=gate(t);d=p[0][1];I=agg(p,'im');A=archive[t]
  checks.append(dict(t=t,relraw=I.sum()/A.sum()-1,relL1=np.abs(I-A).sum()/A.sum(),relpeak=abs(I-A).max()/A.max(),relblur=blur(I).sum()/blur(A).sum()-1,negcell=sum(q*np.minimum(v['sa'],0).sum() for q,v in p)/agg(p,'sa').sum()))
  V=np.pi*np.diff(g.x1_edges[:len(d['r'])+1]**2)[None,:]*np.diff(g.x2_edges)[:,None]
  volumes.append(dict(t=t,**{f'V{level}':sum(q*V[v['T']>=level].sum() for q,v in p)/1e6 for level in [5000,8000,10000,15000,20000,30000]}))
  mats={k:np.stack([data(v,k) for _,v in p]).ravel() for k in bins}
  for mode,key,flux in [('sa','J','im'),('thin','U','it')]:
   w=np.stack([q*v[mode] for q,v in p]).ravel()
   J=agg(p,key);names=d['name'];idx=d['groups'];img=agg(p,flux);core=blur(img)
   assert np.allclose(J.sum(),w.sum()) and np.allclose(w.sum(),core.sum())
   row=dict(t=t,mode=mode,pre=img.sum(),signal=J.sum(),**{el:J[idx==i].sum()/w.sum() for i,el in enumerate(names)})
   row['air']=sum(row[k] for k in names if k.startswith(('Ar','N','O')))
   for k,edges in bins.items():
    m=mats[k];row[k+'mean']=np.average(m,weights=w)
    for f,v in zip([10,50,90],quant(m,w,[.1,.5,.9])):row[k+str(f)]=v
    for a,b in zip(edges,edges[1:]):
     h=w[(m>=a)&(m<b)].sum()
     states.append(dict(t=t,mode=mode,field=k,lo=a,hi=b,signal=h,share=h/w.sum()))
   for k,a in [('T',8000),('T',15000),('T',30000),('ne',1e24),('ne',1e25),('Y',.9),('z',10),('z',50),('z',100),('r',50),('r',100)]:
    row[k+'lt'+str(a)]=w[mats[k]<a].sum()/w.sum()
   rows.append(row)
   for i in np.argsort(-J):
    if J[i]!=0:lines.append(dict(t=t,mode=mode,species=names[idx[i]],wl_nm=d['wl'][i],signal=J[i],share=J[i]/w.sum()))
  # Assign signed spectral increments at the peak and within the saturation region
  lay=np.array([blur(a) for a in agg(p,'layers')]);sm=blur(I);G=ex.loc[300].L/blur(archive[300]).sum()
  for area,m in [('peak',sm>=sm.max()*.9999),('A250',sm*G>=249.5),('frame',sm>0)]:
   if m.any():signals.append(dict(t=t,region=area,**dict(zip(d['name'],lay[:,m].sum(1)/sm[m].sum()))))
 csv(checks,'closure.csv');csv(rows,'components.csv');csv(states,'bins.csv');csv(lines,'lines.csv');csv(signals,'regions.csv');csv(volumes,'volumes.csv')
 for name,off,width in [('nominal',28,10),('center',23,10),('late',33,10),('short',30.5,5),('instant',33,0),('zero_instant',5,0)]:
  ims={t:blur(agg(gate(t,off,width),'im')) for t in sel};G=ex.loc[300].L/ims[300].sum()
  for t,x in ims.items():
   timing.append(dict(**simple(name,t,x,G),rel=x.sum()/ims[300].sum(),raw_ratio=x.sum()/blur(archive[t]).sum()))
 csv(timing,'timing.csv')
 print(pd.DataFrame(checks).to_string(index=False));print(pd.DataFrame(rows)[['t','mode','signal','Cu0','Cu1','Cu2','cont','air','T50','ne50','Y50','z50','r50']].round(4).to_string(index=False))
