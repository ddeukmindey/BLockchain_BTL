$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $RootDir "backend"
$FrontendDir = Join-Path $RootDir "frontend"
$VenvPython = Join-Path $BackendDir ".venv\Scripts\python.exe"
$NodeModules = Join-Path $FrontendDir "node_modules"
$NpmCmd = Join-Path ${env:ProgramFiles} "nodejs\npm.cmd"
$NodeDir = Join-Path ${env:ProgramFiles} "nodejs"
if (Test-Path $NodeDir) {
    $env:Path = "$NodeDir;$env:Path"
}
if (-not (Test-Path $NpmCmd)) {
    $NpmCmd = (Get-Command "npm.cmd" -ErrorAction Stop).Source
}

if (-not (Test-Path $VenvPython) -or -not (Test-Path $NodeModules)) {
    Write-Host "[INFO] Environment incomplete. Running scripts/setup.ps1 first..." -ForegroundColor Yellow
    & (Join-Path $PSScriptRoot "setup.ps1")
}

Write-Host "Starting Backend (http://localhost:8000/docs) and Frontend (http://localhost:5173)..." -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop both servers." -ForegroundColor DarkGray

$beProc = Start-Process -FilePath $VenvPython `
    -ArgumentList "-m", "uvicorn", "main:app", "--reload", "--host", "127.0.0.1", "--port", "8000" `
    -WorkingDirectory $BackendDir `
    -NoNewWindow -PassThru

$feProc = Start-Process -FilePath $NpmCmd `
    -ArgumentList "run", "dev" `
    -WorkingDirectory $FrontendDir `
    -NoNewWindow -PassThru

try {
    while (-not $beProc.HasExited -and -not $feProc.HasExited) {
        Start-Sleep -Milliseconds 500
    }
} finally {
    if ($beProc -and -not $beProc.HasExited) {
        Stop-Process -Id $beProc.Id -Force -ErrorAction SilentlyContinue
    }
    if ($feProc -and -not $feProc.HasExited) {
        Stop-Process -Id $feProc.Id -Force -ErrorAction SilentlyContinue
    }
    Write-Host "`n[STOPPED] Backend and Frontend stopped." -ForegroundColor Yellow
}
