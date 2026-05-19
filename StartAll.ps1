#!/usr/bin/env powershell
# CraneSafe AI - PowerShell Startup Script
# Run: .\StartAll.ps1

$ErrorActionPreference = "Continue"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "   CraneSafe AI - Startup Script" -ForegroundColor Cyan
Write-Host "   Crane Safety Monitoring System" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "[1/4] Checking Python environment..." -ForegroundColor Yellow
try {
    $pythonVersion = & python --version 2>&1
    Write-Host "OK - $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Python not found" -ForegroundColor Red
    Write-Host "Please install Python 3.9+ at https://www.python.org/downloads/" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check dependencies
Write-Host ""
Write-Host "[2/4] Checking dependencies..." -ForegroundColor Yellow
$backendDir = Join-Path $scriptDir "backend"
$reqFile = Join-Path $backendDir "requirements.txt"

if (-not (Test-Path $reqFile)) {
    Write-Host "ERROR: requirements.txt not found" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Installing packages..." -ForegroundColor Yellow
& pip install -r $reqFile -q 2>&1 | Out-Null
Write-Host "OK - Dependencies ready" -ForegroundColor Green

# Check .env
Write-Host ""
Write-Host "[3/4] Checking configuration..." -ForegroundColor Yellow
$envFile = Join-Path $backendDir ".env"
if (-not (Test-Path $envFile)) {
    Write-Host "WARNING: .env file not found" -ForegroundColor Yellow
} else {
    Write-Host "OK - Configuration file found" -ForegroundColor Green
}

# Start services
Write-Host ""
Write-Host "[4/4] Starting services..." -ForegroundColor Yellow
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "   Backend:  http://localhost:5000" -ForegroundColor Cyan
Write-Host "   Frontend: http://localhost:8000" -ForegroundColor Cyan
Write-Host "   Initializing (first run ~30s)" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Start frontend in background
Write-Host "Starting Frontend HTTP Server..." -ForegroundColor Yellow
$frontendDir = Join-Path $scriptDir "frontend"
if (Test-Path $frontendDir) {
    $frontendJob = Start-Job -ScriptBlock {
        Set-Location $args[0]
        & python -m http.server 8000 2>&1 | Out-Null
    } -ArgumentList $frontendDir
    Start-Sleep -Seconds 2
    Write-Host "OK - Frontend started on port 8000" -ForegroundColor Green
} else {
    Write-Host "WARNING: Frontend directory not found" -ForegroundColor Yellow
}

# Open browser
Write-Host ""
Write-Host "Opening browser..." -ForegroundColor Yellow
try {
    Start-Process "http://localhost:8000"
} catch {
    Write-Host "Could not open browser, please visit: http://localhost:8000" -ForegroundColor Yellow
}

# Start backend (foreground)
Write-Host ""
Write-Host "Starting Backend Flask Service..." -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop services" -ForegroundColor Magenta
Write-Host ""

Push-Location $backendDir
try {
    & python app.py
}
catch {
    Write-Host "ERROR: Backend failed to start" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
}
finally {
    # Clean up
    Write-Host ""
    Write-Host "Cleaning up services..." -ForegroundColor Yellow
    if (Get-Variable frontendJob -ErrorAction SilentlyContinue) {
        Stop-Job -Job $frontendJob -ErrorAction SilentlyContinue
        Remove-Job -Job $frontendJob -ErrorAction SilentlyContinue
    }
    Pop-Location
}

Write-Host ""
Write-Host "Services stopped" -ForegroundColor Yellow
Read-Host "Press Enter to exit"
