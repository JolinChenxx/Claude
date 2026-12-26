from common import *
from PIL import Image
from scipy.ndimage import gaussian_filter
from dataclasses import asdict
def stats(a,off):
 # isotropic scale cancels for a linear detector. Rank 300 is below the experimentally censored shoulder.
 q=np.partition(a.ravel(),-300)[-300]
 d=dict(rank300=q,true_or_lower_peak=a.max(),peak_over_rank=a.max()/q)
 for name,b in [('q',q),('p',a.max())]:
  for level in [25,50,75]:
   mask=a>=b*level/100
   yy,xx=np.where(mask)
   d.update({f'A{name}{level}':mask.sum(),f'H{name}{level}':(1+np.ptp(yy))*px,f'W{name}{level}':(1+np.ptp(xx))*px,
   f'top{name}{level}':(80-yy.min())*px-off,f'base{name}{level}':(80-yy.max())*px-off})
 w=np.where(a>=.2*q,np.minimum(a,q),0)
 d['trim']=w.sum();d['trim_area']=w.sum()/q
 for k,v in moments(w).items():d[k+'trim']=v-(off if k=='z' else 0)
 return d
def record(k,t,im,a,off):
 m=frame_metrics(im,t,px)
 ret=dict(run=k,t=t,L=m.L,P=m.peak,B=m.background,z=m.zc_um-off,sx=m.sigma_x2_um2**.5,sz=m.sigma_z2_um2**.5,
  H27=m.thr_top_um-m.thr_bottom_um+px,W27=m.thr_radius_um*2,**{f'A{u}':int((im>=u).sum()) for u in [27,50,100,150,200,225,240,250,255]},**stats(a,off))
 return ret
def simple(k,t,a,G):
 im=cam.to_8bit(a,G);m=frame_metrics(im,t,px)
 return dict(variation=k,t=t,gain=G,signal=a.sum(),DN=a.sum()*G,peak=a.max()*G,L=m.L,A250=m.n_sat,A100=(im>=100).sum(),A200=(im>=200).sum(),**moments(a),**stats(a,0))
if __name__=='__main__':
 frames=[];var=[];paths=[];model={};gain={}
 E={}
 for t in times:
  im=np.array(Image.open(repo/f'data/exp/frames/high/t{t:04d}ns.png'),float)
  m=ex.loc[t];a=im-m.background
  d=record('exp',t,im,a,12*px)
  assert d['A250']==m.n_sat and abs(d['L']-m.L)<1 and d['rank300']+d['B']<250
  frames.append(d);E[t]=d
 for k in pr.LABEL:
  p=pr.resolve(k)
  if 'frames' not in p or 'metrics' not in p:continue
  paths.append(dict(run=k,**{f:str(v) for f,v in p.items() if isinstance(v,Path)}))
  ref=pr.table(p['metrics']).set_index('t_ns')
  imgs=load(k);b={t:blur(imgs[t]) for t in times};G=ex.loc[300].L/b[300].sum();model[k]=b;gain[k]=G
  for t in times:
   a=b[t];im=cam.to_8bit(a,G);d=record(k,t,im,a,0)
   assert d['A250']==ref.loc[t].n_sat and abs(d['L']-ref.loc[t].L)<2,(k,t,d,ref.loc[t])
   d.update(gain=G,raw=imgs[t].sum(),linear=a.sum(),dn_signal=G*a.sum(),dn_peak=G*a.max(),clip_pct=100*(1-np.minimum(G*a,255).sum()/(G*a.sum())),
    **{f'{l}lin':v for l,v in moments(a).items()})
   if E[t]['A250']>0:d['extra_per_flag_to_equal']=(d['dn_signal']-E[t]['L'])/E[t]['A250']
   d['A250_it15gain']=(cam.to_8bit(a,gain['it15'])>=250).sum()
   frames.append(d)
 df=pd.DataFrame(frames)
 for key in ['L','P','rank300','true_or_lower_peak','trim','raw','linear']:
  df[key+'_rel']=df[key]/df.groupby('run')[key].transform('last')
 df['gainfree_sum_rel']=df.linear_rel.fillna(df.L_rel)
 df.to_csv('frames.csv',index=False,float_format='%.10g',mode='x')
 csv(paths,'paths.csv')
 b=model['S4r'];G=gain['S4r'];imgs=load('S4r')
 for d in [0,250,500]:
  f={t:blur(imgs[t],d) for t in times}
  for t in times:var.append(simple('disk'+str(d),t,f[t],ex.loc[300].L/f[300].sum()))
 for t in times:
  a=b[t]
  for k,v in [('it15gain',gain['it15']),('half',G*.5),('250ref',ex.loc[250].L/b[250].sum()),('200ref',ex.loc[200].L/b[200].sum()),('310ref',ex.loc[310].L/blur(imgs[310]).sum())]:
   var.append(simple(k,t,a,v))
  # illustrative spatial redistribution of 10% into a broad halo, sigma=10px, same reference
  def halo(f):return .9*f+.1*gaussian_filter(f,10,mode='constant')
  var.append(simple('halo',t,halo(a),ex.loc[300].L/halo(b[300]).sum()))
  # camera overflow conserving all excess within the column, equal split across unsaturated pixels until full
  y=G*a;cap=np.minimum(y,255)
  for i in range(81):
   residual=y.sum(0)-cap.sum(0);mask=cap<255
   if residual.max()<1.e-5:break
   cap=np.minimum(255,cap+mask*(residual/np.maximum(1,mask.sum(0))))
  var.append(simple('column_spill',t,cap,1))
 csv(var,'camera_variations.csv')
 print(df.query("run=='S4r' or run=='exp'")[['run','t','L','P','A50','A100','A200','A250','dn_peak','gainfree_sum_rel','rank300_rel','trim_rel','Aq50','Hq50','Wq50','ztrim','sxtrim','sztrim']].round(2).to_string(index=False))
