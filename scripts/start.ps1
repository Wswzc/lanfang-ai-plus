$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Create an environment first: py -3.9 -m venv .venv"
    exit 1
}
& ".venv\Scripts\python.exe" -m uvicorn app.main:app --app-dir backend --reload
