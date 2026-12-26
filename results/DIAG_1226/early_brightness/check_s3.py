from frames import *
# Independent check of the corrected radiances without the quarantined metric CSV.
p=raw/'S3_TDM51/gates_28ns'
a=load('S3')
G=ex.loc[300].L/blur(a[300]).sum()
rows=[]
for t in times:
 with np.load(p/f'frame_b_sa_{t}.npz') as v:assert np.array_equal(v['radiance'][0],a[t])
 b=blur(a[t]);d=record('S3',t,cam.to_8bit(b,G),b,0)
 d.update(gain=G,raw=a[t].sum(),linear=b.sum(),dn_signal=G*b.sum(),dn_peak=G*b.max(),clip_pct=100*(1-np.minimum(G*b,255).sum()/(G*b.sum())),**{f'{l}lin':v for l,v in moments(b).items()})
 rows.append(d)
df=pd.DataFrame(rows)
for k in ['L','P','rank300','true_or_lower_peak','trim','raw','linear']:df[k+'_rel']=df[k]/df[k].iloc[-1]
df['gainfree_sum_rel']=df.linear_rel
df.to_csv('S3_corrected.csv',index=False,mode='x',float_format='%.10g')
print(df[df.t.isin([30,80,200])][['t','A250','rank300_rel','linear_rel']])