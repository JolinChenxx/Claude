@echo off
set OPENBLAS_NUM_THREADS=1
D:\sim_tools\envs\lipsim\python.exe D:\sim_tools\T117\amendment_h_restarts.py > D:\sim_tools\T117\amendment_h_restarts.log 2>&1
exit /b %ERRORLEVEL%


