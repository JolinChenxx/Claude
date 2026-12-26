from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import shutil,sys
import numpy as np

root=Path(r"\\wsl.localhost\Ubuntu-24.04\home\linuxuser\runs\T095")
step=.125
z=-16+(np.arange(1168)+.5)*step
r=(np.arange(1040)+.5)*step
for run in ("X_L13_mC","F_L13_mC"):
    src=root/run
    out=Path("results/T123/vof")/run
    out.mkdir(parents=True,exist_ok=True)
    stamps=sorted(int(p.stem.split("_")[-1]) for p in src.glob("fields_near_*.bin")
                  if (src/p.name.replace("_near_","_far_")).exists())
    targets=[240] if sys.argv[1]=="240" else ([180,360,530] if run.startswith("X") else [180,360,stamps[-1]])
    for target in dict.fromkeys(targets):
        actual=min(stamps,key=lambda t:(abs(t-target),t))
        dest=out/f"field_{target:04d}.npz"
        a=np.empty((5,len(z),len(r)),dtype="<f4")
        srcmap=np.full((len(z),len(r)), -1, dtype=np.int8)
        info=[]
        for rank,grid in enumerate(("near","far")):
            p=src/f"fields_{grid}_{actual:04d}.bin"
            raw=p.read_bytes()
            nx,ny,z0,r0,h=unpack_from("<5d",raw)
            assert len(raw)==40+5*int(nx*ny)*4
            values=np.frombuffer(raw,dtype="<f4",offset=40).reshape(5,int(ny),int(nx))
            iz=np.floor((z-z0)/h).astype(int)
            ir=np.floor((r-r0)/h).astype(int)
            mask=(iz[:,None]>=0)&(iz[:,None]<nx)&(ir[None,:]>=0)&(ir[None,:]<ny)&(srcmap<0)
            row,col=np.where(mask)
            a[:,row,col]=values[:,ir[col],iz[row]]
            srcmap[mask]=rank
            info.append((p.name,sha256(raw).hexdigest()))
        assert np.all(srcmap>=0) and np.isfinite(a).all()
        np.savez_compressed(dest,z_um=z,r_um=r,target_t_solver_ns=float(target),
            t_solver_ns=float(actual),t_exp_ns=float(actual-28),source_file=info[0][0],source_sha256=info[0][1],
            sample_spacing_um=step,native_spacing_um=.125,array_axes="z,r",
            resampling=f"nearest native cell; far source {info[1][0]} SHA-256 {info[1][1]}; no temporal interpolation",
            velocity_m_s_per_code_unit=100.,pressure_pa_per_code_unit=8e7,src=srcmap,
            **dict(zip(("f","u.x","u.y","p","solid"),a)))
        for time in {target,actual}:
            f=f"facets_{time:04d}.dat"
            if (src/f).is_file() and not Path("results/T114/trigger-c/vof",run,f).exists():
                shutil.copy2(src/f,out/f)
        print(run,target,actual,dest.stat().st_size,flush=True)
