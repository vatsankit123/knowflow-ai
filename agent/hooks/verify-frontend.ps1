<#
  Hook-equivalent: frontend validation.
  Runs npm run lint and npm run build from frontend/.
  Exits non-zero if any check fails.
#>

$ErrorActionPreference = "Continue"
$repoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$frontend = Join-Path $repoRoot "frontend"

if (-not (Test-Path $frontend)) {
    Write-Host "NOT RUN: frontend/ does not exist yet at $frontend (frontend task not implemented)." -ForegroundColor Yellow
    exit 1
}

$failed = $false
Push-Location $frontend

Write-Host "== npm run lint ==" -ForegroundColor Cyan
npm run lint
if ($LASTEXITCODE -ne 0) {
    Write-Host "FAIL: npm run lint" -ForegroundColor Red
    $failed = $true
} else {
    Write-Host "PASS: npm run lint" -ForegroundColor Green
}

Write-Host "== npm run build ==" -ForegroundColor Cyan
npm run build
if ($LASTEXITCODE -ne 0) {
    Write-Host "FAIL: npm run build" -ForegroundColor Red
    $failed = $true
} else {
    Write-Host "PASS: npm run build" -ForegroundColor Green
}

Pop-Location

if ($failed) {
    Write-Host "FRONTEND VALIDATION: FAIL" -ForegroundColor Red
    exit 1
}

Write-Host "FRONTEND VALIDATION: PASS" -ForegroundColor Green
exit 0
