<# One registered synchronous member as a one-shot Task Scheduler task (task SYNC_<mode>). The free port, the run folder and
   the log are per run, so S1, S2 and S0 can run together.
   .\scripts\win\start_sync.ps1 -Mode S1 -Archive <it15 dir> -Exe <pluto.exe> -Out D:\sim_runs\SYNC1\S1 [-Procs 16] [-Tstop 60] [-From <run dir>, with -Mode replay or E1replay]
   E1 (docs/E1_WIRE.md): -Mode E1a|E1b|E1c, -Tstop 60 for the gates; then -Mode E1replay -From <that run>.
   -Out must not exist; the launcher's own output goes to <Out>.launch.log #>
param(
  [Parameter(Mandatory = $true)][ValidateSet('S1', 'S2', 'S0', 'G1', 'G2', 'replay', 'E1a', 'E1b', 'E1c', 'E1replay')][string]$Mode,
  [Parameter(Mandatory = $true)][string]$Archive,
  [Parameter(Mandatory = $true)][string]$Exe,
  [Parameter(Mandatory = $true)][string]$Out,
  [int]$Procs = 16,
  [double]$Tstop = 0,
  [string]$From = ''
)
$ErrorActionPreference = 'Stop'
if (Test-Path $Out) { throw "$Out exists" }
# E1 members of both horizons and replays of different runs may exist side by side: their task carries the folder name
$name = if ($Mode.StartsWith('E1')) { "E1_$(Split-Path $Out -Leaf)" } else { "SYNC_$Mode" }
$old = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
if ($old -and $old.State -eq 'Running') { throw "$name is running" }
$t = if ($Tstop -gt 0) { " --tstop $Tstop" } else { '' }
if ($From) { $t += " --from '$From'" }
$cmd = "& '$PSScriptRoot\run_lipsim.ps1' '$PSScriptRoot\run_sync.py' --mode $Mode --archive '$Archive' --exe '$Exe' --out '$Out' --procs $Procs$t *> '$Out.launch.log'; exit `$LASTEXITCODE"
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -Command `"$cmd`""
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
New-Item -ItemType Directory -Force -Path (Split-Path $Out) | Out-Null
Register-ScheduledTask -TaskName $name -Action $action -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName $name
Write-Output "started task $name -> $Out"
