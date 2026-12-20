"""One Task Scheduler dispatcher for fresh frozen replay-off qualification."""
import os
import sys
from pathlib import Path

local = Path(__file__).resolve().parent
fresh = Path("D:/sim_runs/T117/replay_off_1220E")
bootstrap = (local / "shared_v2.py").read_text()
exec(bootstrap[:bootstrap.index("audit=r")].replace("root.mkdir()", "root = fresh"))
from amendment_h_table import ROOT as h, sha


def main():
    free = shutil.disk_usage(root.parent).free
    assert free >= 1_270_000_000_000, free
    exe = tools / "mpi/pluto.exe"
    observer = tools / "amendment_h_observer/pluto.exe"
    assert sha(exe) == json.loads((tools / "freeze.json").read_text())["binaries"]["mpi"]["sha256"]
    assert sha(observer) == "674e79533102f204469d6890ea70e61a98ae4240360ff1e73724f42ef052d3d4"
    root.mkdir()
    (root / "preflight.json").write_text(json.dumps(dict(
        free=free, required=1_270_000_000_000, frozen=sha(exe), observed=sha(observer)
    ), indent=2))
    parent = h / "diagnostic_writer_46"
    reference = np.loadtxt(parent / "wall_epochs.log")
    dumps = (parent / "dbl.out").read_text().splitlines()
    ref_idx = int(dumps[-1].split()[0])
    specs = [("switch_after_parallel",16,7,184), ("cut_before_parallel",15,6,167)]
    restart_cases = []
    for name, ranks, index, step in specs:
        dest = root / name
        dest.mkdir()
        shutil.copytree(h / "inputs", dest / "lip_tables")
        for filename in ("pluto.ini","restart.out","wall_epochs.log","grid.out",f"data.{index:04d}.dbl"):
            shutil.copy2(parent / filename, dest / filename)
        (dest / "dbl.out").write_text("\n".join(row for row in dumps if int(row.split()[0]) <= index) + "\n")
        restart_cases.append((name, ranks, exe, ("-restart",str(index)), None))
    groups = [restart_cases]
    for phase, binary in (("frozen",exe),("observed",observer)):
        group = []
        for ranks in (16,15):
            name = f"F_{ranks}_{phase}"
            dest = root / name
            dest.mkdir()
            seed = root.parent / "inherited_f" / f"F_{ranks}"
            shutil.copytree(seed / "lip_tables", dest / "lip_tables")
            shutil.copy2(seed / "pluto.ini", dest / "pluto.ini")
            assert re.search(r"(?m)^tstop\s+46\s*$",(dest/"pluto.ini").read_text())
            group.append((name,ranks,binary,(),"9.75,0.125;10.25,0.125;31.25,0.625"))
        groups.append(group)

    def verify(name, proc):
        _, ranks, index, step = next(case for case in specs if case[0] == name)
        dest = root / name
        actual = np.loadtxt(dest / "wall_epochs.log")
        def phase(rows):
            return rows[(rows[:,0]>=step)&np.isin(rows[:,-1],[1,2])]
        a,b = map(phase,(actual,reference))
        exact = [0,1,2,3,7,9,10,11,12,13,15,17,18,19,24]
        assert a.shape==b.shape and np.array_equal(a[:,exact],b[:,exact]), name
        assert a[-1,1]==46 and a[-1,-1]==2 and np.max(a[:,14])<=1e-12, name
        assert not np.any(a[:,[7,11,12,13,17,18]]), name
        ledger = [4,5,6,8,16,20,21,22,23]
        maxima = []
        for left,right in ((a,b),(a-a[0],b-b[0])):
            scale = np.maximum(1.,np.maximum(np.abs(left[:,ledger]),np.abs(right[:,ledger])))
            maxima.append(float(np.max(np.abs(left[:,ledger]-right[:,ledger])/scale)))
        assert max(maxima)<=1e-10, name
        last = (dest/"dbl.out").read_text().splitlines()[-1].split()
        assert float(last[1])==46
        assert sha(dest/f"data.{int(last[0]):04d}.dbl")==sha(parent/f"data.{ref_idx:04d}.dbl"), name
        result = dict(pid=proc.pid,ranks=ranks,checkpoint=index,start_step=step,
                      terminal=a[-1].tolist(),wall_max_abs=np.abs(a-b).max(axis=0).tolist(),
                      scaled_ledger_maxima=maxima,bitwise_fields=True)
        (dest/"restart_result.json").write_text(json.dumps(result,indent=2))
        return result

    active, done, results = {}, set(), {}
    baseline = host_busy()[1]
    failure = None
    while active or (groups and not failure):
        for name,(proc,ranks) in list(active.items()):
            rc = proc.poll()
            if rc is None:
                continue
            del active[name]
            (root/name/"outcome.json").write_text(json.dumps(dict(pid=proc.pid,exit_code=rc)))
            print(f"{name} exit={rc}",flush=True)
            try:
                if rc:
                    raise RuntimeError(f"{name} exited {rc}")
                if name.endswith("_parallel"):
                    results[name] = verify(name,proc)
                elif name.endswith("_observed"):
                    subprocess.run([sys.executable,"-B",str(tools/"f_zero_balances_1220E.py"),name],
                                   env=env,check=True)
                done.add(name)
            except Exception as err:
                failure = failure or repr(err)
                print(f"FAIL {name}: {err!r}",flush=True)
        if groups and not failure:
            group = groups[0]
            ready = not group[0][0].endswith("_observed") or {"F_16_frozen","F_15_frozen"} <= done
            count = sum(case[1] for case in group)
            total,busy = host_busy()
            projected = max(busy+count,baseline+sum(item[1] for item in active.values())+count)
            refresh = subprocess.check_output([ps,"-NoProfile","-Command",
                "(Get-ScheduledTask -TaskName 'PlasmaPlume-T114-*' | Where-Object State -eq Running).Count"],
                text=True).strip()
            if ready and projected<=.9*total and refresh in ("","0"):
                for name,ranks,binary,extra,sites in group:
                    launch_env = env | dict(LIP_SOURCE_AUDIT="1",LIP_RKL_RATE_AUDIT="1")
                    if sites:
                        launch_env["LIP_SOURCE_AUDIT_SITES"] = sites
                    dest = root / name
                    command = [mpi,"-n",str(ranks),str(binary),"-dec",str(ranks),"1",*extra]
                    with (dest/"stdout.log").open("wb") as log:
                        proc = subprocess.Popen(command,cwd=dest,env=launch_env,
                                                stdout=log,stderr=subprocess.STDOUT)
                    (dest/"launch.json").write_text(json.dumps(dict(
                        pid=proc.pid,ranks=ranks,projected=projected,command=command)))
                    print(f"{name} MPI PID={proc.pid} projected={projected:.2f}/{total:.0f}",flush=True)
                    active[name] = (proc,ranks)
                groups.pop(0)
        if active or (groups and not failure):
            time.sleep(5)
    if results:
        (root/"restart_results_parallel.json").write_text(json.dumps(results,indent=2))
    if failure:
        raise SystemExit(failure)


if __name__ == "__main__":
    main()
