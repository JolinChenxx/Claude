from pathlib import Path
import struct
import hashlib
import json
import shutil

ROOT=Path("D:/sim_runs/T117/amendment_h")
T117=Path("D:/sim_runs/T117")
TOOLS=Path("D:/sim_tools/T117")
REPO=Path("D:/Codex/2026-11-11/wo/outputs/Claude")
CASE=T117/"gate1_pvte_v2/legacy_control"
HEADER=struct.Struct("<8s4i2d")
PINS={
    "eos.bin":"9c1d07ff811d3106ed6580ffdac6ccc12f7ef2c119a8f7608a75d8cf4626d1bd",
    "opt.bin":"66f620dc97f7312b0d41d24b101b227c8641055f29ebfaf3833f046d80f3af27",
    "target_source.bin":"5deaf73ee85fbe21fdbd06a178853fca2a7feda6f194c551a775d19afe9c044c",
    "crater.txt":"047c9731eaf750ea9274e81ee5c4875579234154e30fe4b49cad3bc2ebed957f",
    "crown.txt":"ad8569955a0869fb7b46a79ab58c3fe00e1c8bddb097882c2f62962c674088cf",
}
def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle,"sha256").hexdigest()

def build_table():
    spec=REPO/"results/S-v1a_gates/astra_1219N_review.md"
    assert sha(spec).startswith("5943fc4b53203546")
    paths={
        "X_mC":T117/"X_restart_90/lip_tables/wall.bin",
        "X_pc":Path("D:/sim_runs/T109/dryX_pc2/lip_tables/wall.bin"),
        "F_pc":T117/"inherited_f/F_16/lip_tables/wall.bin",
    }
    expected={"X_mC":"b216a0017da7cc1c","X_pc":"73dc2bc87ac9384","F_pc":"d598f3fac2bfbdc0"}
    prefixes={}
    input_sha={}
    for label,path in paths.items():
        with path.open("rb") as handle:
            hdr=handle.read(HEADER.size)
            magic,version,frames,nr,nz,t0,dt=HEADER.unpack(hdr)
            assert (magic,version,frames,t0,dt)==(b"SV1AWAL2",2,801,0.,1.)
            prefixes[label]=hdr+handle.read(8*(nr+nz))
        input_sha[label]=sha(path)
        assert input_sha[label].startswith(expected[label]),(label,input_sha[label])
        assert path.stat().st_size==len(prefixes[label])+frames*nr*nz*9
    assert len(set(prefixes.values()))==1
    dest=ROOT/"inputs"
    dest.mkdir(parents=True)
    wall=dest/"wall.bin"
    with wall.open("xb") as handle:
        handle.write(prefixes["X_mC"])
        frame=bytes(nr*nz*9)
        for _ in range(frames):
            handle.write(frame)
    with wall.open("rb") as handle:
        assert handle.read(len(prefixes["X_mC"]))==prefixes["X_mC"]
        for _ in range(frames):
            assert handle.read(len(frame))==frame
        assert handle.read(1)==b""
    for name,digest in PINS.items():
        source=CASE/"lip_tables"/name
        assert sha(source)==digest
        shutil.copy2(source,dest/name)
    exe=TOOLS/"mpi/pluto.exe"
    binary_sha=sha(exe)
    assert binary_sha==json.loads((TOOLS/"freeze.json").read_text())["binaries"]["mpi"]["sha256"]
    report={"spec_sha256":sha(spec),"frozen_sha256":binary_sha,"paired_table_sha256":input_sha,
            "control_wall_sha256":sha(wall),"wall_bytes":wall.stat().st_size,
            "nr":nr,"nz":nz,"frames":frames,"t0_ns":t0,"frame_dt_ns":dt,
            "added_vof_cells":0,"max_absolute_velocity":0,"common_inputs":PINS}
    (ROOT/"preflight.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2),flush=True)

if __name__=="__main__":
    build_table()
