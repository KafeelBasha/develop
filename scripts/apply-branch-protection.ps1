#!/usr/bin/env pwsh
# apply-branch-protection.ps1
#
# Installs GitHub CLI (if missing), authenticates, and applies
# branch protection rules to `main` and `develop`.
#
# Usage:
#   .\.github\apply-branch-protection.ps1
#
# Requirements:
#   - Run from the repo root
#   - Windows with winget, OR manually install gh from https://cli.github.com/

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# ── 1. Install GitHub CLI if missing ─────────────────────────────────────────
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Write-Host "GitHub CLI not found. Installing via winget..." -ForegroundColor Yellow
    winget install --id GitHub.cli --silent --accept-package-agreements --accept-source-agreements
    # Refresh PATH for current session
    $env:PATH = [System.Environment]::GetEnvironmentVariable("PATH", "Machine") + ";" +
                [System.Environment]::GetEnvironmentVariable("PATH", "User")
}

$ghVersion = gh --version | Select-Object -First 1
Write-Host "Using: $ghVersion" -ForegroundColor Green

# ── 2. Authenticate if not already ───────────────────────────────────────────
$authStatus = gh auth status 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Not authenticated. Launching GitHub login..." -ForegroundColor Yellow
    gh auth login --web --hostname github.com
}

Write-Host "Authenticated." -ForegroundColor Green

# ── 3. Define protection payload ─────────────────────────────────────────────
$repo = "KafeelBasha/develop"

$protection = @{
    required_status_checks         = @{
        strict   = $true
        contexts = @("Lint (ruff)", "Test (pytest)")
    }
    enforce_admins                  = $true
    required_pull_request_reviews   = @{
        dismiss_stale_reviews            = $true
        require_code_owner_reviews       = $false
        required_approving_review_count  = 1
    }
    restrictions                    = $null
    required_conversation_resolution = $true
} | ConvertTo-Json -Depth 5

# ── 4. Apply to both branches ─────────────────────────────────────────────────
foreach ($branch in @("main", "develop")) {
    Write-Host ""
    Write-Host "Applying protection to '$branch'..." -ForegroundColor Cyan

    $protection | gh api "repos/$repo/branches/$branch/protection" `
        --method PUT `
        --input - 2>&1

    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ '$branch' branch protection applied." -ForegroundColor Green
    } else {
        Write-Host "❌ Failed to apply protection to '$branch'. Check output above." -ForegroundColor Red
        exit 1
    }
}

# ── 5. Validate ───────────────────────────────────────────────────────────────
Write-Host ""
Write-Host "Validating..." -ForegroundColor Cyan

foreach ($branch in @("main", "develop")) {
    Write-Host ""
    Write-Host "── $branch ──" -ForegroundColor White
    gh api "repos/$repo/branches/$branch/protection" | `
        python -c "
import sys, json
d = json.load(sys.stdin)
print('  Required checks     :', d['required_status_checks']['contexts'])
print('  Required approvals  :', d['required_pull_request_reviews']['required_approving_review_count'])
print('  Enforce admins      :', d['enforce_admins']['enabled'])
print('  Dismiss stale       :', d['required_pull_request_reviews']['dismiss_stale_reviews'])
"
}

Write-Host ""
Write-Host "Done. Both branches are protected." -ForegroundColor Green
Write-Host ""
Write-Host "Merge flow from now on:" -ForegroundColor White
Write-Host "  feat/* → develop  :  CI green + 1 approval  → merge enabled"
Write-Host "  develop → main    :  CI green + 1 approval  → merge enabled → Streamlit deploys"
