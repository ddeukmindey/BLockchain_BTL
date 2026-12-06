$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $RootDir "backend"
$FrontendDir = Join-Path $RootDir "frontend"
$VenvPytest = Join-Path $BackendDir ".venv\Scripts\pytest.exe"
$VenvPython = Join-Path $BackendDir ".venv\Scripts\python.exe"
$NodeDir = Join-Path ${env:ProgramFiles} "nodejs"
$NpxCmd = Join-Path $NodeDir "npx.cmd"
$NpmCmd = Join-Path $NodeDir "npm.cmd"
if (Test-Path $NodeDir) {
    $env:Path = "$NodeDir;$env:Path"
}

if (-not (Test-Path $VenvPytest)) {
    throw "Backend .venv not found. Please run .\scripts\setup.ps1 first."
}
if (-not (Test-Path (Join-Path $FrontendDir "node_modules"))) {
    throw "Frontend node_modules not found. Please run .\scripts\setup.ps1 first."
}

Write-Host "=== [1/3] Running Backend pytest ===" -ForegroundColor Cyan
Push-Location $BackendDir
try {
    & $VenvPytest -v
    if ($LASTEXITCODE -ne 0) {
        throw "Backend pytest failed with exit code $LASTEXITCODE."
    }

    $benchFile = Join-Path $BackendDir "benchmark.py"
    if (Test-Path $benchFile) {
        Write-Host "`n=== [1b] Checking benchmark script syntax ===" -ForegroundColor Cyan
        & $VenvPython -m py_compile $benchFile
        if ($LASTEXITCODE -ne 0) {
            throw "benchmark.py syntax check failed."
        }
    }
} finally {
    Pop-Location
}

Write-Host "`n=== [2/3] Running Frontend TypeScript typecheck ===" -ForegroundColor Cyan
Push-Location $FrontendDir
try {
    & $NpxCmd tsc --noEmit
    if ($LASTEXITCODE -ne 0) {
        throw "TypeScript typecheck failed with exit code $LASTEXITCODE."
    }

    Write-Host "`n=== [3/3] Running Frontend Vite production build ===" -ForegroundColor Cyan
    & $NpmCmd run build
    if ($LASTEXITCODE -ne 0) {
        throw "Frontend build failed with exit code $LASTEXITCODE."
    }
} finally {
    Pop-Location
}

Write-Host "`n[PASS] All Backend & Frontend checks succeeded." -ForegroundColor Green
