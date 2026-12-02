---
id: T062
title: Export the T055 high_u_G0wr/it2 gas fields (0–800 ns, r ≤ 200 µm, z ≤ 400 µm) for the molten-Cu spatter project; package + SHA-256; no rerun
owner: codex
status: running
started: 2026-12-02T23:31:39+08:00
depends: []
milestone: none (user data request)
est_time: about 15–30 min on one core; upload depends on the link
priority: high (user request; light, run it before any new heavy job)
---

## Background
The user wants an export of the finished T055 wall-free high-fluence run for an independent molten-Cu spatter project. This is a read-only export: nothing is rerun and nothing in the run directory changes. The script scripts/export_plume.py was tested in the cloud on a smoke run (all keys, SI units, crop, manifest).

## Steps
1. `git pull` on ws. With PYTHONPATH=src, run:
   `python scripts/export_plume.py D:/sim_runs/T055/high_u_G0wr/it2 --out D:/Sync/T062_T055_export --name T055_high_u_G0wr_it2 --t0 0 --t1 800 --rmax-um 200 --zmax-um 400 --subset 300 700`
   - If the run's lip_tables/ lacks eos.bin or opt.bin, pass `--tables D:/sim_runs/tables/v1d` and say so in the report.
   - If surface_transmission.npz is missing but surftrans_*.txt files exist, do not regenerate it. List it as missing and include the surftrans_*.txt files in a second zip.
2. Check the output:
   - the frame count is 321 (2.5 ns cadence) and the actual time stamps are kept;
   - T_valid, and whether the initial frame is flagged;
   - the crop sizes n_r, n_z and the extents;
   - p at the far corner of frame 0 ≈ 101325 Pa.
3. Where to put the files (user's choice, 2026-12-02): keep them only in D:/Sync/T062_T055_export/, which the --out of step 1 already writes. No GitHub release, no other upload. Do not commit the large files to git.
4. Commit MANIFEST.json as results/T055/high_u_G0wr/it2/export_T062/MANIFEST.json. Write tasks/T062.report.md with:
   - the folder path and the file list;
   - the zip's SHA-256 and size, and those of the subset file;
   - the coverage (frames, first/last time, dt range, crop extents);
   - the T_invalid frames and missing files;
   - the SHA-256 of eos.bin and opt.bin.
   Then write handoff/to_claude/T062.md and push.

## Acceptance
- The zip and MANIFEST exist.
- The SHA-256 values in the report match the files.
- The files are in D:/Sync/T062_T055_export/.
- Nothing in D:/sim_runs/T055 changed.
