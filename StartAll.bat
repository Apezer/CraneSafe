@echo off
setlocal enabledelayedexpansion
REM CraneSafe AI - One-Click Startup Script (Windows)

cls
echo.
echo ================================================
echo   CraneSafe AI - Startup Script
echo   Crane Safety Monitoring System
echo ================================================
echo.

REM Get script directory
set SCRIPT_DIR=%~dp0

REM Check Python
echo [1/4] Checking Python environment...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found
    echo Please install Python 3.9+ at https://www.python.org/downloads/
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PY_VERSION=%%i
echo OK - %PY_VERSION%

REM Check dependencies
echo.
echo [2/4] Checking dependencies...
cd /d "%SCRIPT_DIR%backend"
if not exist "requirements.txt" (
    echo ERROR: requirements.txt not found
    cd /d "%SCRIPT_DIR%"
    pause
    exit /b 1
)
echo Installing dependencies if needed...
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo WARNING: Some dependencies failed to install
    echo Attempting to continue anyway...
)
echo OK - Dependencies checked

REM Check .env file
echo.
echo [3/4] Checking configuration...
if not exist ".env" (
    echo WARNING: .env file not found
    echo Please configure your API keys
)
echo OK - Configuration check complete

REM Start services
echo.
echo [4/4] Starting services...
echo ================================================
echo   Backend: http://localhost:5000
echo   Frontend: http://localhost:8000
echo   Initializing (first run may take 30s)
echo ================================================
echo.

REM Start frontend in separate window
start "CraneSafe Frontend" /d "%SCRIPT_DIR%frontend" cmd /c "python -m http.server 8000"

REM Wait for frontend
timeout /t 1 /nobreak >nul

REM Open browser
timeout /t 1 /nobreak >nul
start "" "http://localhost:8000"

REM Start backend (main window)
cd /d "%SCRIPT_DIR%backend"
echo Starting Backend Service...
python app.py

REM Keep window open on error
if errorlevel 1 (
    echo.
    echo ERROR: Backend failed to start
    echo Press any key to exit...
    pause >nul
)

endlocal
