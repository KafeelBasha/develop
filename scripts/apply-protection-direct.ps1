#!/usr/bin/env pwsh
# apply-protection-direct.ps1
# Applies branch protection via GitHub REST API using Personal Access Token
#
# Usage:
#   $env:GITHUB_TOKEN = "ghp_your_token_here"
#   .\.github\apply-protection-direct.ps1

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repo = "KafeelBasha/develop"
$token = $env:GITHUB_TOKEN

if (-not $token) {
    Write-Host "ERROR: GITHUB_TOKEN environment variable not set." -ForegroundColor Red
    Write-Host ""
    Write-Host "Steps to create a token:" -ForegroundColor Yellow
    Write-Host "1. Go to: https://github.com/settings/tokens/new" -ForegroundColor White
    Write-Host "2. Note: 'Branch protection token'" -ForegroundColor White
    Write-Host "3. Expiration: 90 days (or custom)" -ForegroundColor White
    Write-Host "4. Select scopes: repo (all)" -ForegroundColor White
    Write-Host "5. Click 'Generate token'" -ForegroundColor White
    Write-Host "6. Copy the token and run:" -ForegroundColor White
    Write-Host '   $env:GITHUB_TOKEN = "ghp_yourTokenHere"' -ForegroundColor Cyan
    Write-Host '   .\.github\apply-protection-direct.ps1' -ForegroundColor Cyan
    exit 1
}

$headers = @{
    "Authorization" = "Bearer $token"
    "Accept"        = "application/vnd.github+json"
    "X-GitHub-Api-Version" = "2022-11-28"
}

$protection = @{
    required_status_checks = @{
        strict   = $true
        contexts = @("Lint (ruff)", "Test (pytest)")
    }
    enforce_admins = $true
    required_pull_request_reviews = @{
        dismiss_stale_reviews = $true
        require_code_owner_reviews = $false
        required_approving_review_count = 1
    }
    restrictions = $null
    required_conversation_resolution = $true
}

foreach ($branch in @("main", "develop")) {
    Write-Host ""
    Write-Host "Applying protection to '$branch'..." -ForegroundColor Cyan
    
    try {
        $uri = "https://api.github.com/repos/$repo/branches/$branch/protection"
        $response = Invoke-RestMethod -Uri $uri -Method Put -Headers $headers -Body ($protection | ConvertTo-Json -Depth 5) -ContentType "application/json"
        Write-Host "✅ '$branch' branch protection applied." -ForegroundColor Green
    } catch {
        Write-Host "❌ Failed to apply protection to '$branch':" -ForegroundColor Red
        Write-Host $_.Exception.Message -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "Validating..." -ForegroundColor Cyan

foreach ($branch in @("main", "develop")) {
    Write-Host ""
    Write-Host "── $branch ──" -ForegroundColor White
    try {
        $uri = "https://api.github.com/repos/$repo/branches/$branch/protection"
        $p = Invoke-RestMethod -Uri $uri -Headers $headers
        Write-Host "  Required checks     : $($p.required_status_checks.contexts -join ', ')" -ForegroundColor White
        Write-Host "  Required approvals  : $($p.required_pull_request_reviews.required_approving_review_count)" -ForegroundColor White
        Write-Host "  Enforce admins      : $($p.enforce_admins.enabled)" -ForegroundColor White
        Write-Host "  Dismiss stale       : $($p.required_pull_request_reviews.dismiss_stale_reviews)" -ForegroundColor White
    } catch {
        Write-Host "  Could not fetch protection status" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "Done. Both branches are protected." -ForegroundColor Green
Write-Host ""
Write-Host "Merge flow from now on:" -ForegroundColor White
Write-Host "  feat/* → develop  :  CI green + 1 approval  → merge enabled" -ForegroundColor White
Write-Host "  develop → main    :  CI green + 1 approval  → merge enabled → Streamlit deploys" -ForegroundColor White
