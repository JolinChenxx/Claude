"""Dimensionless single-cell test. No simulation dependencies. End states in the common energy reference."""
import math
k=0.35
lam=0.8
# Durations are integer multiples of the coarse step. L and S are external heat rates.
phases=[(2,1.20,0.),(1,1.35,1.5),(3,0.40,0.),(2,0.08,0.)]
def packet(j):return j*(1.4+0.2*j*j)
def inverse(b):
    lo,hi=0.,1.
    for _ in range(54):
        mid=.5*(lo+hi)
        if packet(mid)<b:lo=mid
        else:hi=mid
    return .5*(lo+hi)
def step(H,p,h,L,S,lag):
    # H' + (1+h*lam)*p' = C. Invert the gas equation piecewise (surface temperature min(H',1)).
    C=H+p+h*(L+S)
    pH=(C-1)/(1+h*lam)
    def gas(B):
        hot=(p+h*(S+B+k))/(1+h*(lam+k))
        return hot if hot<=pH else (p+h*(S+B+k*C))/(1+h*(lam+k+k*(1+h*lam)))
    ceiling=pH if lag else min(1.,pH)
    if (lag and p>=1.) or gas(0.)>=ceiling:
        j=0.; tag='off'
    elif gas(packet(1.))<=ceiling:
        j=1.; tag='full'
    else:
        B=(ceiling-p)/h+lam*ceiling-S+k*(ceiling-1.)
        j=inverse(B); tag='pressure' if ceiling==1 else 'energy'
    pn=gas(packet(j)); Hn=C-(1+h*lam)*pn
    W=k*(pn-min(Hn,1.))
    assert abs(Hn-H-h*(L+W-packet(j)))<3e-14
    assert abs(pn-p-h*(S+packet(j)-W-lam*pn))<3e-14
    if not lag:
        g=min(Hn-1,1-pn)
        assert abs(j-min(1.,max(0.,j+g)))<2e-13
    return Hn,pn,j,W,tag
def run(n,lag=False):
    h=1./n; H,p=.4,.25; gas_mass=1.; target_mass=10.
    vent=heat=energy=wall=mass=0.; err=0.; switches=0; last=False; hist=[]
    active=dict.fromkeys(['off','full','pressure','energy'],0)
    for duration,L,S in phases:
        for _ in range(duration*n):
            H,p,j,W,tag=step(H,p,h,L,S,lag)
            active[tag]+=1
            gas_mass=(gas_mass+h*j)/(1+lam*h)
            vent+=lam*h*gas_mass; target_mass-=j*h
            mass+=j*h; wall+=h*W; heat+=h*(L+S); energy+=h*lam*p
            err=max(err,abs(H+p+energy-.65-heat),abs(target_mass+gas_mass+vent-11.))
            switches+=last!=(j>1e-10); last=j>1e-10
            hist.append((H,p,mass,wall))
    return hist,err,switches,active
if __name__=='__main__':
    N=16384; ref=run(N)[0]
    print('Reference step 1/16384; endpoint H,p,mass,wall',ref[-1])
    for lag in [False,True]:
        print('lagged' if lag else 'implicit','1/h H p mass wall max-state-and-integrals-error order max-ledger-error on-off-transitions counts(off,full,pressure,energy)')
        prev=None
        for n in (8,16,32,64,128,256,512,1024):
            hist,err,sw,active=run(n,lag)
            dif=max(abs(a-b) for i,v in enumerate(hist) for a,b in zip(v,ref[(i+1)*(N//n)-1]))
            print(n,*(round(v,8) for v in hist[-1]),'%.6g'%dif,round(math.log2(prev/dif),3) if prev else '-', '%.2g'%err,sw,*active.values())
            prev=dif
    # Persistent sliding: H always hot, p=1. The exact continuous flux has packet(j)=lam, W=0.
    print('sliding test, exact j',inverse(lam),'binary weak mean',lam/packet(1.))
    for n in [16,64,256,1024]:
        for lag in (False,True):
            H,p=2.,1.; M=J=0.
            for i in range(4*n):
                H,p,j,W,tag=step(H,p,1./n,lam,0.,lag)
                M+=j/(4*n); J+=packet(j)/(4*n)
            print(n,'lag' if lag else 'imp',round(M,8),round(J,8),round(p,8))
