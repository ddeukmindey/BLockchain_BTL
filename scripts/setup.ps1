$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $RootDir "backend"
$FrontendDir = Join-Path $RootDir "frontend"
$VenvDir = Join-Path $BackendDir ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$VenvPip = Join-Path $VenvDir "Scripts\pip.exe"

Write-Host "=== [1/4] Checking Python & Node.js ===" -ForegroundColor Cyan
python --version
node --version
npm --version

Write-Host "=== [2/4] Setting up Python virtual environment ===" -ForegroundColor Cyan
if (-not (Test-Path $VenvPython)) {
    python -m venv $VenvDir
}

Write-Host "=== [3/4] Installing Backend dependencies ===" -ForegroundColor Cyan
& $VenvPip install -r (Join-Path $BackendDir "requirements.txt")

Write-Host "=== [4/4] Installing Frontend dependencies ===" -ForegroundColor Cyan
Push-Location $FrontendDir
try {
    npm install
} finally {
    Pop-Location
}

Write-Host "`n[OK] Setup completed. Run .\scripts\dev.ps1 to start BE + FE." -ForegroundColor Green
