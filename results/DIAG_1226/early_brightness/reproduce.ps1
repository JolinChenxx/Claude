# Run from this folder. Creates a fresh child directory with copies of only the diagnostic source.
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$folder = Join-Path $root ('reproduction_' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $folder | Out-Null
$env:TEMP = $folder
$env:TMP = $folder
$env:MPLCONFIGDIR = Join-Path $folder 'mpl'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:NUMEXPR_NUM_THREADS = '1'
$python = 'D:\sim_tools\envs\lipsim\python.exe'
$env:PATH = "D:\sim_tools\envs\lipsim;D:\sim_tools\envs\lipsim\Library\bin;D:\sim_tools\msys64\ucrt64\bin;$env:PATH"
foreach ($file in 'common.py','check_s3.py','frames.py','spectra.py','compare.py','bounds.py','gates.py','extras.py','figures.py','tables.py','rays.cpp','report_source.md') {
    Copy-Item -LiteralPath (Join-Path $root $file) -Destination $folder
}
function Invoke-DiagnosticPython {
    & $python -B -u @args
    if ($LASTEXITCODE -ne 0) { throw "Post-processing failed $args" }
}
Push-Location -LiteralPath $folder
try {
    & 'D:\sim_tools\msys64\ucrt64\bin\g++.exe' -O3 -shared -static -o rays.dll rays.cpp
    if ($LASTEXITCODE -ne 0) { throw 'Diagnostic ray integrator compilation failed' }
    Invoke-DiagnosticPython frames.py
    Invoke-DiagnosticPython check_s3.py
    $indices = (12..17)+(21..50)+(60..65)+(69..98)+(120..125)+(129..138)
    Invoke-DiagnosticPython spectra.py ('b:' + ($indices -join ','))
    foreach ($mode in 'a','c','nist','doppler','opacity2','T90','ne50') {
        Invoke-DiagnosticPython spectra.py ($mode + ':25,45,73,93,133')
    }
    foreach ($member in 'it15','C1','S4r','S5r') { Invoke-DiagnosticPython compare.py $member }
    Invoke-DiagnosticPython bounds.py
    Invoke-DiagnosticPython gates.py
    Invoke-DiagnosticPython extras.py
    Invoke-DiagnosticPython figures.py
    Invoke-DiagnosticPython tables.py
    Write-Output $folder
} finally { Pop-Location }