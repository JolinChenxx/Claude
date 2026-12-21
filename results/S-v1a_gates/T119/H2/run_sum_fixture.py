from fractions import Fraction
import json
import os
from pathlib import Path
import struct
import subprocess
import time

root=Path("D:/sim_tools/T119/H2")
gcc=Path("C:/Program Files/ANSYS Inc/v261/SCADE Rapid Prototyper/contrib/Msys64/mingw64/bin")
mpi=Path("C:/Program Files/Microsoft MPI/Bin/mpiexec.exe")
ps=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
env=dict(os.environ)
env["PATH"]=str(gcc)+os.pathsep+env["PATH"]
sampler=Path("D:/sim_tools/T109/queue.py").read_text()
exec(sampler[sampler.index("def host_busy():"):sampler.index("def reap():")])

def run(command, name, workers):
    total,busy=host_busy()
    while busy+workers>0.9*total:
        time.sleep(10)
        total,busy=host_busy()
    path=root/f"light_{name}.log"
    with path.open("wb") as file:
        proc=subprocess.Popen(command,cwd=root,env=env,stdout=file,stderr=subprocess.STDOUT)
        print(f"{name} PID={proc.pid} projected={busy+workers:.2f}/{total:.0f}",flush=True)
        rc=proc.wait()
    return rc,path.read_text(errors="replace").strip()

def fold(terms):
    result=0.
    for term in terms:
        result=float(Fraction(result)+Fraction(term))
    return result

def raw(word):
    return struct.unpack(">d",bytes.fromhex(word))[0]

def word(value):
    return struct.pack(">d",value).hex()

terms=list(map(raw,("3e22d7fdcf5d3390","3e355bb97a58340c","3e362c11d5cc7e7f","3e25f951a543dbdc")))
assert word(fold(terms))=="3e4ff839853a9d21"
assert word(fold([fold(terms[:2]),fold(terms[2:])]))=="3e4ff839853a9d20"
wide=[2.**59,-2.**59,1.]
expected=list(map(word,[fold(terms),0.,2.**-600,0.,fold(wide[i%3] for i in range(188)),fold(wide*188)]))
compiler=[gcc/"gcc.exe","-O3","-std=c11","-Wall","-Wextra","-I",root/"combined",
          root/"sum_fixture.c"]
serial=root/"sum_serial.exe"
parallel=root/"sum_mpi.exe"
for name,cmd in (
    ("compile_serial",compiler+["-o",serial]),
    ("compile_mpi",compiler+["-DPARALLEL","-DMSMPI_NO_SAL","-include","D:/sim_tools/T117/mpi/windows_compat.h","-I","D:/sim_tools/pluto_ref/msmpi/include",
                             "-I","D:/sim_tools/pluto_ref/msmpi/include/x64",
                             "D:/sim_tools/pluto_ref/msmpi/lib/msmpi.lib","-o",parallel]),
):
    code,log=run(cmd,name,1)
    assert code==0,log

cases={}
for ranks,mode in ((1,0),(16,0),(15,0),(16,1),(15,1),(2,2),(2,3),(2,4),
                   (2,5),(2,6),(2,7),(2,8),(2,9),(2,10)):
    name=f"{ranks}_{mode}"
    cmd=[serial,str(mode)] if ranks==1 else [mpi,"-n",str(ranks),parallel,str(mode)]
    code,log=run(cmd,name,ranks)
    if mode<5:
        assert code==0 and log.split()==expected,(name,code,log,expected)
    else:
        assert code!=0 and "H.2 terminal" in log,(name,code,log)
    cases[name]=dict(exit_code=code,output=log)
(root/"light_results.json").write_text(json.dumps(dict(cases=cases,expected=expected),indent=2)+"\n")

