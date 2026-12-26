@echo off
set TEMP=D:\sim_tools\T117\temp_1220E
set TMP=%TEMP%
set TMPDIR=%TEMP%
set PYTHONDONTWRITEBYTECODE=1
set OPENBLAS_NUM_THREADS=1
D:\sim_tools\envs\lipsim\python.exe -B D:\sim_tools\T118\H1\partition_run.py %1 > D:\sim_tools\T118\H1\%1.log 2>&1
exit /b %ERRORLEVEL%
