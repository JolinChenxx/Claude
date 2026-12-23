"""Build PLUTO 4.4-patch4 from the official archive without the interactive setup.py.

    python scripts/build_pluto.py --problem <dir with definitions.h, init.c[, *.c, *.h]> --out <build dir>
           [--platform linux|windows] [--mpi] [--eos ideal|pvte] [--states plm|weno3]
           [--extra-obj a.o b.o] [--pluto-dir <extracted PLUTO>]

The upstream source is unpacked once from third_party/pluto/pluto-4.4-patch4.tar.gz (SHA256 checked).
Project files in --problem are copied into the build directory; VPATH puts '.' first, so a file there
with an upstream name (e.g. split_source.c) replaces the upstream one. Every such replacement is listed
in build_provenance.json with a unified diff against the official file. On Windows the defs/adapters
from third_party/pluto/windows/ are used (T005/T008); on Linux Config/Linux.gcc.defs (+ mpicc if --mpi).
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TARBALL = REPO / "third_party/pluto/pluto-4.4-patch4.tar.gz"
TAR_SHA = "1ba5527b76d49fdd78ae24dbfbdad085ec83393748f1e618516a9d63bd945787"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def unpack(dest: Path) -> Path:
    root = dest / "PLUTO"
    if (root / "Src").exists():
        return root
    if sha(TARBALL) != TAR_SHA:
        raise SystemExit("PLUTO archive SHA256 mismatch")
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(TARBALL) as tf:
        tf.extractall(dest, filter="data")
    return root


def conduction_reads(obj: Path) -> str | None:
    """'double' or 'int': how the compiled parabolic update takes the value of lip_T_from_prim (int without a prototype)."""
    if not (obj.exists() and shutil.which("objdump")):
        return None
    asm = subprocess.run(["objdump", "-dr", str(obj)], capture_output=True, text=True).stdout.splitlines()
    seen = set()
    for k in (k for k, x in enumerate(asm) if re.search(r"\b(callq?|bl)\b", x) and "lip_T_from_prim" in "".join(asm[k:k + 2])):
        seen.add("int" if re.search(r"cvtsi2sd|cvtdq2pd|scvtf", "".join(asm[k:k + 6])) else "double")  # num (next instructions)
    return seen.pop() if len(seen) == 1 else None


def compiler():
    """The gcc on the path: what the makefile calls on Windows."""
    gcc = shutil.which("gcc")
    if not gcc:
        return None
    return {"path": gcc, "sha256": sha(Path(gcc)), "version": subprocess.run([gcc, "--version"], capture_output=True, text=True).stdout.split("\n")[0]}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--problem", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--platform", choices=["linux", "windows"], default="windows" if os.name == "nt" else "linux")
    ap.add_argument("--mpi", action="store_true")
    ap.add_argument("--eos", choices=["ideal", "pvte"], default="ideal")
    ap.add_argument("--states", default="plm")
    ap.add_argument("--tc", action="store_true", help="thermal conduction module + RKL parabolic update")
    ap.add_argument("--test-hooks", action="store_true", help="accept the test-only options of lip_e1.c; never for production")
    ap.add_argument("--extra-obj", nargs="*", default=[])
    ap.add_argument("--pluto-dir", type=Path, default=None)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--mpi-lib", type=Path, help="Windows, --mpi: import library in place of msmpi.lib, which the linker of GCC 5.1 rejects")
    a = ap.parse_args(argv)

    pluto = a.pluto_dir or unpack(a.out.parent / "_pluto_src")
    src = pluto / "Src"
    a.out.mkdir(parents=True, exist_ok=True)
    replaced = []
    for f in sorted(a.problem.iterdir()):
        if f.suffix in (".c", ".h") or f.name in ("definitions.h",):
            shutil.copy2(f, a.out / f.name)
            ups = list(src.rglob(f.name))
            if ups and f.name not in ("init.c", "definitions.h", "userdef_output.c", "pvte_law.c", "tc_kappa.c"):
                up = ups[0]
                diff = "".join(difflib.unified_diff(up.read_text(errors="replace").splitlines(True),
                                                    f.read_text(errors="replace").splitlines(True),
                                                    str(up.relative_to(pluto)), f.name))
                replaced.append({"file": str(up.relative_to(pluto)), "local": f.name, "upstream_sha256": sha(up),
                                 "local_sha256": sha(f), "diff": diff})
    if a.test_hooks:
        with open(a.out / "definitions.h", "a") as f:
            f.write("\n#define LIP_TEST_HOOKS\n")
    if (a.problem / "lip_sync.c").exists():   # step-synchronous coupling (sockets)
        a.extra_obj += ["lip_sync.o", "lip_sync_io.o", "lip_gasbins.o"] + ["lip_e1.o"] * (a.problem / "lip_e1.c").exists()
    sep = ";" if a.platform == "windows" else ":"
    if a.platform == "windows":
        win = REPO / "third_party/pluto/windows"
        arch = f"Windows.{'mpi8' if a.mpi else 'serial'}.gcc.defs"
        defs = (win / "Config" / arch).read_text()
        if a.mpi_lib:
            if not a.mpi_lib.is_file() or defs.count("msmpi.lib") != 1:
                raise SystemExit("--mpi-lib: no such file, or nothing to replace")
            defs = re.sub(r"\S+msmpi\.lib", lambda _: a.mpi_lib.resolve().as_posix(), defs)
        (pluto / "Config" / arch).write_text(defs)
        shutil.copy2(win / "Src/HD/makefile", src / "HD/makefile")
        for f in ("windows_compat.c", "windows_compat.h"):
            shutil.copy2(win / f, a.out / f)
        a.extra_obj.append("windows_compat.o")
    else:
        arch = "Linux.mpicc.defs" if a.mpi else "Linux.gcc.defs"
    t = (src / "Templates/makefile").read_text()
    t = re.sub(r"(?m)^ARCH\s*=.*$", f"ARCH = {arch}", t)
    t = re.sub(r"(?m)^PLUTO_DIR\s*=.*$", f"PLUTO_DIR = {pluto.resolve().as_posix()}", t)
    t = re.sub(r"(?m)^VPATH\s*=.*$", "VPATH = " + sep.join([".", "$(SRC)/New", "$(SRC)", "$(SRC)/Time_Stepping", "$(SRC)/States"]), t)
    eos_mk = "EOS/PVTE" if a.eos == "pvte" else "EOS/Ideal"
    tc = "include $(SRC)/Thermal_Conduction/makefile\nOBJ += rkl.o parabolic_update.o\n" if a.tc else ""
    extra = (f"include $(SRC)/HD/makefile\ninclude $(SRC)/{eos_mk}/makefile\n{tc}"
             f"OBJ += {a.states}_states.o rk_step.o update_stage.o {' '.join(a.extra_obj)}\n")
    if a.platform == "windows" and "lip_sync_io.o" in a.extra_obj:   # in the recipe: a local_make may reset LDFLAGS
        if t.count("$(LDFLAGS) -o") != 1:
            raise SystemExit("PLUTO link recipe not recognised")
        t = t.replace("$(LDFLAGS) -o", "$(LDFLAGS) -lws2_32 -o")
    if a.platform == "windows":
        t = t.replace("$(SRC)/HD:$(SRC)/MHD", "$(SRC)/HD;$(SRC)/MHD")
    t = t.replace("pluto: $(OBJ)", extra + "\npluto: $(OBJ)")
    (a.out / "makefile").write_text(t)
    make = shutil.which("mingw32-make") or shutil.which("make") or "make"
    r = subprocess.run([make, "-j", str(a.jobs)], cwd=a.out, capture_output=True, text=True)
    (a.out / "build.log").write_text(r.stdout + r.stderr)
    prov = {"tarball_sha256": TAR_SHA, "platform": a.platform, "arch": arch, "mpi": a.mpi, "eos": a.eos,
            "states": a.states, "test_hooks": a.test_hooks, "replaced_upstream_files": replaced, "make_returncode": r.returncode,
            "compiler": compiler(), "mpi_lib_sha256": sha(a.mpi_lib) if a.mpi_lib else None,
            "problem_files": {f.name: sha(f) for f in sorted(a.problem.iterdir()) if f.is_file()}}
    exe = a.out / ("pluto.exe" if a.platform == "windows" else "pluto")
    if exe.exists():
        prov["executable_sha256"] = sha(exe)
    obj = a.out / "parabolic_update.o"
    if obj.exists() and (a.problem / "lip_glue.h").exists():
        prov |= {"parabolic_update_o_sha256": sha(obj), "lip_T_from_prim_read_as": conduction_reads(obj)}
    (a.out / "build_provenance.json").write_text(json.dumps(prov, indent=1))
    print(f"make rc={r.returncode}; replaced upstream files: {[x['file'] for x in replaced]}")
    if r.returncode:
        print(r.stderr[-3000:])
    return r.returncode


if __name__ == "__main__":
    raise SystemExit(main())
