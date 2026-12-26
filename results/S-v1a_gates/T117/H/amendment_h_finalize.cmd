@echo off
set OPENBLAS_NUM_THREADS=1
powershell.exe -NoProfile -File D:\sim_tools\T117\amendment_h_finalize.ps1 > D:\sim_tools\T117\amendment_h_finalize.log 2>&1
exit /b %ERRORLEVEL%
