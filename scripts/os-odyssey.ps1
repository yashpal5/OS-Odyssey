# OS Odyssey CLI — PowerShell wrapper around the shared Python engine.
#
# Usage:
#   .\scripts\os-odyssey.ps1 cpu-schedule --algorithm round-robin --input data/sample-workloads/cpu-basic.json
#   .\scripts\os-odyssey.ps1 compare --input data/sample-workloads/cpu-basic.json --json
#
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptDir

$PythonExe = Join-Path $RootDir "backend\.venv\Scripts\python.exe"
if (-not (Test-Path $PythonExe)) {
    $PythonExe = Join-Path $RootDir "backend\.venv\bin\python"
}
if (-not (Test-Path $PythonExe)) {
    $PythonExe = "python"
}

$CliPy = Join-Path $RootDir "backend\odyssey_cli.py"
& $PythonExe $CliPy @args
exit $LASTEXITCODE
