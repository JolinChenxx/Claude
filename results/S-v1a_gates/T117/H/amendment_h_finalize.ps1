$ErrorActionPreference='Stop'
$name='PlasmaPlume-T117-amendment-H-ledger'
while ((Get-ScheduledTask -TaskName $name).State -eq 'Running') { Start-Sleep -Seconds 15 }
if ((Get-ScheduledTaskInfo -TaskName $name).LastTaskResult -ne 0) { throw 'Control observer task did not complete successfully' }
$py='D:/sim_tools/envs/lipsim/python.exe'
& $py 'D:/sim_tools/T117/amendment_h_check_masks.py'
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $py 'D:/sim_tools/T117/amendment_h_balances.py'
exit $LASTEXITCODE
