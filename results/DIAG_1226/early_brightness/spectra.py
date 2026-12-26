from common import *
import ctypes as ct,time
from scipy.special import voigt_profile
from lipsim.image import forward as F
from lipsim.image.run import T_from_p
from lipsim.io import pluto
from lipsim.eos import mixture as mx
from lipsim.optics import props
from lipsim import params as P
props.set_line_source('nist+kurucz')
tab=F.Tables(tabdir,trace_linear=True)
g=pluto.read_grid(run/'grid.out')
idx=pluto.read_index(run/'dbl.out')
lib=ct.CDLL(str(out/'rays.dll')); fn=lib.transport
fn.argtypes=[ct.c_int]*3+[np.ctypeslib.ndpointer(dtype='float64',flags='C_CONTIGUOUS')]*7
fn.restype=None
def trans(k,B,dw,ds,eff):
 nx,nr=ds.shape;cell=np.zeros(nr);I=np.zeros(nx)
 fn(nx,nr,len(dw),ds,np.ascontiguousarray(k),np.ascontiguousarray(B),dw,cell,I,eff)
 return cell,I
e=P.get('e'); K=F.K_B;H=F.H;C=F.C
bands=P.get('filter_scenarios_nm')
x=(np.arange(42)+.5)*px*1e-6
nr=np.searchsorted(g.x1_edges,700.000001)-1
ds=F.chord_matrix(g.x1_edges[:nr+1]*1e-6,x)
ze=g.x2_edges
overlap=np.maximum(0,np.minimum((np.arange(81)+1)[:,None]*px,ze[None,1:])-np.maximum(np.arange(81)[:,None]*px,ze[None,:-1]))/px
eta=np.ascontiguousarray(overlap.T@blur(np.ones((81,84)))[::-1,42:])
def pixels(img):
 a=(overlap@img)[::-1];return np.hstack([a[:,::-1],a])
def calc(n,mode):
 start=time.time()
 snap=pluto.read_snapshot(run,n,g)
 rho=snap.vars['rho'][:,:nr];Y=snap.vars['tr1'][:,:nr].clip(0,1)
 T=T_from_p(tabdir,rho,snap.vars['prs'][:,:nr]*1.e6,Y)
 if mode=='T90':T*=.90
 band=mode if mode in bands else 'b'
 lc,half=bands[band];lo=(lc-half)*1e-9;hi=(lc+half)*1e-9;wl=lc*1e-9
 props.set_line_source('nist' if mode=='nist' else 'nist+kurucz')
 b=F.band_lines(lc-half,lc+half)
 def field(name):return tab(name,rho,T,Y)
 ne=field('ne');dc=field('dchi_eV');nk={k:field('nion_z'+str(k)) for k in tab.ion_charges()}
 kc=sum(props._K(C/wl,T,k)*ne*v for k,v in nk.items())*np.expm1(H*C/(wl*K*T))
 if mode=='ne50':kc*=.25
 Bc=F.planck_lambda(wl,T)
 keys=sorted(set(zip(b.el,b.z.tolist())))
 nq=np.array([field('nQ_'+el+str(z)) for el,z in keys])
 ids=np.array([keys.index(v) for v in zip(b.el,b.z.tolist())])
 chi=np.array([mx.species(el).chi_eV[z] for el,z in keys])[ids]
 fact=(H*C/b.wl*b.A*b.gu/(4*np.pi))[:,None]
 # effective response after finite detector and disk; tallies in summed pixel radiance
 sa=np.zeros_like(T);thin=np.zeros_like(T);im=np.zeros((len(T),42));it=im.copy()
 J=np.zeros(len(b.wl)+1);U=J.copy();perline=np.zeros((len(b.wl)+1,len(T)))
 layers=np.zeros((len(keys)+1,len(T),42))
 alpha=2. if mode=='opacity2' else 1.
 for iz in np.where((T.max(1)>1800)&(eta.sum(1)>0))[0]:
  sl=slice(None);t=T[iz];ef=eta[iz]
  alive=b.Eu[:,None]<(chi[:,None]-(b.z[:,None]+1)*dc[iz])
  j=fact*nq[ids,iz]*np.exp(-b.Eu[:,None]*e/(K*t))*alive
  kc0=kc[iz]; jc=kc0*Bc[iz]*(hi-lo)
  wt=2*ef@ds
  thin[iz]=wt*(jc+j.sum(0))
  it[iz]=2*ds@(jc+j.sum(0))
  U[-1]+=wt@jc;U[:-1]+=j@wt
  # additional extinction holds emission fixed, source B / alpha
  cc,ic=trans(alpha*kc0[:,None],Bc[iz]/alpha,np.array([hi-lo]),ds,ef)
  im[iz]=ic;sa[iz]=cc;J[-1]+=cc.sum();layers[-1,iz]=ic
  tot=j@(2*ds.sum(0));total=tot.sum()
  if total<=0:continue
  for i in np.flatnonzero(tot>=F.RT_MIN*total):
   l=b.wl[i];sig=l*np.sqrt(K*t/(b.mass[i]*C*C))
   gam=.5*F.stark_fwhm_m(l,ne[iz],b.el[i],int(b.z[i])) if mode!='doppler' else np.zeros_like(t)
   if mode=='ne50':gam*=.5
   ki=l**4/(8*np.pi*C)*b.A[i]*b.gu[i]*nq[ids[i],iz]*np.exp(-b.El[i]*e/(K*t))*(-np.expm1(-H*C/(l*K*t)))*alive[i]
   if ki.max()<=0:continue
   hw=F.voigt_hwhm(sig,gam);rel=(j[i]>=F.REL_CUT*j[i].max())|(ki>=F.REL_CUT*ki.max())
   act=((kc0+ki/(2*hw))*7e-4>1.e-12)|(j[i]>1e-15*j[i].max())
   if not act.any():continue
   end=np.flatnonzero(act)[-1]+1;m=np.searchsorted(x,g.x1_edges[end]*1e-6)
   if not m:continue
   sl=slice(0,end);d=np.ascontiguousarray(ds[:m,sl]);eff=ef[:m]
   lg=F.line_grid(l,lo,hi,hw[rel].min()); dw=np.diff(lg);dw=(np.r_[dw,0]+np.r_[0,dw])*.5
   B=F.planck_lambda(l,t[sl])/alpha
   kc1=kc0[sl,None];kl=ki[sl,None]*voigt_profile(lg[None]-l,sig[sl,None],gam[sl,None])
   # remove numerical zero wings efficiently, conserving continuum subtraction
   keep=(kl.max(0)>1.e-17)
   if not keep.any():continue
   q,p=trans(alpha*(kc1+kl[:,keep]),B,dw[keep],d,eff)
   q0,p0=trans(alpha*kc1,B,np.array([dw[keep].sum()]),d,eff)
   sa[iz,sl]+=q-q0; im[iz,:m]+=p-p0; J[i]+=(q-q0).sum();layers[ids[i],iz,:m]+=p-p0
 assert np.isclose(im.ravel()@eta.ravel(),sa.sum(),rtol=1.e-8)
 assert np.isclose(it.ravel()@eta.ravel(),thin.sum(),rtol=1.e-8)
 assert np.isclose(J.sum(),sa.sum(),rtol=1.e-8)
 a=pixels(im);h=pixels(it)
 assert np.isclose(blur(a).sum(),sa.sum()*2)
 np.savez_compressed(f'{mode}_{n}.npz',ns=snap.t,T=T,ne=ne,Y=Y,sa=sa*2,thin=thin*2,im=a,it=h,
  name=[el+str(z) for el,z in keys]+['cont'],groups=np.r_[ids,len(keys)],wl=np.r_[b.wl*1e9,0],J=J*2,U=U*2,
  layers=np.array([pixels(y) for y in layers]),native=im,z=g.x2,r=g.x1[:nr],eta=eta,qlas=snap.vars['qlas'][:,:nr])
 print(mode,n,snap.t,round(time.time()-start,2),round(sa.sum()/thin.sum(),4),flush=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:
  mode,nums=arg.split(':')
  for n in map(int,nums.split(',')):
   if not Path(f'{mode}_{n}.npz').exists():calc(n,mode)
