from common import *
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams.update({'font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#b1bdc5','axes.titleweight':'bold','axes.titlelocation':'left','text.color':'#1d3444','axes.labelcolor':'#415366','xtick.color':'#415366','ytick.color':'#415366','axes.titlepad':10,'legend.frameon':False})
f=pd.read_csv('frames.csv');co=pd.read_csv('components.csv');sa=co[co['mode']=='sa'];th=co[co['mode']=='thin'];ca=pd.read_csv('common_levels.csv')
C={'exp':'#253653','S4r':'#ce4824','C1':'#8662b7','it15':'#008979','S5r':'#b79133'}
fig,ax=plt.subplots(2,2,figsize=(10,6.9));fig.subplots_adjust(hspace=.46,wspace=.22,left=.073,right=.98,bottom=.115,top=.84)
fig.text(.073,.95,'Early light and the size of the bright region',weight='bold',size=17)
fig.legend(handles=[Line2D([],[],color=C[k],lw=2,marker='o',ms=4,label='Experiment' if k=='exp' else k) for k in ['exp','S4r','C1','it15','S5r']],loc='upper left',bbox_to_anchor=(.062,.94),ncol=5)
for a,(data,col,title) in zip(ax.flat,[(f,'A250','Pixels at or above 250'),(f,'rank300_rel','300th-brightest pixel / its 300 ns value'),(ca,'caprel','Capped signal / its 300 ns value'),(f,'Aq50','Area above half the frame shoulder (pixels)')]):
 a.set_title(title,fontsize=11);a.set_xlim(-4,304);a.set_xticks(np.arange(0,301,50));a.grid(axis='y',color='#e3e9ee');a.set_axisbelow(True)
 for k in ['S5r','C1','it15','S4r','exp']:
  y=data[data.run==k];a.plot(y.t,y[col],color=C[k],lw=2 if k in ['exp','S4r'] else 1.2,marker='o',ms=4 if k in ['exp','S4r'] else 2.8)
 if col!='Aq50':a.set_ylim(bottom=0)
 if a in ax[1]:a.set_xlabel('Frame label (ns)')
fig.text(.073,.025,'Shoulder = background-subtracted rank 300. The cap is 1.8 times the 300 ns shoulder. Only the first panel uses 8-bit model frames.',fontsize=9)
fig.savefig('observables.png',dpi=185);plt.close(fig)
fig,ax=plt.subplots(2,2,figsize=(10,7.3));fig.subplots_adjust(hspace=.52,wspace=.23,left=.074,right=.98,bottom=.12,top=.83)
fig.text(.074,.95,'Where the detected S4r light comes from',weight='bold',size=17)
colors=['#007973','#518ad0','#344970','#e2a333','#acb8c4'];labs=['Cu I','Cu II','Cu III','Continuum','Air lines']
x=np.arange(len(sa))
for a,y,title in [(ax[0,0],sa,'Self-absorbed'),(ax[0,1],th,'Optically thin')]:
 bot=np.zeros(len(sa))
 for k,c,lab in zip(['Cu0','Cu1','Cu2','cont','air'],colors,labs):
  val=y[k].values*y.signal.values/1e6;a.bar(x,val,bottom=bot,color=c,label=lab);bot+=val
 a.set_title(title+'  ·  summed radiance × 10⁻⁶',fontsize=11);a.set_ylim(0,260)
fig.legend(*ax[0,0].get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.065,.935),ncol=5)
for a,k,title,scale in [(ax[1,0],'T','Emitter temperature (kK)',.001),(ax[1,1],'z','Emitter height above face (µm)',1)]:
 a.set_title(title,fontsize=11);a.vlines(x,sa[k+'10']*scale,sa[k+'90']*scale,color='#90b9be',lw=5);a.scatter(x,sa[k+'50']*scale,color='#064a60',s=34,zorder=3);a.set_ylim(bottom=0);a.set_xlabel('Frame label (ns)')
for a in ax.flat:
 a.set_xticks(x,sa.t.to_numpy(),fontsize=9);a.grid(axis='y',color='#e3e9ee');a.set_axisbelow(True)
fig.text(.074,.025,'Each bar represents one 10 ns gate. Lower panels show the median and 10th–90th percentiles weighted by light reaching the detector.',fontsize=9)
fig.savefig('emission.png',dpi=185);plt.close(fig)
fig,ax=plt.subplots(2,5,figsize=(11,5.15));fig.subplots_adjust(left=.086,right=.98,top=.81,bottom=.165,wspace=.10,hspace=.15)
fig.text(.083,.932,'Core shape after removing each frame’s intensity scale',weight='bold',size=16)
fig.text(.083,.87,'White contour at half the 300th-brightest pixel. Colour saturates at that pixel’s value. The dashed line marks the assumed face.',size=9.5)
A=load('S4r')
for j,t in enumerate([30,80,150,200,300]):
 for i in [0,1]:
  a=ax[i,j];im=blur(A[t]) if i else np.array(Image.open(repo/f'data/exp/frames/high/t{t:04d}ns.png'),float)-ex.loc[t].background
  q=np.sort(im.ravel())[-300];v=im/q
  x=(np.arange(84)-41.5)*px;z=((80 if i else 68)-np.arange(81))*px
  a.pcolormesh(x,z,v,cmap='magma',vmin=0,vmax=1,shading='nearest',rasterized=True);a.set_facecolor('#080514')
  a.contour(x,z,v,levels=[.5],colors='white',linewidths=1.05);a.axhline(0,c='#96dfdc',ls='--',lw=.9)
  a.set_aspect('equal');a.set_ylim(-60,660);a.set_xlim(-370,370);a.set_yticks([0,200,400,600]);a.set_xticks([-300,0,300])
  if not i:a.set_title(f'{t} ns',loc='center',pad=6);a.set_xticklabels([])
  if j:a.set_yticklabels([])
  else:a.set_ylabel(('Experiment' if not i else 'S4r')+' (µm)')
fig.text(.083,.06,'Horizontal distance from image centre (µm). Experimental face row 68 is uncertain. The simulated image ends at the face.',fontsize=9)
fig.savefig('shape.png',dpi=180);plt.close(fig)
html='<!DOCTYPE html><html><head><style>body{margin:0}img{display:block;width:100%;height:auto;margin:0 0 8px;border-radius:var(--radius)}</style></head><body>'+''.join(f'<img src="{(out/(s+".png")).as_posix()}" alt="{s}">' for s in ['observables','shape','emission'])+'</body></html>'
Path('figures.html').write_text(html,encoding='utf8')
