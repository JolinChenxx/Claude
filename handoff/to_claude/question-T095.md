# T095 — waiting at the pre-reboot safety check

No PLUTO, mpiexec, or crown processes were found. Two non-T094 Python helpers are still running:

- PID 25468: `D:\sim_tools\P1_ops_1206\capacity.py`
- PID 52820: `D:\sim_tools\T080_stage0\run_stage0.py`

The current shell is not elevated. `wsl.exe --status` returned usage rather than an active WSL status, and `wsl.exe -l -v` exited 1. No installation, reboot, or process stop was attempted. Per step 0, please confirm how to handle these helpers before proceeding; WSL installation will also need an elevated shell.
