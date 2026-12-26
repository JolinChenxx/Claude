from frames import *
from lipsim.io import pluto
from lipsim.pipeline import metrics as met
from scipy.ndimage import binary_opening,binary_dilation
from lipsim.image.run import T_from_p
from lipsim.image import forward as F
grid=pluto.read_grid(run/'grid.out');z=grid.x2[:,None];r=grid.x1[None,:]
V=np.diff(grid.x2_edges)[:,None]*np.pi*np.diff(grid.x1_edges**2)[None,:]
bgt=pr.table(pr.resolve('S4r')['budget']);shock=pr.table(pr.resolve('S4r')['shock']).dropna()
drop=pd.read_csv(run/'droplets.csv');tx,sx=pr.exp_shock()
def interp(df,k,t):return np.interp(t,df.t_ns,df[k])
def tier(q,cond):return q[np.broadcast_to(cond,q.shape)].sum()/q.sum() if q.sum()>0 else np.nan
rows=[]
for n,ts,*_ in pluto.read_index(run/'dbl.out'):
 if ts>150:break
 s=pluto.read_snapshot(run,n,grid).vars
 q=s['qlas']*V
 rows.append(dict(ns=ts,relQ=q.sum(),below10=tier(q,z<10),below50=tier(q,z<50),r20=tier(q,r<20),Y90=tier(q,s['tr1']>=.9),zmean=(q*z).sum()/q.sum() if q.sum()>0 else np.nan,Egas=interp(bgt,'E_gas_abs',ts)*1e6))
csv(rows,'laser.csv')
f=pd.read_csv('frames.csv');a=load('S4r')
rows=[]
for t in times:
 ts=t+33
 h=interp(drop,'z_front_um',ts);image=a[t];b=blur(image)
 im=np.array(Image.open(repo/f'data/exp/frames/high/t{t:04d}ns.png'),float);B,sd=met.corner_stats(im);sig=im-B
 mask=binary_dilation(met._largest(binary_opening(sig>max(5,3*sd),np.ones((3,3),bool))),iterations=2)
 w=np.where(mask,sig,0);assert w.sum()==ex.loc[t].L
 yy,xx=np.indices(im.shape);height=(68-yy)*px
 shockend=interp(shock,'R_axis_um',ts+5)
 rim=height>shockend+218+px
 core=np.where(rim,0,w);zkeep=moments(core)
 x=dict(t=t,gas_uJ=interp(bgt,'E_gas_abs',ts)*1e6,pe_ng=interp(bgt,'M_pe',ts)*1e12,cu_ng=interp(bgt,'M_Cu',ts)*1e12,drop_evap_pg=interp(drop,'M_evaporated',ts)*1e15,drop_z=h,shock_mid=interp(shock,'R_axis_um',ts),shock_exp=np.interp(t,tx,sx) if t>=tx.min() else np.nan,horizon=shockend+218+px,beyond_share=w[rim].sum()/w.sum(),keep_sz=zkeep['sz'],keep_z=zkeep['z']-12*px,top10_share=w[yy<10].sum()/w.sum(),face60_z=moments(w)['z']-19.6*px,face76_z=moments(w)['z']-3.95*px)
 for bound in [10,50,100]:
  m=image.copy();m[(80-yy+.5)*px<bound]=0
  red=blur(m);x['loss'+str(bound)]=1-red.sum()/b.sum();x['dz'+str(bound)]=moments(red)['z']-moments(b)['z']
 for rank in [200,300,500]:
  for k,im0 in [('E',sig),('S',b)]:
   q=np.partition(im0.ravel(),-rank)[-rank]
   x[k+'Ahalf'+str(rank)]=(im0>=.5*q).sum();x[k+'q'+str(rank)]=q
 # compare concentration using a sub-ceiling order statistic against rank 300
 for k,im0 in [('E',sig),('S',b)]:
  u=np.sort(im0.ravel())[::-1];x[k+'q150q300']=u[149]/u[299];x[k+'q50q300']=u[49]/u[299]
 rows.append(x)
csv(rows,'bounds.csv')
rows=[]
for k in ['it15','C1','S3r','S4','S4r','S5r']:
 b=pr.table(pr.resolve(k)['budget']);u=f[f.run==k].set_index('t')
 for t in times:
  d=dict(run=k,t=t,**{q:interp(b,q,t+33)*(1e6 if q[0]=='E' else 1e12) for q in ['E_gas_abs','E_targ_abs','E_rad','E_wall','M_Cu','M_pe'] if q in b})
  d.update(**u.loc[t,['raw','linear','gain','A250','A250_it15gain','linear_rel','trim_rel']])
  rows.append(d)
csv(rows,'ledger.csv')
# one-factor image probes at nearest saved midpoint. Re-reference once per series.
outrows=[]
for mode in ['b','thin','a','c','nist','doppler','T90','opacity2','ne50','noAir','noCu','noCont','noCuI','noCuII','noCuIII','screen10','screen50']:
 imgs={}
 for t in [30,80,150,200,300]:
  n=round((t+33)/2.5)
  key=mode if mode in ['a','b','c','nist','doppler','T90','opacity2','ne50'] else 'b'
  y=np.load(f'{key}_{n}.npz')
  a=y['it' if mode=='thin' else 'im']
  if mode.startswith('no'):
   s={'noAir':['N0','N1','O0','O1','Ar0','Ar1'],'noCu':['Cu0','Cu1','Cu2'],'noCuI':['Cu0'],'noCuII':['Cu1'],'noCuIII':['Cu2'],'noCont':['cont']}[mode]
   a=a-y['layers'][np.isin(y['name'],s)].sum(0)
  if mode.startswith('screen'):
   a[(80-np.arange(81)+.5)*px<int(mode[6:])]=0
  imgs[t]=blur(a)
 if mode=='b':ref=imgs
 G=ex.loc[300].L/imgs[300].sum()
 for t,a in imgs.items():
  x=simple(mode,t,a,G);x.update(raw_factor=a.sum()/ref[t].sum(),shape_factor=a.sum()/imgs[300].sum()/(ref[t].sum()/ref[300].sum()),rel=a.sum()/imgs[300].sum())
  outrows.append(x)
csv(outrows,'spectral_variations.csv')
