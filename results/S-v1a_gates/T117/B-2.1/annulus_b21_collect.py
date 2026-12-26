p0=1./1.4
fails=[]
summary={}
def check(ok,label):
    if not ok: fails.append(label)

def whole(name,N,sig,m):
    folder=root/f"{name}_frozen"
    companion=root/f"{name}_ledger"
    for f in ("dbl.out","wall_epochs.log"):
        check((folder/f).read_bytes()==(companion/f).read_bytes(),f"{name} {f} companion identity")
    io=(folder/"dbl.out").read_text().splitlines()
    row=io[-1].split()
    for file in folder.glob("data.*.dbl"):
        check(file.read_bytes()==(companion/file.name).read_bytes(),f"{name} {file.name} identity")
    check(float(row[1])==.5,f"{name} reached T")
    f=np.fromfile(folder/f"data.{int(row[0]):04d}.dbl","<f8").reshape(len(row[6:]),32,N)
    ep=np.loadtxt(folder/"wall_epochs.log")
    pre=json.loads((source/name/"preflight.json").read_text())
    K=pre["K"]
    previous=0
    volumes=[]
    frames=[]
    switches=[]
    for step,t,k,*rest,phase in ep:
        k=int(k)
        if phase==1:
            previous=k
            if not frames or frames[-1]!=k:
                frames.append(k)
            if rest[0]:
                check(rest[0]==32,f"{name} non-ring change at {step}")
                switches.append(k)
        volumes.append(pre["gas_volumes"][previous])
    check(frames==list(range(K+1)),f"{name} phase-1 frame order")
    check(switches==[k for k in pre["switches"] if k<=K],f"{name} switch order")
    check(ep[-1,-1]==2 and ep[-1,2]==K and ep[-1,1]==.5,f"{name} terminal phase")
    nsolid=pre["counts"][K]
    r=(np.arange(N)+.5)*1.25/N
    gas=f[:,:,nsolid:]
    check(np.isfinite(gas).all() and np.min(gas[0])>0 and np.min(gas[4])>0,f"{name} positive finite gas")
    check(np.max(np.abs(gas[5]-.25))<=1e-11,f"{name} Cu")
    check(np.max(np.abs(ep[:,16]-volumes))<=1e-12*max(volumes),f"{name} staircase volume")
    radial=.25+sig*.2*ep[:,1]
    geom=float(np.max(np.abs(ep[:,16]-ep[0,16]+ep[:,8]-ep[0,8])/(.04*radial)))
    check(geom<=1.25/N,f"{name} geometry {geom}")
    check(not np.any(ep[:,[7,11,12,13,17,18]]),f"{name} floor, creation, failed route, conversion or fallback")
    remap=float(np.max(ep[:,14]))
    check(remap<=1e-12,f"{name} remap {remap}")
    check(ep[-1,9]==(32*(2*N//25) if sig==1 else 0) and ep[-1,10]==(32*(2*N//25) if sig==-1 else 0),f"{name} switch totals")
    L=np.loadtxt(companion/"annulus_ledger.csv",delimiter=",")
    check(len(L)==int(row[3])+1 and np.array_equal(L[:,0],np.arange(len(L))) and L[-1,1]==.5,
          f"{name} one ledger per step")
    check(np.max(np.abs(np.diff(L[:,1])-L[1:,2]))<=4*np.finfo(float).eps,f"{name} ledger clock")
    Q=L[:,4:9]
    B=L[:,9:14]+L[:,14:19]+L[:,19:24]
    B[:,2]+=L[:,24]+L[:,25]; B[:,3]+=L[:,26]; B[:,4]+=L[:,27]
    def norm(a,b,transfer):
        absres=np.abs(b-a-transfer)
        return absres/(np.abs(a)+np.abs(b)+np.abs(transfer)+1e-30),absres
    ss,sa=norm(Q[:-1],Q[1:],np.diff(B,axis=0))
    cs,ca=norm(Q[0],Q[-1],B[-1]-B[0])
    check(np.max(ss)<=1e-10,f"{name} step ledger {np.max(ss)}")
    check(np.max(cs)<=1e-9,f"{name} cumulative ledger {np.max(cs)}")
    check(np.max(L[:,3])<=1e-10,f"{name} far boundary isolation")
    return r[nsolid:],gas,ep,{"axial_max_range":np.ptp(gas[[0,1,4]],axis=1).max(axis=1).tolist(),
        "geometry_length":geom,"remap":remap,"step_norm":ss.max(axis=0).tolist(),
        "step_abs":sa.max(axis=0).tolist(),"cumulative_norm":cs.tolist(),"cumulative_abs":ca.tolist(),
        "far_max":float(L[:,3].max()),"boundary_integrals":(L[-1,9:24]-L[0,9:24]).tolist()}

def diagnostic(name,x,gas,ep,sig,N,M):
    d=projection_root/f"ref_{sig}_{M}"
    ref=json.loads((d/"reference.json").read_text())
    projected=np.load(d/f"projection_{N}.npz")
    assert np.allclose(x,projected["r"],rtol=0,atol=1e-15)
    f=gas[[0,1,4]]
    p=projected["primitive"]
    l1=np.average(np.abs(f-p.T[:,None,:]).mean(axis=1),axis=1,weights=projected["volume"])
    window=projected["window"]
    expected=p[window].mean(axis=0)
    mean=f.mean(axis=1)[:,window].mean(axis=1)
    errs=np.abs(mean-expected)/ref["grids"][str(N)]["scale"]
    verdict=(errs<=np.array([.08,.05,.06] if N==500 else [.05,.03,.04])).tolist()
    I,W=ep[-1,[4,6]]-ep[0,[4,6]]
    integ=[abs(I-ref["I"])/abs(ref["I"]),abs(W-ref["W"])/abs(ref["W"])]
    verdict.extend(bool(v<=(.05 if N==500 else .03)) for v in integ)
    speed=None
    if sig>0:
        press=f[2].mean(axis=0); threshold=ref["threshold"]
        hits=np.flatnonzero((press[:-1]>=threshold)&(press[1:]<threshold))
        hits=[i for i in hits if .5<=(x[i]+x[i+1])/2<=1.]
        if hits:
            i=hits[-1]
            speed=(float(np.interp(threshold,press[i:i+2][::-1],x[i:i+2][::-1]))-.25)/.5
            verdict.append(abs(speed-ref["speed"])/abs(ref["speed"])<=(.03 if N==500 else .02))
        else:
            verdict.append(False)
    return {"l1":l1.tolist(),"window_relative":errs.tolist(),"impulse_work_relative":integ,
            "shock_speed":speed,"decisions":verdict}

for sig,N,m in itertools.product((1,-1),(500,1000),(4,2)):
    name=f"case_{sig}_{N}_{m}"
    x,gas,ep,summary[name]=whole(name,N,sig,m)
    M=cert[str(sig)]["certified"]
    a=diagnostic(name,x,gas,ep,sig,N,M)
    b=diagnostic(name,x,gas,ep,sig,N,M//2)
    summary[name].update(finest=a,previous=b)
    check(all(a["decisions"]),f"{name} finest scalar gates {a}")
    check(a["decisions"]==b["decisions"],f"{name} scalar reference sensitivity")
summary["ratios"]={}
for sig,m in itertools.product((1,-1),(4,2)):
    a=summary[f"case_{sig}_500_{m}"]; b=summary[f"case_{sig}_1000_{m}"]
    key=f"{sig}_{m}"
    summary["ratios"][key]={}
    decision={}
    for level in ("finest","previous"):
        coarse=np.array(a[level]["l1"]); fine=np.array(b[level]["l1"])
        ok=fine<=.85*coarse
        decision[level]=ok.tolist()
        summary["ratios"][key][level]={"coarse":coarse.tolist(),"fine":fine.tolist(),"pass":ok.tolist()}
        if level=="finest":
            for q,passed in zip(("rho","vr","p"),ok):
                check(passed,f"{key} {q} fine L1 exceeds 0.85 coarse")
    check(decision["finest"]==decision["previous"],f"{key} L1 reference sensitivity")
summary["failures"]=fails
(root/"comparison.json").write_text(json.dumps(summary,indent=2))
for fail in fails: print("FAIL",fail,flush=True)
raise SystemExit(bool(fails))

