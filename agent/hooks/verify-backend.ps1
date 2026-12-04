<#
  Hook-equivalent: backend validation.
  Runs ruff format --check, ruff check, and pytest against backend/.
  Exits non-zero if any check fails.
#>

$ErrorActionPreference = "Continue"
$repoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$backend = Join-Path $repoRoot "backend"

if (-not (Test-Path $backend)) {
    Write-Host "NOT RUN: backend/ does not exist yet at $backend (foundation task not implemented)." -ForegroundColor Yellow
    exit 1
}

$failed = $false

Write-Host "== ruff format --check backend ==" -ForegroundColor Cyan
python -m ruff format --check $backend
if ($LASTEXITCODE -ne 0) {
    Write-Host "FAIL: ruff format --check" -ForegroundColor Red
    $failed = $true
} else {
    Write-Host "PASS: ruff format --check" -ForegroundColor Green
}

Write-Host "== ruff check backend ==" -ForegroundColor Cyan
python -m ruff check $backend
if ($LASTEXITCODE -ne 0) {
    Write-Host "FAIL: ruff check" -ForegroundColor Red
    $failed = $true
} else {
    Write-Host "PASS: ruff check" -ForegroundColor Green
}

Write-Host "== pytest backend/app/tests ==" -ForegroundColor Cyan
python -m pytest (Join-Path $backend "app\tests") -q
if ($LASTEXITCODE -ne 0) {
    Write-Host "FAIL: pytest" -ForegroundColor Red
    $failed = $true
} else {
    Write-Host "PASS: pytest" -ForegroundColor Green
}

if ($failed) {
    Write-Host "BACKEND VALIDATION: FAIL" -ForegroundColor Red
    exit 1
}

Write-Host "BACKEND VALIDATION: PASS" -ForegroundColor Green
exit 0
