@echo off
set TEMP=D:\sim_tools\T117\temp_1220E
set TMP=%TEMP%
set TMPDIR=%TEMP%
set PYTHONDONTWRITEBYTECODE=1
set OPENBLAS_NUM_THREADS=1
D:\sim_tools\envs\lipsim\python.exe -B D:\sim_tools\T117\obs_1221A_3b\run.py > D:\sim_tools\T117\obs_1221A_3b\dispatcher.log 2>&1
exit /b %ERRORLEVEL%
