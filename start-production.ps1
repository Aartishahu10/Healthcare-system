$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

Write-Host "Building frontend..."
Set-Location (Join-Path $root "frontend")
npm install
npm run build

Write-Host "Installing backend production dependencies..."
Set-Location (Join-Path $root "backend")
$python = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    python -m venv (Join-Path $root ".venv")
}
& $python -m pip install -r requirements.txt
& $python setup_local_production.py

Write-Host "Starting local production-style server..."
& $python -u run_prod.py
