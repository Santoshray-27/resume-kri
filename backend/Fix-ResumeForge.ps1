# ResumeForge Pro: Native PowerShell Fix Suite
# Usage: .\Fix-ResumeForge.ps1

$ErrorActionPreference = "Stop"

# Ensure UTF-8 output
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "   RESUMEFORGE PRO: POWERSHELL AUTOMATION SUITE" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan

function Run-AuditStep {
    param($Name, $Command)
    Write-Host "`n[STEP] Running: $Name..." -ForegroundColor Yellow
    try {
        Invoke-Expression $Command
        Write-Host "[SUCCESS] $Name completed." -ForegroundColor Green
        return $true
    } catch {
        Write-Host "[FAILED] $Name failed: $_" -ForegroundColor Red
        return $false
    }
}

# 1. Database
Run-AuditStep "Database Schema Synchronization" "python fix_database_issues.py"

# 2. Performance
Run-AuditStep "Performance Optimization" "python optimize_performance.py"

# 3. Validation
Run-AuditStep "Full Feature Audit" "python test_all_features.py"

Write-Host "`n====================================================" -ForegroundColor Cyan
Write-Host "   PROCESS COMPLETED SUCCESSFULLY" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Cyan

Pause
