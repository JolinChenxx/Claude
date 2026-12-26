"""Archive small, bounded diagnostic evidence alongside the report."""
import hashlib
import json
from itertools import islice
import shutil
from pathlib import Path

root = Path(__file__).resolve().parent
runs = Path("D:/sim_runs/T123")
original = Path("D:/sim_runs/T078/pe2_thin_G0wr_v1x9_r3/it15")
for arm, historic in (("it15", original), ("A1", runs/"A1_reference"), ("A1b", runs/"A1b_reference")):
    src = runs / f"dump18_diag_{arm}"
    if not (src / "outcome.json").exists():
        continue
    dst = root / arm
    dst.mkdir(exist_ok=True)
    for name in ("preflight.json", "launch.json", "outcome.json", "stdout.log"):
        shutil.copyfile(src/name, dst/name)
    for path in src.glob("t123_trace_*.csv"):
        shutil.copyfile(path, dst/path.name)
    def capture(run):
        hits = []
        for log in sorted(run.glob("pluto.*.log")):
            with log.open(errors="replace") as stream:
                lines = iter(stream)
                for line in islice(lines, 10000):
                    if "step = 18000" in line or "@step = 18000" in line:
                        break
                    if "@step = 16859 " in line:
                        hits.append(f"{log.name}: {line.strip()}")
                        if "E < 0" in line:
                            hits.extend(f"{log.name}: {next(lines, '').strip()}" for _ in range(4))
        return hits
    old, new = capture(historic), capture(src)
    for name, hits in (("historic_events.txt", old), ("replay_events.txt", new)):
        (dst / name).write_text("\n".join(hits) + "\n", encoding="utf-8")
    inputs = ["data.0018.dbl", "lip_restart.16306.txt", "restart.out", "pluto.ini"]
    inputs.extend(str(p.relative_to(src)) for p in (src/"lip_tables").rglob("*") if p.is_file())
    evidence = {}
    for name in inputs:
        with (src/name).open("rb") as stream:
            evidence[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    (dst/"input_hashes.json").write_text(json.dumps(evidence, indent=2) + "\n")

