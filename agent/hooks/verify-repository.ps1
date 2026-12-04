<#
  Hook-equivalent: repository hygiene validation.
  Confirms .gitignore covers required patterns and, if git is initialized,
  that no forbidden paths (secrets, env files, build artifacts, caches)
  are tracked.
  Exits non-zero if any check fails.
#>

$ErrorActionPreference = "Continue"
$repoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Push-Location $repoRoot

$failed = $false
$requiredGitignoreEntries = @(
    ".env", "*.db", ".venv", "venv", "__pycache__",
    ".pytest_cache", ".ruff_cache", "node_modules", "frontend/dist"
)

$gitignorePath = Join-Path $repoRoot ".gitignore"
if (-not (Test-Path $gitignorePath)) {
    Write-Host "FAIL: .gitignore not found at repository root." -ForegroundColor Red
    $failed = $true
} else {
    $gitignoreContent = Get-Content $gitignorePath -Raw
    foreach ($pattern in $requiredGitignoreEntries) {
        if ($gitignoreContent -notmatch [regex]::Escape($pattern)) {
            Write-Host "FAIL: .gitignore is missing an entry for '$pattern'." -ForegroundColor Red
            $failed = $true
        }
    }
    if (-not $failed) {
        Write-Host "PASS: .gitignore covers all required patterns." -ForegroundColor Green
    }
}

$gitAvailable = Get-Command git -ErrorAction SilentlyContinue
$isGitRepo = Test-Path (Join-Path $repoRoot ".git")

if ($gitAvailable -and $isGitRepo) {
    Write-Host "== Scanning git-tracked files for forbidden content ==" -ForegroundColor Cyan
    $tracked = git ls-files
    $forbiddenRegexes = @(
        '\.env$', '\.db$', '(^|/)\.venv/', '(^|/)venv/',
        '(^|/)__pycache__/', '(^|/)\.pytest_cache/', '(^|/)\.ruff_cache/',
        '(^|/)node_modules/', '^frontend/dist/'
    )
    $anyTracked = $false
    foreach ($pattern in $forbiddenRegexes) {
        $matches = $tracked | Where-Object { $_ -match $pattern }
        if ($matches) {
            $anyTracked = $true
            Write-Host "FAIL: forbidden tracked file(s) matching '$pattern':" -ForegroundColor Red
            $matches | ForEach-Object { Write-Host "  $_" }
            $failed = $true
        }
    }
    if (-not $anyTracked) {
        Write-Host "PASS: no forbidden files are tracked by git." -ForegroundColor Green
    }
} else {
    Write-Host "WARNING: git not available or repository not yet initialized; skipping tracked-file scan. Re-run after 'git init' and an initial commit." -ForegroundColor Yellow
}

Pop-Location

if ($failed) {
    Write-Host "REPOSITORY VALIDATION: FAIL" -ForegroundColor Red
    exit 1
}

Write-Host "REPOSITORY VALIDATION: PASS" -ForegroundColor Green
exit 0
