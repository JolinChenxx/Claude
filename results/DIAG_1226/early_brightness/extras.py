from gates import *
from scipy.ndimage import gaussian_filter
# Global level in units of the unsaturated shoulder of each series at 300 ns.
rows=[];v=[]
for key in ['exp','S4r','C1','it15','S5r','gaussian']:
 if key=='exp':
  a={t:np.array(Image.open(repo/f'data/exp/frames/high/t{t:04d}ns.png'),float)-ex.loc[t].background for t in times}
 elif key=='gaussian':
  a={t:gaussian_filter(archive[t],109/px,mode='constant') for t in times}
 else:a={t:blur(y) for t,y in load(key).items() if t<=300}
 Q=np.sort(a[300].ravel())[-300]
 for t,y in a.items():
  x=y/Q;w=np.where(x>=.2,np.minimum(x,1.8),0)
  m=moments(w);m['z']-=12*px if key=='exp' else 0
  d=dict(run=key,t=t,capsum=w.sum(),**m)
  for h in [.25,.5,1,1.5,1.8]:
   yy,xx=np.where(x>=h)
   d['A'+str(h)]=len(xx)
   for label,coord in [('W',xx),('H',yy)]:d[label+str(h)]=(np.ptp(coord)+1)*px if len(xx) else 0
  rows.append(d)
  if key=='gaussian':v.append(simple('gaussian',t,y,ex.loc[300].L/a[300].sum()))
a=pd.DataFrame(rows);a['caprel']=a.capsum/a.groupby('run').capsum.transform('last')
a.to_csv('common_levels.csv',index=False,mode='x',float_format='%.9g')
csv(v,'gaussian.csv')
# Energy-weighted qlas depth. Use ledger increments rather than assuming a snapshot source unit.
laser=pd.read_csv('laser.csv');M=np.diff(laser.Egas)
for c in ['below10','below50','Y90','r20']:
 q=laser[c].fillna(0).values
 print(c, np.dot(.5*(q[1:]+q[:-1]),M)/M.sum())
# full offset removal
ims={t:blur(agg(gate(t,0,10),'im')) for t in sel}
csv([dict(**simple('zero',t,x,ex.loc[300].L/ims[300].sum()),rel=x.sum()/ims[300].sum()) for t,x in ims.items()],'zero.csv')
for k in ['it15','S4r','C1','S5r']:
 df=pd.read_csv(f'compare_{k}.csv');print(df.query("mode=='sa'")[['run','t','V8','T50','z50','Cu0','Cu1','Cu2','cont','signal','above8']].round(3).to_string(index=False))
print(a.query("run in ['exp','S4r']")[['run','t','caprel','A0.5','A1','A1.5','A1.8','z','sx','sz']].round(2).to_string(index=False))
print(pd.read_csv('zero.csv')[['t','A250','rel','z']])
print(pd.read_csv('gaussian.csv').query("t in [30,80,150,200,300]")[['t','DN','A250','Aq50','peak_over_rank','z','sz','sx']])
