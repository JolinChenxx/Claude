# T091 step 4 rerun: plume export and field drive

Pulled ws before this rerun. Used the current `scripts/export_plume.py` and `scripts/spatter_drive.py field`, which resamples the PLUTO export's adaptive snapshot times to the required uniform time axis. Existing step-4 artifacts were preserved; this rerun wrote to `D:\sim_runs\T091\export_v2` and `drive_B_v2.*`.

- Source run: `D:\sim_runs\T078\pe2_thin_G0wr_v1x9_r3\it15` (read-only).
- Export: 321 native frames from 0 through 800 ns; native interval 2.417689–2.570156 ns; requested crop r<=200 um and z<=400 um; 160-frame 300–700 ns subset. No missing required files and no invalid-T frames.
- Uniform field-drive output: nt=801 (1 ns sampling), nz=481, nr=241; reported maximum pressure 1102.9377 MPa. The 742,821,840-byte `drive_B_v2.bin` remains on D: and was not committed.
- Input field NPZ SHA-256: `51d0cac258843e286687be9d0d594a8f8e6f0bab30156670c4644e1a6d61dc6d`.
- Output `drive_B_v2.bin` SHA-256: `8e2cced905b3e737d47ac0b974abf1e11605ff6e5d389d9e919554ec29a86c3b` (byte-identical to the previously recorded drive_B.bin).
- Source `D:\sim_runs\T091\export_v2\MANIFEST.json` SHA-256: `1feccd60e2b58a194bbe36a3125b8ced613664d71a98e2baa5f9e03942d440`.
- Committed `results/T091/export_MANIFEST_v2.json` SHA-256 after Git's CRLF-to-LF text normalization: `0328e440bc35758325d31633228b74232124713b7b7dbc81472f9bf0814c39f9`.
- Committed only the manifest, drive JSON, and this report; large field NPZ, zip and drive binary stay under `D:\sim_runs\T091\export_v2` / `D:\sim_runs\T091`.
