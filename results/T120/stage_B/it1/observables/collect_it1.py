"""Extract only complete T120 dumps and report registered low-series evidence."""
import argparse
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import numpy as np

repo=Path(r"D:/Codex/2026-11-11/wo/outputs/Claude")
sys.path.insert(0,str(repo/"src"))
from lipsim.io import pluto
from lipsim.image import camera
from PIL import Image
import pandas as pd

run=Path("D:/sim_runs/T120/low_pe2_thin_G0wr_v1x9/it1_a050")
root=Path("D:/sim_runs/T120/analysis_it1_a050")
root.mkdir(exist_ok=True)
tables=Path("D:/sim_runs/tables/v1d_kz")
env=dict(os.environ,PYTHONPATH=str(repo/"src"))
python=[sys.executable,"-B","-u"]
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
sampler=Path("D:/sim_tools/T109/queue.py").read_text()
exec(sampler[sampler.index("def host_busy():"):sampler.index("def reap():")])

def snapshot():
    grid=pluto.read_grid(run/"grid.out")
    lines=(run/"dbl.out").read_text().splitlines()
    valid=[]
    for line in lines:
        row=line.split()
        if len(row)<7 or row[4]!="single_file":
            break
        number=int(row[0])
        path=run/f"data.{number:04d}.dbl"
        if not path.exists() or path.stat().st_size!=8*len(grid.x1)*len(grid.x2)*len(row[6:]):
            break
        valid.append((number,float(row[1]),line,path))
    if not valid or [row[0] for row in valid]!=list(range(len(valid))):
        raise ValueError("no contiguous complete DBL prefix")
    return valid


def stage(valid, directory):
    directory.mkdir()
    shutil.copyfile(run/"grid.out",directory/"grid.out")
    shutil.copytree(run/"lip_tables",directory/"lip_tables")
    (directory/"dbl.out").write_text("\n".join(row[2] for row in valid)+"\n")
    for _,_,_,path in valid:
        os.link(path,directory/path.name)


def command(args):
    print("RUN",args,flush=True)
    subprocess.run(python+args,cwd=repo,env=env,check=True)


def shock(snapshot_dir, output):
    track=output/"shock_track.csv"
    command([str(repo/"scripts/shock_track.py"),str(snapshot_dir),"--out",str(track)])
    samples=pd.read_csv(track)
    exp=pd.read_csv(repo/"data/exp/curves/fig3d_shock.csv",comment="#").query('fluence == "low"').sort_values("t_ns")
    assert len(exp)==22
    observed=samples[np.isfinite(samples.R_axis_um)]
    query=exp.t_ns.to_numpy()+28
    compare=np.interp(query,observed.t_ns,observed.R_axis_um,left=np.nan,right=np.nan) if len(observed) else np.full(len(query),np.nan)
    exp=exp.rename(columns={"R_um":"R_exp_um","t_ns":"t_exp_ns"}).drop(columns="fluence")
    exp["t_solver_ns"]=query
    exp["R_model_um"]=compare
    good=np.isfinite(compare)&(compare>0)&(exp.R_exp_um>0)
    exp["supported"]=good
    exp.to_csv(output/"shock_pairs_low.csv",index=False)
    summary=dict(last_solver_ns=float(samples.t_ns.iloc[-1]),supported=int(good.sum()),
        target_points=22,log_rmse=float(np.sqrt(np.mean(np.log(compare[good]/exp.R_exp_um[good])**2))) if good.any() else None,
        missing_native_front_rows=int(samples.R_axis_um.isna().sum()))
    budget=run/"budget.csv"
    if budget.exists():
        b=pd.read_csv(budget)
        b=b[b.t_ns<=summary["last_solver_ns"]]
        crossing=b[b.E_gas_abs>=1e-6]
        summary["first_sample_at_1uJ_ns"]=float(crossing.t_ns.iloc[0]) if len(crossing) else None
        if len(b) and b.t_ns.max()>=150:
            summary["gas_energy_at_solver_150_J"]=float(np.interp(150,b.t_ns,b.E_gas_abs))
    (output/"shock_summary.json").write_text(json.dumps(summary,indent=2)+"\n")


def imaging(snapshot_dir,output,coverage,workers):
    image_dir=output/"c0"
    command(["-m","lipsim.image",str(snapshot_dir),"--series","low","--scenarios",
             str(repo/"configs/imaging/v3_kz_C0.yaml"),"--tables",str(tables),
             "--out",str(image_dir),"--workers",str(workers),"--t-offset-ns","28","--filters","b"])
    publish_image(output,coverage)


def publish_image(output,coverage):
    image_dir=output/"c0"
    summary=json.loads((image_dir/"image_summary.json").read_text())
    assert summary["settings"]["stark_match"]=="strict" and summary["settings"]["subpix"]==1
    with np.load(image_dir/"frames_b_sa.npz") as frames:
        t=frames["t_ns"]; radiance=frames["radiance"]; um=float(frames["um_per_px"])
    ok=np.isfinite(radiance).all(axis=(1,2))&(t+38<=coverage+1e-9)
    exp=pd.read_csv(repo/"data/exp/metrics_low.csv").groupby("t_ns",as_index=False).mean(numeric_only=True)
    bracket=exp[exp.t_ns.isin((280,340))]
    assert list(bracket.t_ns)==[280,340]
    exp_ref=float(np.interp(300,bracket.t_ns,bracket.L))
    ref=t==280
    publish=output/"plume"
    publish.mkdir(exist_ok=True)
    np.savez_compressed(publish/"raw_complete_s3_gates.npz",t_exp_ns=t[ok],radiance=radiance[ok],um_per_px=um)
    gain=summary["b_sa_low"]["gain"]
    ref_signal=float(radiance[ref].sum()) if np.count_nonzero(ok&ref)==1 else None
    calibrated=(ref_signal is not None and ref_signal>0 and exp_ref>0 and
                summary["b_sa_low"]["t_ref_used_ns"]==280 and gain>0)
    if calibrated:
        assert np.isclose(gain,exp_ref/ref_signal,rtol=1e-12,atol=0)
        metrics=pd.read_csv(image_dir/"metrics_b_sa_low.csv")
        metrics=metrics[metrics.t_ns.isin(t[ok])].copy()
        metrics.loc[metrics.thr_mean_gray.isna(),"thr_radius_um"]=np.nan
        baseline=metrics.loc[metrics.t_ns==280,"thr_mean_gray"].iloc[0]
        metrics["thr_mean_gray_ratio_280"]=metrics.thr_mean_gray/baseline if baseline>0 else np.nan
        exp.loc[exp.thr_mean_gray.isna(),"thr_radius_um"]=np.nan
        exp_base=exp.loc[exp.t_ns==280,"thr_mean_gray"].iloc[0]
        exp["thr_mean_gray_ratio_280"]=exp.thr_mean_gray/exp_base if exp_base>0 else np.nan
        metrics.merge(exp[["t_ns","thr_mean_gray","thr_radius_um","thr_mean_gray_ratio_280"]],
                      on="t_ns",how="left",suffixes=("_model","_exp")).to_csv(publish/"comparison.csv",index=False)
        for time,frame in zip(t[ok],radiance[ok]):
            Image.fromarray(camera.to_8bit(frame,gain).astype(np.uint8)).save(publish/f"t{int(time):04d}ns.png")
    evidence=dict(last_solver_ns=coverage,complete_gates=t[ok].tolist(),missing_gates=t[~ok].tolist(),
                  calibrated=bool(calibrated),gain=gain if calibrated else None,
                  model_reference_exp_ns=280,experimental_L_at_300=exp_ref,
                  experimental_interpolation_bracket_ns=[280,340],pre_gain_signal=ref_signal,
                  settings=summary["settings"],series="low",filter="b",self_absorption=True,defocus_um=0)
    (publish/"plume_summary.json").write_text(json.dumps(evidence,indent=2)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--image",action="store_true")
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--only-through",type=float)
    parser.add_argument("--wait-through",type=float)
    args=parser.parse_args()
    total,busy=host_busy()
    workers=(args.workers if args.image else 1)
    while busy+workers>.9*total:
        time.sleep(15)
        total,busy=host_busy()
    print(f"collector PID={os.getpid()} projected={busy+workers:.2f}/{total:.0f}",flush=True)
    valid=snapshot()
    while args.wait_through is not None and valid[-1][1]<args.wait_through:
        if (run/"outcome.json").exists():
            raise RuntimeError("hydro exited before requested reporting coverage")
        time.sleep(15)
        valid=snapshot()
    if args.only_through is not None:
        valid=[row for row in valid if row[1]<=args.only_through]
    last=valid[-1][1]
    output=root/f"snapshot_{valid[-1][0]:04d}_{'image' if args.image else 'shock'}"
    output.mkdir()
    staged=output/"dbles"
    stage(valid,staged)
    shock(staged,output)
    if args.image:
        imaging(staged,output,last,args.workers)
    print(f"EVIDENCE {output} latest complete solver {last:.12g} ns",flush=True)
