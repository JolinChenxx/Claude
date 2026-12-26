import os,sys
from pathlib import Path
out=Path(__file__).resolve().parent
os.chdir(out)
for k in ['TEMP','TMP']:os.environ[k]=str(out)
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
os.environ['MPLCONFIGDIR']=str(out/'mpl')
sys.dont_write_bytecode=True
repo=Path(r'D:\Codex\2026-11-11\wo\outputs\Claude')
raw=Path(r'D:\sim_runs\SYNC_1223')
tabdir=Path(r'D:\sim_runs\tables\v1d_kz')
run=raw/'S4r_retry2_TDM51/run'
sys.path[:0]=[str(repo/'src'),str(repo/'scripts')]
import numpy as np,pandas as pd
import paper_runs as pr
from lipsim.image import camera as cam
from lipsim.pipeline.metrics import frame_metrics
from scipy.signal import fftconvolve
px=10.72
times=[0,20,30,50,60,70,80,150,160,180,200,250,260,300]
ex=pr.exp_metrics()
def blur(a,d=500):
 if d==0:return a.copy()
 r=.436*d/px;n=int(np.ceil(r));y,x=np.mgrid[-n:n+1,-n:n+1];k=(x*x+y*y<=r*r).astype(float)
 return np.maximum(0,fftconvolve(a,k/k.sum(),mode='same'))
def load(k):
 a=np.load(pr.resolve(k)['frames'])
 return {int(t):b for t,b in zip(a['t_ns'],a['radiance'])}
def csv(rows,path):
 pd.DataFrame(rows).to_csv(path,index=False,float_format='%.10g',mode='x')
def moments(a):
 y,x=np.indices(a.shape);z=(80-y)*px;x=x*px
 w=a/a.sum();zc=(w*z).sum();xc=(w*x).sum()
 return dict(z=zc,sx=np.sqrt((w*(x-xc)**2).sum()),sz=np.sqrt((w*(z-zc)**2).sum()))
