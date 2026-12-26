import itertools
import math

def shell_projection(profile, sig, M, n):
    assert M % n == 0 and n % 25 == 0 and sig in (1, -1)
    first = (7 if sig == 1 else 3) * n // 25
    b = M // n
    count = (n - first) * b
    h = 1.25 / M
    start = first * 1.25 / n
    radius = start + (np.arange(count) + .5) * h
    assert profile.shape == (M, 4) and np.allclose(profile[:count, 0], radius, rtol=0, atol=4*np.finfo(float).eps)
    x = (np.arange(first, n) + .5) * 1.25 / n
    weights = (h * radius).reshape(-1, b)
    rho, u, pressure = profile[:count, 1:].T
    gamma_minus_one = 1.4 - 1
    conserved = np.column_stack((rho, rho*u, pressure/gamma_minus_one + rho*u*u/2))
    volumes = np.array([math.fsum(row) for row in weights])
    np.testing.assert_allclose(volumes, x * (1.25/n), rtol=4*np.finfo(float).eps, atol=0)
    integrals = (conserved * weights.reshape(-1, 1)).reshape(-1, b, 3)
    sums = np.array([[math.fsum(col) for col in block.T] for block in integrals])
    den, mom, energy = (sums / volumes[:, None]).T
    primitive = np.column_stack((den, mom/den, gamma_minus_one*(energy - mom*mom/(2*den))))
    return x, primitive, volumes

def projection_preflight(root):
    tests = []
    gm = 1.4 - 1
    def recover(state):
        rho, mom, energy = state.T
        return np.column_stack((rho, mom/rho, gm*(energy - mom*mom/(2*rho))))
    left = np.array([1.2, .3, 2.1])
    right = np.array([.9, -.2, 1.7])
    for sig in (1, -1):
        for n in (500, 1000):
            for M in (2000, 4000, 8000, 16000, 32000, 64000):
                first = (7 if sig == 1 else 3) * n // 25
                start = first * 1.25 / n
                h = 1.25 / M
                dr = 1.25 / n
                start_q = Fraction(5*first, 4*n)
                h_q = Fraction(5, 4*M)
                dr_q = Fraction(5, 4*n)
                face = start_q + 4*dr_q
                jumps = (start_q, face, face+dr_q/2, face+dr_q/2-h_q/3, face+dr_q/2+h_q/3)
                for jump_q in jumps:
                    def fractions(spacing, count):
                        index = int((jump_q-start_q)//spacing)
                        result = np.zeros(count)
                        result[:index] = 1
                        lo = start_q + index*spacing
                        hi = lo+spacing
                        result[index] = float((jump_q-lo)*(jump_q+lo)/((hi-lo)*(hi+lo)))
                        return result
                    fraction = fractions(h_q, M)
                    raw = recover(right + fraction[:,None]*(left-right))
                    profile = np.column_stack((start+(np.arange(M)+.5)*h, raw))
                    x, actual, measured_volume = shell_projection(profile, sig, M, n)
                    expected = right + fractions(dr_q,n-first)[:,None]*(left-right)
                    jump = float(jump_q)
                    delta = float(np.max(np.abs(actual-recover(expected))))
                    np.testing.assert_allclose(actual,recover(expected),rtol=0,atol=32*np.finfo(float).eps)
                    rho, u, pressure = actual.T
                    recovered = np.column_stack((rho,rho*u,pressure/gm+rho*u*u/2))
                    total = np.array([math.fsum(col) for col in (recovered*measured_volume[:,None]).T])
                    inside = float((jump_q-start_q)*(jump_q+start_q)/2)
                    whole = (1.25-start)*(1.25+start)/2
                    balance = total-(inside*left+(whole-inside)*right)
                    np.testing.assert_allclose(balance,0,rtol=0,atol=16*np.finfo(float).eps)
                    tests.append(dict(sign=sig,N=n,M=M,jump=jump,max_primitive_error=delta,conservation=balance.tolist()))
    (root/"projection_preflight.json").write_text(json.dumps(tests,indent=2))
    print(f"PASS {len(tests)} shell projection preflight cases",flush=True)

projection_preflight(root)
import itertools
p0=1/1.4
T=.5

def crossing(r,p,threshold):
    indices=np.flatnonzero((p[:-1]>=threshold)&(p[1:]<threshold))
    indices=[i for i in indices if .5 <= (r[i]+r[i+1])/2 <= 1.]
    assert indices,"missing outward crossing"
    i=indices[-1]
    return float(np.interp(threshold,p[i:i+2][::-1],r[i:i+2][::-1]))

def loadlevel(d,sig,N,raw):
    profile=np.fromfile(raw/"profile.bin",dtype="<f8").reshape(N,4)
    r,den,u,p=profile.T
    metadata=dict(item.split("=") for item in (raw/"stdout.log").read_text().splitlines()[-1].split())
    report={key:float(v) for key,v in metadata.items()}
    report["profile_sha256"]=hashlib.sha256((raw/"profile.bin").read_bytes()).hexdigest()
    report["history_sha256"]=hashlib.sha256((raw/"history.csv").read_bytes()).hexdigest()
    if sig==1:
        original=json.loads((raw/"reference.json").read_text())
        for key in ("profile_sha256", "history_sha256"):
            assert report[key] == original[key], (raw,key)
        mid=(r[:-1]+r[1:])/2
        allowed=np.flatnonzero((mid>=.5)&(mid<=1))
        dp=p[:-1]-p[1:]
        i=allowed[np.flatnonzero(dp[allowed]==max(dp[allowed]))[-1]]
        plateau=float(np.interp(mid[i]-.01,r,p))
        assert plateau>p0
        threshold=(plateau+p0)/2
        end=crossing(r,p,threshold)
        report["threshold"]=threshold
        report["speed"]=(end-.25)/T
    else:
        end=.63
    report["window_end"]=end
    report["grids"]={}
    for n in (500,1000):
        start=.25+sig*.2*T
        x,sample,volumes=shell_projection(profile,sig,N,n)
        window=np.flatnonzero((x>start+.25*(end-start))&(x<start+.75*(end-start)))
        means=sample[window].mean(axis=0)
        norm=[abs(means[0]-1.),.2,abs(means[2]-p0)]
        assert min(norm)>0
        np.savez(d/f"projection_{n}.npz",r=x,primitive=sample,window=window,volume=volumes)
        report["grids"][str(n)]={"window_indices":window.tolist(),"means":means.tolist(),"scale":norm}
    return report

report={}
for sig in (1,-1):
    previous=None
    consecutive=0
    levels=[]
    for N in (2000,4000,8000,16000,32000,64000):
        d=root/f"ref_{sig}_{N}"
        d.mkdir()
        raw=original_root/d.name if sig==1 else d
        if sig==-1:
            run([str(refbin),str(N),str(sig)],d,d/"stdout.log",1)
        level=loadlevel(d,sig,N,raw)
        if previous is not None:
            prior,prevd=previous
            checks=[]
            level["differences"]={}
            for n in (500,1000):
                a=np.load(prevd/f"projection_{n}.npz")
                b=np.load(d/f"projection_{n}.npz")
                dif=np.average(np.abs(a["primitive"]-b["primitive"]),axis=0,weights=b["volume"])
                window_same=np.array_equal(a["window"],b["window"])
                grid=level["grids"][str(n)]
                delta=np.abs(np.array(grid["means"])-prior["grids"][str(n)]["means"])/grid["scale"]
                checks.append(bool(np.all(dif<=1e-5*np.array([1.,1.,p0])) and window_same and np.all(delta<=1e-3)))
                level["differences"][str(n)]={"sample_L1":dif.tolist(),"window_relative":delta.tolist(),"same_window":window_same}
            for q in ("I","W","speed") if sig==1 else ("I","W"):
                err=abs(level[q]-prior[q])/abs(level[q])
                level["differences"][q]=err
                checks.append(err<=1e-3)
            consecutive=consecutive+1 if all(checks) else 0
        level["M"]=N
        level["consecutive"]=consecutive
        (d/"reference.json").write_text(json.dumps(level,indent=2))
        levels.append(level)
        report[str(sig)]={"levels":levels,"certified":N if N>=8000 and consecutive>=2 else None}
        (root/"references.json").write_text(json.dumps(report,indent=2))
        print(f"reference sign={sig} M={N} consecutive={consecutive} {level.get('differences','initial')}",flush=True)
        if consecutive>=2 and N>=8000:
            break
        previous=(level,d)
    if report[str(sig)]["certified"] is None:
        raise SystemExit(f"reference inconclusive for sign {sig} at M=64000")
print("PASS certified both annulus references; hydro release awaits collector and ledger instrumentation",flush=True)
